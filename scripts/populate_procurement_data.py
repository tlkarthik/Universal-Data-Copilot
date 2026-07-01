"""
Populate procurement database with realistic transactional data.
Maintains referential integrity across all tables.
"""

import snowflake.connector
import pandas as pd
from faker import Faker
import random
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv
from snowflake.connector.pandas_tools import write_pandas

load_dotenv()

fake = Faker()
Faker.seed(42)
random.seed(42)

conn = snowflake.connector.connect(
    account=os.getenv('SNOWFLAKE_ACCOUNT'),
    user=os.getenv('SNOWFLAKE_USER'),
    password=os.getenv('SNOWFLAKE_PASSWORD'),
    warehouse='COMPUTE_WH',
    database='PROCUREMENT_DB',
    schema='PROCUREMENT'
)

cursor = conn.cursor()

print("=" * 80)
print("POPULATING PROCUREMENT DATA")
print("=" * 80)

# Get existing master data
print("\nFetching master data...")
cursor.execute("SELECT supplier_id, region, status FROM supplier_master")
suppliers = cursor.fetchall()
print(f"  [OK] {len(suppliers)} suppliers")

cursor.execute("SELECT employee_id, department FROM employee_master WHERE department IN ('Procurement', 'Finance')")
procurement_employees = cursor.fetchall()
print(f"  [OK] {len(procurement_employees)} procurement employees")

cursor.execute("SELECT employee_id, department FROM employee_master")
all_employees = cursor.fetchall()
print(f"  [OK] {len(all_employees)} total employees")

cursor.execute("SELECT employee_id FROM employee_master WHERE department IN ('Warehouse', 'Operations', 'Logistics') LIMIT 100")
warehouse_employees = cursor.fetchall()
if not warehouse_employees:
    warehouse_employees = all_employees[:100]
print(f"  [OK] {len(warehouse_employees)} warehouse employees")

cursor.execute("SELECT item_id, item_name, category, unit_price FROM item_master")
items = cursor.fetchall()
print(f"  [OK] {len(items)} items")

# ==============================================================================
# 1. CONTRACTS (1,000 records)
# ==============================================================================
print("\n[1/7] Generating contracts data...")
contracts_data = []
contract_types = ['Master Service Agreement', 'Purchase Agreement', 'Framework Agreement', 'Blanket PO']
payment_terms_list = ['Net 30', 'Net 45', 'Net 60', '2/10 Net 30', 'Due on Receipt']
statuses = ['Active', 'Active', 'Active', 'Expired', 'Draft']

for i in range(1000):
    supplier = random.choice(suppliers)
    employee = random.choice(procurement_employees)
    start_date = fake.date_between(start_date='-2y', end_date='today')
    end_date = start_date + timedelta(days=random.randint(365, 1095))

    today = datetime.now().date()
    if end_date < today:
        status = 'Expired'
    elif start_date > today:
        status = 'Draft'
    else:
        status = random.choice(['Active', 'Active', 'Active', 'Pending Approval'])

    created_datetime = datetime.combine(start_date - timedelta(days=random.randint(7, 30)), datetime.min.time())

    contracts_data.append({
        'CONTRACT_ID': f'CTR-{i+1:06d}',
        'CONTRACT_NUMBER': f'CN-{start_date.year}-{i+1:05d}',
        'SUPPLIER_ID': supplier[0],
        'CONTRACT_TYPE': random.choice(contract_types),
        'START_DATE': start_date,
        'END_DATE': end_date,
        'TOTAL_VALUE': round(random.uniform(50000, 5000000), 2),
        'STATUS': status,
        'PAYMENT_TERMS': random.choice(payment_terms_list),
        'CURRENCY': 'USD',
        'CREATED_BY': employee[0],
        'CREATED_DATE': created_datetime
    })

contracts_df = pd.DataFrame(contracts_data)
write_pandas(conn, contracts_df, 'CONTRACTS', quote_identifiers=False)
print(f"[OK] Loaded {len(contracts_df):,} contracts")

# ==============================================================================
# 2. REQUISITIONS (8,000 records)
# ==============================================================================
print("\n[2/7] Generating requisitions data...")
requisitions_data = []
req_statuses = ['Draft', 'Submitted', 'Approved', 'Rejected', 'Converted to PO']
priorities = ['Low', 'Medium', 'High', 'Urgent']

for i in range(8000):
    employee = random.choice(all_employees)
    request_date = fake.date_between(start_date='-18m', end_date='today')
    required_date = request_date + timedelta(days=random.randint(7, 90))

    status = random.choice(req_statuses)
    approved_date = None
    approved_by = None

    if status in ['Approved', 'Converted to PO']:
        approved_date = request_date + timedelta(days=random.randint(1, 7))
        approved_by = random.choice(procurement_employees)[0]
    elif status == 'Rejected':
        approved_date = request_date + timedelta(days=random.randint(1, 7))
        approved_by = random.choice(procurement_employees)[0]

    requisitions_data.append({
        'REQUISITION_ID': f'REQ-{i+1:06d}',
        'REQUISITION_NUMBER': f'RN-{request_date.year}-{i+1:05d}',
        'REQUESTOR_ID': employee[0],
        'DEPARTMENT': employee[1],
        'REQUEST_DATE': request_date,
        'REQUIRED_DATE': required_date,
        'STATUS': status,
        'PRIORITY': random.choice(priorities),
        'JUSTIFICATION': fake.sentence(nb_words=10),
        'TOTAL_AMOUNT': round(random.uniform(1000, 100000), 2),
        'APPROVED_BY': approved_by,
        'APPROVED_DATE': approved_date
    })

requisitions_df = pd.DataFrame(requisitions_data)
write_pandas(conn, requisitions_df, 'REQUISITIONS', quote_identifiers=False)
print(f"[OK] Loaded {len(requisitions_df):,} requisitions")

# Get approved requisitions for PO creation
approved_reqs = [r for r in requisitions_data if r['STATUS'] in ['Approved', 'Converted to PO']]
active_contracts = [c for c in contracts_data if c['STATUS'] == 'Active']

# ==============================================================================
# 3. PURCHASE ORDERS (50,000 records)
# ==============================================================================
print("\n[3/7] Generating purchase orders data...")
purchase_orders_data = []
po_statuses = ['Draft', 'Approved', 'Sent to Supplier', 'Acknowledged', 'Partially Received', 'Fully Received', 'Closed', 'Cancelled']
delivery_statuses = ['Not Started', 'In Transit', 'Partially Delivered', 'Delivered', 'Delayed']
locations = ['New York Office', 'London Office', 'Singapore Office', 'Mumbai Office', 'Sydney Office', 'Toronto Office']

for i in range(50000):
    has_requisition = random.random() < 0.7
    requisition = random.choice(approved_reqs) if has_requisition and approved_reqs else None

    has_contract = random.random() < 0.6
    contract = random.choice(active_contracts) if has_contract and active_contracts else None

    buyer = random.choice(procurement_employees)

    if requisition:
        po_date = requisition['APPROVED_DATE'] + timedelta(days=random.randint(1, 5))
        supplier_id = contract['SUPPLIER_ID'] if contract else random.choice(suppliers)[0]
    elif contract:
        po_date = fake.date_between(start_date=contract['START_DATE'], end_date=min(contract['END_DATE'], datetime.now().date()))
        supplier_id = contract['SUPPLIER_ID']
    else:
        po_date = fake.date_between(start_date='-18m', end_date='today')
        supplier_id = random.choice(suppliers)[0]

    delivery_date = po_date + timedelta(days=random.randint(14, 90))

    today = datetime.now().date()
    days_since_po = (today - po_date).days

    if days_since_po < 0:
        status = 'Draft'
        delivery_status = 'Not Started'
    elif days_since_po < 2:
        status = 'Approved'
        delivery_status = 'Not Started'
    elif days_since_po < 5:
        status = random.choice(['Sent to Supplier', 'Acknowledged'])
        delivery_status = 'Not Started'
    elif delivery_date < today:
        status = random.choice(['Partially Received', 'Fully Received', 'Closed'])
        delivery_status = random.choice(['Delivered', 'Delivered', 'Partially Delivered'])
    else:
        status = random.choice(['Acknowledged', 'Partially Received'])
        delivery_status = random.choice(['In Transit', 'Partially Delivered'])

    if random.random() < 0.05:
        status = 'Cancelled'
        delivery_status = 'Not Started'

    if delivery_status == 'In Transit' and random.random() < 0.15:
        delivery_status = 'Delayed'

    created_datetime = datetime.combine(po_date, datetime.min.time())

    purchase_orders_data.append({
        'PO_ID': f'PO-{i+1:06d}',
        'PO_NUMBER': f'PO-{po_date.year}-{i+1:06d}',
        'SUPPLIER_ID': supplier_id,
        'REQUISITION_ID': requisition['REQUISITION_ID'] if requisition else None,
        'CONTRACT_ID': contract['CONTRACT_ID'] if contract else None,
        'BUYER_ID': buyer[0],
        'PO_DATE': po_date,
        'DELIVERY_DATE': delivery_date,
        'STATUS': status,
        'TOTAL_AMOUNT': round(random.uniform(5000, 500000), 2),
        'CURRENCY': 'USD',
        'PAYMENT_TERMS': random.choice(payment_terms_list),
        'SHIP_TO_LOCATION': random.choice(locations),
        'DELIVERY_STATUS': delivery_status,
        'CREATED_DATE': created_datetime
    })

    if i % 10000 == 0 and i > 0:
        print(f"  ... generated {i:,} POs")

purchase_orders_df = pd.DataFrame(purchase_orders_data)
write_pandas(conn, purchase_orders_df, 'PURCHASE_ORDERS', quote_identifiers=False)
print(f"[OK] Loaded {len(purchase_orders_df):,} purchase orders")

# ==============================================================================
# 4. PURCHASE ORDER LINES (200,000+ records, 2-8 lines per PO)
# ==============================================================================
print("\n[4/7] Generating purchase order lines data...")
po_lines_data = []
line_statuses = ['Open', 'Partially Received', 'Fully Received', 'Closed', 'Cancelled']
uom_list = ['EA', 'BOX', 'CS', 'PK', 'SET', 'KG', 'LB']

line_counter = 0
for idx, po in enumerate(purchase_orders_data):
    num_lines = random.randint(2, 8)

    for line_num in range(1, num_lines + 1):
        item = random.choice(items)
        quantity = random.randint(1, 100)
        unit_price = float(item[3]) * random.uniform(0.9, 1.1)
        line_amount = quantity * unit_price

        if po['DELIVERY_STATUS'] == 'Delivered':
            received_qty = quantity
            line_status = random.choice(['Fully Received', 'Closed'])
        elif po['DELIVERY_STATUS'] == 'Partially Delivered':
            received_qty = quantity * random.uniform(0.3, 0.8)
            line_status = 'Partially Received'
        else:
            received_qty = 0
            line_status = 'Open'

        if po['STATUS'] == 'Cancelled':
            line_status = 'Cancelled'
            received_qty = 0

        line_counter += 1
        po_lines_data.append({
            'PO_LINE_ID': f'POL-{line_counter:08d}',
            'PO_ID': po['PO_ID'],
            'LINE_NUMBER': line_num,
            'ITEM_ID': item[0],
            'DESCRIPTION': item[1],
            'QUANTITY': quantity,
            'UNIT_PRICE': round(unit_price, 2),
            'LINE_AMOUNT': round(line_amount, 2),
            'UOM': random.choice(uom_list),
            'DELIVERY_DATE': po['DELIVERY_DATE'],
            'RECEIVED_QUANTITY': round(received_qty, 2),
            'STATUS': line_status
        })

    if idx % 10000 == 0 and idx > 0:
        print(f"  ... generated {len(po_lines_data):,} PO lines for {idx:,} POs")

po_lines_df = pd.DataFrame(po_lines_data)
write_pandas(conn, po_lines_df, 'PURCHASE_ORDER_LINES', quote_identifiers=False)
print(f"[OK] Loaded {len(po_lines_df):,} purchase order lines")

# ==============================================================================
# 5. GOODS RECEIPTS (180,000+ records)
# ==============================================================================
print("\n[5/7] Generating goods receipts data...")
goods_receipts_data = []
quality_statuses = ['Passed', 'Passed', 'Passed', 'Failed', 'Pending']
gr_statuses = ['Completed', 'Completed', 'Pending Inspection', 'Partially Accepted']

gr_counter = 0
for idx, po_line in enumerate(po_lines_data):
    if po_line['RECEIVED_QUANTITY'] > 0:
        num_receipts = random.randint(1, 3) if po_line['STATUS'] == 'Partially Received' else 1

        remaining_qty = po_line['RECEIVED_QUANTITY']
        for receipt_num in range(num_receipts):
            if remaining_qty <= 0:
                break

            receipt_qty = remaining_qty if receipt_num == num_receipts - 1 else remaining_qty * random.uniform(0.3, 0.7)
            quality_status = random.choice(quality_statuses)

            if quality_status == 'Failed':
                accepted_qty = 0
                rejected_qty = receipt_qty
            elif quality_status == 'Pending':
                accepted_qty = 0
                rejected_qty = 0
            else:
                accepted_qty = receipt_qty * random.uniform(0.95, 1.0)
                rejected_qty = receipt_qty - accepted_qty

            po = next(p for p in purchase_orders_data if p['PO_ID'] == po_line['PO_ID'])
            receipt_date = po['DELIVERY_DATE'] + timedelta(days=random.randint(-5, 10))

            gr_counter += 1
            goods_receipts_data.append({
                'GR_ID': f'GR-{gr_counter:08d}',
                'GR_NUMBER': f'GR-{receipt_date.year}-{gr_counter:07d}',
                'PO_LINE_ID': po_line['PO_LINE_ID'],
                'PO_ID': po_line['PO_ID'],
                'RECEIPT_DATE': receipt_date,
                'RECEIVED_QUANTITY': round(receipt_qty, 2),
                'ACCEPTED_QUANTITY': round(accepted_qty, 2),
                'REJECTED_QUANTITY': round(rejected_qty, 2),
                'RECEIVED_BY': random.choice(warehouse_employees)[0],
                'STATUS': random.choice(gr_statuses) if quality_status == 'Passed' else 'Pending Inspection',
                'QUALITY_CHECK_STATUS': quality_status,
                'NOTES': fake.sentence() if random.random() < 0.2 else None
            })

            remaining_qty -= receipt_qty

    if idx % 50000 == 0 and idx > 0:
        print(f"  ... generated {len(goods_receipts_data):,} goods receipts")

goods_receipts_df = pd.DataFrame(goods_receipts_data)
write_pandas(conn, goods_receipts_df, 'GOODS_RECEIPTS', quote_identifiers=False)
print(f"[OK] Loaded {len(goods_receipts_df):,} goods receipts")

# ==============================================================================
# 6. INVOICES (40,000 records)
# ==============================================================================
print("\n[6/7] Generating invoices data...")
invoices_data = []
invoice_statuses = ['Draft', 'Pending Approval', 'Approved', 'Rejected', 'Paid', 'Partially Paid', 'Overdue']
payment_statuses = ['Unpaid', 'Partially Paid', 'Paid', 'Overdue']

pos_with_receipts = list(set([gr['PO_ID'] for gr in goods_receipts_data]))
pos_to_invoice = random.sample(pos_with_receipts, int(len(pos_with_receipts) * 0.8))

for i, po_id in enumerate(pos_to_invoice):
    po = next(p for p in purchase_orders_data if p['PO_ID'] == po_id)

    gr_dates = [gr['RECEIPT_DATE'] for gr in goods_receipts_data if gr['PO_ID'] == po_id]
    if gr_dates:
        invoice_date = max(gr_dates) + timedelta(days=random.randint(1, 14))
    else:
        invoice_date = po['DELIVERY_DATE'] + timedelta(days=random.randint(7, 21))

    payment_term = po['PAYMENT_TERMS']
    if 'Net 30' in payment_term:
        days_to_pay = 30
    elif 'Net 45' in payment_term:
        days_to_pay = 45
    elif 'Net 60' in payment_term:
        days_to_pay = 60
    else:
        days_to_pay = 30

    due_date = invoice_date + timedelta(days=days_to_pay)

    today = datetime.now().date()
    if due_date < today:
        status = random.choice(['Paid', 'Paid', 'Overdue'])
        payment_status = 'Paid' if status == 'Paid' else 'Overdue'
    else:
        status = random.choice(['Pending Approval', 'Approved', 'Approved'])
        payment_status = 'Unpaid'

    net_amount = po['TOTAL_AMOUNT'] * random.uniform(0.8, 1.0)
    tax_amount = net_amount * 0.1
    total_amount = net_amount + tax_amount

    approved_date = None
    approved_by_emp = None
    if status in ['Approved', 'Paid']:
        approved_date = invoice_date + timedelta(days=random.randint(1, 5))
        approved_by_emp = random.choice(procurement_employees)[0]

    received_date = invoice_date + timedelta(days=random.randint(0, 3))

    invoices_data.append({
        'INVOICE_ID': f'INV-{i+1:06d}',
        'INVOICE_NUMBER': f'SI-{po["SUPPLIER_ID"][-4:]}-{invoice_date.year}-{i+1:05d}',
        'SUPPLIER_ID': po['SUPPLIER_ID'],
        'PO_ID': po_id,
        'INVOICE_DATE': invoice_date,
        'DUE_DATE': due_date,
        'TOTAL_AMOUNT': round(total_amount, 2),
        'TAX_AMOUNT': round(tax_amount, 2),
        'NET_AMOUNT': round(net_amount, 2),
        'CURRENCY': 'USD',
        'STATUS': status,
        'PAYMENT_STATUS': payment_status,
        'RECEIVED_DATE': received_date,
        'APPROVED_BY': approved_by_emp,
        'APPROVED_DATE': approved_date
    })

    if i % 10000 == 0 and i > 0:
        print(f"  ... generated {i:,} invoices")

invoices_df = pd.DataFrame(invoices_data)
write_pandas(conn, invoices_df, 'INVOICES', quote_identifiers=False)
print(f"[OK] Loaded {len(invoices_df):,} invoices")

# ==============================================================================
# 7. PAYMENTS (35,000 records)
# ==============================================================================
print("\n[7/7] Generating payments data...")
payments_data = []
payment_methods = ['Wire Transfer', 'ACH', 'Check', 'Credit Card', 'Electronic Payment']
payment_statuses_pay = ['Completed', 'Completed', 'Pending', 'Failed', 'Cancelled']

paid_invoices = [inv for inv in invoices_data if inv['PAYMENT_STATUS'] in ['Paid', 'Partially Paid']]

for i, invoice in enumerate(paid_invoices):
    payment_date = invoice['APPROVED_DATE'] + timedelta(days=random.randint(1, 10)) if invoice['APPROVED_DATE'] else invoice['DUE_DATE']

    if invoice['PAYMENT_STATUS'] == 'Partially Paid':
        payment_amount = invoice['TOTAL_AMOUNT'] * random.uniform(0.5, 0.9)
    else:
        payment_amount = invoice['TOTAL_AMOUNT']

    payments_data.append({
        'PAYMENT_ID': f'PAY-{i+1:06d}',
        'PAYMENT_NUMBER': f'PMT-{payment_date.year}-{i+1:06d}',
        'INVOICE_ID': invoice['INVOICE_ID'],
        'SUPPLIER_ID': invoice['SUPPLIER_ID'],
        'PAYMENT_DATE': payment_date,
        'PAYMENT_AMOUNT': round(payment_amount, 2),
        'PAYMENT_METHOD': random.choice(payment_methods),
        'REFERENCE_NUMBER': f'REF-{fake.uuid4()[:12].upper()}',
        'STATUS': random.choice(['Completed', 'Completed', 'Completed', 'Pending']),
        'PROCESSED_BY': random.choice(procurement_employees)[0],
        'BANK_ACCOUNT': f'****{random.randint(1000, 9999)}'
    })

payments_df = pd.DataFrame(payments_data)
write_pandas(conn, payments_df, 'PAYMENTS', quote_identifiers=False)
print(f"[OK] Loaded {len(payments_df):,} payments")

# ==============================================================================
# SUMMARY
# ==============================================================================
print("\n" + "=" * 80)
print("DATA POPULATION COMPLETE")
print("=" * 80)

cursor.execute("""
SELECT
    'contracts' as table_name, COUNT(*) as row_count FROM contracts
UNION ALL
SELECT 'requisitions', COUNT(*) FROM requisitions
UNION ALL
SELECT 'purchase_orders', COUNT(*) FROM purchase_orders
UNION ALL
SELECT 'purchase_order_lines', COUNT(*) FROM purchase_order_lines
UNION ALL
SELECT 'goods_receipts', COUNT(*) FROM goods_receipts
UNION ALL
SELECT 'invoices', COUNT(*) FROM invoices
UNION ALL
SELECT 'payments', COUNT(*) FROM payments
ORDER BY table_name
""")

print("\n📊 Final Table Counts:")
total_rows = 0
for row in cursor.fetchall():
    count = row[1]
    total_rows += count
    print(f"   {row[0]:25s}: {count:>10,} rows")

print(f"\n   {'TOTAL':25s}: {total_rows:>10,} rows")

print("\n[SUCCESS] All data loaded successfully with referential integrity!")

cursor.close()
conn.close()

print("\n" + "=" * 80)
print("ENTERPRISE PROCUREMENT DATABASE READY!")
print("=" * 80)

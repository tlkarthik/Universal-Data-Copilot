"""
Generate complete procurement schema with meaningful relationships.

This creates a realistic procure-to-pay flow:
1. Employee creates Requisition for Items
2. Requisition becomes Purchase Order with Supplier
3. PO has multiple PO Lines (items)
4. Goods Receipt confirms delivery
5. Supplier sends Invoice matching PO
6. Payment settles Invoice

All data maintains referential integrity and tells a coherent story.
"""

import snowflake.connector
import pandas as pd
from faker import Faker
import random
from datetime import datetime, timedelta
from decimal import Decimal
import os
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

fake = Faker()
Faker.seed(42)
random.seed(42)

# Snowflake connection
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
print("GENERATING COMPLETE PROCUREMENT SCHEMA")
print("=" * 80)

from snowflake.connector.pandas_tools import write_pandas

# ============================================================================
# STEP 1: Create Contracts Table
# ============================================================================
print("\n[1/7] Generating CONTRACTS data...")
conn.commit()

# Get existing suppliers and employees
cursor.execute("SELECT supplier_id, region FROM supplier_master")
suppliers = cursor.fetchall()

cursor.execute("SELECT employee_id, department FROM employee_master WHERE department IN ('Procurement', 'Finance')")
procurement_employees = cursor.fetchall()

# Generate 1000 contracts
contracts_data = []
contract_types = ['Master Service Agreement', 'Purchase Agreement', 'Framework Agreement', 'Blanket PO']
payment_terms_list = ['Net 30', 'Net 45', 'Net 60', '2/10 Net 30', 'Due on Receipt']
statuses = ['Active', 'Expired', 'Draft', 'Pending Approval']

for i in range(1000):
    supplier = random.choice(suppliers)
    employee = random.choice(procurement_employees)
    start_date = fake.date_between(start_date='-2y', end_date='today')
    end_date = start_date + timedelta(days=random.randint(365, 1095))  # 1-3 years

    # Determine status based on dates
    today = datetime.now().date()
    if end_date < today:
        status = 'Expired'
    elif start_date > today:
        status = 'Pending Approval'
    else:
        status = random.choice(['Active', 'Active', 'Active', 'Draft'])  # Bias toward Active

    contracts_data.append({
        'contract_id': f'CTR-{i+1:06d}',
        'contract_number': f'CN-{start_date.year}-{i+1:05d}',
        'supplier_id': supplier[0],
        'contract_type': random.choice(contract_types),
        'start_date': start_date,
        'end_date': end_date,
        'total_value': round(random.uniform(50000, 5000000), 2),
        'status': status,
        'payment_terms': random.choice(payment_terms_list),
        'currency': 'USD',
        'created_by': employee[0],
        'created_date': start_date - timedelta(days=random.randint(7, 30))
    })

contracts_df = pd.DataFrame(contracts_data)
success, nchunks, nrows, _ = write_pandas(conn, contracts_df, 'contracts', auto_create_table=True)
print(f"✓ Inserted {len(contracts_df):,} contracts")

# ============================================================================
# STEP 2: Create Requisitions Table
# ============================================================================
print("\n[2/7] Creating REQUISITIONS table...")

cursor.execute("""
CREATE OR REPLACE TABLE requisitions (
    requisition_id VARCHAR(50) PRIMARY KEY,
    requisition_number VARCHAR(50) UNIQUE NOT NULL,
    requestor_id VARCHAR(50) NOT NULL,
    department VARCHAR(50),
    request_date DATE,
    required_date DATE,
    status VARCHAR(20),
    priority VARCHAR(20),
    justification TEXT,
    total_amount DECIMAL(15,2),
    approved_by VARCHAR(50),
    approved_date DATE,
    -- FOREIGN KEY (requestor_id) REFERENCES employee_master(employee_id)
)
""")
conn.commit()

cursor.execute("SELECT employee_id, department FROM employee_master")
all_employees = cursor.fetchall()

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
        'requisition_id': f'REQ-{i+1:06d}',
        'requisition_number': f'RN-{request_date.year}-{i+1:05d}',
        'requestor_id': employee[0],
        'department': employee[1],
        'request_date': request_date,
        'required_date': required_date,
        'status': status,
        'priority': random.choice(priorities),
        'justification': fake.sentence(nb_words=10),
        'total_amount': round(random.uniform(1000, 100000), 2),
        'approved_by': approved_by,
        'approved_date': approved_date
    })

requisitions_df = pd.DataFrame(requisitions_data)
# Data cleared by CREATE OR REPLACE above
# cursor.execute("DELETE FROM requisitions")
write_pandas(conn,requisitions_df, 'requisitions', auto_create_table=True)
print(f"✓ Inserted {len(requisitions_df):,} requisitions")

# ============================================================================
# STEP 3: Create Purchase Orders Table
# ============================================================================
print("\n[3/7] Creating PURCHASE_ORDERS table...")

cursor.execute("""
CREATE OR REPLACE TABLE purchase_orders (
    po_id VARCHAR(50) PRIMARY KEY,
    po_number VARCHAR(50) UNIQUE NOT NULL,
    supplier_id VARCHAR(50) NOT NULL,
    requisition_id VARCHAR(50),
    contract_id VARCHAR(50),
    buyer_id VARCHAR(50) NOT NULL,
    po_date DATE,
    delivery_date DATE,
    status VARCHAR(20),
    total_amount DECIMAL(15,2),
    currency VARCHAR(10),
    payment_terms VARCHAR(50),
    ship_to_location VARCHAR(100),
    delivery_status VARCHAR(20),
    created_date TIMESTAMP,
    -- FOREIGN KEY (supplier_id) REFERENCES supplier_master(supplier_id),
    -- FOREIGN KEY (requisition_id) REFERENCES requisitions(requisition_id),
    -- FOREIGN KEY (contract_id) REFERENCES contracts(contract_id),
    -- FOREIGN KEY (buyer_id) REFERENCES employee_master(employee_id)
)
""")
conn.commit()

# Get approved requisitions that can be converted to POs
approved_reqs = [r for r in requisitions_data if r['status'] in ['Approved', 'Converted to PO']]
active_contracts = [c for c in contracts_data if c['status'] == 'Active']

purchase_orders_data = []
po_statuses = ['Draft', 'Approved', 'Sent to Supplier', 'Acknowledged', 'Partially Received', 'Fully Received', 'Closed', 'Cancelled']
delivery_statuses = ['Not Started', 'In Transit', 'Partially Delivered', 'Delivered', 'Delayed']
locations = ['New York Office', 'London Office', 'Singapore Office', 'Mumbai Office', 'Sydney Office', 'Toronto Office']

# Create 50,000 POs
for i in range(50000):
    # 70% of POs have a requisition, 30% are direct
    has_requisition = random.random() < 0.7
    requisition = random.choice(approved_reqs) if has_requisition and approved_reqs else None

    # 60% of POs have a contract
    has_contract = random.random() < 0.6
    contract = random.choice(active_contracts) if has_contract and active_contracts else None

    buyer = random.choice(procurement_employees)

    # If requisition exists, use its date as basis
    if requisition:
        po_date = requisition['approved_date'] + timedelta(days=random.randint(1, 5))
        supplier_id = contract['supplier_id'] if contract else random.choice(suppliers)[0]
    elif contract:
        # PO within contract period
        po_date = fake.date_between(start_date=contract['start_date'], end_date=min(contract['end_date'], datetime.now().date()))
        supplier_id = contract['supplier_id']
    else:
        po_date = fake.date_between(start_date='-18m', end_date='today')
        supplier_id = random.choice(suppliers)[0]

    delivery_date = po_date + timedelta(days=random.randint(14, 90))

    # Determine status based on dates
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

    # Small chance of cancellation
    if random.random() < 0.05:
        status = 'Cancelled'
        delivery_status = 'Not Started'

    # Small chance of delay
    if delivery_status == 'In Transit' and random.random() < 0.15:
        delivery_status = 'Delayed'

    purchase_orders_data.append({
        'po_id': f'PO-{i+1:06d}',
        'po_number': f'PO-{po_date.year}-{i+1:06d}',
        'supplier_id': supplier_id,
        'requisition_id': requisition['requisition_id'] if requisition else None,
        'contract_id': contract['contract_id'] if contract else None,
        'buyer_id': buyer[0],
        'po_date': po_date,
        'delivery_date': delivery_date,
        'status': status,
        'total_amount': round(random.uniform(5000, 500000), 2),
        'currency': 'USD',
        'payment_terms': random.choice(payment_terms_list),
        'ship_to_location': random.choice(locations),
        'delivery_status': delivery_status,
        'created_date': po_date
    })

purchase_orders_df = pd.DataFrame(purchase_orders_data)
# Data cleared by CREATE OR REPLACE above
# cursor.execute("DELETE FROM purchase_orders")
write_pandas(conn,purchase_orders_df, 'purchase_orders', auto_create_table=True)
print(f"✓ Inserted {len(purchase_orders_df):,} purchase orders")

# ============================================================================
# STEP 4: Create Purchase Order Lines Table
# ============================================================================
print("\n[4/7] Creating PURCHASE_ORDER_LINES table...")

cursor.execute("""
CREATE OR REPLACE TABLE purchase_order_lines (
    po_line_id VARCHAR(50) PRIMARY KEY,
    po_id VARCHAR(50) NOT NULL,
    line_number INT,
    item_id VARCHAR(50) NOT NULL,
    description TEXT,
    quantity DECIMAL(10,2),
    unit_price DECIMAL(10,2),
    line_amount DECIMAL(15,2),
    uom VARCHAR(20),
    delivery_date DATE,
    received_quantity DECIMAL(10,2),
    status VARCHAR(20),
    -- FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id),
    -- FOREIGN KEY (item_id) REFERENCES item_master(item_id)
)
""")
conn.commit()

cursor.execute("SELECT item_id, item_name, category, unit_price FROM item_master")
items = cursor.fetchall()

po_lines_data = []
line_statuses = ['Open', 'Partially Received', 'Fully Received', 'Closed', 'Cancelled']
uom_list = ['EA', 'BOX', 'CS', 'PK', 'SET', 'KG', 'LB']

line_counter = 0
for po in purchase_orders_data:
    # Each PO has 2-8 line items
    num_lines = random.randint(2, 8)
    po_total = 0

    for line_num in range(1, num_lines + 1):
        item = random.choice(items)
        quantity = random.randint(1, 100)
        unit_price = float(item[3]) * random.uniform(0.9, 1.1)  # Slight variation from catalog price
        line_amount = quantity * unit_price
        po_total += line_amount

        # Received quantity based on PO delivery status
        if po['delivery_status'] == 'Delivered':
            received_qty = quantity
            line_status = random.choice(['Fully Received', 'Closed'])
        elif po['delivery_status'] == 'Partially Delivered':
            received_qty = quantity * random.uniform(0.3, 0.8)
            line_status = 'Partially Received'
        else:
            received_qty = 0
            line_status = 'Open'

        if po['status'] == 'Cancelled':
            line_status = 'Cancelled'
            received_qty = 0

        line_counter += 1
        po_lines_data.append({
            'po_line_id': f'POL-{line_counter:08d}',
            'po_id': po['po_id'],
            'line_number': line_num,
            'item_id': item[0],
            'description': item[1],
            'quantity': quantity,
            'unit_price': round(unit_price, 2),
            'line_amount': round(line_amount, 2),
            'uom': random.choice(uom_list),
            'delivery_date': po['delivery_date'],
            'received_quantity': round(received_qty, 2),
            'status': line_status
        })

    # Update PO total (not actually updating in this script, but for consistency)
    po['total_amount'] = round(po_total, 2)

po_lines_df = pd.DataFrame(po_lines_data)
# Data cleared by CREATE OR REPLACE above
# cursor.execute("DELETE FROM purchase_order_lines")
write_pandas(conn,po_lines_df, 'purchase_order_lines', auto_create_table=True)
print(f"✓ Inserted {len(po_lines_df):,} purchase order lines")

# ============================================================================
# STEP 5: Create Goods Receipts Table
# ============================================================================
print("\n[5/7] Creating GOODS_RECEIPTS table...")

cursor.execute("""
CREATE OR REPLACE TABLE goods_receipts (
    gr_id VARCHAR(50) PRIMARY KEY,
    gr_number VARCHAR(50) UNIQUE NOT NULL,
    po_line_id VARCHAR(50) NOT NULL,
    po_id VARCHAR(50) NOT NULL,
    receipt_date DATE,
    received_quantity DECIMAL(10,2),
    accepted_quantity DECIMAL(10,2),
    rejected_quantity DECIMAL(10,2),
    received_by VARCHAR(50),
    status VARCHAR(20),
    quality_check_status VARCHAR(20),
    notes TEXT,
    -- FOREIGN KEY (po_line_id) REFERENCES purchase_order_lines(po_line_id),
    -- FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id),
    -- FOREIGN KEY (received_by) REFERENCES employee_master(employee_id)
)
""")
conn.commit()

cursor.execute("SELECT employee_id FROM employee_master WHERE department IN ('Warehouse', 'Operations', 'Logistics')")
warehouse_employees = cursor.fetchall()
if not warehouse_employees:
    warehouse_employees = all_employees[:100]  # Fallback

goods_receipts_data = []
quality_statuses = ['Passed', 'Passed', 'Passed', 'Failed', 'Pending']
gr_statuses = ['Completed', 'Completed', 'Pending Inspection', 'Partially Accepted']

gr_counter = 0
for po_line in po_lines_data:
    if po_line['received_quantity'] > 0:
        # Create 1-3 receipts per line
        num_receipts = random.randint(1, 3) if po_line['status'] == 'Partially Received' else 1

        remaining_qty = po_line['received_quantity']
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
                accepted_qty = receipt_qty * random.uniform(0.95, 1.0)  # 95-100% acceptance
                rejected_qty = receipt_qty - accepted_qty

            # Find the PO for this line
            po = next(p for p in purchase_orders_data if p['po_id'] == po_line['po_id'])
            receipt_date = po['delivery_date'] + timedelta(days=random.randint(-5, 10))

            gr_counter += 1
            goods_receipts_data.append({
                'gr_id': f'GR-{gr_counter:08d}',
                'gr_number': f'GR-{receipt_date.year}-{gr_counter:07d}',
                'po_line_id': po_line['po_line_id'],
                'po_id': po_line['po_id'],
                'receipt_date': receipt_date,
                'received_quantity': round(receipt_qty, 2),
                'accepted_quantity': round(accepted_qty, 2),
                'rejected_quantity': round(rejected_qty, 2),
                'received_by': random.choice(warehouse_employees)[0],
                'status': random.choice(gr_statuses) if quality_status == 'Passed' else 'Pending Inspection',
                'quality_check_status': quality_status,
                'notes': fake.sentence() if random.random() < 0.2 else None
            })

            remaining_qty -= receipt_qty

goods_receipts_df = pd.DataFrame(goods_receipts_data)
# Data cleared by CREATE OR REPLACE above
# cursor.execute("DELETE FROM goods_receipts")
write_pandas(conn,goods_receipts_df, 'goods_receipts', auto_create_table=True)
print(f"✓ Inserted {len(goods_receipts_df):,} goods receipts")

# ============================================================================
# STEP 6: Create Invoices Table
# ============================================================================
print("\n[6/7] Creating INVOICES table...")

cursor.execute("""
CREATE OR REPLACE TABLE invoices (
    invoice_id VARCHAR(50) PRIMARY KEY,
    invoice_number VARCHAR(50) UNIQUE NOT NULL,
    supplier_id VARCHAR(50) NOT NULL,
    po_id VARCHAR(50),
    invoice_date DATE,
    due_date DATE,
    total_amount DECIMAL(15,2),
    tax_amount DECIMAL(15,2),
    net_amount DECIMAL(15,2),
    currency VARCHAR(10),
    status VARCHAR(20),
    payment_status VARCHAR(20),
    received_date DATE,
    approved_by VARCHAR(50),
    approved_date DATE,
    -- FOREIGN KEY (supplier_id) REFERENCES supplier_master(supplier_id),
    -- FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id)
)
""")
conn.commit()

invoices_data = []
invoice_statuses = ['Draft', 'Pending Approval', 'Approved', 'Rejected', 'Paid', 'Partially Paid', 'Overdue']
payment_statuses = ['Unpaid', 'Partially Paid', 'Paid', 'Overdue']

# Create invoices for 80% of POs that have receipts
pos_with_receipts = list(set([gr['po_id'] for gr in goods_receipts_data]))
pos_to_invoice = random.sample(pos_with_receipts, int(len(pos_with_receipts) * 0.8))

for i, po_id in enumerate(pos_to_invoice):
    po = next(p for p in purchase_orders_data if p['po_id'] == po_id)

    # Invoice date after receipt
    gr_dates = [gr['receipt_date'] for gr in goods_receipts_data if gr['po_id'] == po_id]
    if gr_dates:
        invoice_date = max(gr_dates) + timedelta(days=random.randint(1, 14))
    else:
        invoice_date = po['delivery_date'] + timedelta(days=random.randint(7, 21))

    # Parse payment terms to get due date
    payment_term = po['payment_terms']
    if 'Net 30' in payment_term:
        days_to_pay = 30
    elif 'Net 45' in payment_term:
        days_to_pay = 45
    elif 'Net 60' in payment_term:
        days_to_pay = 60
    else:
        days_to_pay = 30

    due_date = invoice_date + timedelta(days=days_to_pay)

    # Determine status based on dates
    today = datetime.now().date()
    if due_date < today:
        status = random.choice(['Paid', 'Paid', 'Overdue'])
        payment_status = 'Paid' if status == 'Paid' else 'Overdue'
    else:
        status = random.choice(['Pending Approval', 'Approved', 'Approved'])
        payment_status = 'Unpaid'

    # Invoice amount slightly varies from PO (could have partial delivery, taxes, etc.)
    net_amount = po['total_amount'] * random.uniform(0.8, 1.0)
    tax_amount = net_amount * 0.1  # 10% tax
    total_amount = net_amount + tax_amount

    approved_date = None
    approved_by_emp = None
    if status in ['Approved', 'Paid']:
        approved_date = invoice_date + timedelta(days=random.randint(1, 5))
        approved_by_emp = random.choice(procurement_employees)[0]

    received_date = invoice_date + timedelta(days=random.randint(0, 3))

    invoices_data.append({
        'invoice_id': f'INV-{i+1:06d}',
        'invoice_number': f'SI-{po["supplier_id"][-4:]}-{invoice_date.year}-{i+1:05d}',
        'supplier_id': po['supplier_id'],
        'po_id': po_id,
        'invoice_date': invoice_date,
        'due_date': due_date,
        'total_amount': round(total_amount, 2),
        'tax_amount': round(tax_amount, 2),
        'net_amount': round(net_amount, 2),
        'currency': 'USD',
        'status': status,
        'payment_status': payment_status,
        'received_date': received_date,
        'approved_by': approved_by_emp,
        'approved_date': approved_date
    })

invoices_df = pd.DataFrame(invoices_data)
# Data cleared by CREATE OR REPLACE above
# cursor.execute("DELETE FROM invoices")
write_pandas(conn,invoices_df, 'invoices', auto_create_table=True)
print(f"✓ Inserted {len(invoices_df):,} invoices")

# ============================================================================
# STEP 7: Create Payments Table
# ============================================================================
print("\n[7/7] Creating PAYMENTS table...")

cursor.execute("""
CREATE OR REPLACE TABLE payments (
    payment_id VARCHAR(50) PRIMARY KEY,
    payment_number VARCHAR(50) UNIQUE NOT NULL,
    invoice_id VARCHAR(50) NOT NULL,
    supplier_id VARCHAR(50) NOT NULL,
    payment_date DATE,
    payment_amount DECIMAL(15,2),
    payment_method VARCHAR(50),
    reference_number VARCHAR(100),
    status VARCHAR(20),
    processed_by VARCHAR(50),
    bank_account VARCHAR(50),
    -- FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id),
    -- FOREIGN KEY (supplier_id) REFERENCES supplier_master(supplier_id),
    -- FOREIGN KEY (processed_by) REFERENCES employee_master(employee_id)
)
""")
conn.commit()

cursor.execute("SELECT employee_id FROM employee_master WHERE department IN ('Finance', 'Accounts Payable')")
finance_employees = cursor.fetchall()
if not finance_employees:
    finance_employees = procurement_employees

payments_data = []
payment_methods = ['Wire Transfer', 'ACH', 'Check', 'Credit Card', 'Electronic Payment']
payment_statuses = ['Completed', 'Completed', 'Pending', 'Failed', 'Cancelled']

# Create payments for paid invoices
paid_invoices = [inv for inv in invoices_data if inv['payment_status'] in ['Paid', 'Partially Paid']]

for i, invoice in enumerate(paid_invoices):
    payment_date = invoice['approved_date'] + timedelta(days=random.randint(1, 10)) if invoice['approved_date'] else invoice['due_date']

    # Payment amount could be full or partial
    if invoice['payment_status'] == 'Partially Paid':
        payment_amount = invoice['total_amount'] * random.uniform(0.5, 0.9)
    else:
        payment_amount = invoice['total_amount']

    payments_data.append({
        'payment_id': f'PAY-{i+1:06d}',
        'payment_number': f'PMT-{payment_date.year}-{i+1:06d}',
        'invoice_id': invoice['invoice_id'],
        'supplier_id': invoice['supplier_id'],
        'payment_date': payment_date,
        'payment_amount': round(payment_amount, 2),
        'payment_method': random.choice(payment_methods),
        'reference_number': f'REF-{fake.uuid4()[:12].upper()}',
        'status': random.choice(['Completed', 'Completed', 'Completed', 'Pending']),
        'processed_by': random.choice(finance_employees)[0],
        'bank_account': f'****{random.randint(1000, 9999)}'
    })

payments_df = pd.DataFrame(payments_data)
# Data cleared by CREATE OR REPLACE above
# cursor.execute("DELETE FROM payments")
write_pandas(conn,payments_df, 'payments', auto_create_table=True)
print(f"✓ Inserted {len(payments_df):,} payments")

# ============================================================================
# Summary
# ============================================================================
print("\n" + "=" * 80)
print("SCHEMA GENERATION COMPLETE")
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
for row in cursor.fetchall():
    print(f"   {row[0]:25s}: {row[1]:>10,} rows")

print("\n✅ All tables created successfully with referential integrity!")
print("\n🔗 Relationships:")
print("   Employee → Requisition → Purchase Order → PO Lines → Goods Receipt")
print("                                ↓              ↓")
print("                           Supplier ←──── Contract")
print("                                ↓              ↓")
print("                           Invoice ────────→ Payment")

cursor.close()
conn.close()

print("\n" + "=" * 80)
print("Ready for complex JOIN queries!")
print("=" * 80)

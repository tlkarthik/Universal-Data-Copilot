"""
Comprehensive data quality audit for procurement database.
Checks referential integrity, business logic, date consistency, and more.
"""

import snowflake.connector
import os
from dotenv import load_dotenv

load_dotenv()

conn = snowflake.connector.connect(
    account=os.getenv('SNOWFLAKE_ACCOUNT'),
    user=os.getenv('SNOWFLAKE_USER'),
    password=os.getenv('SNOWFLAKE_PASSWORD'),
    warehouse='COMPUTE_WH',
    database='PROCUREMENT_DB',
    schema='PROCUREMENT'
)

cursor = conn.cursor()

print('=' * 80)
print('DATA QUALITY AUDIT REPORT')
print('=' * 80)

# ==============================================================================
# 1. CHECK REFERENTIAL INTEGRITY
# ==============================================================================
print('\n[1. REFERENTIAL INTEGRITY CHECK]')
print('-' * 80)

# Check contracts -> supplier_master
cursor.execute('''
    SELECT COUNT(*) as orphaned
    FROM contracts
    WHERE supplier_id NOT IN (SELECT supplier_id FROM supplier_master)
''')
orphaned = cursor.fetchone()[0]
status = '[OK]' if orphaned == 0 else '[ERROR]'
print(f'{status} Contracts with invalid supplier_id: {orphaned} (should be 0)')

# Check contracts -> employee_master
cursor.execute('''
    SELECT COUNT(*) as orphaned
    FROM contracts
    WHERE created_by NOT IN (SELECT employee_id FROM employee_master)
''')
orphaned = cursor.fetchone()[0]
status = '[OK]' if orphaned == 0 else '[ERROR]'
print(f'{status} Contracts with invalid created_by: {orphaned} (should be 0)')

# Check purchase_orders -> supplier_master
cursor.execute('''
    SELECT COUNT(*) as orphaned
    FROM purchase_orders
    WHERE supplier_id NOT IN (SELECT supplier_id FROM supplier_master)
''')
orphaned = cursor.fetchone()[0]
status = '[OK]' if orphaned == 0 else '[ERROR]'
print(f'{status} POs with invalid supplier_id: {orphaned} (should be 0)')

# Check purchase_orders -> contracts (NULL allowed)
cursor.execute('''
    SELECT COUNT(*) as orphaned
    FROM purchase_orders
    WHERE contract_id IS NOT NULL
      AND contract_id NOT IN (SELECT contract_id FROM contracts)
''')
orphaned = cursor.fetchone()[0]
status = '[OK]' if orphaned == 0 else '[ERROR]'
print(f'{status} POs with invalid contract_id: {orphaned} (should be 0)')

# Check purchase_order_lines -> purchase_orders
cursor.execute('''
    SELECT COUNT(*) as orphaned
    FROM purchase_order_lines
    WHERE po_id NOT IN (SELECT po_id FROM purchase_orders)
''')
orphaned = cursor.fetchone()[0]
status = '[OK]' if orphaned == 0 else '[ERROR]'
print(f'{status} PO Lines with invalid po_id: {orphaned} (should be 0)')

# Check invoices -> purchase_orders
cursor.execute('''
    SELECT COUNT(*) as orphaned
    FROM invoices
    WHERE po_id IS NOT NULL
      AND po_id NOT IN (SELECT po_id FROM purchase_orders)
''')
orphaned = cursor.fetchone()[0]
status = '[OK]' if orphaned == 0 else '[ERROR]'
print(f'{status} Invoices with invalid po_id: {orphaned} (should be 0)')

# Check payments -> invoices
cursor.execute('''
    SELECT COUNT(*) as orphaned
    FROM payments
    WHERE invoice_id NOT IN (SELECT invoice_id FROM invoices)
''')
orphaned = cursor.fetchone()[0]
status = '[OK]' if orphaned == 0 else '[ERROR]'
print(f'{status} Payments with invalid invoice_id: {orphaned} (should be 0)')

# ==============================================================================
# 2. CHECK DATA REALISM - DATES
# ==============================================================================
print('\n[2. DATE LOGIC VALIDATION]')
print('-' * 80)

# Check contract dates (end > start)
cursor.execute('''
    SELECT COUNT(*) as bad_dates
    FROM contracts
    WHERE end_date <= start_date
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} Contracts with end_date <= start_date: {bad} (should be 0)')

# Check PO dates (delivery > po_date)
cursor.execute('''
    SELECT COUNT(*) as bad_dates
    FROM purchase_orders
    WHERE delivery_date <= po_date
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} POs with delivery_date <= po_date: {bad} (should be 0)')

# Check invoice dates (due > invoice)
cursor.execute('''
    SELECT COUNT(*) as bad_dates
    FROM invoices
    WHERE due_date <= invoice_date
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} Invoices with due_date <= invoice_date: {bad} (should be 0)')

# Check requisition approval logic
cursor.execute('''
    SELECT COUNT(*) as bad_dates
    FROM requisitions
    WHERE approved_date IS NOT NULL
      AND approved_date < request_date
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} Requisitions approved before request: {bad} (should be 0)')

# ==============================================================================
# 3. CHECK DATA REALISM - AMOUNTS
# ==============================================================================
print('\n[3. AMOUNT VALIDATION]')
print('-' * 80)

# Check contract values are positive
cursor.execute('''
    SELECT COUNT(*) as bad_amounts
    FROM contracts
    WHERE total_value <= 0
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} Contracts with zero/negative value: {bad} (should be 0)')

# Check PO amounts are positive
cursor.execute('''
    SELECT COUNT(*) as bad_amounts
    FROM purchase_orders
    WHERE total_amount <= 0
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} POs with zero/negative amount: {bad} (should be 0)')

# Check PO line amounts match calculation
cursor.execute('''
    SELECT COUNT(*) as mismatched
    FROM purchase_order_lines
    WHERE ABS(line_amount - (quantity * unit_price)) > 0.01
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} PO lines with amount mismatch: {bad} (should be 0)')

# Check invoice tax calculation is reasonable
cursor.execute('''
    SELECT COUNT(*) as bad_tax
    FROM invoices
    WHERE ABS(total_amount - (net_amount + tax_amount)) > 0.01
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} Invoices with tax calculation error: {bad} (should be 0)')

# ==============================================================================
# 4. CHECK BUSINESS LOGIC
# ==============================================================================
print('\n[4. BUSINESS LOGIC VALIDATION]')
print('-' * 80)

# Check received_quantity <= ordered quantity
cursor.execute('''
    SELECT COUNT(*) as over_received
    FROM purchase_order_lines
    WHERE received_quantity > quantity * 1.1
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad < 100 else '[WARN]'
print(f'{status} PO lines over-received by >10%: {bad} (low is good)')

# Check goods receipt accepted + rejected = received
cursor.execute('''
    SELECT COUNT(*) as mismatched
    FROM goods_receipts
    WHERE ABS(received_quantity - (accepted_quantity + rejected_quantity)) > 0.01
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} Goods receipts with qty mismatch: {bad} (should be 0)')

# Check payment amount <= invoice amount
cursor.execute('''
    SELECT COUNT(*) as overpaid
    FROM payments p
    JOIN invoices i ON p.invoice_id = i.invoice_id
    WHERE p.payment_amount > i.total_amount * 1.01
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[WARN]'
print(f'{status} Payments exceeding invoice by >1%: {bad} (should be 0)')

# Check cancelled POs don't have invoices
cursor.execute('''
    SELECT COUNT(*) as bad_invoices
    FROM invoices i
    JOIN purchase_orders po ON i.po_id = po.po_id
    WHERE po.status = 'Cancelled'
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[WARN]'
print(f'{status} Invoices for cancelled POs: {bad} (low is good)')

# ==============================================================================
# 5. CHECK STATUS TRANSITIONS
# ==============================================================================
print('\n[5. STATUS CONSISTENCY]')
print('-' * 80)

# Check PO status vs delivery status alignment
cursor.execute('''
    SELECT COUNT(*) as misaligned
    FROM purchase_orders
    WHERE status IN ('Fully Received', 'Closed')
      AND delivery_status NOT IN ('Delivered', 'Partially Delivered')
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad < 100 else '[WARN]'
print(f'{status} POs with status/delivery mismatch: {bad} (low is acceptable)')

# Check paid invoices have payments
cursor.execute('''
    SELECT COUNT(*) as missing_payments
    FROM invoices
    WHERE payment_status = 'Paid'
      AND invoice_id NOT IN (SELECT invoice_id FROM payments)
''')
bad = cursor.fetchone()[0]
status = '[OK]' if bad == 0 else '[ERROR]'
print(f'{status} Paid invoices without payment records: {bad} (should be 0)')

# ==============================================================================
# 6. SAMPLE DATA INSPECTION
# ==============================================================================
print('\n[6. SAMPLE DATA INSPECTION]')
print('-' * 80)

print('\nSample Contract:')
cursor.execute('''
    SELECT c.contract_number, s.supplier_name, c.total_value, c.status,
           c.start_date, c.end_date
    FROM contracts c
    JOIN supplier_master s ON c.supplier_id = s.supplier_id
    LIMIT 1
''')
row = cursor.fetchone()
print(f'  {row[0]}: {row[1]}, ${row[2]:,.2f}, {row[3]}, {row[4]} to {row[5]}')

print('\nSample Purchase Order with Supplier:')
cursor.execute('''
    SELECT po.po_number, s.supplier_name, po.total_amount, po.status,
           po.po_date, po.delivery_date
    FROM purchase_orders po
    JOIN supplier_master s ON po.supplier_id = s.supplier_id
    LIMIT 1
''')
row = cursor.fetchone()
print(f'  {row[0]}: {row[1]}, ${row[2]:,.2f}, {row[3]}, {row[4]} -> {row[5]}')

print('\nSample Invoice with PO:')
cursor.execute('''
    SELECT i.invoice_number, po.po_number, s.supplier_name,
           i.total_amount, i.payment_status
    FROM invoices i
    JOIN purchase_orders po ON i.po_id = po.po_id
    JOIN supplier_master s ON i.supplier_id = s.supplier_id
    LIMIT 1
''')
row = cursor.fetchone()
print(f'  {row[0]}: PO {row[1]}, {row[2]}, ${row[3]:,.2f}, {row[4]}')

# ==============================================================================
# 7. TEST VIEWS
# ==============================================================================
print('\n[7. VIEW VALIDATION]')
print('-' * 80)

print('\nv_supplier_spend_summary (top 3):')
cursor.execute('''
    SELECT supplier_name, total_pos, total_spend, avg_po_value
    FROM v_supplier_spend_summary
    WHERE total_pos > 0
    ORDER BY total_spend DESC
    LIMIT 3
''')
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]} POs, ${row[2]:,.2f} total, ${row[3]:,.2f} avg')

print('\nv_open_po_dashboard (sample):')
cursor.execute('''
    SELECT po_number, supplier_name, urgency, days_overdue
    FROM v_open_po_dashboard
    LIMIT 3
''')
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]}, {row[2]}, {row[3]} days')

print('\nv_invoice_aging (aging buckets):')
cursor.execute('''
    SELECT aging_bucket, COUNT(*) as invoice_count, SUM(total_amount) as total_amount
    FROM v_invoice_aging
    GROUP BY aging_bucket
    ORDER BY aging_bucket
''')
for row in cursor.fetchall():
    print(f'  {row[0]}: {row[1]} invoices, ${row[2]:,.2f}')

# ==============================================================================
# 8. TEST COMPLEX JOIN
# ==============================================================================
print('\n[8. COMPLEX JOIN TEST]')
print('-' * 80)

print('\n3-Way Match Sample (PO vs Invoice vs GR):')
cursor.execute('''
    SELECT
        po.po_number,
        i.invoice_number,
        po.total_amount as po_amount,
        i.net_amount as invoice_amount,
        (i.net_amount - po.total_amount) as variance,
        COUNT(DISTINCT gr.gr_id) as gr_count
    FROM purchase_orders po
    JOIN invoices i ON po.po_id = i.po_id
    LEFT JOIN goods_receipts gr ON po.po_id = gr.po_id
    GROUP BY po.po_number, i.invoice_number, po.total_amount, i.net_amount
    HAVING ABS(i.net_amount - po.total_amount) > 1000
    LIMIT 3
''')
for row in cursor.fetchall():
    print(f'  PO {row[0]}: Invoice {row[1]}, PO=${row[2]:,.2f}, Inv=${row[3]:,.2f}, Var=${row[4]:,.2f}, {row[5]} receipts')

# ==============================================================================
# 9. DATA DISTRIBUTION CHECK
# ==============================================================================
print('\n[9. DATA DISTRIBUTION]')
print('-' * 80)

print('\nPO Status Distribution:')
cursor.execute('''
    SELECT status, COUNT(*) as count,
           ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as pct
    FROM purchase_orders
    GROUP BY status
    ORDER BY count DESC
''')
for row in cursor.fetchall():
    print(f'  {row[0]:25s}: {row[1]:>6,} ({row[2]:>5.1f}%)')

print('\nInvoice Payment Status Distribution:')
cursor.execute('''
    SELECT payment_status, COUNT(*) as count,
           ROUND(COUNT(*) * 100.0 / SUM(COUNT(*)) OVER (), 2) as pct
    FROM invoices
    GROUP BY payment_status
    ORDER BY count DESC
''')
for row in cursor.fetchall():
    print(f'  {row[0]:25s}: {row[1]:>6,} ({row[2]:>5.1f}%)')

conn.close()

print('\n' + '=' * 80)
print('AUDIT COMPLETE')
print('=' * 80)

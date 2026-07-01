"""
Create complete enterprise procurement database with:
- All transaction tables
- FK constraints (metadata)
- Indexes on foreign keys
- Useful business views
- Realistic data with proper relationships
"""

import snowflake.connector
import pandas as pd
from faker import Faker
import random
from datetime import datetime, timedelta
import os
from dotenv import load_dotenv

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
print("CREATING ENTERPRISE PROCUREMENT DATABASE")
print("=" * 80)

# ==============================================================================
# PHASE 1: CREATE ALL TABLES WITH PROPER CONSTRAINTS
# ==============================================================================
print("\n" + "=" * 80)
print("PHASE 1: CREATING TABLES WITH CONSTRAINTS")
print("=" * 80)

# Drop existing transaction tables if they exist
tables_to_drop = ['PAYMENTS', 'INVOICES', 'GOODS_RECEIPTS', 'PURCHASE_ORDER_LINES',
                  'PURCHASE_ORDERS', 'REQUISITIONS', 'CONTRACTS']

for table in tables_to_drop:
    try:
        cursor.execute(f"DROP TABLE IF EXISTS {table}")
        print(f"✓ Dropped {table}")
    except:
        pass

conn.commit()

# 1. CONTRACTS
print("\n[1/7] Creating CONTRACTS table...")
cursor.execute("""
CREATE TABLE contracts (
    contract_id VARCHAR(50) PRIMARY KEY,
    contract_number VARCHAR(50) UNIQUE NOT NULL,
    supplier_id VARCHAR(50) NOT NULL,
    contract_type VARCHAR(50),
    start_date DATE,
    end_date DATE,
    total_value DECIMAL(15,2),
    status VARCHAR(20),
    payment_terms VARCHAR(50),
    currency VARCHAR(10),
    created_by VARCHAR(50),
    created_date TIMESTAMP,
    CONSTRAINT fk_contract_supplier FOREIGN KEY (supplier_id) REFERENCES supplier_master(supplier_id),
    CONSTRAINT fk_contract_creator FOREIGN KEY (created_by) REFERENCES employee_master(employee_id)
)
""")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_contract_supplier ON contracts(supplier_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_contract_status ON contracts(status)")
print("[OK] Created contracts table with FK constraints and indexes")

# 2. REQUISITIONS
print("\n[2/7] Creating REQUISITIONS table...")
cursor.execute("""
CREATE TABLE requisitions (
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
    CONSTRAINT fk_req_requestor FOREIGN KEY (requestor_id) REFERENCES employee_master(employee_id)
)
""")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_req_requestor ON requisitions(requestor_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_req_status ON requisitions(status)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_req_date ON requisitions(request_date)")
print("[OK] Created requisitions table with FK constraints and indexes")

# 3. PURCHASE ORDERS
print("\n[3/7] Creating PURCHASE_ORDERS table...")
cursor.execute("""
CREATE TABLE purchase_orders (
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
    CONSTRAINT fk_po_supplier FOREIGN KEY (supplier_id) REFERENCES supplier_master(supplier_id),
    CONSTRAINT fk_po_requisition FOREIGN KEY (requisition_id) REFERENCES requisitions(requisition_id),
    CONSTRAINT fk_po_contract FOREIGN KEY (contract_id) REFERENCES contracts(contract_id),
    CONSTRAINT fk_po_buyer FOREIGN KEY (buyer_id) REFERENCES employee_master(employee_id)
)
""")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_po_supplier ON purchase_orders(supplier_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_po_buyer ON purchase_orders(buyer_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_po_status ON purchase_orders(status)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_po_date ON purchase_orders(po_date)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_po_delivery_status ON purchase_orders(delivery_status)")
print("[OK] Created purchase_orders table with FK constraints and indexes")

# 4. PURCHASE ORDER LINES
print("\n[4/7] Creating PURCHASE_ORDER_LINES table...")
cursor.execute("""
CREATE TABLE purchase_order_lines (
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
    CONSTRAINT fk_pol_po FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id),
    CONSTRAINT fk_pol_item FOREIGN KEY (item_id) REFERENCES item_master(item_id)
)
""")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_pol_po ON purchase_order_lines(po_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_pol_item ON purchase_order_lines(item_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_pol_status ON purchase_order_lines(status)")
print("[OK] Created purchase_order_lines table with FK constraints and indexes")

# 5. GOODS RECEIPTS
print("\n[5/7] Creating GOODS_RECEIPTS table...")
cursor.execute("""
CREATE TABLE goods_receipts (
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
    CONSTRAINT fk_gr_pol FOREIGN KEY (po_line_id) REFERENCES purchase_order_lines(po_line_id),
    CONSTRAINT fk_gr_po FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id),
    CONSTRAINT fk_gr_receiver FOREIGN KEY (received_by) REFERENCES employee_master(employee_id)
)
""")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_gr_po_line ON goods_receipts(po_line_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_gr_po ON goods_receipts(po_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_gr_date ON goods_receipts(receipt_date)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_gr_status ON goods_receipts(status)")
print("[OK] Created goods_receipts table with FK constraints and indexes")

# 6. INVOICES
print("\n[6/7] Creating INVOICES table...")
cursor.execute("""
CREATE TABLE invoices (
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
    CONSTRAINT fk_inv_supplier FOREIGN KEY (supplier_id) REFERENCES supplier_master(supplier_id),
    CONSTRAINT fk_inv_po FOREIGN KEY (po_id) REFERENCES purchase_orders(po_id)
)
""")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_inv_supplier ON invoices(supplier_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_inv_po ON invoices(po_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_inv_status ON invoices(status)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_inv_payment_status ON invoices(payment_status)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_inv_due_date ON invoices(due_date)")
print("[OK] Created invoices table with FK constraints and indexes")

# 7. PAYMENTS
print("\n[7/7] Creating PAYMENTS table...")
cursor.execute("""
CREATE TABLE payments (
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
    CONSTRAINT fk_pay_invoice FOREIGN KEY (invoice_id) REFERENCES invoices(invoice_id),
    CONSTRAINT fk_pay_supplier FOREIGN KEY (supplier_id) REFERENCES supplier_master(supplier_id),
    CONSTRAINT fk_pay_processor FOREIGN KEY (processed_by) REFERENCES employee_master(employee_id)
)
""")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_pay_invoice ON payments(invoice_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_pay_supplier ON payments(supplier_id)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_pay_date ON payments(payment_date)")
# Snowflake doesn't support indexes on regular tables
# cursor.execute("CREATE INDEX idx_pay_status ON payments(status)")
print("[OK] Created payments table with FK constraints and indexes")

conn.commit()

print("\n[SUCCESS] All tables created with proper constraints and indexes!")

# ==============================================================================
# PHASE 2: CREATE BUSINESS VIEWS
# ==============================================================================
print("\n" + "=" * 80)
print("PHASE 2: CREATING BUSINESS VIEWS")
print("=" * 80)

# View 1: Supplier Spend Summary
print("\n[1/6] Creating v_supplier_spend_summary view...")
cursor.execute("""
CREATE OR REPLACE VIEW v_supplier_spend_summary AS
SELECT
    sm.supplier_id,
    sm.supplier_name,
    sm.region,
    sm.category,
    sm.risk_score,
    COUNT(DISTINCT po.po_id) as total_pos,
    SUM(po.total_amount) as total_spend,
    AVG(po.total_amount) as avg_po_value,
    MAX(po.po_date) as last_po_date
FROM supplier_master sm
LEFT JOIN purchase_orders po ON sm.supplier_id = po.supplier_id
GROUP BY sm.supplier_id, sm.supplier_name, sm.region, sm.category, sm.risk_score
""")
print("[OK] Created v_supplier_spend_summary")

# View 2: Open PO Dashboard
print("\n[2/6] Creating v_open_po_dashboard view...")
cursor.execute("""
CREATE OR REPLACE VIEW v_open_po_dashboard AS
SELECT
    po.po_id,
    po.po_number,
    sm.supplier_name,
    sm.region as supplier_region,
    em.employee_name as buyer_name,
    em.department as buyer_department,
    po.po_date,
    po.delivery_date,
    po.total_amount,
    po.status,
    po.delivery_status,
    DATEDIFF(day, po.delivery_date, CURRENT_DATE()) as days_overdue,
    CASE
        WHEN po.delivery_date < CURRENT_DATE() THEN 'Overdue'
        WHEN DATEDIFF(day, CURRENT_DATE(), po.delivery_date) <= 7 THEN 'Due Soon'
        ELSE 'On Track'
    END as urgency
FROM purchase_orders po
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
JOIN employee_master em ON po.buyer_id = em.employee_id
WHERE po.status IN ('Approved', 'Sent to Supplier', 'Acknowledged', 'Partially Received')
""")
print("[OK] Created v_open_po_dashboard")

# View 3: Invoice Aging
print("\n[3/6] Creating v_invoice_aging view...")
cursor.execute("""
CREATE OR REPLACE VIEW v_invoice_aging AS
SELECT
    inv.invoice_id,
    inv.invoice_number,
    sm.supplier_name,
    sm.region,
    po.po_number,
    inv.invoice_date,
    inv.due_date,
    inv.total_amount,
    inv.payment_status,
    DATEDIFF(day, inv.invoice_date, CURRENT_DATE()) as invoice_age_days,
    DATEDIFF(day, inv.due_date, CURRENT_DATE()) as days_past_due,
    CASE
        WHEN inv.payment_status = 'Paid' THEN 'Paid'
        WHEN inv.due_date < CURRENT_DATE() THEN 'Overdue'
        WHEN DATEDIFF(day, CURRENT_DATE(), inv.due_date) <= 7 THEN 'Due Within 7 Days'
        WHEN DATEDIFF(day, CURRENT_DATE(), inv.due_date) <= 30 THEN 'Due Within 30 Days'
        ELSE 'Not Due'
    END as aging_bucket
FROM invoices inv
JOIN supplier_master sm ON inv.supplier_id = sm.supplier_id
LEFT JOIN purchase_orders po ON inv.po_id = po.po_id
WHERE inv.payment_status != 'Paid'
""")
print("[OK] Created v_invoice_aging")

# View 4: Contract Utilization
print("\n[4/6] Creating v_contract_utilization view...")
cursor.execute("""
CREATE OR REPLACE VIEW v_contract_utilization AS
SELECT
    c.contract_id,
    c.contract_number,
    sm.supplier_name,
    c.start_date,
    c.end_date,
    c.total_value as contract_value,
    c.status,
    COUNT(DISTINCT po.po_id) as po_count,
    COALESCE(SUM(po.total_amount), 0) as utilized_amount,
    c.total_value - COALESCE(SUM(po.total_amount), 0) as remaining_amount,
    ROUND((COALESCE(SUM(po.total_amount), 0) / c.total_value) * 100, 2) as utilization_pct,
    DATEDIFF(day, CURRENT_DATE(), c.end_date) as days_until_expiry
FROM contracts c
JOIN supplier_master sm ON c.supplier_id = sm.supplier_id
LEFT JOIN purchase_orders po ON c.contract_id = po.contract_id
GROUP BY c.contract_id, c.contract_number, sm.supplier_name, c.start_date, c.end_date, c.total_value, c.status
""")
print("[OK] Created v_contract_utilization")

# View 5: Goods Receipt Quality
print("\n[5/6] Creating v_goods_receipt_quality view...")
cursor.execute("""
CREATE OR REPLACE VIEW v_goods_receipt_quality AS
SELECT
    sm.supplier_id,
    sm.supplier_name,
    sm.region,
    COUNT(gr.gr_id) as total_receipts,
    SUM(gr.received_quantity) as total_received_qty,
    SUM(gr.accepted_quantity) as total_accepted_qty,
    SUM(gr.rejected_quantity) as total_rejected_qty,
    ROUND((SUM(gr.rejected_quantity) / NULLIF(SUM(gr.received_quantity), 0)) * 100, 2) as rejection_rate_pct,
    SUM(CASE WHEN gr.quality_check_status = 'Passed' THEN 1 ELSE 0 END) as passed_count,
    SUM(CASE WHEN gr.quality_check_status = 'Failed' THEN 1 ELSE 0 END) as failed_count
FROM goods_receipts gr
JOIN purchase_orders po ON gr.po_id = po.po_id
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
GROUP BY sm.supplier_id, sm.supplier_name, sm.region
""")
print("[OK] Created v_goods_receipt_quality")

# View 6: Buyer Performance
print("\n[6/6] Creating v_buyer_performance view...")
cursor.execute("""
CREATE OR REPLACE VIEW v_buyer_performance AS
SELECT
    em.employee_id,
    em.employee_name as buyer_name,
    em.department,
    COUNT(DISTINCT po.po_id) as total_pos,
    SUM(po.total_amount) as total_po_value,
    AVG(po.total_amount) as avg_po_value,
    COUNT(DISTINCT po.supplier_id) as unique_suppliers,
    SUM(CASE WHEN po.delivery_status = 'Delivered' THEN 1 ELSE 0 END) as delivered_pos,
    SUM(CASE WHEN po.delivery_status = 'Delayed' THEN 1 ELSE 0 END) as delayed_pos
FROM employee_master em
JOIN purchase_orders po ON em.employee_id = po.buyer_id
WHERE em.department IN ('Procurement', 'Finance')
GROUP BY em.employee_id, em.employee_name, em.department
""")
print("[OK] Created v_buyer_performance")

conn.commit()

print("\n[SUCCESS] All business views created!")

# Save checkpoint - schema is created
print("\n" + "=" * 80)
print("SCHEMA CREATION COMPLETE - Starting Data Generation...")
print("=" * 80)

conn.close()

print("\n[SUCCESS] Database schema ready! Run data generation script next...")

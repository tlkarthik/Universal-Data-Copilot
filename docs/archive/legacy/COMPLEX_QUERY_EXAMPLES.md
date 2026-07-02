# 🔥 Complex Procurement Queries with JOINs

These are real-world procurement queries that require multi-table JOIN operations.

---

## 📊 **Spend Analysis Queries**

### 1. Total Spend by Supplier (Last Quarter)
```
"Show total spend by supplier for last quarter"
```
**Expected JOIN:**
```sql
SELECT 
    sm.supplier_name,
    sm.region,
    SUM(po.total_amount) as total_spend,
    COUNT(DISTINCT po.po_id) as po_count
FROM purchase_orders po
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
WHERE po.po_date >= DATEADD(month, -3, CURRENT_DATE())
GROUP BY sm.supplier_name, sm.region
ORDER BY total_spend DESC
LIMIT 20
```

---

### 2. Category Spend Analysis
```
"Analyze total spend by item category and supplier region"
```
**Expected JOIN:**
```sql
SELECT 
    im.category,
    sm.region,
    SUM(pol.line_amount) as total_spend,
    COUNT(DISTINCT pol.po_id) as order_count,
    AVG(pol.unit_price) as avg_price
FROM purchase_order_lines pol
JOIN item_master im ON pol.item_id = im.item_id
JOIN purchase_orders po ON pol.po_id = po.po_id
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
GROUP BY im.category, sm.region
ORDER BY total_spend DESC
```

---

### 3. Department-wise Spend
```
"Show total spend by department for current year"
```
**Expected JOIN:**
```sql
SELECT 
    em.department,
    COUNT(DISTINCT po.po_id) as po_count,
    SUM(po.total_amount) as total_spend,
    AVG(po.total_amount) as avg_po_value
FROM purchase_orders po
JOIN employee_master em ON po.buyer_id = em.employee_id
WHERE YEAR(po.po_date) = YEAR(CURRENT_DATE())
GROUP BY em.department
ORDER BY total_spend DESC
```

---

## 🚚 **PO Performance Queries**

### 4. Open POs with Delivery Delays
```
"List all open purchase orders with delivery delays"
```
**Expected JOIN:**
```sql
SELECT 
    po.po_number,
    sm.supplier_name,
    po.delivery_date,
    po.total_amount,
    DATEDIFF(day, po.delivery_date, CURRENT_DATE()) as days_delayed,
    em.employee_name as buyer
FROM purchase_orders po
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
JOIN employee_master em ON po.buyer_id = em.employee_id
WHERE po.status IN ('Sent to Supplier', 'Acknowledged', 'Partially Received')
  AND po.delivery_date < CURRENT_DATE()
ORDER BY days_delayed DESC
```

---

### 5. PO Line Items Not Fully Received
```
"Show purchase order lines that are not fully received"
```
**Expected JOIN:**
```sql
SELECT 
    po.po_number,
    sm.supplier_name,
    pol.line_number,
    im.item_name,
    pol.quantity as ordered_qty,
    pol.received_quantity as received_qty,
    (pol.quantity - pol.received_quantity) as pending_qty,
    po.delivery_date
FROM purchase_order_lines pol
JOIN purchase_orders po ON pol.po_id = po.po_id
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
JOIN item_master im ON pol.item_id = im.item_id
WHERE pol.status IN ('Open', 'Partially Received')
  AND pol.received_quantity < pol.quantity
ORDER BY po.delivery_date
```

---

## 💰 **Invoice & Payment Queries**

### 6. Pending Invoices
```
"Find invoices pending approval with amounts over 50000"
```
**Expected JOIN:**
```sql
SELECT 
    inv.invoice_number,
    sm.supplier_name,
    po.po_number,
    inv.total_amount,
    inv.invoice_date,
    inv.due_date,
    DATEDIFF(day, inv.invoice_date, CURRENT_DATE()) as days_pending
FROM invoices inv
JOIN supplier_master sm ON inv.supplier_id = sm.supplier_id
LEFT JOIN purchase_orders po ON inv.po_id = po.po_id
WHERE inv.status = 'Pending Approval'
  AND inv.total_amount > 50000
ORDER BY inv.total_amount DESC
```

---

### 7. Overdue Payments
```
"Show overdue invoices with payment details"
```
**Expected JOIN:**
```sql
SELECT 
    inv.invoice_number,
    sm.supplier_name,
    sm.region,
    inv.total_amount,
    inv.due_date,
    DATEDIFF(day, inv.due_date, CURRENT_DATE()) as days_overdue,
    inv.payment_status
FROM invoices inv
JOIN supplier_master sm ON inv.supplier_id = sm.supplier_id
WHERE inv.payment_status = 'Overdue'
  AND inv.due_date < CURRENT_DATE()
ORDER BY days_overdue DESC
```

---

### 8. Payment Cycle Time Analysis
```
"Calculate average payment cycle time by supplier"
```
**Expected JOIN:**
```sql
SELECT 
    sm.supplier_name,
    sm.region,
    COUNT(pay.payment_id) as payment_count,
    AVG(DATEDIFF(day, inv.invoice_date, pay.payment_date)) as avg_payment_days,
    SUM(pay.payment_amount) as total_paid
FROM payments pay
JOIN invoices inv ON pay.invoice_id = inv.invoice_id
JOIN supplier_master sm ON pay.supplier_id = sm.supplier_id
WHERE pay.status = 'Completed'
GROUP BY sm.supplier_name, sm.region
HAVING COUNT(pay.payment_id) > 5
ORDER BY avg_payment_days DESC
```

---

## 📋 **Contract Compliance Queries**

### 9. POs Without Contracts
```
"Find purchase orders not linked to any contract"
```
**Expected JOIN:**
```sql
SELECT 
    po.po_number,
    sm.supplier_name,
    po.total_amount,
    po.po_date,
    em.employee_name as buyer
FROM purchase_orders po
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
JOIN employee_master em ON po.buyer_id = em.employee_id
WHERE po.contract_id IS NULL
  AND po.status != 'Cancelled'
  AND po.total_amount > 10000
ORDER BY po.total_amount DESC
```

---

### 10. Contract Utilization
```
"Show contract utilization percentage by supplier"
```
**Expected JOIN:**
```sql
SELECT 
    c.contract_number,
    sm.supplier_name,
    c.total_value as contract_value,
    COALESCE(SUM(po.total_amount), 0) as utilized_amount,
    ROUND((COALESCE(SUM(po.total_amount), 0) / c.total_value) * 100, 2) as utilization_pct,
    c.status,
    c.end_date
FROM contracts c
JOIN supplier_master sm ON c.supplier_id = sm.supplier_id
LEFT JOIN purchase_orders po ON c.contract_id = po.contract_id
WHERE c.status = 'Active'
GROUP BY c.contract_number, sm.supplier_name, c.total_value, c.status, c.end_date
ORDER BY utilization_pct DESC
```

---

## 🎯 **Supplier Performance Queries**

### 11. On-Time Delivery Rate
```
"Show supplier on-time delivery rate for last 6 months"
```
**Expected JOIN:**
```sql
SELECT 
    sm.supplier_name,
    sm.region,
    COUNT(DISTINCT po.po_id) as total_pos,
    SUM(CASE WHEN gr.receipt_date <= po.delivery_date THEN 1 ELSE 0 END) as on_time_deliveries,
    ROUND((SUM(CASE WHEN gr.receipt_date <= po.delivery_date THEN 1 ELSE 0 END) * 100.0) / COUNT(DISTINCT po.po_id), 2) as on_time_pct
FROM purchase_orders po
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
JOIN goods_receipts gr ON po.po_id = gr.po_id
WHERE po.po_date >= DATEADD(month, -6, CURRENT_DATE())
  AND gr.status = 'Completed'
GROUP BY sm.supplier_name, sm.region
HAVING COUNT(DISTINCT po.po_id) >= 5
ORDER BY on_time_pct DESC
```

---

### 12. Quality Rejection Rate
```
"Find suppliers with high rejection rates in goods receipts"
```
**Expected JOIN:**
```sql
SELECT 
    sm.supplier_name,
    sm.risk_score,
    COUNT(gr.gr_id) as total_receipts,
    SUM(gr.rejected_quantity) as total_rejected,
    SUM(gr.received_quantity) as total_received,
    ROUND((SUM(gr.rejected_quantity) / SUM(gr.received_quantity)) * 100, 2) as rejection_rate_pct
FROM goods_receipts gr
JOIN purchase_orders po ON gr.po_id = po.po_id
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
WHERE gr.receipt_date >= DATEADD(month, -3, CURRENT_DATE())
GROUP BY sm.supplier_name, sm.risk_score
HAVING SUM(gr.received_quantity) > 0
ORDER BY rejection_rate_pct DESC
LIMIT 20
```

---

## 🔍 **Requisition-to-PO Queries**

### 13. Requisition Approval Time
```
"Calculate average requisition approval time by department"
```
**Expected JOIN:**
```sql
SELECT 
    req.department,
    COUNT(req.requisition_id) as total_reqs,
    AVG(DATEDIFF(day, req.request_date, req.approved_date)) as avg_approval_days,
    SUM(CASE WHEN req.status = 'Approved' THEN 1 ELSE 0 END) as approved_count,
    SUM(CASE WHEN req.status = 'Rejected' THEN 1 ELSE 0 END) as rejected_count
FROM requisitions req
WHERE req.request_date >= DATEADD(month, -6, CURRENT_DATE())
  AND req.approved_date IS NOT NULL
GROUP BY req.department
ORDER BY avg_approval_days DESC
```

---

### 14. Requisition-to-PO Conversion
```
"Show requisitions converted to purchase orders with buyer details"
```
**Expected JOIN:**
```sql
SELECT 
    req.requisition_number,
    req_emp.employee_name as requestor,
    req.department,
    po.po_number,
    buyer_emp.employee_name as buyer,
    req.total_amount as req_amount,
    po.total_amount as po_amount,
    DATEDIFF(day, req.approved_date, po.po_date) as days_to_po
FROM requisitions req
JOIN purchase_orders po ON req.requisition_id = po.requisition_id
JOIN employee_master req_emp ON req.requestor_id = req_emp.employee_id
JOIN employee_master buyer_emp ON po.buyer_id = buyer_emp.employee_id
WHERE req.status = 'Converted to PO'
ORDER BY days_to_po DESC
```

---

## 🔄 **3-Way Match Queries**

### 15. Invoice vs PO vs GR Reconciliation
```
"Show invoices with 3-way match discrepancies"
```
**Expected JOIN:**
```sql
SELECT 
    inv.invoice_number,
    po.po_number,
    sm.supplier_name,
    po.total_amount as po_amount,
    SUM(gr.accepted_quantity * pol.unit_price) as gr_amount,
    inv.net_amount as invoice_amount,
    (inv.net_amount - po.total_amount) as po_variance,
    (inv.net_amount - SUM(gr.accepted_quantity * pol.unit_price)) as gr_variance
FROM invoices inv
JOIN purchase_orders po ON inv.po_id = po.po_id
JOIN supplier_master sm ON inv.supplier_id = sm.supplier_id
JOIN purchase_order_lines pol ON po.po_id = pol.po_id
JOIN goods_receipts gr ON pol.po_line_id = gr.po_line_id
WHERE inv.status = 'Pending Approval'
GROUP BY inv.invoice_number, po.po_number, sm.supplier_name, po.total_amount, inv.net_amount
HAVING ABS(inv.net_amount - po.total_amount) > (po.total_amount * 0.05)  -- 5% variance
ORDER BY ABS(po_variance) DESC
```

---

## 🌟 **Advanced Analytics**

### 16. Maverick Spend Detection
```
"Identify high-value purchases without proper contracts"
```
**Expected JOIN:**
```sql
SELECT 
    po.po_number,
    sm.supplier_name,
    po.total_amount,
    em.employee_name as buyer,
    em.department,
    po.po_date,
    CASE 
        WHEN po.contract_id IS NULL THEN 'No Contract'
        WHEN po.requisition_id IS NULL THEN 'No Requisition'
        ELSE 'Valid'
    END as compliance_issue
FROM purchase_orders po
JOIN supplier_master sm ON po.supplier_id = sm.supplier_id
JOIN employee_master em ON po.buyer_id = em.employee_id
WHERE (po.contract_id IS NULL OR po.requisition_id IS NULL)
  AND po.total_amount > 25000
  AND po.status != 'Cancelled'
  AND po.po_date >= DATEADD(month, -12, CURRENT_DATE())
ORDER BY po.total_amount DESC
```

---

### 17. Supplier Risk Exposure
```
"Calculate total exposure to high-risk suppliers"
```
**Expected JOIN:**
```sql
SELECT 
    sm.supplier_name,
    sm.region,
    sm.risk_score,
    COUNT(DISTINCT po.po_id) as active_po_count,
    SUM(po.total_amount) as total_po_value,
    SUM(CASE WHEN inv.payment_status = 'Unpaid' THEN inv.total_amount ELSE 0 END) as unpaid_invoices,
    SUM(po.total_amount) + SUM(CASE WHEN inv.payment_status = 'Unpaid' THEN inv.total_amount ELSE 0 END) as total_exposure
FROM supplier_master sm
LEFT JOIN purchase_orders po ON sm.supplier_id = po.supplier_id AND po.status IN ('Approved', 'Sent to Supplier', 'Acknowledged', 'Partially Received')
LEFT JOIN invoices inv ON sm.supplier_id = inv.supplier_id
WHERE sm.risk_score >= 7
GROUP BY sm.supplier_name, sm.region, sm.risk_score
ORDER BY total_exposure DESC
```

---

### 18. Buyer Productivity
```
"Show buyer productivity metrics with PO processing time"
```
**Expected JOIN:**
```sql
SELECT 
    em.employee_name as buyer,
    em.department,
    COUNT(DISTINCT po.po_id) as pos_created,
    SUM(po.total_amount) as total_value_processed,
    AVG(po.total_amount) as avg_po_value,
    AVG(DATEDIFF(day, req.approved_date, po.po_date)) as avg_req_to_po_days,
    COUNT(DISTINCT po.supplier_id) as unique_suppliers
FROM employee_master em
JOIN purchase_orders po ON em.employee_id = po.buyer_id
LEFT JOIN requisitions req ON po.requisition_id = req.requisition_id
WHERE po.po_date >= DATEADD(month, -6, CURRENT_DATE())
  AND em.department = 'Procurement'
GROUP BY em.employee_name, em.department
ORDER BY pos_created DESC
```

---

## 🎯 **TEST THESE QUERIES IN ORDER:**

1. ✅ Start with **Query #1** (simple 2-table join)
2. ✅ Then **Query #4** (3-table join)
3. ✅ Then **Query #8** (4-table join with aggregation)
4. ✅ Then **Query #15** (complex 5-table 3-way match)
5. ✅ Finally **Query #17** (advanced risk analysis)

---

## 📝 **NOTES:**

- All queries use proper JOIN syntax (not implicit joins)
- Foreign key relationships are maintained through supplier_id, po_id, employee_id, etc.
- Queries include realistic business logic (date filters, status checks, amount thresholds)
- Aggregations use GROUP BY with proper HAVING clauses
- Window functions and CTEs can be added for more advanced analytics

---

**✅ Ready to test once schema generation completes!**

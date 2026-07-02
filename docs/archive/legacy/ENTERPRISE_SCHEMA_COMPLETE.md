# 🏢 Enterprise Procurement Schema - Complete Setup

**Status:** ✅ In Progress  
**Date:** 2026-07-01

---

## 📊 **WHAT WE'RE BUILDING**

A complete **enterprise-grade procurement database** with:
- ✅ **7 Transaction Tables** (contracts, requisitions, POs, lines, receipts, invoices, payments)
- ✅ **3 Master Tables** (suppliers, employees, items)
- ✅ **Foreign Key Constraints** (metadata for relationships)
- ✅ **6 Business Views** (spend analysis, aging, quality metrics)
- ✅ **~500K+ Records** with realistic data and proper referential integrity

---

## 🗂️ **DATABASE SCHEMA**

### **Master Data Tables (Existing)**
```
supplier_master      (10,000 rows)
├─ supplier_id (PK)
├─ supplier_name, region, country, city
├─ category, risk_score, esg_score
└─ payment_terms, currency, status

employee_master      (5,000 rows)
├─ employee_id (PK)
├─ employee_name, department, cost_center
├─ manager_id, region, designation
└─ status

item_master          (100,000 rows)
├─ item_id (PK)
├─ item_name, category, subcategory
├─ unit_price, manufacturer, brand
└─ country_of_origin, status
```

### **Transaction Tables (New)**
```
contracts            (1,000 rows)
├─ contract_id (PK)
├─ supplier_id (FK → supplier_master)
├─ created_by (FK → employee_master)
├─ contract_number, contract_type
├─ start_date, end_date, total_value
└─ status, payment_terms, currency

requisitions         (8,000 rows)
├─ requisition_id (PK)
├─ requestor_id (FK → employee_master)
├─ requisition_number, department
├─ request_date, required_date, status
├─ priority, justification, total_amount
└─ approved_by, approved_date

purchase_orders      (50,000 rows)
├─ po_id (PK)
├─ supplier_id (FK → supplier_master)
├─ requisition_id (FK → requisitions)
├─ contract_id (FK → contracts)
├─ buyer_id (FK → employee_master)
├─ po_number, po_date, delivery_date
├─ status, total_amount, currency
├─ payment_terms, ship_to_location
└─ delivery_status, created_date

purchase_order_lines (200,000+ rows)
├─ po_line_id (PK)
├─ po_id (FK → purchase_orders)
├─ item_id (FK → item_master)
├─ line_number, description
├─ quantity, unit_price, line_amount
├─ uom, delivery_date
├─ received_quantity, status
└─

goods_receipts       (180,000+ rows)
├─ gr_id (PK)
├─ po_line_id (FK → purchase_order_lines)
├─ po_id (FK → purchase_orders)
├─ received_by (FK → employee_master)
├─ gr_number, receipt_date
├─ received_quantity, accepted_quantity, rejected_quantity
├─ status, quality_check_status
└─ notes

invoices             (40,000 rows)
├─ invoice_id (PK)
├─ supplier_id (FK → supplier_master)
├─ po_id (FK → purchase_orders)
├─ invoice_number, invoice_date, due_date
├─ total_amount, tax_amount, net_amount
├─ currency, status, payment_status
├─ received_date, approved_by, approved_date
└─

payments             (35,000 rows)
├─ payment_id (PK)
├─ invoice_id (FK → invoices)
├─ supplier_id (FK → supplier_master)
├─ processed_by (FK → employee_master)
├─ payment_number, payment_date
├─ payment_amount, payment_method
├─ reference_number, status
└─ bank_account
```

---

## 🔗 **RELATIONSHIPS (Procure-to-Pay Flow)**

```
Employee ──creates──> Requisition
                          │
                     approves
                          ↓
                   Purchase Order ←─linked to─ Contract ←─signed with─ Supplier
                          │                                                │
                    has many                                          has many
                          ↓                                                ↓
                   PO Lines ←─references─ Item                      Invoices
                          │                                                │
                   delivered to                                      paid via
                          ↓                                                ↓
                  Goods Receipt                                        Payments
```

---

## 📈 **BUSINESS VIEWS**

### **1. v_supplier_spend_summary**
Aggregate spend by supplier with PO counts and averages
```sql
SELECT supplier_name, region, total_spend, total_pos, avg_po_value, last_po_date
FROM v_supplier_spend_summary
```

### **2. v_open_po_dashboard**
Real-time view of open purchase orders with delivery tracking
```sql
SELECT po_number, supplier_name, buyer_name, delivery_date, days_overdue, urgency
FROM v_open_po_dashboard
WHERE urgency = 'Overdue'
```

### **3. v_invoice_aging**
Invoice aging buckets for AP management
```sql
SELECT invoice_number, supplier_name, total_amount, aging_bucket, days_past_due
FROM v_invoice_aging
WHERE aging_bucket = 'Overdue'
```

### **4. v_contract_utilization**
Contract spend vs. committed amounts
```sql
SELECT contract_number, supplier_name, contract_value, utilized_amount, 
       utilization_pct, days_until_expiry
FROM v_contract_utilization
WHERE utilization_pct < 50
```

### **5. v_goods_receipt_quality**
Supplier quality metrics based on GR rejection rates
```sql
SELECT supplier_name, total_receipts, rejection_rate_pct, 
       passed_count, failed_count
FROM v_goods_receipt_quality
WHERE rejection_rate_pct > 5
ORDER BY rejection_rate_pct DESC
```

### **6. v_buyer_performance**
Buyer productivity and performance metrics
```sql
SELECT buyer_name, department, total_pos, total_po_value, 
       unique_suppliers, delivered_pos, delayed_pos
FROM v_buyer_performance
ORDER BY total_po_value DESC
```

---

## 🎯 **COMPLEX QUERIES NOW POSSIBLE**

### **Spend Analysis**
✅ "Show total spend by supplier for last quarter"  
✅ "Analyze spend by category and supplier region"  
✅ "Show department-wise spend for current year"

### **PO Operations**
✅ "List all open purchase orders with delivery delays"  
✅ "Show PO line items not fully received"  
✅ "Find POs without contracts (maverick spend)"

### **Invoice & Payments**
✅ "Show invoices pending approval over $50K"  
✅ "List overdue invoices with supplier details"  
✅ "Calculate average payment cycle time by supplier"

### **Supplier Performance**
✅ "Show supplier on-time delivery rate for last 6 months"  
✅ "Find suppliers with high rejection rates"  
✅ "Calculate total exposure to high-risk suppliers"

### **Contract Management**
✅ "Show contract utilization percentage by supplier"  
✅ "Find contracts expiring in next 30 days"  
✅ "Identify high-value POs without proper contracts"

### **3-Way Match**
✅ "Show invoices with PO vs GR vs Invoice discrepancies"  
✅ "Find invoice-PO mismatches over 5%"

### **Analytics**
✅ "Show buyer productivity metrics"  
✅ "Calculate requisition approval time by department"  
✅ "Analyze requisition-to-PO conversion rates"

---

## ⚙️ **DATA CHARACTERISTICS**

### **Realistic Business Rules**
- ✅ 70% of POs have requisitions (30% direct)
- ✅ 60% of POs linked to contracts
- ✅ 80% of delivered goods have invoices
- ✅ 90%+ invoice payment rate
- ✅ 5-15% goods rejection rate
- ✅ 5% PO cancellation rate
- ✅ 15% delivery delays

### **Time Ranges**
- Contracts: 2 years history, up to 3-year terms
- Requisitions: 18 months history
- Purchase Orders: 18 months history
- Invoices: Aligned with PO delivery dates
- Payments: 1-10 days after invoice approval

### **Value Ranges**
- Contracts: $50K - $5M
- Requisitions: $1K - $100K
- Purchase Orders: $5K - $500K
- Invoices: 80-100% of PO value (variations for partial delivery, taxes)
- PO Lines: 2-8 items per PO

---

## 🚀 **TESTING THE SYSTEM**

### **Step 1: Verify Schema**
```sql
-- Check all tables exist
SHOW TABLES IN PROCUREMENT_DB.PROCUREMENT;

-- Check row counts
SELECT 'contracts', COUNT(*) FROM contracts
UNION ALL
SELECT 'purchase_orders', COUNT(*) FROM purchase_orders
UNION ALL
...
```

### **Step 2: Verify Foreign Keys**
```sql
-- Check FK constraints
SHOW FOREIGN KEYS IN PROCUREMENT_DB.PROCUREMENT;

-- Verify referential integrity
SELECT COUNT(*) FROM purchase_orders WHERE supplier_id NOT IN (SELECT supplier_id FROM supplier_master);
-- Should return 0
```

### **Step 3: Test Simple Query**
```
"Show top 10 suppliers by region"
```

### **Step 4: Test JOIN Query**
```
"Show total spend by supplier for last quarter"
```

### **Step 5: Test Complex Query**
```
"Show invoices with 3-way match discrepancies over 5%"
```

---

## 📁 **FILES CREATED**

1. **scripts/create_enterprise_procurement_db.py** (Schema creation)
   - Creates all 7 transaction tables
   - Defines PK/FK constraints
   - Creates 6 business views
   
2. **scripts/populate_procurement_data.py** (Data generation)
   - Generates ~500K+ records
   - Maintains referential integrity
   - Realistic business distributions

3. **COMPLEX_QUERY_EXAMPLES.md** (18 test queries)
   - Real-world procurement scenarios
   - Multi-table JOINs
   - Aggregations and analytics

4. **backend/app/agents/enhanced_sql_agent.py** (Updated)
   - Added all 7 new tables to SCHEMA_METADATA
   - Updated ENTITY_TABLE_MAP with new entities
   - Ready to handle complex queries

---

## 🎓 **KEY DIFFERENCES: Basic vs Enterprise**

| Feature | Basic Setup | Enterprise Setup |
|---------|-------------|------------------|
| **Tables** | 3 master tables | 10 tables (3 master + 7 transaction) |
| **Records** | 115K | 500K+ |
| **Relationships** | None | Full FK constraints on all tables |
| **Views** | None | 6 business views |
| **Query Complexity** | Single table only | Multi-table JOINs (2-5 tables) |
| **Use Cases** | Simple filtering/aggregation | Full procure-to-pay analytics |
| **JOIN Operations** | ❌ Not possible | ✅ Full support |
| **Realistic Business Logic** | ❌ Static data | ✅ Complete workflows |

---

## ✅ **SUCCESS CRITERIA**

Before marking complete, verify:
- [ ] All 10 tables created successfully
- [ ] All 6 views created successfully
- [ ] FK constraints defined (metadata)
- [ ] ~500K+ total records loaded
- [ ] Referential integrity verified (no orphaned records)
- [ ] Simple query works: "Show top 10 suppliers"
- [ ] JOIN query works: "Show total spend by supplier"
- [ ] Complex query works: "Show invoice aging with 3-way match"
- [ ] Backend agents updated with new schema
- [ ] API accepts and processes complex queries

---

## 🏁 **NEXT STEPS AFTER COMPLETION**

1. **Test via API**: Try 5 complex queries via http://localhost:8000/docs
2. **Measure Performance**: Latency for multi-table JOINs
3. **Validate SQL**: Check generated SQL for correctness
4. **Frontend Integration**: Connect React UI to test queries
5. **Add Critic Agent**: Optional 3rd agent for SQL validation

---

**Status: ⏳ Creating schema and generating data...**

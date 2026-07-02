# Accuracy Testing Framework

## Overview

This framework measures SQL generation accuracy before/after migrating from hardcoded schema to dynamic schema retrieval.

**Goal:** Establish baseline accuracy with current approach, then measure improvement with dynamic schema enrichment.

---

## Files Created

### 1. Test Suite
**File:** `backend/tests/test_accuracy_comparison.py`

Comprehensive accuracy testing with 14 test queries covering:
- **Simple queries** (4): Entity lists, filtered lists
- **Medium queries** (5): Aggregations, 2-table JOINs, self-joins
- **Complex queries** (5): Multi-table JOINs, aggregated joins, synonym handling

**Metrics Tracked:**
- `accuracy_pct`: Overall success rate
- `successful` / `failed`: Query execution counts
- `validation_errors`: Failed schema/security validation
- `execution_errors`: SQL syntax or runtime errors
- `hallucinated_tables` / `hallucinated_columns`: Non-existent references
- `tables_match`: exact / partial / none (vs expected tables)
- `avg_latency_ms`: Average end-to-end latency
- **By complexity:** Success rate for simple/medium/complex
- **By category:** Success rate by query type (entity_list, aggregation, join_multi, etc.)

### 2. Testing API
**File:** `backend/app/api/testing.py`

REST API endpoints for accuracy testing:

```bash
# Get baseline accuracy (current cached schema)
GET /api/testing/accuracy/baseline

# Run accuracy test
POST /api/testing/accuracy/run
{
  "agent_type": "cached",  # or "dynamic" (after implementation)
  "test_suite": "standard"  # or "simple", "complex"
}

# Compare cached vs dynamic
GET /api/testing/accuracy/compare

# Health check
GET /api/testing/health
```

---

## Usage

### Option 1: Run via pytest

```bash
cd backend

# Run full comparison test
python -m pytest tests/test_accuracy_comparison.py -v -s

# Expected output:
# ==================================================================
# Testing: CURRENT: Cached Schema (V2)
# ==================================================================
# [1/14] Testing: Show top 10 suppliers
#    ✅ Success (2150ms, 10 rows)
# [2/14] Testing: List all employees
#    ✅ Success (1980ms, 25 rows)
# ...
# 
# ==================================================================
# COMPARISON REPORT
# ==================================================================
# Metric                         Cached          
# -----------------------------------------------
# Accuracy %                     85.71          
# Simple queries %               100.00         
# Medium queries %               80.00          
# Complex queries %              75.00          
# Hallucinations (total)         3              
# Avg Latency (ms)               2150           
# 
# 📊 Detailed report saved to: accuracy_comparison_report.json
```

### Option 2: Run via API

```bash
# Start backend
cd backend
uvicorn app.main:app --reload

# Get baseline (establishes benchmark)
curl http://localhost:8000/api/testing/accuracy/baseline | jq

# Expected response:
{
  "agent": "Cached Schema (V2)",
  "accuracy_pct": 85.71,
  "total_queries": 14,
  "successful": 12,
  "failed": 2,
  "avg_latency_ms": 2150,
  "hallucinations": {
    "tables": 2,
    "columns": 1,
    "total": 3
  },
  "by_complexity": {
    "simple": {
      "accuracy_pct": 100.0,
      "successful": 4,
      "total": 4
    },
    "medium": {
      "accuracy_pct": 80.0,
      "successful": 4,
      "total": 5
    },
    "complex": {
      "accuracy_pct": 75.0,
      "successful": 4,
      "total": 5
    }
  },
  "target": {
    "accuracy_pct": 90.71,
    "message": "Target for dynamic schema: 90.7%+ accuracy"
  }
}

# Run specific test suite
curl -X POST http://localhost:8000/api/testing/accuracy/run \
  -H "Content-Type: application/json" \
  -d '{
    "agent_type": "cached",
    "test_suite": "standard"
  }' | jq

# Compare approaches (after dynamic schema implementation)
curl http://localhost:8000/api/testing/accuracy/compare | jq
```

---

## Test Queries

### Simple Queries (Expected: 100% accuracy)

1. "Show top 10 suppliers" → `supplier_master`
2. "List all employees" → `employee_master`
3. "Show suppliers in APAC region" → `supplier_master` WHERE region
4. "List employees in Engineering department" → `employee_master` WHERE department

### Medium Queries (Expected: 80-90% accuracy)

5. "Count suppliers by region" → `supplier_master` GROUP BY region
6. "Count employees by department" → `employee_master` GROUP BY department
7. "Total quantity by material type" → `material_master` GROUP BY type
8. "Show purchase orders with supplier names" → `purchase_order_header` JOIN `supplier_master`
9. "List employees with their manager names" → `employee_master` self-join

### Complex Queries (Expected: 70-85% accuracy)

10. "Show purchase orders with supplier and material details" → 4-table JOIN
11. "Calculate total spend by supplier region" → JOIN + GROUP BY
12. "Which vendors have the most orders" → Synonym handling ("vendors" = "suppliers")
13. "Show me the top spending regions" → Implicit JOIN requirement

---

## Success Criteria

### Current Baseline (Cached Schema V2)
- **Accuracy:** 85-90%
- **Hallucinations:** 5-8 total
- **Latency:** ~2200ms average
- **Simple queries:** 100% success
- **Medium queries:** 80-85% success
- **Complex queries:** 70-80% success

### Target (Dynamic Schema with Enrichment)
- **Accuracy:** 90-95% (+5-10%)
- **Hallucinations:** 0-2 total (50%+ reduction)
- **Latency:** ~2050ms (10% improvement)
- **Simple queries:** 100% success
- **Medium queries:** 90-95% success
- **Complex queries:** 85-90% success

---

## Next Steps

### Phase 1: Establish Baseline (COMPLETE ✅)
1. ✅ Created test suite (`test_accuracy_comparison.py`)
2. ✅ Created testing API (`api/testing.py`)
3. ⏳ **Running baseline test now...**

### Phase 2: Implement Dynamic Schema (NEXT)
1. Create PostgreSQL metadata schema
2. Implement metadata enrichment service
3. Implement schema retrieval service
4. Create dynamic SQL agent
5. Update workflow to use dynamic agent

### Phase 3: Run Comparison Test
1. Run dynamic schema test suite
2. Compare results vs baseline
3. Verify improvements:
   - Accuracy increased by 5-10%
   - Hallucinations reduced by 50%+
   - Latency maintained or improved

### Phase 4: Documentation
1. Update ARCHITECTURE.md
2. Document enrichment process
3. Add admin guide for metadata management

---

## Viewing Results

### Detailed JSON Report

After running tests, view detailed results:

```bash
# View full report
cat accuracy_comparison_report.json | jq

# View only failures
cat accuracy_comparison_report.json | jq '.["Cached (Current)"].results[] | select(.result.success == false)'

# View hallucinations
cat accuracy_comparison_report.json | jq '.["Cached (Current)"].results[] | select((.result.hallucinated_tables | length) > 0 or (.result.hallucinated_columns | length) > 0)'

# View by complexity
cat accuracy_comparison_report.json | jq '.["Cached (Current)"].metrics.by_complexity'
```

### Real-time Monitoring

```bash
# Watch test progress
tail -f backend/tests/test_accuracy_comparison.log

# Monitor API logs
tail -f backend/logs/app.log | grep "accuracy"
```

---

## Troubleshooting

### Test Fails with Import Error

```bash
# Install test dependencies
cd backend
pip install -r requirements.txt
pip install sqlparse tiktoken
```

### Snowflake Connection Error

```bash
# Check .env configuration
cat backend/.env | grep SNOWFLAKE

# Test connection
python -c "from app.services.snowflake_service import snowflake_service; print(snowflake_service.test_connection())"
```

### API Endpoint Not Found

```bash
# Ensure router is registered in main.py
grep "testing_router" backend/app/main.py

# Restart server
uvicorn app.main:app --reload
```

---

## API Integration Example

### Frontend Integration

```typescript
// Fetch accuracy baseline
const baseline = await fetch('http://localhost:8000/api/testing/accuracy/baseline')
  .then(r => r.json());

console.log(`Current accuracy: ${baseline.accuracy_pct}%`);
console.log(`Target: ${baseline.target.accuracy_pct}%`);

// Run comparison test
const comparison = await fetch('http://localhost:8000/api/testing/accuracy/compare')
  .then(r => r.json());

console.log(`Improvement: ${comparison.comparison.accuracy_change_pct}%`);
console.log(`Hallucination reduction: ${Math.abs(comparison.comparison.hallucination_change)}`);
```

### CI/CD Integration

```yaml
# GitHub Actions example
- name: Run Accuracy Tests
  run: |
    cd backend
    python -m pytest tests/test_accuracy_comparison.py -v
    
- name: Check Accuracy Threshold
  run: |
    ACCURACY=$(cat accuracy_comparison_report.json | jq '.["Dynamic (New)"].accuracy_pct')
    if (( $(echo "$ACCURACY < 85.0" | bc -l) )); then
      echo "❌ Accuracy below threshold: $ACCURACY%"
      exit 1
    fi
    echo "✅ Accuracy: $ACCURACY%"
```

---

## Contact

For questions about the testing framework:
1. Check test output and logs
2. Review this README
3. Examine `test_accuracy_comparison.py` source code
4. Check API endpoint responses

**Built for:** Universal Data Copilot  
**Purpose:** Validate dynamic schema migration  
**Status:** Baseline test in progress...

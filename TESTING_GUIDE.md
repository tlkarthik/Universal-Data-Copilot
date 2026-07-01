# 🧪 Complete Testing Guide

## Prerequisites Checklist

Before testing, ensure:
- [x] Snowflake data loaded (115K rows)
- [x] `.env` file configured with correct credentials
- [ ] Python dependencies installed
- [ ] Backend can start

---

## Step 1: Install Dependencies

```bash
cd E:\Universal-Data-Copilot\backend
pip install -r requirements.txt
```

**Expected:** All packages install without errors

---

## Step 2: Start Backend

From the **project root** (`E:\Universal-Data-Copilot`):

```bash
cd E:\Universal-Data-Copilot
python -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

**Expected Output:**
```
INFO:     Will watch for changes in these directories: ['E:\\Universal-Data-Copilot']
INFO:     Uvicorn running on http://127.0.0.1:8000 (Press CTRL+C to quit)
INFO:     Started reloader process [####]
INFO:     Starting Universal Data Copilot API...
INFO:     Environment: development
INFO:     ✓ Snowflake connection successful
INFO:     Application startup complete.
INFO:     Started server process [####]
```

**If you see errors:**
- Check `.env` file is in project root
- Verify Snowflake credentials
- Ensure OpenAI API key is set

---

## Step 3: Test Health Endpoint

Open new terminal:

```bash
curl http://localhost:8000/health
```

**Expected Response:**
```json
{
  "status": "healthy",
  "services": {
    "api": "up",
    "snowflake": "up"
  }
}
```

---

## Step 4: Test API Docs

Open browser: **http://localhost:8000/docs**

You should see:
- FastAPI interactive documentation
- `/api/query/` endpoint listed
- Try it out button

---

## Step 5: Test Simple Query

### Method A: Using API Docs (Easiest)

1. Go to http://localhost:8000/docs
2. Click on `POST /api/query/`
3. Click "Try it out"
4. Enter request body:
```json
{
  "question": "Show top 10 suppliers by region"
}
```
5. Click "Execute"

**Expected Response:**
```json
{
  "question": "Show top 10 suppliers by region",
  "intent": {
    "entities": ["supplier"],
    "metric": null,
    "aggregation": "count",
    "dimensions": ["region"],
    ...
  },
  "sql": "SELECT supplier_master.region, COUNT(*) as count...",
  "explanation": "This query retrieves suppliers grouped by region...",
  "results": [
    {"REGION": "APAC", "COUNT": 2500},
    {"REGION": "EMEA", "COUNT": 2000},
    ...
  ],
  "row_count": 4,
  "execution_time_ms": 234.56,
  "confidence": 0.85
}
```

### Method B: Using cURL

```bash
curl -X POST "http://localhost:8000/api/query/" \
  -H "Content-Type: application/json" \
  -d '{"question": "Show top 10 suppliers by region"}'
```

### Method C: Using Python Script

```bash
python scripts/test_query.py
```

---

## Step 6: Test All Sample Queries

Try these queries one by one:

### Query 1: Simple List
```json
{"question": "List all suppliers in APAC region"}
```
**Expected:** List of suppliers with region=APAC

### Query 2: Aggregation
```json
{"question": "Count employees by department"}
```
**Expected:** Count grouped by department

### Query 3: With Filter
```json
{"question": "Show suppliers with risk score above 70"}
```
**Expected:** Filtered supplier list

### Query 4: Category Query
```json
{"question": "List items in Electronics category"}
```
**Expected:** Items where category=Electronics

### Query 5: Top N
```json
{"question": "Show top 5 regions by supplier count"}
```
**Expected:** Top 5 regions sorted by count DESC

---

## Step 7: Verify Query Quality

For each query, check:

### ✅ Intent Extraction
- [ ] Correct entities identified
- [ ] Metric extracted properly
- [ ] Filters captured correctly
- [ ] Limit/sort order correct

### ✅ SQL Generation
- [ ] Valid Snowflake SQL syntax
- [ ] Correct table names (supplier_master, etc.)
- [ ] Proper WHERE clauses
- [ ] GROUP BY when needed
- [ ] LIMIT added (max 1000)

### ✅ Results
- [ ] Query executes without error
- [ ] Results match expectation
- [ ] Row count makes sense
- [ ] Data looks realistic

### ✅ Performance
- [ ] Execution time < 5 seconds
- [ ] Most queries < 3 seconds

### ✅ Explanation
- [ ] Human-readable
- [ ] Accurately describes the query
- [ ] Mentions key filters/aggregations

---

## Step 8: Test Error Handling

### Test Invalid Query
```json
{"question": "asdfghjkl"}
```
**Expected:** Should handle gracefully, may return error or attempt best guess

### Test Ambiguous Query
```json
{"question": "show data"}
```
**Expected:** May ask for clarification or make reasonable assumption

---

## Step 9: Performance Testing

Run this query 5 times and record latency:

```json
{"question": "Count suppliers by region"}
```

**Target:**
- First call: < 5 seconds (cold start)
- Subsequent: < 3 seconds

**Record:**
- Run 1: ___ ms
- Run 2: ___ ms
- Run 3: ___ ms
- Run 4: ___ ms
- Run 5: ___ ms
- Average: ___ ms

---

## Step 10: Verify Snowflake Data

Check that queries actually return real data:

```bash
# In Snowflake UI, run:
USE DATABASE PROCUREMENT_DB;
USE SCHEMA PROCUREMENT;

SELECT region, COUNT(*) 
FROM supplier_master 
GROUP BY region;
```

Compare Snowflake results with API results - they should match!

---

## Common Issues & Solutions

### Issue: "Module not found" errors
**Solution:**
```bash
cd backend
pip install --upgrade -r requirements.txt
```

### Issue: "ValidationError" for Settings
**Solution:**
- Check `.env` file exists in project root
- Verify all required env vars are set
- Try: `cat .env` to see contents

### Issue: "Snowflake connection failed"
**Solution:**
- Verify account identifier: `vh39520.ap-southeast-7.aws`
- Check username/password
- Test with: `python scripts/test_vh39520.py`

### Issue: "OpenAI API error"
**Solution:**
- Verify API key is valid
- Check API key has credits/quota
- Test key: `curl https://api.openai.com/v1/models -H "Authorization: Bearer YOUR_KEY"`

### Issue: Slow queries (>10 seconds)
**Possible causes:**
- Cold start (first query is slower)
- OpenAI API latency
- Large result set from Snowflake

---

## Success Criteria

Before moving to frontend, verify:

- [ ] Backend starts without errors
- [ ] Health endpoint returns healthy
- [ ] Snowflake connection works
- [ ] At least 3 sample queries work
- [ ] SQL is valid and executes
- [ ] Results are returned correctly
- [ ] Average latency < 5 seconds
- [ ] Explanations are clear
- [ ] No crashes or exceptions

---

## Next Steps After Testing

Once all tests pass:

1. **Document Results:**
   - Which queries worked
   - Which queries failed
   - Average latency
   - Any issues found

2. **Build Frontend:**
   - React chat interface
   - Query input
   - Results display

3. **Write Tests:**
   - Unit tests for agents
   - Integration tests
   - Benchmark tests

---

## Quick Start Command

**Just run this:**
```bash
cd E:\Universal-Data-Copilot
python -m uvicorn backend.app.main:app --reload
```

Then open: **http://localhost:8000/docs**

Test query: `{"question": "Show top 10 suppliers by region"}`

**That's it!** 🚀

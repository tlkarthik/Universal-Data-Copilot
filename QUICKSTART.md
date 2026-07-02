# Quick Start Guide

**Get Universal Data Copilot running in 5 minutes**

---

## Prerequisites

- Python 3.13+
- Node.js 18+
- Snowflake account with data
- OpenAI API key (GPT-4o access)

---

## Installation

### 1. Install Dependencies

```bash
# Backend
cd backend
pip install -r requirements.txt

# Frontend
cd ../frontend
npm install
```

### 2. Configure Environment

Create `backend/.env`:

```bash
# Snowflake Connection
SNOWFLAKE_ACCOUNT=your-account.region.aws
SNOWFLAKE_USER=your-username
SNOWFLAKE_PASSWORD=your-password
SNOWFLAKE_DATABASE=your-database
SNOWFLAKE_SCHEMA=your-schema
SNOWFLAKE_WAREHOUSE=your-warehouse

# OpenAI
OPENAI_API_KEY=sk-proj-xxxxx

# Optional: LangSmith Tracing
LANGCHAIN_TRACING_V2=true
LANGCHAIN_API_KEY=ls_...
```

### 3. Enrich Schema (One-time Setup)

```bash
cd backend
python -m app.scripts.enrich
```

**What this does:**
- Fetches your Snowflake schema (tables, columns, types)
- AI-enriches with descriptions and synonyms (GPT-4o)
- Stores in `backend/metadata.db` (SQLite)

**Time:** ~5 minutes for 10 tables  
**Cost:** ~$0.21

---

## Start the Application

```bash
# Windows
start.bat

# Linux/Mac
./start.sh
```

**This will:**
1. Kill any existing processes on ports 8000/3000
2. Start backend on http://localhost:8000
3. Start frontend on http://localhost:3000
4. Open two terminal windows

**Access Points:**
- Frontend UI: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

---

## First Query

1. Open http://localhost:3000
2. Enter your OpenAI API key (first-time setup)
3. Try these questions:

```
Show top 10 suppliers
List orders by status
Count employees by department
Total spend by supplier region in 2024
```

---

## Verify It's Working

### Check Enrichment Status

```bash
curl http://localhost:8000/api/enrichment/stats
```

Expected response:
```json
{
  "tables": 10,
  "columns": 119,
  "enriched": true
}
```

### Test Query via API

```bash
curl -X POST http://localhost:8000/api/query/ \
  -H "Content-Type: application/json" \
  -H "X-OpenAI-API-Key: sk-proj-xxxxx" \
  -d '{"question": "Show top 5 suppliers"}'
```

Expected response:
```json
{
  "sql": "SELECT * FROM SUPPLIER_MASTER LIMIT 5",
  "results": [...],
  "execution_time_seconds": 1.2,
  "tokens_used": 1250,
  "cost_usd": 0.0032
}
```

---

## Stop Services

```bash
# Windows
stop.bat

# Linux/Mac
# Close terminal windows or Ctrl+C
```

---

## Troubleshooting

### Backend won't start

**Error:** `ModuleNotFoundError: No module named 'app'`  
**Fix:**
```bash
cd backend
pip install -r requirements.txt
```

**Error:** `snowflake.connector.errors.DatabaseError: 250001`  
**Fix:** Check Snowflake credentials in `backend/.env`

### Frontend won't start

**Error:** `Port 3000 already in use`  
**Fix:** Run `stop.bat` first, then `start.bat`

**Error:** `npm ERR! Missing script: "dev"`  
**Fix:**
```bash
cd frontend
npm install
```

### API Key validation fails

**Error:** "API key validation failed"  
**Fix:** 
1. Check key starts with `sk-proj-` or `sk-`
2. Verify GPT-4o access at https://platform.openai.com/
3. Try test query in playground first

### No data returned

**Error:** Query succeeds but returns empty results  
**Check:**
1. Is your Snowflake database populated?
2. Run: `SELECT COUNT(*) FROM YOUR_TABLE` in Snowflake console
3. Check schema name matches `.env` config

---

## Next Steps

**Learn how it works:**
- [QUERY_FLOW.md](QUERY_FLOW.md) - Simple explanation
- [COMPLEX_QUERY_DEEP_DIVE.md](COMPLEX_QUERY_DEEP_DIVE.md) - Detailed flow

**Customize:**
- Intent extraction: `backend/app/agents/intent.py`
- SQL generation: `backend/app/agents/sql.py`
- UI components: `frontend/components/`

**Deploy:**
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Production deployment
- [SECURITY.md](SECURITY.md) - Security checklist

---

## Common Questions

**Q: How much does each query cost?**  
A: ~$0.003-0.005 per query (GPT-4o usage)

**Q: Can I use my own database (not Snowflake)?**  
A: Yes, modify `backend/app/services/snowflake.py`

**Q: Where is the data stored?**  
A: Enriched metadata in `backend/metadata.db` (SQLite)  
   Actual data stays in Snowflake

**Q: Can I customize the AI responses?**  
A: Yes, edit prompts in `backend/app/agents/intent.py` and `sql.py`

**Q: Is it secure for production?**  
A: NO - see [SECURITY.md](SECURITY.md) for required fixes

---

**Need Help?** Check [README.md](README.md) for full documentation

---

**You're all set! Start querying your data in natural language!**

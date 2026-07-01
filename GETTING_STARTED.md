# 🚀 Getting Started Guide

## Step 1: Generate Sample Data (FIRST TIME ONLY)

This will create the Snowflake database schema and load sample procurement data.

```bash
# Install Python dependencies
cd backend
pip install -r requirements.txt

# Return to root directory
cd ..

# Generate development dataset
python scripts/generate_procurement_data.py --env dev
```

**This will create:**
- ✅ 10,000 suppliers
- ✅ 100,000 items  
- ✅ 5,000 employees
- ✅ Snowflake tables in `PROCUREMENT_DB.PROCUREMENT` schema

**Expected time:** ~5-10 minutes

---

## Step 2: Test Backend Connection

```bash
# Install backend dependencies (if not already done)
cd backend
pip install -r requirements.txt

# Run FastAPI server
uvicorn app.main:app --reload --port 8000
```

**Expected output:**
```
INFO:     Started server process
INFO:     Waiting for application startup.
INFO:     ✓ Snowflake connection successful
INFO:     Application startup complete.
INFO:     Uvicorn running on http://127.0.0.1:8000
```

**Test endpoints:**
- Health check: http://localhost:8000/health
- API docs: http://localhost:8000/docs

---

## Step 3: Verify Snowflake Data

Open another terminal and test the connection:

```bash
cd backend
python -c "
from app.services import snowflake_service
from app.core.config import settings

# Test connection
if snowflake_service.test_connection():
    print('✓ Snowflake connected!')
    
    # Query supplier count
    result = snowflake_service.execute_query('SELECT COUNT(*) as count FROM supplier_master')
    print(f'Suppliers in database: {result[0][\"count\"]}')
else:
    print('✗ Connection failed')
"
```

---

## Step 4: Run with Docker (Alternative)

If you prefer Docker:

```bash
# Build and start all services
docker-compose up --build

# Check logs
docker-compose logs -f backend

# Stop services
docker-compose down
```

---

## Common Issues

### Issue: `ModuleNotFoundError: No module named 'app'`
**Solution:** Make sure you're in the `backend/` directory when running Python commands.

### Issue: Snowflake connection timeout
**Solution:** 
1. Check your `.env` file has correct credentials
2. Verify Snowflake account identifier: `vh39520.ap-southeast-7.aws`
3. Check if your warehouse is running in Snowflake UI
4. Make sure you're using the account locator from your Snowflake URL

### Issue: `pip install` fails
**Solution:** 
```bash
# Use a virtual environment
python -m venv venv
venv\Scripts\activate  # Windows
pip install -r requirements.txt
```

---

## Next Steps

Once backend is running:
1. ✅ Test health endpoint
2. ✅ Verify Snowflake connection
3. 🔄 Build LangGraph agents (Phase 1B)
4. 🔄 Create query API endpoints
5. 🔄 Build frontend UI

---

## Quick Reference

| Service | URL | Purpose |
|---------|-----|---------|
| Backend API | http://localhost:8000 | FastAPI server |
| API Docs | http://localhost:8000/docs | Interactive API documentation |
| Health Check | http://localhost:8000/health | Service status |
| Frontend | http://localhost:3000 | React UI (coming soon) |
| PostgreSQL | localhost:5432 | Metadata store (Docker) |

---

## Development Workflow

1. **Data Generation** (one-time)
   ```bash
   python scripts/generate_procurement_data.py --env dev
   ```

2. **Backend Development**
   ```bash
   cd backend
   uvicorn app.main:app --reload
   ```

3. **Frontend Development** (when ready)
   ```bash
   cd frontend
   npm install
   npm run dev
   ```

4. **Testing**
   ```bash
   cd backend
   pytest tests/ -v
   ```

---

**Need help?** Open an issue on GitHub or check the [main README](README.md).

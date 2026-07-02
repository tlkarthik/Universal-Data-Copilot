# Enrichment API Guide

## Overview

Implemented **SQLite-based metadata enrichment pipeline** with REST API.

**NO Docker/PostgreSQL needed** - uses lightweight SQLite database.

## Architecture

```
Snowflake INFORMATION_SCHEMA 
    ↓
Auto-Enrichment (samples, cardinality, nulls)
    ↓
AI-Enrichment (GPT-4o descriptions, synonyms)
    ↓
SQLite Database (metadata.db)
    ↓
Dynamic Schema Retrieval
    ↓
SQL Agent (NO hardcoded schema!)
```

## API Endpoints

### 1. Trigger Enrichment

```bash
POST /api/enrichment/run
```

**Request:**
```json
{
  "mode": "full",           // "full" or "incremental"
  "clear_existing": true    // Clear DB before enrichment
}
```

**Response:**
```json
{
  "success": true,
  "tables_enriched": 10,
  "columns_enriched": 119,
  "cost_usd": 0.21,
  "duration_seconds": 219,
  "message": "Successfully enriched 10 tables with 119 columns"
}
```

**Example:**
```bash
curl -X POST "http://localhost:8001/api/enrichment/run" \
  -H "Content-Type: application/json" \
  -d '{"mode": "full", "clear_existing": true}'
```

---

### 2. Get Stats

```bash
GET /api/enrichment/stats
```

**Response:**
```json
{
  "tables": 10,
  "columns": 119,
  "database_path": "E:\\Universal-Data-Copilot\\backend\\metadata.db"
}
```

**Example:**
```bash
curl "http://localhost:8001/api/enrichment/stats"
```

---

### 3. Get All Tables

```bash
GET /api/enrichment/tables
```

**Response:**
```json
{
  "database": "PROCUREMENT_DB",
  "schema": "PROCUREMENT",
  "tables": {
    "SUPPLIER_MASTER": {
      "table_name": "SUPPLIER_MASTER",
      "description": "Master table containing supplier information",
      "row_count": 1000,
      "columns": [
        {
          "column_name": "SUPPLIER_ID",
          "data_type": "TEXT",
          "description": "Unique identifier for each supplier",
          "business_name": "Supplier Identifier",
          "synonyms": ["Vendor ID", "Supplier Code", "Supplier Number"],
          "sample_values": ["SUP-000001", "SUP-000002"],
          "cardinality": 1000,
          "null_percentage": 0.0
        }
      ]
    }
  },
  "count": 10
}
```

**Example:**
```bash
curl "http://localhost:8001/api/enrichment/tables" | python -m json.tool
```

---

### 4. Clear Metadata

```bash
DELETE /api/enrichment/clear
```

**Response:**
```json
{
  "success": true,
  "message": "All metadata cleared from database"
}
```

**Example:**
```bash
curl -X DELETE "http://localhost:8001/api/enrichment/clear"
```

---

## Files Created

### Core Services

1. **`app/services/metadata_db_service.py`**
   - SQLite database service
   - CRUD operations for metadata
   - Schema: `schema_tables`, `schema_columns`
   - Global instance: `metadata_db_service`

2. **`app/services/metadata_enrichment_service.py`** (UPDATED)
   - Now saves to SQLite instead of JSON
   - 3-tier enrichment: Auto + AI + Manual
   - Global instance: `metadata_enrichment_service`

3. **`app/services/schema_retrieval_service.py`** (UPDATED)
   - Reads from SQLite database (fallback to JSON)
   - Keyword-based table matching
   - Global instance: `schema_retrieval_service`

### API Endpoints

4. **`app/api/enrichment.py`**
   - REST API for enrichment pipeline
   - Endpoints: /run, /stats, /tables, /clear

5. **`app/main.py`** (UPDATED)
   - Registered enrichment router

### Database

6. **`metadata.db`**
   - SQLite database storing enriched metadata
   - Location: `backend/metadata.db`
   - Tables: `schema_tables`, `schema_columns`

---

## Database Schema

### schema_tables
```sql
CREATE TABLE schema_tables (
    table_id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_name VARCHAR(255) NOT NULL UNIQUE,
    table_schema VARCHAR(255) DEFAULT 'PROCUREMENT',
    description TEXT,
    row_count BIGINT,
    business_domain VARCHAR(100),
    tags TEXT,  -- JSON array
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    last_updated TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);
```

### schema_columns
```sql
CREATE TABLE schema_columns (
    column_id INTEGER PRIMARY KEY AUTOINCREMENT,
    table_id INTEGER NOT NULL,
    column_name VARCHAR(255) NOT NULL,
    ordinal_position INTEGER,
    data_type VARCHAR(100),
    character_maximum_length INTEGER,
    numeric_precision INTEGER,
    numeric_scale INTEGER,
    is_nullable BOOLEAN,
    column_default TEXT,
    
    -- Auto-enrichment
    sample_values TEXT,  -- JSON array
    cardinality BIGINT,
    null_percentage DECIMAL(5,2),
    
    -- AI-enrichment
    description TEXT,
    business_name VARCHAR(255),
    data_domain VARCHAR(100),
    synonyms TEXT,  -- JSON array
    common_queries TEXT,  -- JSON array
    
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    
    FOREIGN KEY (table_id) REFERENCES schema_tables(table_id) ON DELETE CASCADE,
    UNIQUE(table_id, column_name)
);
```

---

## Testing the Pipeline

### Step 1: Check Stats (Before Enrichment)

```bash
curl "http://localhost:8001/api/enrichment/stats"
```

Expected: `{"tables": 0, "columns": 0, ...}`

---

### Step 2: Trigger Enrichment

```bash
curl -X POST "http://localhost:8001/api/enrichment/run" \
  -H "Content-Type: application/json" \
  -d '{"mode": "full", "clear_existing": true}'
```

Expected: Takes 3-5 minutes, costs ~$0.21

---

### Step 3: Check Stats (After Enrichment)

```bash
curl "http://localhost:8001/api/enrichment/stats"
```

Expected: `{"tables": 10, "columns": 119, ...}`

---

### Step 4: View Enriched Data

```bash
# Get all tables
curl "http://localhost:8001/api/enrichment/tables" | python -m json.tool > enriched_tables.json

# View one table
curl "http://localhost:8001/api/enrichment/tables" | python -m json.tool | grep -A 50 "SUPPLIER_MASTER"
```

---

### Step 5: Test Query Endpoint (Dynamic Schema)

```bash
curl -X POST "http://localhost:8001/api/query/" \
  -H "Content-Type: application/json" \
  -d '{"question": "Show top 10 suppliers"}' | python -m json.tool
```

Expected: SQL generated using ONLY enriched metadata from database

---

## Verification Queries

### Check Database Directly

```bash
# Install sqlite3 if not available
# On Windows: download from https://sqlite.org/download.html

cd E:/Universal-Data-Copilot/backend

# Check tables
sqlite3 metadata.db "SELECT COUNT(*) as table_count FROM schema_tables;"

# Check columns
sqlite3 metadata.db "SELECT COUNT(*) as column_count FROM schema_columns;"

# View table list
sqlite3 metadata.db "SELECT table_name, row_count FROM schema_tables ORDER BY table_name;"

# View column details for one table
sqlite3 metadata.db "
SELECT c.column_name, c.data_type, c.description, c.business_name
FROM schema_columns c
JOIN schema_tables t ON c.table_id = t.table_id
WHERE t.table_name = 'SUPPLIER_MASTER'
ORDER BY c.ordinal_position;
"

# Check AI enrichment quality
sqlite3 metadata.db "
SELECT 
    column_name,
    LENGTH(description) as desc_len,
    LENGTH(synonyms) as syn_len,
    cardinality
FROM schema_columns
LIMIT 10;
"
```

---

## Cost & Performance

### One-Time Enrichment
- **Time**: 3-5 minutes
- **Cost**: ~$0.21 (119 columns × $0.00175)
- **API**: GPT-4o for AI enrichment

### Per-Query (After Enrichment)
- **Time**: ~2s (schema retrieval + SQL generation + execution)
- **Cost**: $0.003-0.005 (smaller context = cheaper)

### Database
- **Size**: ~200KB (10 tables, 119 columns with full enrichment)
- **Type**: SQLite (no Docker needed!)

---

## Migration from JSON

The system supports **fallback** to JSON file:

1. If SQLite database is empty → tries to load from `enriched_metadata.json`
2. If both exist → SQLite takes priority
3. Old JSON file is still valid, but **database is the source of truth**

---

## Next Steps

1. **Run enrichment** via API
2. **Verify data** in SQLite
3. **Test queries** with dynamic schema
4. **Measure accuracy** (should be 100% like before)
5. **Scale to 100+ tables** (just add more tables to Snowflake)

---

## Troubleshooting

### Error: "Snowflake connection failed"
```bash
# Check .env file
cat .env | grep SNOWFLAKE

# Test connection
python -c "from app.services.snowflake_service import snowflake_service; print(snowflake_service.test_connection())"
```

### Error: "OpenAI API key missing"
```bash
# Check .env file
cat .env | grep OPENAI

# Test OpenAI
python -c "import openai; openai.api_key='sk-...'; print('OK')"
```

### Error: "Database locked"
```bash
# Close all connections
python -c "from app.services.metadata_db_service import metadata_db_service; metadata_db_service.close()"

# Or delete and re-create
rm metadata.db
```

### Enrichment takes too long
```bash
# Check progress in logs
tail -f logs/app.log | grep enrichment

# Check Snowflake connection
curl "http://localhost:8001/health"
```

---

## Summary

✅ **SQLite-based enrichment** - No Docker needed
✅ **REST API** - Trigger enrichment via HTTP
✅ **Dynamic schema retrieval** - Reads from database
✅ **AI enrichment** - GPT-4o descriptions, synonyms
✅ **Auto enrichment** - Samples, cardinality, nulls
✅ **Fallback to JSON** - Backwards compatible

**Database**: `metadata.db` (SQLite)
**API Port**: 8001 (or 8000 if available)
**Cost**: $0.21 for 119 columns
**Time**: 3-5 minutes

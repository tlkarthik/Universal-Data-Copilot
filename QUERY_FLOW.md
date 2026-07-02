# Query Flow Explained

## Overview

User asks a question in natural language → System generates SQL → Executes on Snowflake → Returns results

---

## Step-by-Step Flow

### 1. User Input

**User asks:**
```
"Show top 10 suppliers by region"
```

**How to send:**
```bash
# Via API
curl -X POST "http://localhost:8000/api/query/" \
  -H "Content-Type: application/json" \
  -d '{"question": "Show top 10 suppliers by region"}'
```

**Received by:** `backend/app/api/query.py`

---

### 2. Intent Extraction (Agent 1)

**File:** `backend/app/agents/intent.py`

**What it does:**
- Takes natural language question
- Uses GPT-4o to extract structured intent
- Identifies: entities, metrics, filters, aggregations, limit

**Input:**
```
"Show top 10 suppliers by region"
```

**Output:**
```python
{
    "entities": ["supplier"],
    "metric": null,
    "aggregation": "count",
    "dimensions": ["region"],
    "filters": [],
    "limit": 10,
    "sort_order": "desc"
}
```

**What's happening:**
- GPT-4o analyzes the question
- Extracts what user wants (suppliers)
- Identifies grouping (by region)
- Captures limit (top 10)

---

### 3. Schema Retrieval (Dynamic)

**File:** `backend/app/services/retrieval.py`

**What it does:**
- Takes the intent
- Searches SQLite database for relevant tables
- Uses keyword matching on table/column names, descriptions, synonyms

**Process:**
```python
# Intent has: entities=["supplier"], dimensions=["region"]
# Search terms: "supplier", "region"

# Searches in metadata.db:
1. Table names containing "supplier" → SUPPLIER_MASTER (score: 10)
2. Column names containing "region" → region column (score: 3)
3. Descriptions mentioning "supplier" (score: 5)
4. Synonyms: "vendor", "provider" (score: 2)

# Top match: SUPPLIER_MASTER table
```

**Output (Retrieved Schema):**
```python
{
    "tables": {
        "SUPPLIER_MASTER": {
            "table_name": "SUPPLIER_MASTER",
            "description": "Master table containing supplier information",
            "columns": [
                {
                    "column_name": "SUPPLIER_ID",
                    "data_type": "TEXT",
                    "description": "Unique identifier for each supplier",
                    "synonyms": ["Vendor ID", "Supplier Code"]
                },
                {
                    "column_name": "SUPPLIER_NAME",
                    "data_type": "TEXT",
                    "description": "Name of the supplier"
                },
                {
                    "column_name": "REGION",
                    "data_type": "TEXT",
                    "description": "Geographical region where supplier operates",
                    "synonyms": ["Area", "Territory"],
                    "sample_values": ["APAC", "EMEA", "Americas", "Global"]
                }
            ]
        }
    },
    "confidence": 0.9,
    "tables_retrieved": ["SUPPLIER_MASTER"]
}
```

**Key point:** Only relevant tables are retrieved, not all 10 tables!

---

### 4. SQL Generation (Agent 2)

**File:** `backend/app/agents/sql.py`

**What it does:**
- Takes intent + retrieved schema
- Uses GPT-4o to generate SQL
- Uses ONLY the retrieved schema (no hardcoded schema!)

**LLM Prompt sent to GPT-4o:**
```
You are a SQL generator for Snowflake.

RETRIEVED SCHEMA (relevant tables only):
Table: SUPPLIER_MASTER
  Description: Master table containing supplier information
  Columns:
    - SUPPLIER_ID (TEXT) - Unique identifier
    - SUPPLIER_NAME (TEXT) - Name of the supplier
    - REGION (TEXT) - Geographical region | Samples: APAC, EMEA, Americas

Question: "Show top 10 suppliers by region"

Intent:
- Entities: supplier
- Aggregation: count
- Dimensions: region
- Limit: 10

Generate SQL using ONLY the tables/columns above.
```

**GPT-4o generates:**
```sql
SELECT 
    region,
    COUNT(*) as supplier_count
FROM PROCUREMENT_DB.PROCUREMENT.SUPPLIER_MASTER
GROUP BY region
ORDER BY supplier_count DESC
LIMIT 10
```

---

### 5. SQL Validation

**File:** `backend/app/services/validation.py`

**What it does:**
- Validates SQL against retrieved schema
- Ensures all tables exist in retrieved schema
- Ensures all columns exist in those tables
- Prevents hallucination (inventing non-existent columns)

**Validation checks:**
```python
✓ Table "SUPPLIER_MASTER" exists in retrieved schema
✓ Column "region" exists in SUPPLIER_MASTER
✓ Syntax is valid
✓ No security issues (no DELETE/DROP/etc)
```

**If validation fails:**
```python
{
    "error": "Schema Error: Column 'xyz' does not exist in SUPPLIER_MASTER",
    "available_columns": ["SUPPLIER_ID", "SUPPLIER_NAME", "REGION", ...]
}
```

---

### 6. SQL Execution

**File:** `backend/app/services/snowflake.py`

**What it does:**
- Connects to Snowflake
- Executes the generated SQL
- Returns results

**Execution:**
```python
# Connect to Snowflake
connection = snowflake.connector.connect(
    account='vh39520.ap-southeast-7.aws',
    user='...',
    password='...',
    database='PROCUREMENT_DB',
    schema='PROCUREMENT'
)

# Execute SQL
cursor.execute("""
    SELECT region, COUNT(*) as supplier_count
    FROM PROCUREMENT_DB.PROCUREMENT.SUPPLIER_MASTER
    GROUP BY region
    ORDER BY supplier_count DESC
    LIMIT 10
""")

# Fetch results
results = cursor.fetchall()
```

**Snowflake returns:**
```
[
    {"region": "APAC", "supplier_count": 3245},
    {"region": "EMEA", "supplier_count": 2891},
    {"region": "Americas", "supplier_count": 2654},
    {"region": "Global", "supplier_count": 1210}
]
```

---

### 7. Response to User

**File:** `backend/app/api/query.py`

**Response includes:**
```json
{
    "question": "Show top 10 suppliers by region",
    "intent": {
        "entities": ["supplier"],
        "aggregation": "count",
        "dimensions": ["region"],
        "limit": 10
    },
    "sql": "SELECT region, COUNT(*) as supplier_count FROM PROCUREMENT_DB.PROCUREMENT.SUPPLIER_MASTER GROUP BY region ORDER BY supplier_count DESC LIMIT 10",
    "results": [
        {"region": "APAC", "supplier_count": 3245},
        {"region": "EMEA", "supplier_count": 2891},
        {"region": "Americas", "supplier_count": 2654},
        {"region": "Global", "supplier_count": 1210}
    ],
    "row_count": 4,
    "execution_time_ms": 342,
    "confidence": 0.9,
    "prompt_tokens": 850,
    "completion_tokens": 49,
    "total_tokens": 899,
    "cost_usd": 0.003
}
```

---

## Complete Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│ USER INPUT                                                   │
│ "Show top 10 suppliers by region"                          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 1: API Endpoint (app/api/query.py)                    │
│ - Receives HTTP POST request                                │
│ - Validates input                                           │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 2: Intent Agent (app/agents/intent.py)                │
│ - Uses GPT-4o                                               │
│ - Extracts: entities, metrics, filters, limit              │
│ Output: {entities: ["supplier"], dimensions: ["region"]}   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 3: Schema Retrieval (app/services/retrieval.py)       │
│ - Searches metadata.db (SQLite)                            │
│ - Keyword matching on table/column names                   │
│ - Returns: SUPPLIER_MASTER table with columns              │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 4: SQL Agent (app/agents/sql.py)                      │
│ - Uses GPT-4o                                               │
│ - Input: Intent + Retrieved schema                         │
│ - Generates SQL using ONLY retrieved tables                │
│ Output: SELECT region, COUNT(*) FROM SUPPLIER_MASTER...    │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 5: Validation (app/services/validation.py)            │
│ - Checks table exists in retrieved schema                  │
│ - Checks columns exist                                      │
│ - Prevents hallucination                                    │
│ Output: ✓ Valid or ✗ Error                                 │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 6: Execution (app/services/snowflake.py)              │
│ - Connects to Snowflake                                     │
│ - Executes SQL                                              │
│ - Returns results                                           │
│ Output: [{"region": "APAC", "count": 3245}, ...]          │
└────────────────────┬────────────────────────────────────────┘
                     │
                     ▼
┌─────────────────────────────────────────────────────────────┐
│ STEP 7: Response                                            │
│ - JSON with: question, SQL, results, metrics               │
│ - Sent back to user                                        │
└─────────────────────────────────────────────────────────────┘
```

---

## Key Features

### 1. Zero Hallucination
- SQL agent only sees retrieved schema
- Validation checks all tables/columns exist
- **Cannot invent non-existent columns**

### 2. Dynamic Schema
- No hardcoded schema in code
- Retrieves only relevant tables from SQLite
- Scales to 100+ tables without code changes

### 3. Multi-Agent
- Agent 1: Extract intent
- Agent 2: Generate SQL
- Separation of concerns

### 4. Full Transparency
- Response includes SQL generated
- Shows token usage and cost
- Includes confidence score

---

## Example Queries

### Simple Query
```
"Show all suppliers"
→ SELECT * FROM SUPPLIER_MASTER LIMIT 1000
```

### Filtered Query
```
"Show suppliers in APAC region"
→ SELECT * FROM SUPPLIER_MASTER WHERE region = 'APAC'
```

### Aggregation
```
"Count suppliers by region"
→ SELECT region, COUNT(*) FROM SUPPLIER_MASTER GROUP BY region
```

### JOIN Query
```
"Show purchase orders with supplier names"
→ SELECT po.order_id, s.supplier_name 
  FROM PURCHASE_ORDERS po 
  JOIN SUPPLIER_MASTER s ON po.supplier_id = s.supplier_id
```

---

## Test It Yourself

```bash
# Start server
start.bat

# Test query
curl -X POST "http://localhost:8000/api/query/" \
  -H "Content-Type: application/json" \
  -d '{"question": "Show top 10 suppliers by region"}' \
  | python -m json.tool
```

**You'll see the complete flow in the response!**

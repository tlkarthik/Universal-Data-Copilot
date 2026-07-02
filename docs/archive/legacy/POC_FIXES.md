# POC Critical Fixes - Dynamic Schema & Validation

**Date:** July 2, 2026  
**Focus:** Fix hardcoded schema issue + add validation  
**Status:** In Progress

---

## Problem Statement

Original implementation had **HARDCODED schema** in `enhanced_sql_agent.py`:
- Lines 13-84: SCHEMA_METADATA dictionary (all 10 tables hardcoded)
- Lines 87-110: ENTITY_TABLE_MAP (entity mappings hardcoded)

**This violates POC requirement:** Schema should be dynamically retrieved from Snowflake INFORMATION_SCHEMA.

---

## Solution Overview

### New Architecture

```
User Question
    ↓
Intent Agent (existing, unchanged)
    ↓
[NEW] Schema Service
    ├─ Query Snowflake INFORMATION_SCHEMA
    ├─ Cache schema metadata (1-hour TTL)
    └─ Format for LLM prompt
    ↓
Enhanced SQL Agent V2 (NEW)
    ├─ Use dynamic schema
    ├─ Generate SQL
    └─ No hardcoded tables/columns
    ↓
[NEW] Validation Service
    ├─ Security validation (SELECT-only, no DML/DDL)
    ├─ Syntax validation (sqlparse)
    ├─ Schema validation (columns exist)
    └─ LIMIT enforcement (max 1000)
    ↓
Snowflake Execution
    ↓
Results
```

---

## New Services Created

### 1. Schema Service (`backend/app/services/schema_service.py`)

**Purpose:** Dynamically retrieve schema metadata from Snowflake

**Key Features:**
- Queries `INFORMATION_SCHEMA.TABLES` for table metadata
- Queries `INFORMATION_SCHEMA.COLUMNS` for column metadata
- Queries `INFORMATION_SCHEMA.REFERENTIAL_CONSTRAINTS` for FK relationships
- Fetches sample values (5 per column) for LLM context
- **In-memory caching** with 1-hour TTL (performance optimization)
- Format schema for LLM prompts

**API:**
```python
from app.services.schema_service import schema_service

# Get complete metadata
metadata = schema_service.get_schema_metadata(snowflake_service)
# Returns: {
#   "database": "PROCUREMENT_DB",
#   "schema": "PROCUREMENT",
#   "tables": {
#     "supplier_master": {
#       "description": "...",
#       "columns": [...],
#       "foreign_keys": [...],
#       "sample_values": {...}
#     }
#   }
# }

# Get LLM-friendly format
schema_text = schema_service.format_schema_for_llm(snowflake_service)

# Invalidate cache (force refresh)
schema_service.invalidate_cache()
```

**Benefits:**
- ✅ No hardcoded schema
- ✅ Automatic discovery of new tables/columns
- ✅ Works with any Snowflake database
- ✅ Fast (cached)

---

### 2. Validation Service (`backend/app/services/validation_service.py`)

**Purpose:** Validate SQL queries for safety and correctness

**Validation Checks:**

1. **Security Validation**
   - ✅ Only SELECT allowed (no DELETE, UPDATE, INSERT, TRUNCATE, DROP, ALTER, CREATE)
   - ✅ Must start with SELECT or WITH (CTE)
   - ✅ No multiple statements (SQL injection protection)

2. **Syntax Validation**
   - ✅ SQL can be parsed (using sqlparse library)
   - ✅ Valid SQL syntax

3. **Schema Validation**
   - ✅ All referenced tables exist in schema
   - ✅ All referenced columns exist in tables
   - ✅ Warnings for potentially aliased columns

4. **LIMIT Enforcement**
   - ✅ Adds LIMIT 1000 if missing
   - ✅ Reduces LIMIT if > 1000
   - ✅ Prevents accidental full table scans

5. **Best Practices**
   - ⚠️ Warning for SELECT * (performance issue)

**API:**
```python
from app.services.validation_service import validation_service

result = validation_service.validate_query(sql, schema_metadata)
# Returns: {
#   "is_valid": bool,
#   "errors": [str],         # Blocking errors
#   "warnings": [str],       # Non-blocking warnings
#   "corrected_sql": str     # Auto-corrected SQL (if corrections made)
# }
```

**Example Validation:**

```python
# Input SQL
sql = "SELECT * FROM supplier_master"

# Validation result
{
  "is_valid": True,
  "errors": [],
  "warnings": [
    "Query uses SELECT * - consider specifying explicit columns",
    "Added LIMIT to 1000"
  ],
  "corrected_sql": "SELECT * FROM supplier_master\nLIMIT 1000"
}
```

**Security Example:**

```python
# Dangerous SQL
sql = "DELETE FROM supplier_master WHERE 1=1"

# Validation result
{
  "is_valid": False,
  "errors": [
    "Security Error: Forbidden keyword 'DELETE' found"
  ],
  "warnings": [],
  "corrected_sql": None
}
```

---

### 3. Enhanced SQL Agent V2 (`backend/app/agents/enhanced_sql_agent_v2.py`)

**Purpose:** Generate SQL using dynamic schema (replaces hardcoded version)

**Key Changes:**

**BEFORE (Hardcoded):**
```python
SCHEMA_METADATA = {
    "supplier_master": {
        "columns": ["supplier_id", "supplier_name", ...],
        ...
    },
    # ... hardcoded for all 10 tables
}

def _get_schema_info(self):
    return SCHEMA_METADATA  # Static!
```

**AFTER (Dynamic):**
```python
def generate_sql(self, state):
    # Fetch schema dynamically
    schema_metadata = schema_service.get_schema_metadata(snowflake_service)
    schema_info = schema_service.format_schema_for_llm(snowflake_service)
    
    # Generate SQL using dynamic schema
    sql = llm.invoke({...})
    
    # Validate SQL
    validation_result = validation_service.validate_query(sql, schema_metadata)
    
    if not validation_result["is_valid"]:
        state["error"] = "Validation failed"
        return state
    
    # Use corrected SQL if available
    if validation_result["corrected_sql"]:
        sql = validation_result["corrected_sql"]
```

**Benefits:**
- ✅ No hardcoded schema
- ✅ Validates SQL before returning
- ✅ Auto-corrects LIMIT issues
- ✅ Provides validation warnings to user

---

## Implementation Status

### ✅ Completed

1. **Schema Service** - `backend/app/services/schema_service.py`
   - Dynamic schema ingestion
   - In-memory caching
   - LLM-friendly formatting

2. **Validation Service** - `backend/app/services/validation_service.py`
   - Security validation
   - Syntax validation
   - Schema validation
   - LIMIT enforcement

3. **Enhanced SQL Agent V2** - `backend/app/agents/enhanced_sql_agent_v2.py`
   - Uses dynamic schema
   - Integrated validation
   - No hardcoded data

4. **Dependencies** - Updated `requirements.txt`
   - Added sqlparse==0.5.1 (for SQL parsing)
   - Added tiktoken==0.8.0 (for token counting)

### 🔄 TODO

5. **Update Workflow** - Modify `backend/app/agents/workflow_v2.py`
   - Replace `enhanced_sql_agent` with `enhanced_sql_agent_v2`
   - Pass `snowflake_service` in state
   - Handle validation results

6. **Update API** - Modify `backend/app/api/query.py`
   - Pass validation warnings to frontend
   - Include schema metadata in response (optional)

7. **Update Frontend** - Display validation warnings
   - Show warnings in TelemetryPanel
   - Display corrected SQL if different from original

8. **Testing** - Test with various queries
   - Test schema discovery
   - Test validation (security, syntax, schema)
   - Test LIMIT enforcement
   - Test error handling

9. **Documentation** - Update architecture docs
   - Document dynamic schema approach
   - Document validation pipeline

---

## Migration Plan

### Phase 1: Backend Updates (Now)

1. Install dependencies:
   ```bash
   cd backend
   pip install sqlparse==0.5.1 tiktoken==0.8.0
   ```

2. Update workflow to use V2 agent
3. Update API to pass validation results
4. Test backend thoroughly

### Phase 2: Frontend Updates (Next)

5. Display validation warnings in UI
6. Show corrected SQL (if different)
7. Test end-to-end

### Phase 3: Cleanup (Final)

8. Delete old `enhanced_sql_agent.py` (hardcoded version)
9. Update documentation
10. Commit changes

---

## Testing Checklist

### Schema Discovery Tests

- [ ] Schema service can connect to Snowflake
- [ ] All 10 tables discovered
- [ ] All columns discovered for each table
- [ ] Foreign key relationships discovered
- [ ] Sample values fetched
- [ ] Cache works (subsequent calls fast)

### Validation Tests

**Security:**
- [ ] SELECT query: ✅ Pass
- [ ] DELETE query: ❌ Block
- [ ] UPDATE query: ❌ Block
- [ ] DROP TABLE query: ❌ Block
- [ ] Multiple statements: ❌ Block

**Schema:**
- [ ] Valid table: ✅ Pass
- [ ] Invalid table: ❌ Fail
- [ ] Valid column: ✅ Pass
- [ ] Invalid column: ❌ Fail

**LIMIT:**
- [ ] No LIMIT: ✅ Auto-add LIMIT 1000
- [ ] LIMIT 500: ✅ Pass
- [ ] LIMIT 5000: ✅ Reduce to 1000

**Syntax:**
- [ ] Valid SQL: ✅ Pass
- [ ] Invalid SQL: ❌ Fail

### End-to-End Tests

- [ ] "Top 10 suppliers by spend" - works
- [ ] "List suppliers in APAC" - works
- [ ] "Count employees by department" - works
- [ ] Query with hallucinated column - fails with clear error
- [ ] Query with invalid table - fails with clear error

---

## Expected Outcomes

### Before (Hardcoded)

```
Query: "Show top 10 suppliers"
↓
SQL Agent uses hardcoded SCHEMA_METADATA
↓
Generates SQL
↓
No validation
↓
Execute
```

**Problems:**
- ❌ Can't handle new tables without code change
- ❌ Can't handle new columns without code change
- ❌ No validation (security risk)
- ❌ No LIMIT enforcement

### After (Dynamic)

```
Query: "Show top 10 suppliers"
↓
Schema Service fetches from INFORMATION_SCHEMA (cached)
↓
SQL Agent V2 uses dynamic schema
↓
Generates SQL
↓
Validation Service checks security, syntax, schema
↓
Auto-correct LIMIT if needed
↓
Execute safe, validated SQL
```

**Benefits:**
- ✅ Automatic discovery of new tables/columns
- ✅ Security validation (SELECT-only)
- ✅ Schema validation (no hallucinated columns)
- ✅ LIMIT enforcement (no full table scans)
- ✅ Clear error messages
- ✅ Works with any Snowflake database

---

## Performance Considerations

### Caching Strategy

**Problem:** Querying INFORMATION_SCHEMA on every request is slow (~500ms)

**Solution:** In-memory cache with 1-hour TTL

```
First request: 500ms (fetch schema)
Subsequent requests: <1ms (use cache)
After 1 hour: 500ms (refresh cache)
```

**Cache Invalidation:**
- Automatic: After 1 hour
- Manual: Call `schema_service.invalidate_cache()`
- Use manual invalidation after schema changes (new tables/columns)

### Expected Latency

**Before fixes:**
- Query latency: ~2.2s

**After fixes:**
- Query latency (cache hit): ~2.2s (no change)
- Query latency (cache miss): ~2.7s (+500ms for schema fetch)
- Validation overhead: ~50ms (negligible)

**Net result:** Minimal performance impact due to caching

---

## Comparison: POC vs Full Implementation

### POC Scope (What We're Fixing Now)

✅ Dynamic schema ingestion  
✅ Schema validation  
✅ Security validation  
✅ LIMIT enforcement  
✅ Accurate SQL generation  

### Future Enhancements (Not POC)

❌ Multi-tenancy (client_id separation)  
❌ PostgreSQL + Qdrant metadata store  
❌ Universal AST (database-agnostic)  
❌ Query Planner Agent  
❌ Critic Agent (semantic validation)  
❌ Feedback loop  
❌ Regression testing  
❌ 9-layer architecture  

---

## Next Steps

1. **Run implementation** (update workflow, API, test)
2. **Test thoroughly** (all validation scenarios)
3. **Update frontend** (show warnings)
4. **Document** (update ARCHITECTURE.md)
5. **Commit** (clean commit with clear message)

---

**This POC fix addresses the core requirement: Dynamic schema + Validation**

Multi-tenancy and advanced features are deferred to future phases.

# 🔧 Refactor Guide: 3 Agents → 2 Agents

## Why Refactor?

Query Planner and SQL Generator are redundant - both do similar work.

**Benefits:**
- ⚡ ~400ms faster per query
- 💰 ~20% cheaper (1 less LLM call)
- 🧹 Simpler code
- 📊 Easier to maintain

---

## Changes Needed

### 1. Enhance SQL Generator Agent

**Current SQL Agent Prompt:**
```python
# Only gets structured plan
"Query Plan: {tables}, {columns}, {filters}..."
```

**New SQL Agent Prompt:**
```python
# Gets intent + full schema directly
"""
Question: {question}

Intent:
- Entities: {entities}
- Filters: {filters}
- Aggregation: {aggregation}
- Limit: {limit}

Available Schema:
- supplier_master: supplier_id, supplier_name, region, country...
- employee_master: employee_id, employee_name, department...
- item_master: item_id, item_name, category...

Generate SQL directly from intent and schema.
"""
```

### 2. Update Workflow

**Current (3 agents):**
```python
workflow.add_node("extract_intent", intent_agent.extract_intent)
workflow.add_node("create_plan", planner_agent.create_plan)  # ← Remove
workflow.add_node("generate_sql", sql_agent.generate_sql)
workflow.add_node("execute_sql", execute_sql_node)

workflow.add_edge("extract_intent", "create_plan")
workflow.add_edge("create_plan", "generate_sql")
```

**New (2 agents):**
```python
workflow.add_node("extract_intent", intent_agent.extract_intent)
workflow.add_node("generate_sql", enhanced_sql_agent.generate_sql)
workflow.add_node("execute_sql", execute_sql_node)

workflow.add_edge("extract_intent", "generate_sql")  # Direct
```

### 3. Update SQL Agent to Include Schema

**Add to SQL Agent init:**
```python
from app.agents.planner_agent import SCHEMA_METADATA

class SQLAgent:
    def __init__(self):
        self.llm = ChatOpenAI(model="gpt-4o", temperature=0)
        self.schema = SCHEMA_METADATA  # Include schema
```

**Update generate_sql method:**
```python
def generate_sql(self, state: AgentState) -> AgentState:
    intent = state["intent"]
    
    # Get relevant schema based on intent entities
    relevant_schema = self._get_relevant_schema(intent.entities)
    
    result = chain.invoke({
        "question": state["question"],
        "intent": intent.dict(),
        "schema": relevant_schema,
    })
```

### 4. Remove Planner Agent

**Files to delete/modify:**
- Keep: `planner_agent.py` for schema metadata only
- Remove: `create_plan` node from workflow
- Remove: `QueryPlan` from state (optional)
- Update: Tests to reflect 2-agent system

---

## Migration Steps

1. **Backup current code**
   ```bash
   git checkout -b refactor-2-agents
   ```

2. **Update SQL Agent**
   - Add schema context to prompt
   - Add entity-to-table mapping
   - Remove dependency on QueryPlan

3. **Update Workflow**
   - Remove planner node
   - Connect intent → sql directly

4. **Update Tests**
   - Remove planner tests (or adapt)
   - Update integration tests

5. **Test Thoroughly**
   - All sample queries should still work
   - Measure latency improvement
   - Verify accuracy maintained

---

## Expected Results

**Before (3 agents):**
```
Query: "Show top 10 suppliers by region"
Time: ~1900ms
Cost: ~$0.005
Calls: 3
```

**After (2 agents):**
```
Query: "Show top 10 suppliers by region"
Time: ~1500ms (-400ms)
Cost: ~$0.004 (-20%)
Calls: 2
```

---

## When to Keep 3 Agents?

Keep the planner if you:
- Add Vector DB for semantic search
- Need to retrieve from query history
- Have 20+ tables (retrieval becomes valuable)
- Want to cache schema lookups separately

---

## Alternative: Keep 3 But Make Planner Useful

Make Planner a **Schema Retriever**:
- Query vector DB for relevant tables
- Retrieve sample queries
- Get actual data samples
- Identify join paths from graph DB

Then the distinction is clear:
- **Planner** = Information Retrieval
- **SQL Agent** = Code Generation

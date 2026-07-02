# Analytics & Observability Guide - Universal Data Copilot

## Overview

The Universal Data Copilot has **two observability/analytics systems** implemented:

1. **LangSmith** - LangChain's official tracing tool (conditional, optional)
2. **Langfuse** - LLM observability platform (configured but not fully implemented)
3. **Custom Logging** - Built-in structured logging for tracking

---

## 1. LangSmith Integration

### What is LangSmith?

**LangSmith** is LangChain's official debugging and monitoring platform for LLM applications.

**Purpose:**
- Trace LangChain agent execution step-by-step
- Debug LLM calls and chain execution
- Monitor performance and costs
- Visualize agent workflows

### Implementation Status: ✅ IMPLEMENTED

**File:** `backend/app/services/langsmith_service.py`

**Features:**
```python
class LangSmithService:
    def __init__(self):
        self.enabled = bool(os.getenv('LANGSMITH_API_KEY'))  # Auto-enable if key present
        self.project = os.getenv('LANGSMITH_PROJECT', 'data-copilot')
        
    def get_tracer(self):
        """Get LangSmith tracer for LangChain callbacks"""
        
    def get_trace_url(self, run_id: str) -> str:
        """Get URL to view trace in LangSmith dashboard"""
```

### How to Enable LangSmith

**Step 1: Get LangSmith API Key**
```bash
# Sign up at: https://smith.langchain.com/
# Get your API key from settings
```

**Step 2: Configure Environment**
```bash
# Add to backend/.env
LANGSMITH_API_KEY=your_api_key_here
LANGSMITH_PROJECT=universal-data-copilot
LANGSMITH_ORG=your_org_name
```

**Step 3: LangSmith Auto-Traces**
Once configured, LangSmith automatically traces:
- All LangChain LLM calls
- Agent workflow steps
- Prompt templates
- Response parsing
- Error handling

### What LangSmith Shows You

**Dashboard View:**
```
Query: "Show top 10 suppliers"
└─ Intent Agent
   ├─ LLM Call (gpt-4o)
   │  ├─ Prompt: [system message + user question]
   │  ├─ Response: {entities: ["supplier"], ...}
   │  └─ Tokens: 450 prompt, 120 completion
   └─ Duration: 1850ms

└─ SQL Agent
   ├─ Schema Retrieval
   │  └─ Retrieved: supplier_master (13 columns)
   ├─ LLM Call (gpt-4o)
   │  ├─ Prompt: [schema + intent]
   │  ├─ Response: SELECT ... FROM supplier_master
   │  └─ Tokens: 890 prompt, 65 completion
   └─ Duration: 1230ms

└─ SQL Execution
   └─ Snowflake: 145ms, 10 rows
```

### LangSmith URLs

When enabled, trace URLs are generated:
```
https://smith.langchain.com/o/{org}/p/{project}/r/{run_id}
```

---

## 2. Langfuse Integration

### What is Langfuse?

**Langfuse** is an open-source LLM observability platform.

**Purpose:**
- Track LLM calls across entire application
- Monitor costs, latency, quality
- Analyze user feedback
- Debug production issues
- A/B test prompts

### Implementation Status: ⚠️ CONFIGURED BUT NOT ACTIVE

**Configuration:**
```python
# backend/app/core/config.py
class Settings(BaseSettings):
    langfuse_public_key: str = ""
    langfuse_secret_key: str = ""
    langfuse_host: str = "https://cloud.langfuse.com"
```

**Dependency:**
```
requirements.txt:
langfuse==2.52.2
```

### How to Enable Langfuse

**Step 1: Get Langfuse Keys**
```bash
# Option 1: Cloud (easiest)
# Sign up at: https://cloud.langfuse.com/
# Get public & secret keys from project settings

# Option 2: Self-hosted
# Deploy: https://langfuse.com/docs/deployment/self-host
```

**Step 2: Configure Environment**
```bash
# Add to backend/.env
LANGFUSE_PUBLIC_KEY=pk-lf-xxx
LANGFUSE_SECRET_KEY=sk-lf-xxx
LANGFUSE_HOST=https://cloud.langfuse.com  # or your self-hosted URL
```

**Step 3: Instrument Code (TODO)**

To fully enable Langfuse, you need to add instrumentation:

```python
# backend/app/services/langfuse_service.py (CREATE THIS)
from langfuse import Langfuse
from app.core.config import settings

class LangfuseService:
    def __init__(self):
        if settings.langfuse_public_key:
            self.client = Langfuse(
                public_key=settings.langfuse_public_key,
                secret_key=settings.langfuse_secret_key,
                host=settings.langfuse_host
            )
            self.enabled = True
        else:
            self.enabled = False
    
    def trace_query(self, query_id: str, question: str):
        """Create trace for query"""
        if not self.enabled:
            return None
        
        return self.client.trace(
            name="query",
            id=query_id,
            input={"question": question}
        )
    
    def track_llm_call(self, trace, name: str, prompt: str, response: str, tokens: dict):
        """Track individual LLM call"""
        if not self.enabled or not trace:
            return
        
        trace.generation(
            name=name,
            model="gpt-4o",
            input=prompt,
            output=response,
            usage=tokens
        )

langfuse_service = LangfuseService()
```

**Step 4: Update Query Handler**

```python
# backend/app/api/query.py
from app.services.langfuse_service import langfuse_service

@router.post("/")
async def query_data(request: QueryRequest):
    query_id = str(uuid.uuid4())
    
    # Create Langfuse trace
    trace = langfuse_service.trace_query(query_id, request.question)
    
    # Process query
    final_state = await process_query_v2(request.question)
    
    # Track LLM calls
    if trace:
        trace.generation(
            name="intent_extraction",
            model="gpt-4o",
            input=request.question,
            output=final_state.get("intent"),
            usage={
                "prompt_tokens": token_data["prompt_tokens"],
                "completion_tokens": token_data["completion_tokens"]
            }
        )
    
    # Finalize trace
    if trace:
        trace.update(output={"sql": final_state["sql"], "row_count": len(final_state["results"])})
```

### What Langfuse Would Show

**Dashboard:**
- **Traces:** All queries with full execution flow
- **Generations:** Individual LLM calls with prompts/responses
- **Costs:** Token usage and estimated costs
- **Latency:** Time spent in each step
- **Scores:** User feedback and quality metrics
- **Analytics:** Usage patterns, error rates

---

## 3. Custom Logging System

### Current Implementation: ✅ FULLY IMPLEMENTED

**File:** `backend/app/core/logging_config.py`

**Four Specialized Loggers:**

#### 3.1 Query Logger
**Purpose:** Track all incoming queries
```python
query_logger.info("Query started", extra={
    'extra_data': {
        'query_id': query_id,
        'question': request.question
    }
})
```

#### 3.2 Token Logger
**Purpose:** Track token usage and costs
```python
token_logger.info("Token usage", extra={
    'extra_data': {
        'query_id': query_id,
        'prompt_tokens': 890,
        'completion_tokens': 65,
        'total_tokens': 955,
        'estimated_cost': 0.00285
    }
})
```

#### 3.3 Telemetry Logger
**Purpose:** Track performance metrics
```python
telemetry_logger.info("Query completed", extra={
    'extra_data': {
        'query_id': query_id,
        'total_time_ms': 2850,
        'row_count': 10,
        'success': True
    }
})
```

#### 3.4 Error Logger
**Purpose:** Track errors and failures
```python
error_logger.error("Query processing failed", extra={
    'extra_data': {
        'query_id': query_id,
        'error': error_message
    }
})
```

### Log Output Location

Logs are written to:
```
backend/logs/
├── queries.log      # All queries
├── tokens.log       # Token usage
├── telemetry.log    # Performance metrics
└── errors.log       # Errors only
```

### Analyzing Custom Logs

```bash
# View recent queries
tail -f backend/logs/queries.log

# Analyze token costs
grep "estimated_cost" backend/logs/tokens.log | awk '{sum+=$NF} END {print "Total cost: $" sum}'

# Check error rate
wc -l backend/logs/errors.log

# Find slow queries (>3s)
grep "total_time_ms" backend/logs/telemetry.log | awk '$NF > 3000 {print}'
```

---

## 4. Token Tracking Service

### What It Tracks

**File:** `backend/app/services/token_tracker.py`

**Metrics:**
```python
token_data = {
    "prompt_tokens": 890,
    "completion_tokens": 65,
    "total_tokens": 955,
    "estimated_cost": 0.00285  # Based on GPT-4o pricing
}
```

**Cost Calculation:**
```python
# GPT-4o pricing (as of 2026)
COST_PER_1K_PROMPT = 0.005
COST_PER_1K_COMPLETION = 0.015

estimated_cost = (
    (prompt_tokens / 1000) * COST_PER_1K_PROMPT +
    (completion_tokens / 1000) * COST_PER_1K_COMPLETION
)
```

---

## 5. Comparison: LangSmith vs Langfuse vs Custom

| Feature | LangSmith | Langfuse | Custom Logs |
|---------|-----------|----------|-------------|
| **LangChain Native** | ✅ Yes | ❌ No | ❌ No |
| **Setup Complexity** | Easy | Medium | Easy |
| **Cost** | Paid (free tier) | Free (self-host) | Free |
| **Real-time Dashboard** | ✅ Yes | ✅ Yes | ❌ No |
| **Trace Visualization** | ✅ Excellent | ✅ Good | ❌ No |
| **Token Tracking** | ✅ Yes | ✅ Yes | ✅ Yes |
| **User Feedback** | ❌ No | ✅ Yes | ❌ No |
| **A/B Testing** | ✅ Yes | ✅ Yes | ❌ No |
| **Privacy** | Cloud only | Self-host option | ✅ Local |
| **Current Status** | ✅ Implemented | ⚠️ Config only | ✅ Implemented |

---

## 6. Recommendations

### For Development (Current)
**Use:** LangSmith + Custom Logs
- Enable LangSmith for debugging
- Custom logs for basic tracking
- Low setup effort

### For Production (Future)
**Use:** Langfuse + Custom Logs
- Self-host Langfuse for privacy
- Full observability with user feedback
- A/B test prompts
- Track quality metrics

---

## 7. Quick Start Guide

### Enable LangSmith (5 minutes)

```bash
# 1. Get API key from https://smith.langchain.com/

# 2. Add to .env
echo "LANGSMITH_API_KEY=your_key_here" >> backend/.env
echo "LANGSMITH_PROJECT=data-copilot" >> backend/.env

# 3. Restart server
cd backend
uvicorn app.main:app --reload

# 4. Make a query
curl -X POST http://localhost:8000/api/query/ \
  -H "Content-Type: application/json" \
  -d '{"question": "Show top 10 suppliers"}'

# 5. View trace at: https://smith.langchain.com/
```

### View Custom Logs

```bash
# Real-time query monitoring
tail -f backend/logs/queries.log

# Token usage
cat backend/logs/tokens.log | jq '.extra_data'

# Performance metrics
cat backend/logs/telemetry.log | jq '.extra_data.total_time_ms'
```

---

## 8. Current Implementation Summary

### ✅ What's Working
1. **LangSmith** - Conditional tracing (enable with API key)
2. **Custom Logging** - 4 specialized loggers
3. **Token Tracking** - Cost estimation per query
4. **Query IDs** - Track requests end-to-end

### ⚠️ What's Configured But Inactive
1. **Langfuse** - Keys in config, but no instrumentation

### ❌ What's Missing
1. **Langfuse Service** - Need to create service layer
2. **Frontend Metrics** - No UI for viewing logs
3. **Alerting** - No automated alerts on errors
4. **User Feedback** - No rating/feedback system

---

## 9. Next Steps to Improve Analytics

### Priority 1: Enable Langfuse (2 hours)
1. Create `langfuse_service.py`
2. Instrument query handler
3. Track all LLM calls
4. Deploy self-hosted Langfuse

### Priority 2: Build Analytics Dashboard (4 hours)
1. Create `/analytics` endpoint
2. Aggregate log data
3. Show charts: queries/day, avg latency, token costs
4. Display recent errors

### Priority 3: User Feedback (2 hours)
1. Add thumbs up/down to responses
2. Store feedback in Langfuse
3. Track accuracy improvements

---

**Current State:** Basic observability with LangSmith + Custom Logs  
**Recommended:** Add Langfuse for production-grade monitoring  
**Effort:** ~4-6 hours to full implementation

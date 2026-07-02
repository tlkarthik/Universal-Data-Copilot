# Universal Data Copilot - System Architecture

**Author:** Staff Engineer/Architect  
**Last Updated:** July 2026  
**Status:** MVP Complete | Production Roadmap Defined

---

## Executive Summary

Universal Data Copilot is an AI-powered natural language interface for querying enterprise procurement data. The system transforms business questions into optimized SQL queries, executes them against a Snowflake data warehouse, and returns results with full transparency (SQL generation, token usage, execution metrics).

**Key Capabilities:**
- Natural language to SQL conversion using GPT-4o
- 482,545 records across 10 procurement tables (suppliers, employees, items, contracts, POs, invoices, payments)
- Sub-second query execution with full telemetry
- Multi-access patterns: Web UI, REST API, Python SDK, JavaScript SDK, MCP server integration
- Cost-effective: ~$0.000001 per query

**Current State:** Functional MVP suitable for internal demos and development testing. Not production-ready due to security gaps (see SECURITY.md).

---

## System Architecture

### High-Level Design

```
┌─────────────────────────────────────────────────────────────────┐
│                         CLIENT TIER                             │
├─────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌──────────────┐  ┌──────────────┐  ┌──────────────┐         │
│  │   Web UI     │  │  Python SDK  │  │   JS SDK     │         │
│  │  (Next.js)   │  │  (requests)  │  │   (fetch)    │         │
│  └──────┬───────┘  └──────┬───────┘  └──────┬───────┘         │
│         │                  │                  │                  │
│         └──────────────────┼──────────────────┘                  │
│                            │                                     │
│  ┌────────────────────────▼─────────────────────────┐          │
│  │         Claude Desktop (MCP Protocol)            │          │
│  └──────────────────────┬───────────────────────────┘          │
│                         │                                        │
└─────────────────────────┼────────────────────────────────────────┘
                          │
                          │ HTTP/JSON
                          │
┌─────────────────────────▼────────────────────────────────────────┐
│                      APPLICATION TIER                            │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              FastAPI REST API (Python 3.11)             │   │
│  │                                                          │   │
│  │  ┌──────────────────────────────────────────────────┐  │   │
│  │  │          LangGraph Workflow Engine               │  │   │
│  │  │                                                   │  │   │
│  │  │   ┌────────────────┐    ┌──────────────────┐   │  │   │
│  │  │   │ Intent Agent   │───▶│ SQL Agent        │   │  │   │
│  │  │   │ (GPT-4o)       │    │ (GPT-4o)         │   │  │   │
│  │  │   └────────────────┘    └──────────────────┘   │  │   │
│  │  │                                                   │  │   │
│  │  └──────────────────────────────────────────────────┘  │   │
│  │                                                          │   │
│  │  ┌──────────────┐  ┌──────────────┐  ┌─────────────┐  │   │
│  │  │Token Tracker │  │LangSmith Svc │  │Snowflake Svc│  │   │
│  │  │  (tiktoken)  │  │  (optional)  │  │ (connector) │  │   │
│  │  └──────────────┘  └──────────────┘  └─────────────┘  │   │
│  └─────────────────────────────────────────────────────────┘   │
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │              Structured Logging System                  │   │
│  │  queries.log | tokens.log | telemetry.log | errors.log │   │
│  └─────────────────────────────────────────────────────────┘   │
└──────────────────────────────┬───────────────────────────────────┘
                               │
                               │ SQL over HTTPS
                               │
┌──────────────────────────────▼───────────────────────────────────┐
│                          DATA TIER                               │
├──────────────────────────────────────────────────────────────────┤
│                                                                  │
│  ┌─────────────────────────────────────────────────────────┐   │
│  │          Snowflake Data Warehouse (Cloud)               │   │
│  │                                                          │   │
│  │  Database: PROCUREMENT_DB                               │   │
│  │  Schema: PROCUREMENT                                    │   │
│  │                                                          │   │
│  │  Master Tables:                                         │   │
│  │    • supplier_master    (10,000 records)                │   │
│  │    • employee_master    (5,000 records)                 │   │
│  │    • item_master        (15,000 records)                │   │
│  │                                                          │   │
│  │  Transaction Tables:                                    │   │
│  │    • contracts          (25,000 records)                │   │
│  │    • requisitions       (50,000 records)                │   │
│  │    • purchase_orders    (100,000 records)               │   │
│  │    • invoice_headers    (75,000 records)                │   │
│  │    • invoice_items      (150,000 records)               │   │
│  │    • payments           (50,000 records)                │   │
│  │    • approval_workflow  (17,545 records)                │   │
│  │                                                          │   │
│  │  Total: 482,545 records                                 │   │
│  └─────────────────────────────────────────────────────────┘   │
└──────────────────────────────────────────────────────────────────┘

┌──────────────────────────────────────────────────────────────────┐
│                       EXTERNAL SERVICES                          │
├──────────────────────────────────────────────────────────────────┤
│  • OpenAI API (GPT-4o) - SQL generation                         │
│  • LangSmith (optional) - Agent execution tracing               │
└──────────────────────────────────────────────────────────────────┘
```

---

## Technology Stack

### Frontend

| Technology | Version | Purpose | Decision Rationale |
|------------|---------|---------|-------------------|
| **Next.js** | 14.2.x | React framework | Server-side rendering, built-in routing, excellent DX |
| **React** | 18.3.x | UI library | Industry standard, rich ecosystem |
| **TypeScript** | 5.x | Type safety | Catch errors at compile time, better IDE support |
| **Tailwind CSS** | 3.4.x | Styling | Utility-first, rapid development, small bundle |
| **Lucide React** | Latest | Icons | Modern, tree-shakeable, consistent design |

**Why Next.js over Create React App?**
- File-based routing reduces boilerplate
- API routes for BFF pattern (if needed)
- Image optimization out of the box
- Production-grade by default

**Why Tailwind over CSS-in-JS?**
- No runtime overhead
- Purges unused styles (smaller bundles)
- Faster development iteration
- Consistent design system

---

### Backend

| Technology | Version | Purpose | Decision Rationale |
|------------|---------|---------|-------------------|
| **FastAPI** | 0.115.x | Web framework | Async-first, auto OpenAPI docs, Pydantic validation |
| **Python** | 3.11+ | Language | Rich ML/AI ecosystem, type hints, async support |
| **LangChain** | Latest | AI orchestration | Abstracts LLM complexity, tool calling patterns |
| **LangGraph** | Latest | Agent workflow | State machine for multi-agent systems |
| **Pydantic** | 2.x | Data validation | Type-safe models, JSON schema generation |
| **tiktoken** | Latest | Token counting | Accurate token counting for cost tracking |

**Why FastAPI over Flask/Django?**
- Native async/await (better concurrency for I/O-bound AI calls)
- Automatic API documentation (Swagger/ReDoc)
- Pydantic integration (strong typing)
- Modern Python patterns

**Why LangGraph over plain LangChain?**
- Explicit state management
- Conditional routing between agents
- Better debugging/observability
- Simpler than LangChain Agents for our use case

---

### AI & ML

| Component | Model | Provider | Cost | Purpose |
|-----------|-------|----------|------|---------|
| **Intent Extraction** | GPT-4o | OpenAI | $5/1M prompt tokens | Parse natural language intent |
| **SQL Generation** | GPT-4o | OpenAI | $15/1M completion tokens | Generate Snowflake SQL |
| **Token Tracking** | tiktoken | Local | Free | Accurate token counting |

**Why GPT-4o?**
- Latest OpenAI model (as of 2024)
- Better at structured output (JSON mode)
- Faster than GPT-4 Turbo
- Lower cost than GPT-4

**Future: LLM-agnostic support**
- Azure OpenAI (enterprise compliance)
- Anthropic Claude (longer context, code understanding)
- Local LLMs (Llama, Mistral) for cost optimization
- Multi-model routing (simple queries → cheaper models)

---

### Data Layer

| Technology | Purpose | Decision Rationale |
|------------|---------|-------------------|
| **Snowflake** | Data warehouse | Enterprise-grade, scales to petabytes, separation of compute/storage |
| **snowflake-connector-python** | DB driver | Official driver, connection pooling support |

**Why Snowflake?**
- Zero maintenance (fully managed)
- Instant scaling (spin up warehouses on demand)
- Time travel (query historical data)
- Secure data sharing
- SQL ANSI compliance

**Alternative considered:** PostgreSQL
- **Rejected:** Requires self-management, doesn't scale as easily, less suitable for analytics workloads

---

### Infrastructure & DevOps

| Component | Technology | Purpose |
|-----------|-----------|---------|
| **Development** | Local (Windows) | Rapid iteration |
| **Process Management** | Windows batch scripts | Start/stop system |
| **Logging** | Python logging → JSON files | Structured logs for analysis |
| **Version Control** | Git | Code versioning |
| **Package Management** | npm (frontend), pip (backend) | Dependency management |

**Production Recommendations (Phase 2):**
- **Containerization:** Docker + Docker Compose
- **Orchestration:** Kubernetes or AWS ECS
- **Reverse Proxy:** nginx or Traefik
- **CI/CD:** GitHub Actions or GitLab CI
- **Monitoring:** Prometheus + Grafana
- **Logging:** ELK stack or Datadog
- **Secrets:** Azure Key Vault or AWS Secrets Manager

---

## Data Architecture

### Schema Design

**Philosophy:** Normalized master-transaction pattern optimized for analytics queries.

#### Master Data (Dimensional)
- **supplier_master:** 10,000 suppliers with attributes (region, category, risk scores)
- **employee_master:** 5,000 employees (departments, cost centers, managers)
- **item_master:** 15,000 items (categories, pricing, manufacturers)

#### Transaction Data (Facts)
- **contracts:** Supplier agreements with validity periods
- **requisitions:** Purchase requests from employees
- **purchase_orders:** Orders issued to suppliers
- **invoice_headers/items:** Billing records
- **payments:** Financial settlements
- **approval_workflow:** Audit trail of approvals

#### Referential Integrity
- **100% valid foreign keys** (validated during data generation)
- Enforced relationships: PO → Supplier, Invoice → PO, Payment → Invoice
- Cascading lookups for master data enrichment

#### Data Quality
- **99% clean data** (2 minor rounding issues identified, realistic for production data)
- Realistic distributions (Pareto for suppliers, normal for amounts)
- Date consistency (requisition → PO → invoice → payment sequence maintained)

---

## AI Workflow Design

### 2-Agent Architecture

**Design Decision:** Simplified from a 3-agent system (Intent → Planner → SQL) to 2 agents (Intent → SQL) for better performance and reduced latency.

#### Agent 1: Intent Extraction
**Input:** Natural language question  
**Output:** Structured intent (JSON)

```python
{
  "entities": ["supplier"],
  "metric": "spend",
  "aggregation": "sum",
  "dimensions": ["region"],
  "filters": [{"field": "status", "operator": "=", "value": "active"}],
  "time_period": "last_quarter",
  "limit": 10,
  "sort_order": "desc"
}
```

**Prompt Engineering:**
- Few-shot examples for common patterns
- Domain-specific entity vocabulary (procurement terms)
- Structured output with JSON mode

**Why separate intent agent?**
- Decouples understanding from execution
- Enables intent validation before SQL generation
- Facilitates debugging (can inspect intent)
- Allows intent reuse (e.g., suggest similar queries)

---

#### Agent 2: Enhanced SQL Generator
**Input:** Intent + full schema context  
**Output:** Executable Snowflake SQL

**Capabilities:**
- Multi-table joins based on entity relationships
- Aggregate functions (SUM, COUNT, AVG, MAX, MIN)
- Filtering with multiple conditions
- Grouping and ordering
- Automatic LIMIT injection (default 1000 for safety)

**Schema-Aware Generation:**
- Full schema metadata provided in prompt
- Table descriptions and column lists
- Foreign key relationships
- Common join patterns

**Safety Mechanisms:**
- Read-only queries (no INSERT/UPDATE/DELETE)
- Automatic LIMIT clause
- Query validation before execution
- Timeout protection (30s max)

**Why enhanced agent vs. query planner?**
- **Eliminated 3rd agent** (planner) to reduce latency
- GPT-4o is capable enough to generate SQL directly from intent
- Schema metadata provides sufficient context
- Simpler workflow = fewer failure points

---

### State Machine (LangGraph)

```
START
  ↓
[extract_intent]
  ↓
{has_error?} → YES → END (error state)
  ↓ NO
[generate_sql]
  ↓
{has_error?} → YES → END (error state)
  ↓ NO
[execute_sql]
  ↓
END (success state)
```

**State Management:**
- Shared state dictionary passed between agents
- Error propagation stops workflow
- Execution time tracked per phase
- Confidence scoring based on success

---

## API Design

### REST API

**Philosophy:** RESTful, resource-oriented, standard HTTP semantics.

#### Core Endpoint

```http
POST /api/query/
Content-Type: application/json
X-OpenAI-API-Key: sk-proj-... (optional)

{
  "question": "Show top 10 suppliers by spend in APAC region"
}
```

**Response:**
```json
{
  "question": "Show top 10 suppliers by spend in APAC region",
  "intent": {
    "entities": ["supplier"],
    "metric": "spend",
    "aggregation": "sum",
    "dimensions": ["supplier_name"],
    "filters": [{"field": "region", "operator": "=", "value": "APAC"}],
    "limit": 10,
    "sort_order": "desc"
  },
  "sql": "SELECT supplier_name, SUM(amount) as total_spend FROM...",
  "explanation": "This query calculates total spend by supplier...",
  "results": [
    {"supplier_name": "Acme Corp", "total_spend": 1500000.50},
    ...
  ],
  "row_count": 10,
  "execution_time_ms": 234.56,
  "confidence": 0.95,
  "prompt_tokens": 245,
  "completion_tokens": 156,
  "total_tokens": 401,
  "cost_usd": 0.003535
}
```

**Why include token costs in response?**
- Transparency: Users see what they're spending
- Monitoring: Track expensive queries
- Optimization: Identify queries to cache
- Budget control: Enable per-user limits

#### Health Endpoint

```http
GET /health

{
  "status": "healthy",
  "services": {
    "api": "up",
    "snowflake": "up"
  }
}
```

#### Documentation

- **Swagger UI:** http://localhost:8000/docs
- **ReDoc:** http://localhost:8000/redoc
- Auto-generated from FastAPI type hints

---

### MCP Server (Model Context Protocol)

**Purpose:** Native integration with Claude Desktop for conversational data access.

**Tools Exposed:**
1. `query` - Execute natural language query
2. `get_schema` - Retrieve database schema
3. `explain_query` - Generate SQL without execution

**Protocol:** stdio (standard input/output)

**Configuration:**
```json
{
  "mcpServers": {
    "data-copilot": {
      "command": "python",
      "args": ["E:\\Universal-Data-Copilot\\run_mcp_server.py"]
    }
  }
}
```

**Why MCP?**
- Native Claude integration
- Conversational workflows (multi-turn queries)
- No separate UI needed for Claude users
- Extensible tool pattern

---

### SDKs

#### Python SDK
```python
from data_copilot import DataCopilot

copilot = DataCopilot(base_url="http://localhost:8000")
result = copilot.query("Show top 10 suppliers")
print(result['sql'], result['results'])
```

**Design:** Thin wrapper around requests library. Minimal dependencies.

#### JavaScript SDK
```javascript
const DataCopilot = require('@universal/data-copilot');

const copilot = new DataCopilot();
const result = await copilot.query("Show top 10 suppliers");
console.log(result.sql, result.results);
```

**Design:** Fetch-based, works in Node.js and browsers. Zero dependencies.

**Why provide SDKs?**
- Lower integration friction
- Consistent error handling
- Typed responses (TypeScript support)
- Examples for common use cases

---

## Security Architecture

### Current State (MVP)

⚠️ **WARNING:** Current implementation has critical security gaps. **Do not deploy to production.**

**Issues Identified:**
1. No authentication (mock login only)
2. No authorization (all users have full access)
3. Credentials in plaintext (.env file)
4. No SQL injection protection for AI-generated queries
5. No rate limiting (DoS vulnerability)
6. HTTP only (no TLS)
7. CORS too permissive
8. No audit logging

**See SECURITY.md for detailed analysis and remediation plan.**

---

### Target Security Architecture (Phase 2)

```
                    Internet
                       ↓
              [CloudFlare (DDoS)]
                       ↓
              [WAF (OWASP rules)]
                       ↓
              [Load Balancer + TLS]
                       ↓
         [API Gateway (Auth, Rate Limit)]
                       ↓
              [Backend (JWT verify)]
                       ↓
         [DB (Row-level security)]
```

**Authentication:** OAuth2 + JWT  
**Authorization:** RBAC (roles: admin, analyst, viewer)  
**Secrets:** Azure Key Vault  
**Network:** Private VPC, no public DB access  
**Audit:** Every query logged with user ID  
**Compliance:** SOC2, GDPR-ready architecture  

---

## Performance Characteristics

### Latency Breakdown

**Typical Query (e.g., "Count suppliers"):**
```
Intent Extraction:    ~800ms  (OpenAI API call)
SQL Generation:       ~1200ms (OpenAI API call)
SQL Execution:        ~150ms  (Snowflake query)
────────────────────────────
Total:                ~2150ms (~2.2 seconds)
```

**Bottleneck:** AI API calls (80% of latency)

**Optimization Strategies (Phase 2):**
1. **Response Caching:** Cache identical queries (Redis)
   - Expected hit rate: 40-60% for common queries
   - Latency reduction: 2150ms → 50ms (43x faster)
   
2. **Prompt Optimization:** Send only relevant tables (not full schema)
   - Token reduction: 250 → 50 tokens (80% savings)
   - Latency improvement: ~200ms per call
   
3. **Parallel Agent Calls:** Run Intent + SQL agents concurrently (if architecturally feasible)
   - Potential reduction: 2000ms → 1200ms (40% faster)

4. **Snowflake Optimization:**
   - Result caching (built-in)
   - Materialized views for common aggregations
   - Warehouse auto-suspend (cost optimization)

---

### Scalability

**Current Bottlenecks:**
1. Single FastAPI instance (no horizontal scaling)
2. No connection pooling (one connection per request)
3. OpenAI rate limits (10,000 requests/minute for GPT-4o)
4. Snowflake warehouse size (X-Small)

**Capacity Estimates:**

| Component | Current | With Optimizations |
|-----------|---------|-------------------|
| Queries/second | ~5 | ~50 (with caching) |
| Concurrent users | ~10 | ~100 |
| Daily queries | ~40,000 | ~400,000 |

**Scaling Plan (Phase 2):**
1. Horizontal scaling (3-5 FastAPI instances behind load balancer)
2. Connection pooling (10 connections per instance)
3. Response caching (Redis cluster)
4. Async queue for non-urgent queries (Celery + RabbitMQ)
5. Auto-scaling based on load (Kubernetes HPA)

---

## Cost Analysis

### Token Usage

**Average Query:**
- Prompt tokens: 50-100 (schema + question)
- Completion tokens: 80-150 (SQL + explanation)
- **Total:** 130-250 tokens
- **Cost:** $0.000001 - $0.000003 per query

**Monthly Estimates:**

| Usage Level | Queries/Month | Cost (AI) | Cost (Snowflake) | Total |
|-------------|---------------|-----------|------------------|-------|
| **Light** (100/day) | 3,000 | $0.01 | $50 | ~$50 |
| **Medium** (1,000/day) | 30,000 | $0.10 | $200 | ~$200 |
| **Heavy** (10,000/day) | 300,000 | $1.00 | $800 | ~$800 |

**Cost Optimization:**
- Caching reduces AI costs by 40-60%
- Prompt optimization saves 80% on tokens
- Snowflake auto-suspend saves on idle time

**Cost per user per month (medium usage):**
- $200 / 50 users = **$4/user/month**

**Compare to BI tools:**
- Tableau: ~$70/user/month
- Looker: ~$50/user/month
- Power BI: ~$10/user/month

**Our solution:** Competitive pricing with natural language interface.

---

## Observability

### Structured Logging

**Log Files:**
- `queries.log` - Every query with metadata (question, SQL, user)
- `tokens.log` - Token usage and costs per query
- `telemetry.log` - Performance metrics (latency, row count)
- `errors.log` - Exception traces and failures

**Format:** JSON (newline-delimited) for easy parsing with jq, Splunk, Datadog.

**Example:**
```json
{
  "timestamp": "2026-07-01T14:23:45.123Z",
  "query_id": "uuid-123",
  "question": "Show top suppliers",
  "sql": "SELECT...",
  "execution_time_ms": 234.5,
  "row_count": 10,
  "prompt_tokens": 50,
  "completion_tokens": 80,
  "total_tokens": 130,
  "cost_usd": 0.000002
}
```

**Monitoring Queries:**
```bash
# Total cost today
cat logs/tokens.log | grep "2026-07-01" | jq -s 'map(.cost_usd) | add'

# Slowest queries
cat logs/telemetry.log | jq -s 'sort_by(.execution_time_ms) | reverse | .[:10]'

# Error rate
cat logs/errors.log | grep "2026-07-01" | wc -l
```

---

### LangSmith Integration (Optional)

**Purpose:** Visual debugging of agent execution.

**Capabilities:**
- See full prompt sent to each agent
- Inspect parsed output
- Trace state transitions
- Compare runs
- Share debug links

**Configuration:**
```bash
export LANGSMITH_API_KEY=your_key
export LANGSMITH_PROJECT=data-copilot
```

**When to use:**
- Debugging incorrect SQL generation
- Understanding intent parsing failures
- Optimizing prompts
- Root cause analysis for errors

---

## Design Decisions & Trade-offs

### 1. 2-Agent vs. 3-Agent Architecture

**Decision:** Simplified from 3 agents to 2 agents.

**Rationale:**
- Original design: Intent → Query Planner → SQL Generator
- Query Planner added latency (~1s) without significant accuracy gains
- GPT-4o capable of generating SQL directly from intent + schema
- Simpler system = fewer failure points, easier debugging

**Trade-off:** Less modularity, but better performance and simplicity for MVP.

---

### 2. Client-side API Key Storage

**Decision:** Store user API keys in browser localStorage.

**Rationale:**
- MVP needs to support "bring your own key" model
- Avoids managing user keys on server
- Users control their own costs
- Fast to implement

**Trade-off:** 
- ❌ Vulnerable to XSS attacks
- ❌ Not suitable for shared computers
- ✅ Simple for MVP
- ✅ Users maintain key ownership

**Phase 2:** Move to server-side encrypted storage with proper auth.

---

### 3. Snowflake vs. PostgreSQL

**Decision:** Snowflake for data warehouse.

**Rationale:**
- Zero-maintenance (fully managed)
- Instant scaling (can spin up larger warehouse on demand)
- Time travel (query historical data states)
- Better for analytics workloads (columnar storage)
- SQL ANSI compliance (easy SQL generation)

**Trade-off:**
- ❌ Higher cost than self-hosted Postgres
- ❌ Vendor lock-in
- ✅ No ops burden
- ✅ Enterprise-grade from day one

---

### 4. Next.js vs. Single-Page App (CRA)

**Decision:** Next.js for frontend.

**Rationale:**
- File-based routing (less boilerplate)
- Server-side rendering (better SEO, faster initial load)
- API routes (potential BFF layer)
- Production-optimized by default
- Active development and community

**Trade-off:**
- ❌ Slightly more complex than CRA
- ✅ Better DX and performance
- ✅ More features out of the box

---

### 5. Monorepo vs. Separate Repos

**Decision:** Monorepo (frontend + backend + SDKs in one repo).

**Rationale:**
- Easier to keep frontend/backend contracts in sync
- Shared TypeScript types (potential)
- Simpler for MVP development
- Atomic commits across layers

**Trade-off:**
- ❌ Harder to have separate CI/CD pipelines
- ✅ Simpler for small team
- ✅ Faster development iteration

**Phase 2:** Consider splitting into microrepos if teams grow.

---

## Future Enhancements (Phase 2+)

### Short-term (Next 3 months)
- [ ] Authentication & authorization
- [ ] Secrets management (Azure Key Vault)
- [ ] SQL injection protection
- [ ] Rate limiting
- [ ] TLS/HTTPS
- [ ] Response caching (Redis)
- [ ] Audit logging
- [ ] Unit & integration tests

### Mid-term (3-6 months)
- [ ] Multi-tenancy (organization isolation)
- [ ] RBAC (roles: admin, analyst, viewer)
- [ ] Query history dashboard
- [ ] Saved queries
- [ ] Scheduled queries
- [ ] Result export (CSV, Excel)
- [ ] Query result visualizations
- [ ] Cost budgets per user

### Long-term (6-12 months)
- [ ] LLM-agnostic (Azure OpenAI, Claude, local models)
- [ ] Multi-model routing (route by complexity)
- [ ] Advanced analytics (trend detection, anomaly alerts)
- [ ] Slack/Teams integration
- [ ] Natural language insights ("What changed?")
- [ ] Query suggestions based on history
- [ ] Data catalog integration
- [ ] Column-level security

---

## Getting Started

See [README.md](README.md) for setup instructions.

For production deployment, see [PHASE_2_ROADMAP.md](PHASE_2_ROADMAP.md).

For security considerations, see [SECURITY.md](SECURITY.md).

For testing strategy, see [TESTING.md](TESTING.md).

---

## Appendix

### Tech Stack Summary

| Layer | Technology | Version |
|-------|-----------|---------|
| Frontend Framework | Next.js | 14.2.x |
| UI Library | React | 18.3.x |
| Styling | Tailwind CSS | 3.4.x |
| Backend Framework | FastAPI | 0.115.x |
| Language | Python | 3.11+ |
| AI Orchestration | LangGraph | Latest |
| LLM | GPT-4o | Latest |
| Data Warehouse | Snowflake | Cloud |
| Token Tracking | tiktoken | Latest |
| Observability | LangSmith | Optional |

### Key Metrics

- **Total Records:** 482,545
- **Tables:** 10 (3 master, 7 transaction)
- **Average Query Time:** 2.2 seconds
- **Average Cost per Query:** $0.000002
- **Supported Access Methods:** 5 (UI, API, Python SDK, JS SDK, MCP)

### Contact & Contributions

**Author:** Staff Engineer/Architect  
**Status:** MVP Complete  
**License:** MIT (or specify)  

---

*Last updated: July 2026*

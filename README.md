# Universal Data Copilot

**AI-Powered Natural Language Interface for Enterprise Procurement Data**

*Staff Engineer/Architect Portfolio Project*

---

## 🎯 Overview

Transform natural language questions into SQL queries with AI. Built for procurement analytics, handling 482K+ records with sub-second execution and full cost transparency.

**Tech Stack:** FastAPI • Next.js • GPT-4o • LangGraph • Snowflake • Python • TypeScript

---

## 🚀 Quick Start

```bash
# 1. Install dependencies
cd frontend && npm install && cd ../backend && pip install -r requirements.txt

# 2. Configure environment
cp backend/.env.example backend/.env
# Edit .env with your credentials

# 3. Start system
start_system.bat  # Windows
./start_system.sh # Mac/Linux

# 4. Access
# Web UI: http://localhost:3000
# API Docs: http://localhost:8000/docs
```

---

## 📖 Documentation

**Start here for different audiences:**

| Role | Document | Purpose |
|------|----------|---------|
| **Staff Engineers / Architects** | [ARCHITECTURE.md](ARCHITECTURE.md) | System design, tech stack, trade-offs |
| **Engineering Managers** | [PHASE_2_ROADMAP.md](PHASE_2_ROADMAP.md) | Production roadmap, timeline, budget |
| **Security Engineers** | [SECURITY.md](SECURITY.md) | Vulnerabilities & remediation |
| **QA Engineers** | [TESTING.md](TESTING.md) | Test strategy & coverage |
| **Users / Product Managers** | This README | Features & usage |

---

## ✨ Key Features

- 🤖 Natural language → SQL (GPT-4o powered)
- ⚡ ~2 second end-to-end latency
- 💰 $0.000001 per query (with tracking)
- 🔍 Full telemetry (tokens, cost, confidence)
- 🌐 Multi-access: UI, API, Python SDK, JS SDK, MCP
- 📊 482K records with 99% data quality
- 🎨 Professional orange-themed UI

---

## 🏗️ Architecture Highlight

```
Frontend (Next.js)  ──┐
Python SDK ────────────┼──► FastAPI ──► LangGraph ──► GPT-4o ──► Snowflake
JavaScript SDK ────────┤              (2-Agent Flow)            (482K records)
Claude Desktop (MCP) ──┘
```

**2-Agent AI System:**
1. **Intent Agent:** Extracts structured intent from natural language
2. **SQL Agent:** Generates optimized Snowflake SQL

**See [ARCHITECTURE.md](ARCHITECTURE.md) for detailed technical design.**

---

## 📊 Example Usage

```
USER: "Show top 10 suppliers by spend in APAC region"

SYSTEM:
├─ Intent: {entities: [supplier], region: APAC, limit: 10}
├─ SQL: SELECT supplier_name, SUM(amount) as total_spend
│       FROM supplier_master JOIN purchase_orders
│       WHERE region = 'APAC' GROUP BY supplier_name
│       ORDER BY total_spend DESC LIMIT 10;
├─ Results: 10 rows in 234ms
└─ Cost: $0.000002 | Tokens: 145 | Confidence: 95%
```

---

## 🎨 UI Features

- **Collapsed History View:** Handle 100+ queries efficiently
- **Search & Filter:** Find queries by text or date
- **Expandable Details:** Click to see SQL, results, tokens, cost
- **Telemetry Panel:** Real-time performance metrics
- **Settings:** Configure OpenAI API key
- **Integrations:** View API, SDK, MCP access methods

---

## 🔒 Security Status

⚠️ **Current: MVP (40% production-ready)**

**Known Issues:**
- No authentication (mock only)
- No SQL injection protection
- Credentials in plaintext
- No rate limiting
- HTTP only (no TLS)

**Do not deploy to production.** See [SECURITY.md](SECURITY.md) for remediation plan.

---

## 📈 Performance

| Metric | Current | With Optimization |
|--------|---------|-------------------|
| Latency | ~2.2s | ~0.5s (with cache) |
| Cost | $0.000002/query | 40% savings (cache) |
| Throughput | 5 QPS | 50 QPS (scaled) |

---

## 🛣️ Roadmap

**Phase 1 (MVP - Complete):** Natural language queries, basic UI, telemetry  
**Phase 2 (12-16 weeks):** Authentication, caching, monitoring, production deploy  
**Phase 3 (Future):** Multi-tenancy, LLM-agnostic, advanced features  

**See [PHASE_2_ROADMAP.md](PHASE_2_ROADMAP.md) for detailed timeline and budget.**

---

## 💼 Why This Project?

**Demonstrates:**
- System design & architecture (distributed systems, AI workflows)
- Full-stack engineering (Python, TypeScript, React)
- AI/ML integration (LangChain, GPT-4o)
- Data engineering (Snowflake, SQL optimization)
- Security awareness (threat modeling)
- Technical writing (comprehensive docs)
- Production thinking (observability, scalability)

**Built for:** Staff Engineer / Architect job applications

---

## 📂 Project Structure

```
├── ARCHITECTURE.md          ⭐ Technical deep dive
├── PHASE_2_ROADMAP.md       ⭐ Production plan
├── SECURITY.md              ⭐ Security analysis
├── TESTING.md               Testing strategy
├── backend/
│   ├── app/
│   │   ├── agents/          LangGraph agents
│   │   ├── api/             FastAPI routes
│   │   └── services/        Snowflake, tracking
│   └── logs/                JSON logs
├── frontend/
│   ├── components/          React UI
│   └── lib/                 API client
├── sdk/
│   ├── python/              Python SDK
│   └── javascript/          JS SDK
└── start_system.bat         Launch script
```

---

## 🧪 Testing

```bash
# Backend
cd backend && pytest tests/ --cov

# Frontend
cd frontend && npm test

# E2E
npm run test:e2e
```

**Coverage:** 40% backend, 20% frontend (MVP)  
**Target:** 80% backend, 70% frontend (production)

---

## 📝 API Example

```bash
curl -X POST http://localhost:8000/api/query/ \
  -H "Content-Type: application/json" \
  -H "X-OpenAI-API-Key: sk-proj-..." \
  -d '{"question": "Count suppliers by region"}'
```

**Response:**
```json
{
  "sql": "SELECT region, COUNT(*) FROM supplier_master GROUP BY region",
  "results": [...],
  "total_tokens": 65,
  "cost_usd": 0.000001,
  "execution_time_ms": 156
}
```

---

## 💻 Development

**Add new agent:**
```python
# backend/app/agents/my_agent.py
class MyAgent:
    def process(self, state: AgentState) -> AgentState:
        # Logic here
        return state
```

**Add API endpoint:**
```python
# backend/app/api/my_endpoint.py
@router.post("/my-endpoint")
async def my_endpoint():
    return {"status": "ok"}
```

---

## 🤝 Contact

**Author:** Staff Engineer/Architect  
**Email:** [Your email]  
**LinkedIn:** [Your profile]  
**Portfolio:** This project demonstrates system design, AI/ML, and production engineering skills.

---

## 📄 License

MIT License

---

**⭐ Built as a Staff Engineer/Architect work sample**

*Showcases: Architecture • AI/ML • Full-stack • DevOps • Security • Technical Writing*

*Last Updated: July 2026*

# Universal Data Copilot

**AI-Powered Procurement Analytics - Production-Quality Prototype**

Natural language to SQL conversion with real-time telemetry. Enterprise-grade procurement intelligence system.

---

## 🚀 Quick Start

### Launch System

**Double-click:**
```
start_system.bat
```

**Access:** http://localhost:3000

### Stop System

**Double-click:**
```
stop_system.bat
```

---

## 📦 First Time Setup

### 1. Install Dependencies
```bash
cd frontend
npm install
cd ..
```

### 2. Launch
```
Double-click: start_system.bat
```

---

## ✨ Features

### Production UI
- **Professional dark theme** - No emojis, elegant design
- **Mock authentication** - Google/GitHub OAuth (WIP warnings)
- **3-step onboarding** - Smooth introduction flow
- **Query interface** - Natural language input
- **Real-time telemetry** - Debug panel with execution phases
- **Query history** - Last 10 queries tracked

### AI Backend
- **2-Agent system** - Intent extraction + SQL generation
- **GPT-4o powered** - OpenAI latest model
- **Complex JOINs** - Up to 5-table joins supported
- **Sub-3-second queries** - Fast execution
- **482K+ records** - Realistic procurement data

### Enterprise Database
- **10 tables** - Complete procure-to-pay schema
- **6 business views** - Pre-built analytics
- **100% referential integrity** - All foreign keys valid
- **99% data quality** - Audit verified

---

## 🎯 Sample Queries

### Simple
```
Show top 10 suppliers by region
Count employees by department
```

### With JOINs
```
Total spend by supplier for last quarter
Show suppliers with high rejection rates
```

### Complex Analytics
```
Calculate average payment cycle time by supplier
Find invoices with 3-way match discrepancies
```

---

## 📊 System Architecture

```
Frontend (Next.js)
    ↓ REST API
Backend (FastAPI + LangChain)
    ↓ 2-Agent System
    ├─ Intent Agent (GPT-4o)
    └─ Enhanced SQL Agent (GPT-4o)
    ↓ Snowflake Connector
Database (Snowflake)
    ├─ 10 Tables (482K records)
    └─ 6 Business Views
```

---

## 🔧 Tech Stack

**Frontend:**
- Next.js 14, React 18, TypeScript
- Tailwind CSS, Lucide Icons

**Backend:**
- Python 3.11, FastAPI
- LangChain, OpenAI GPT-4o
- Pydantic

**Database:**
- Snowflake (482K records)
- 10 normalized tables
- 6 business views

---

## 📁 Project Structure

```
├── start_system.bat              # Launch script
├── stop_system.bat               # Stop script
├── run_backend.py                # Backend launcher
├── .env                          # Credentials
│
├── backend/                      # FastAPI application
│   ├── app/agents/              # AI agents
│   ├── app/api/                 # REST endpoints
│   └── app/services/            # Business logic
│
├── frontend/                     # Next.js application
│   ├── app/                     # Pages
│   ├── components/              # React components
│   └── lib/                     # Utilities
│
├── scripts/                      # Database scripts
│   ├── create_enterprise_procurement_db.py
│   └── populate_procurement_data.py
│
├── docs/                         # Documentation
│   ├── 2_AGENT_REFACTOR_COMPLETE.md
│   ├── FRONTEND_GUIDE.md
│   ├── SYSTEM_READY.md
│   └── TESTING_GUIDE.md
│
├── COMPLEX_QUERY_EXAMPLES.md    # 18 test queries
└── ENTERPRISE_SCHEMA_COMPLETE.md # Database schema
```

---

## 🌐 URLs

| Service | URL | Description |
|---------|-----|-------------|
| **Frontend** | http://localhost:3000 | Main UI |
| **Backend** | http://localhost:8000 | API server |
| **API Docs** | http://localhost:8000/docs | Swagger UI |

---

## 🧪 Testing

### Quick Test
1. Open http://localhost:3000
2. Click "Skip authentication"
3. Click through onboarding
4. Try: "Show top 10 suppliers by region"
5. Verify: 4 rows returned (regions)

### Full Test
- Run all 18 queries from `COMPLEX_QUERY_EXAMPLES.md`
- Check telemetry panel for execution details
- Verify SQL generation is correct

---

## 🛠️ Troubleshooting

### Port Already in Use
```bash
# Run stop script
stop_system.bat

# Wait 5 seconds
# Run start script
start_system.bat
```

### Backend Won't Start
```bash
# Check Python version
python --version  # Need 3.11+

# Check .env file
dir .env  # Must exist with credentials
```

### Frontend Won't Start
```bash
# Check Node version
node --version  # Need 18+

# Reinstall dependencies
cd frontend
rmdir /s /q node_modules
npm install
```

---

## 📚 Documentation

- **docs/SYSTEM_READY.md** - Complete system overview
- **docs/FRONTEND_GUIDE.md** - UI features and testing
- **docs/TESTING_GUIDE.md** - Test scenarios
- **docs/2_AGENT_REFACTOR_COMPLETE.md** - Architecture details
- **COMPLEX_QUERY_EXAMPLES.md** - 18 sample queries
- **ENTERPRISE_SCHEMA_COMPLETE.md** - Database schema

---

## 📈 Performance

- **Total Query Time**: 1-3 seconds
- **Intent Extraction**: ~300ms
- **SQL Generation**: ~200ms
- **Database Execution**: 500-2000ms
- **UI Response**: <500ms

---

## 🎨 UI Features

### Implemented
- ✅ Login page (mock OAuth)
- ✅ 3-step onboarding
- ✅ Main dashboard
- ✅ Query interface
- ✅ Telemetry panel
- ✅ Query history
- ✅ Dark theme

### Work in Progress
- ⏳ Google OAuth (proper warning)
- ⏳ GitHub OAuth (proper warning)
- ⏳ Analytics dashboard
- ⏳ Settings panel

---

## 💾 Database

### Master Tables
- supplier_master (10K)
- employee_master (5K)
- item_master (100K)

### Transaction Tables
- contracts (1K)
- requisitions (8K)
- purchase_orders (50K)
- purchase_order_lines (250K)
- goods_receipts (51K)
- invoices (5.7K)
- payments (2.4K)

### Business Views
- v_supplier_spend_summary
- v_open_po_dashboard
- v_invoice_aging
- v_contract_utilization
- v_goods_receipt_quality
- v_buyer_performance

---

## 🔐 Requirements

- **Python**: 3.11+
- **Node.js**: 18+
- **Snowflake**: Active account
- **OpenAI**: Valid API key
- **Ports**: 3000, 8000 available

---

## 📝 Version

**1.0.0-beta** (2026-07-01)

---

## 🎓 Support

For issues:
1. Check terminal logs for errors
2. Review documentation in `docs/`
3. Verify `.env` has correct credentials
4. Try `stop_system.bat` then `start_system.bat`

---

**Built with Python, FastAPI, LangChain, GPT-4o, Snowflake, Next.js, React, TypeScript**

**Status: Production-Quality Prototype Complete** ✅

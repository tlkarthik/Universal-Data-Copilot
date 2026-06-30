# Universal Enterprise Data Copilot

AI-powered natural language to SQL conversion for enterprise data analytics.

## 🚀 Quick Start

### Prerequisites
- Docker Desktop
- Python 3.11+
- Node.js 20+
- Snowflake account
- OpenAI API key

### 1. Environment Setup

```bash
# Environment variables already configured in .env
# Verify Snowflake and OpenAI credentials
```

### 2. Generate Sample Data

```bash
# Install Python dependencies
cd backend
pip install -r requirements.txt

# Generate development dataset (10K suppliers, 100K items)
cd ..
python scripts/generate_procurement_data.py --env dev
```

### 3. Start Services

```bash
# Start all services with Docker Compose
docker-compose up --build

# Or run backend locally
cd backend
uvicorn app.main:app --reload
```

### 4. Access Applications

- **Frontend**: http://localhost:3000 (Coming soon)
- **Backend API**: http://localhost:8000
- **API Docs**: http://localhost:8000/docs
- **Health Check**: http://localhost:8000/health

## 📁 Project Structure

```
universal-data-copilot/
├── backend/               # FastAPI + LangGraph backend
│   ├── app/
│   │   ├── agents/       # LangGraph AI agents
│   │   ├── api/          # FastAPI routes
│   │   ├── models/       # Pydantic schemas
│   │   ├── services/     # Snowflake, metadata
│   │   └── core/         # Configuration
│   └── tests/            # Backend tests
├── frontend/             # Next.js + React (in progress)
├── scripts/             # Data generation scripts
└── docs/                # Documentation & PRD
```

## 🛠️ Development Status

### ✅ Completed (Phase 1A)
- [x] Project structure & configuration
- [x] Docker Compose setup
- [x] Snowflake connection service
- [x] FastAPI backend foundation
- [x] Environment configuration
- [x] Data generation script
- [x] Health check endpoints

### 🚧 In Progress (Phase 1B)
- [ ] LangGraph 3-agent system
- [ ] Query API endpoints
- [ ] Frontend React UI
- [ ] Benchmark query testing

## 🧪 Testing Snowflake Connection

```bash
# Run backend locally
cd backend
pip install -r requirements.txt
uvicorn app.main:app --reload

# Check health endpoint
curl http://localhost:8000/health
```

## 📊 Tech Stack

- **Backend**: Python 3.11, FastAPI, LangGraph
- **Frontend**: Next.js 14, React 18, TypeScript, Tailwind CSS
- **AI**: OpenAI GPT-4o, LangChain
- **Databases**: Snowflake (data), PostgreSQL (metadata)
- **DevOps**: Docker, Docker Compose

## 📖 Documentation

- [PRD](docs/PRD.pdf) - Product Requirements Document

## 🔒 Security Note

⚠️ Never commit `.env` file with real credentials to git!

## License

MIT

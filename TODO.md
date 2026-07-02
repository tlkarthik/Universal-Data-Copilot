# TODO - Priority Action Items

**Universal Data Copilot - Implementation Roadmap**

Last Updated: 2026-07-02

---

## 🎯 Your Priority List

### 1. Search Term Extraction Improvements

**Current Limitations:** (see `SEARCH_TERMS_EXTRACTION.md`)
- No stemming: "order" vs "orders" treated as different
- No synonym expansion in search terms
- Simple tokenization (splits on spaces only)
- No semantic understanding

**Action Items:**

#### 1.1 Add Stemming
**Priority:** High  
**Effort:** 2 hours  
**File:** `backend/app/services/retrieval.py`

```python
# Add to requirements.txt
nltk==3.8.1

# Update _extract_search_terms():
from nltk.stem import PorterStemmer

stemmer = PorterStemmer()

def _extract_search_terms(self, question, intent):
    terms = set()
    
    # ... existing code ...
    
    # Apply stemming
    stemmed_terms = {stemmer.stem(term) for term in terms}
    return stemmed_terms

# Result:
# "orders" → "order"
# "suppliers" → "suppli"
# "spending" → "spend"
```

**Benefits:**
- Better recall (finds more relevant tables)
- Handles plural/singular automatically
- Improves matching accuracy

---

#### 1.2 Add Synonym Expansion
**Priority:** Medium  
**Effort:** 4 hours  
**File:** `backend/app/services/retrieval.py`

```python
# Add synonym mapping
SYNONYM_MAP = {
    "vendor": ["supplier", "provider"],
    "cost": ["amount", "price", "spend"],
    "po": ["purchase order"],
    "qty": ["quantity"],
    "emp": ["employee", "staff"]
}

def _expand_synonyms(self, terms):
    expanded = set(terms)
    for term in terms:
        if term in SYNONYM_MAP:
            expanded.update(SYNONYM_MAP[term])
    return expanded
```

**Benefits:**
- User can say "vendor" → finds SUPPLIER_MASTER
- "cost" → finds AMOUNT columns
- Better user experience

---

#### 1.3 Add Bigram/Trigram Support
**Priority:** Low  
**Effort:** 3 hours  

```python
# Keep multi-word concepts together
# "purchase order" → single term (not "purchase" + "order")
# "line item" → single term

def _extract_ngrams(self, question):
    # Extract 2-word and 3-word phrases
    words = question.lower().split()
    bigrams = [f"{words[i]}_{words[i+1]}" for i in range(len(words)-1)]
    trigrams = [f"{words[i]}_{words[i+1]}_{words[i+2]}" for i in range(len(words)-2)]
    return bigrams + trigrams
```

**Benefits:**
- Better matching for multi-word table names
- "purchase order" matches PURCHASE_ORDERS better

---

### 2. Onboarding Pipeline (Auto-Enrichment)

**Current:** User must manually run enrichment  
**Goal:** Auto-enrich when Snowflake credentials entered

**Action Items:**

#### 2.1 Frontend Auto-Trigger
**Priority:** High  
**Effort:** 4 hours  
**Files:** `frontend/components/OnboardingFlow.tsx`, `frontend/lib/api.ts`

```typescript
// After Snowflake credentials validated:
async function triggerEnrichment() {
  const response = await fetch('http://localhost:8000/api/enrichment/run', {
    method: 'POST',
    headers: {'Content-Type': 'application/json'},
    body: JSON.stringify({mode: 'full', clear_existing: true})
  });
  
  // Show progress bar
  // Poll /api/enrichment/stats for progress
}
```

**UI Flow:**
1. User enters Snowflake credentials
2. System validates connection
3. **NEW:** Auto-starts enrichment
4. Shows progress: "Enriching 10 tables... 3/10 done"
5. Completes onboarding when done

---

#### 2.2 Progress Tracking
**Priority:** High  
**Effort:** 3 hours  
**File:** `backend/app/services/enrichment.py`

```python
# Add progress tracking
class EnrichmentService:
    def __init__(self):
        self.progress = {
            'current_table': None,
            'tables_done': 0,
            'tables_total': 0,
            'columns_done': 0
        }
    
    # Store progress in Redis or SQLite
    # Frontend polls: GET /api/enrichment/progress
```

---

#### 2.3 Incremental Enrichment
**Priority:** Medium  
**Effort:** 6 hours  

**Current:** Re-enriches all 10 tables every time  
**Goal:** Only enrich new/changed tables

```python
# Detect schema changes
def get_new_tables():
    # Query Snowflake for tables
    # Compare with metadata.db
    # Return only new ones
    
def get_modified_columns():
    # Check if column count changed
    # Check if data types changed
    # Return only modified
```

**Benefits:**
- Faster updates (seconds vs minutes)
- Lower cost (fewer GPT-4o calls)
- Scales to 100+ tables

---

### 3. Observability Integration

**Current:** Console logging only  
**Goal:** LangFuse/LangSmith integration

#### 3.1 LangSmith Integration
**Priority:** High  
**Effort:** 4 hours  
**File:** `backend/app/services/langsmith.py`

**Status:** Already configured but not instrumented!

**TODO:**
```python
# backend/app/agents/intent.py
from langsmith import traceable

@traceable(name="intent_extraction")
def extract_intent(self, state):
    # Existing code
    # LangSmith will auto-track tokens, latency, prompts
```

**Setup:**
1. Get LangSmith API key: https://smith.langchain.com/
2. Add to `.env`:
   ```
   LANGCHAIN_TRACING_V2=true
   LANGCHAIN_API_KEY=ls_...
   LANGCHAIN_PROJECT=data-copilot
   ```
3. Add `@traceable` decorator to all LLM calls
4. View traces at: https://smith.langchain.com/

---

#### 3.2 LangFuse Integration
**Priority:** Medium  
**Effort:** 5 hours  
**File:** `backend/app/services/langfuse_service.py`

**Status:** Config exists but not connected

**TODO:**
```python
from langfuse import Langfuse

langfuse = Langfuse(
    public_key=settings.langfuse_public_key,
    secret_key=settings.langfuse_secret_key
)

# Wrap all queries
trace = langfuse.trace(name="query")
trace.span(name="intent_extraction", input={...}, output={...})
```

**Dashboard will show:**
- Cost per query
- Latency breakdown
- Token usage trends
- Error rates

---

#### 3.3 Structured Logging
**Priority:** Medium  
**Effort:** 3 hours  

**Replace console logging with structured JSON:**

```python
import structlog

logger = structlog.get_logger()

logger.info("query_started", 
    query_id="123",
    question="Show suppliers",
    user_id="user@example.com"
)

# Benefits:
# - Easy to parse
# - Easy to search
# - Integrates with log aggregators (ELK, Datadog)
```

---

### 4. Security Hardening

**Current:** MVP security (40% production-ready)  
**Goal:** Production-grade security

See [SECURITY.md](SECURITY.md) for full analysis.

#### 4.1 Authentication
**Priority:** CRITICAL  
**Effort:** 8 hours  

**TODO:**
```python
# backend/app/core/auth.py
from fastapi import Depends, HTTPException
from fastapi.security import HTTPBearer

security = HTTPBearer()

async def get_current_user(token: str = Depends(security)):
    # Verify JWT token
    # Return user object
    
# Apply to all endpoints
@router.post("/api/query/", dependencies=[Depends(get_current_user)])
```

**Steps:**
1. Add `python-jose[cryptography]` to requirements
2. Create user registration/login endpoints
3. Generate JWT tokens
4. Protect all API endpoints
5. Add user context to queries

---

#### 4.2 SQL Injection Protection
**Priority:** CRITICAL  
**Effort:** 4 hours  

**Current:** Validation prevents most, but not bulletproof

**TODO:**
```python
# Use parameterized queries
# Never string concat user input into SQL

# Add SQL parser validation
from sqlparse import parse, tokens

def validate_sql_safety(sql):
    parsed = parse(sql)[0]
    
    # Check for dangerous patterns
    dangerous = ['UNION', 'DROP', 'DELETE', 'INSERT', 'UPDATE', 'EXEC']
    for token in parsed.flatten():
        if token.value.upper() in dangerous:
            raise SecurityError(f"Dangerous SQL: {token.value}")
```

---

#### 4.3 Rate Limiting
**Priority:** HIGH  
**Effort:** 3 hours  

```python
# Add slowapi
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

@app.post("/api/query/")
@limiter.limit("10/minute")  # 10 queries per minute per IP
async def query_data():
    ...
```

---

#### 4.4 Secrets Management
**Priority:** HIGH  
**Effort:** 2 hours  

**Current:** .env file (plaintext)  
**TODO:** Use secrets manager

```python
# For production: AWS Secrets Manager / Azure Key Vault
import boto3

def get_secret(secret_name):
    client = boto3.client('secretsmanager')
    response = client.get_secret_value(SecretId=secret_name)
    return json.loads(response['SecretString'])

# OR use environment variables only (12-factor app)
# No .env in production
```

---

### 5. Server Deployment (Public Access)

**Current:** Runs on localhost only  
**Goal:** Deploy to server with HTTPS

#### 5.1 Dockerization
**Priority:** HIGH  
**Effort:** 4 hours  

**TODO:** Create production Dockerfiles

```dockerfile
# backend/Dockerfile
FROM python:3.13-slim

WORKDIR /app
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY app/ ./app/
COPY metadata.db ./

EXPOSE 8000
CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

```dockerfile
# frontend/Dockerfile
FROM node:18-alpine

WORKDIR /app
COPY package*.json ./
RUN npm ci --production

COPY . .
RUN npm run build

EXPOSE 3000
CMD ["npm", "start"]
```

```yaml
# docker-compose.yml
version: '3.8'
services:
  backend:
    build: ./backend
    ports: ["8000:8000"]
    environment:
      - SNOWFLAKE_ACCOUNT=${SNOWFLAKE_ACCOUNT}
      - OPENAI_API_KEY=${OPENAI_API_KEY}
  
  frontend:
    build: ./frontend
    ports: ["3000:3000"]
    depends_on: [backend]
```

---

#### 5.2 Cloud Deployment
**Priority:** HIGH  
**Effort:** 1 day  

**Options:**

**Option A: AWS**
```bash
# 1. EC2 instance
# 2. Application Load Balancer
# 3. Route53 for DNS
# 4. ACM for SSL certificate
# 5. CloudWatch for logs

# Deploy:
docker-compose up -d
```

**Option B: GCP**
```bash
# 1. Cloud Run (serverless containers)
# 2. Cloud Load Balancing
# 3. Cloud DNS
# 4. Managed SSL

# Deploy:
gcloud run deploy data-copilot --source .
```

**Option C: Azure**
```bash
# 1. App Service
# 2. Application Gateway
# 3. Azure DNS
# 4. Key Vault for secrets
```

**Recommendation:** **Cloud Run (GCP)** - Easiest, auto-scales, pay-per-use

---

#### 5.3 CI/CD Pipeline
**Priority:** MEDIUM  
**Effort:** 4 hours  

```yaml
# .github/workflows/deploy.yml
name: Deploy

on:
  push:
    branches: [main]

jobs:
  deploy:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      
      - name: Build Docker images
        run: docker-compose build
      
      - name: Run tests
        run: |
          cd backend
          pytest tests/
      
      - name: Deploy to Cloud Run
        run: |
          gcloud run deploy ...
```

---

#### 5.4 Domain & HTTPS
**Priority:** HIGH  
**Effort:** 2 hours  

**TODO:**
1. Register domain: `datacopilot.yourcompany.com`
2. Point DNS to load balancer
3. Get SSL certificate (Let's Encrypt or cloud provider)
4. Configure HTTPS redirect

**Result:**
- https://datacopilot.yourcompany.com
- Secure WebSocket connections
- Trusted by browsers

---

#### 5.5 Monitoring & Alerts
**Priority:** MEDIUM  
**Effort:** 4 hours  

**Setup:**
- **Uptime monitoring:** UptimeRobot or Pingdom
- **Error tracking:** Sentry
- **Performance:** Prometheus + Grafana
- **Logs:** CloudWatch / Stackdriver

**Alerts:**
- API downtime
- Error rate > 5%
- Latency > 10s
- Cost > $100/day

---

## 📋 Quick Reference

### Effort Estimates

| Task | Effort | Priority |
|------|--------|----------|
| 1.1 Stemming | 2h | HIGH |
| 1.2 Synonyms | 4h | MEDIUM |
| 1.3 N-grams | 3h | LOW |
| 2.1 Auto-trigger | 4h | HIGH |
| 2.2 Progress | 3h | HIGH |
| 2.3 Incremental | 6h | MEDIUM |
| 3.1 LangSmith | 4h | HIGH |
| 3.2 LangFuse | 5h | MEDIUM |
| 3.3 Structured logs | 3h | MEDIUM |
| 4.1 Auth | 8h | CRITICAL |
| 4.2 SQL injection | 4h | CRITICAL |
| 4.3 Rate limiting | 3h | HIGH |
| 4.4 Secrets | 2h | HIGH |
| 5.1 Docker | 4h | HIGH |
| 5.2 Cloud deploy | 8h | HIGH |
| 5.3 CI/CD | 4h | MEDIUM |
| 5.4 HTTPS | 2h | HIGH |
| 5.5 Monitoring | 4h | MEDIUM |

**Total Effort:** ~73 hours (~2-3 weeks for 1 engineer)

---

### Priority Order

**Week 1 (CRITICAL):**
1. Security: Auth (8h)
2. Security: SQL injection (4h)
3. Security: Rate limiting (3h)
4. Onboarding: Auto-trigger (4h)
5. Observability: LangSmith (4h)

**Week 2 (HIGH):**
1. Search: Stemming (2h)
2. Onboarding: Progress (3h)
3. Deployment: Docker (4h)
4. Deployment: Cloud (8h)
5. Deployment: HTTPS (2h)

**Week 3 (MEDIUM):**
1. Search: Synonyms (4h)
2. Onboarding: Incremental (6h)
3. Observability: LangFuse (5h)
4. Observability: Structured logs (3h)
5. Deployment: CI/CD + Monitoring (8h)

---

## 🎯 Success Metrics

**After these TODOs:**
- ✅ Production-ready security
- ✅ Public HTTPS access
- ✅ Auto-enrichment on setup
- ✅ Better search accuracy
- ✅ Full observability
- ✅ Scalable deployment
- ✅ Cost tracking
- ✅ Error monitoring

---

## 📝 Notes

- All estimates assume 1 experienced engineer
- Security items are BLOCKERS for public deployment
- Auto-enrichment improves UX significantly
- Observability is essential for debugging
- Start with Docker, then cloud deployment
- Test each change in staging environment

---

**Questions? See:**
- [docs/DEPLOYMENT.md](docs/DEPLOYMENT.md) - Deployment details
- [SECURITY.md](SECURITY.md) - Security specifics
- [docs/ROADMAP.md](docs/ROADMAP.md) - Long-term features

---

*This is your implementation checklist. Check off items as you complete them!*

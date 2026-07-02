# Phase 2: Production Readiness Roadmap

**Document Owner:** Staff Engineer/Architect  
**Last Updated:** July 2026  
**Status:** Planning Phase  
**Estimated Timeline:** 12-16 weeks

---

## Executive Summary

This document outlines the path from current MVP to production-ready system. The roadmap is divided into 4 phases over 12-16 weeks, prioritizing security, reliability, and scalability.

**Critical Path:** Security foundations must be completed before any production deployment.

---

## Current State Assessment

### What Works (MVP)
✅ 2-agent AI system generates accurate SQL  
✅ Sub-second Snowflake query execution  
✅ Structured logging and telemetry  
✅ Multi-access patterns (UI, API, SDKs, MCP)  
✅ Token cost tracking  
✅ 482K records with 99% data quality  

### What's Missing (Blockers)
❌ No authentication/authorization  
❌ Credentials in plaintext  
❌ No SQL validation (injection risk)  
❌ No rate limiting  
❌ HTTP only (no TLS)  
❌ No deployment automation  
❌ No monitoring/alerting  
❌ No test coverage  

**Production Readiness:** 40%

---

## Phase 1: Security Foundations (Weeks 1-4)

**Goal:** Eliminate critical security vulnerabilities.

### Week 1-2: Authentication & Authorization

**Tasks:**
- [ ] Implement OAuth2 + JWT authentication
- [ ] Add user management (database table)
- [ ] Create login/logout flows
- [ ] Session management with refresh tokens
- [ ] RBAC framework (roles: admin, analyst, viewer)

**Deliverables:**
```python
# backend/app/core/auth.py
from fastapi import Depends, HTTPException
from fastapi.security import OAuth2PasswordBearer

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="token")

async def get_current_user(token: str = Depends(oauth2_scheme)):
    # Verify JWT, extract user
    return user

# Usage in endpoints
@router.post("/api/query/")
async def query_data(
    request: QueryRequest,
    current_user: User = Depends(get_current_user)
):
    # User is authenticated
    ...
```

**Testing:**
- Unit tests for JWT generation/validation
- Integration tests for login flow
- Load test for token verification overhead

---

### Week 2-3: Secrets Management

**Tasks:**
- [ ] Migrate to Azure Key Vault (or AWS Secrets Manager)
- [ ] Rotate all exposed credentials
- [ ] Remove .env file from git history
- [ ] Add secrets injection in deployment pipeline
- [ ] Document secret rotation procedures

**Implementation:**
```python
# backend/app/core/secrets.py
from azure.keyvault.secrets import SecretClient
from azure.identity import DefaultAzureCredential

credential = DefaultAzureCredential()
client = SecretClient(vault_url="https://my-vault.vault.azure.net/", credential=credential)

def get_secret(name: str) -> str:
    return client.get_secret(name).value

# Usage
SNOWFLAKE_PASSWORD = get_secret("snowflake-password")
OPENAI_API_KEY = get_secret("openai-api-key")
```

**Security Checklist:**
- [ ] No secrets in code
- [ ] No secrets in environment variables
- [ ] Secrets fetched at runtime
- [ ] Audit trail for secret access
- [ ] Principle of least privilege (service account)

---

### Week 3-4: SQL Injection Protection

**Tasks:**
- [ ] Implement SQL validation before execution
- [ ] Whitelist allowed tables
- [ ] Create read-only Snowflake user
- [ ] Add query sanitization
- [ ] Test with OWASP SQL injection payloads

**Implementation:**
```python
# backend/app/services/sql_validator.py
ALLOWED_TABLES = {
    "supplier_master", "employee_master", "item_master",
    "contracts", "requisitions", "purchase_orders",
    "invoice_headers", "invoice_items", "payments"
}

def validate_sql(sql: str) -> tuple[bool, str]:
    # 1. Parse SQL (sqlparse library)
    # 2. Extract table names
    # 3. Check against whitelist
    # 4. Reject INSERT/UPDATE/DELETE/DROP/CREATE
    # 5. Ensure SELECT only
    
    if not is_select_only(sql):
        return False, "Only SELECT queries allowed"
    
    tables = extract_tables(sql)
    invalid = tables - ALLOWED_TABLES
    if invalid:
        return False, f"Invalid tables: {invalid}"
    
    return True, "OK"
```

**Testing:**
- [ ] Attempt SQL injection via natural language
- [ ] Try accessing non-whitelisted tables
- [ ] Attempt DML operations (INSERT, UPDATE, DELETE)
- [ ] Fuzz test with random inputs

---

### Week 4: TLS & Network Security

**Tasks:**
- [ ] Configure TLS certificates (Let's Encrypt)
- [ ] Set up nginx reverse proxy
- [ ] Configure HTTPS redirects
- [ ] Update CORS policy (restrictive)
- [ ] Add security headers (HSTS, CSP, etc.)

**nginx Configuration:**
```nginx
server {
    listen 443 ssl http2;
    server_name data-copilot.example.com;

    ssl_certificate /etc/letsencrypt/live/data-copilot.example.com/fullchain.pem;
    ssl_certificate_key /etc/letsencrypt/live/data-copilot.example.com/privkey.pem;

    # Security headers
    add_header Strict-Transport-Security "max-age=31536000; includeSubDomains" always;
    add_header X-Content-Type-Options "nosniff" always;
    add_header X-Frame-Options "DENY" always;
    add_header Content-Security-Policy "default-src 'self'" always;

    # Frontend
    location / {
        root /var/www/frontend/build;
        try_files $uri $uri/ /index.html;
    }

    # Backend API
    location /api {
        proxy_pass http://localhost:8000;
        proxy_set_header X-Real-IP $remote_addr;
        proxy_set_header X-Forwarded-For $proxy_add_x_forwarded_for;
        proxy_set_header X-Forwarded-Proto $scheme;
    }
}
```

---

## Phase 2: Production Infrastructure (Weeks 5-8)

**Goal:** Deploy to cloud with reliability and observability.

### Week 5-6: Containerization & Orchestration

**Tasks:**
- [ ] Create Dockerfiles (frontend, backend)
- [ ] Docker Compose for local development
- [ ] Kubernetes manifests (or Terraform for ECS)
- [ ] Set up container registry
- [ ] Configure health checks

**Dockerfile (Backend):**
```dockerfile
FROM python:3.11-slim

WORKDIR /app

COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt

COPY backend/app ./app

EXPOSE 8000

CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
```

**Kubernetes Deployment:**
```yaml
apiVersion: apps/v1
kind: Deployment
metadata:
  name: data-copilot-backend
spec:
  replicas: 3
  selector:
    matchLabels:
      app: data-copilot-backend
  template:
    metadata:
      labels:
        app: data-copilot-backend
    spec:
      containers:
      - name: backend
        image: myregistry/data-copilot-backend:latest
        ports:
        - containerPort: 8000
        env:
        - name: SNOWFLAKE_ACCOUNT
          valueFrom:
            secretKeyRef:
              name: snowflake-creds
              key: account
        livenessProbe:
          httpGet:
            path: /health
            port: 8000
          initialDelaySeconds: 10
          periodSeconds: 30
        resources:
          requests:
            memory: "512Mi"
            cpu: "500m"
          limits:
            memory: "1Gi"
            cpu: "1000m"
```

---

### Week 6-7: Monitoring & Alerting

**Tasks:**
- [ ] Set up Prometheus for metrics
- [ ] Configure Grafana dashboards
- [ ] Add application metrics (query rate, latency, errors)
- [ ] Set up alerting rules
- [ ] Integrate with PagerDuty/Opsgenie

**Metrics to Track:**
- Request rate (queries/second)
- Latency (p50, p95, p99)
- Error rate (5xx responses)
- Token usage (tokens/minute)
- Cost (USD/hour)
- Snowflake query latency
- AI API response time

**Alert Rules:**
```yaml
groups:
- name: data-copilot
  rules:
  - alert: HighErrorRate
    expr: rate(http_requests_total{status=~"5.."}[5m]) > 0.05
    for: 5m
    annotations:
      summary: "High error rate: {{ $value }}"
  
  - alert: HighLatency
    expr: histogram_quantile(0.95, http_request_duration_seconds_bucket) > 5
    for: 5m
    annotations:
      summary: "P95 latency > 5s"
  
  - alert: HighCost
    expr: rate(ai_cost_usd_total[1h]) * 3600 > 10
    for: 10m
    annotations:
      summary: "AI costs > $10/hour"
```

**Grafana Dashboard:**
- Query volume over time
- Latency distribution (heatmap)
- Error rate by endpoint
- Token usage by user
- Cost breakdown (AI vs. Snowflake)

---

### Week 7-8: CI/CD Pipeline

**Tasks:**
- [ ] GitHub Actions workflow (or GitLab CI)
- [ ] Automated testing (unit, integration, e2e)
- [ ] Security scanning (Snyk, Trivy)
- [ ] Docker image building
- [ ] Deployment automation
- [ ] Rollback procedures

**GitHub Actions Workflow:**
```yaml
name: CI/CD

on:
  push:
    branches: [main]
  pull_request:
    branches: [main]

jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Set up Python
        uses: actions/setup-python@v4
        with:
          python-version: '3.11'
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: pytest backend/tests/ --cov
      - name: Security scan
        run: bandit -r backend/app/

  build:
    needs: test
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v3
      - name: Build Docker image
        run: docker build -t data-copilot-backend:${{ github.sha }} .
      - name: Push to registry
        run: docker push myregistry/data-copilot-backend:${{ github.sha }}

  deploy:
    needs: build
    runs-on: ubuntu-latest
    if: github.ref == 'refs/heads/main'
    steps:
      - name: Deploy to Kubernetes
        run: kubectl set image deployment/data-copilot-backend backend=myregistry/data-copilot-backend:${{ github.sha }}
```

---

## Phase 3: Scale & Optimize (Weeks 9-12)

**Goal:** Handle production load efficiently.

### Week 9-10: Caching Layer

**Tasks:**
- [ ] Set up Redis cluster
- [ ] Implement response caching
- [ ] Add cache invalidation logic
- [ ] Cache TTL strategy
- [ ] Monitor cache hit rate

**Implementation:**
```python
# backend/app/services/cache.py
import redis
import hashlib
import json

redis_client = redis.Redis(host='redis', port=6379, decode_responses=True)

def cache_key(question: str, user_id: str) -> str:
    return hashlib.sha256(f"{question}:{user_id}".encode()).hexdigest()

async def get_cached_response(question: str, user_id: str) -> Optional[dict]:
    key = cache_key(question, user_id)
    cached = redis_client.get(key)
    if cached:
        return json.loads(cached)
    return None

async def cache_response(question: str, user_id: str, response: dict, ttl: int = 3600):
    key = cache_key(question, user_id)
    redis_client.setex(key, ttl, json.dumps(response))
```

**Expected Impact:**
- 40-60% cache hit rate
- Latency: 2.2s → 50ms (for cache hits)
- Cost reduction: 40-60% on AI API calls

---

### Week 10-11: Rate Limiting & Throttling

**Tasks:**
- [ ] Implement per-user rate limits
- [ ] Add per-IP rate limits (DDoS protection)
- [ ] Tiered limits (free vs. paid users)
- [ ] Queue system for burst handling
- [ ] Monitor rate limit violations

**Implementation:**
```python
# backend/app/middleware/rate_limit.py
from slowapi import Limiter
from slowapi.util import get_remote_address

limiter = Limiter(key_func=get_remote_address)

# Apply to endpoints
@router.post("/api/query/")
@limiter.limit("60/minute")  # 60 queries per minute
async def query_data(request: Request, ...):
    ...
```

**Rate Limit Tiers:**
- **Free:** 60 queries/hour
- **Basic:** 300 queries/hour
- **Pro:** 1,000 queries/hour
- **Enterprise:** Unlimited (with contract)

---

### Week 11-12: Performance Optimization

**Tasks:**
- [ ] Connection pooling (Snowflake)
- [ ] Async queue for long-running queries (Celery)
- [ ] Prompt optimization (reduce tokens)
- [ ] Database query optimization
- [ ] Frontend code splitting & lazy loading

**Connection Pooling:**
```python
# backend/app/services/snowflake_pool.py
from snowflake.connector.pooling import SnowflakeConnectionPool

pool = SnowflakeConnectionPool(
    user=settings.snowflake_user,
    password=settings.snowflake_password,
    account=settings.snowflake_account,
    warehouse=settings.snowflake_warehouse,
    database=settings.snowflake_database,
    schema=settings.snowflake_schema,
    pool_size=10,
    pool_timeout=30
)

def execute_query(sql: str):
    conn = pool.getconn()
    try:
        cursor = conn.cursor()
        cursor.execute(sql)
        results = cursor.fetchall()
        return results
    finally:
        pool.putconn(conn)
```

---

## Phase 4: Enterprise Features (Weeks 13-16)

**Goal:** Multi-tenancy, advanced features, compliance.

### Week 13-14: Multi-Tenancy

**Tasks:**
- [ ] Organization model (tenant isolation)
- [ ] Row-level security in Snowflake
- [ ] Per-org data access controls
- [ ] Billing by organization
- [ ] Admin dashboard per org

**Data Model:**
```sql
-- Add organization context
CREATE TABLE organizations (
    org_id VARCHAR PRIMARY KEY,
    org_name VARCHAR,
    created_at TIMESTAMP,
    subscription_tier VARCHAR  -- free, basic, pro, enterprise
);

CREATE TABLE users (
    user_id VARCHAR PRIMARY KEY,
    org_id VARCHAR REFERENCES organizations(org_id),
    email VARCHAR,
    role VARCHAR  -- admin, analyst, viewer
);

-- Row-level security policy
CREATE ROW ACCESS POLICY org_access AS (org_id VARCHAR) RETURNS BOOLEAN ->
    CURRENT_USER_ORG() = org_id;

ALTER TABLE supplier_master ADD ROW ACCESS POLICY org_access ON (org_id);
```

---

### Week 14-15: Advanced Features

**Tasks:**
- [ ] Saved queries
- [ ] Scheduled queries (run daily/weekly)
- [ ] Query folders/organization
- [ ] Query sharing (within org)
- [ ] Export to CSV/Excel
- [ ] Email alerts on query completion

**Implementation:**
```python
# Saved queries
class SavedQuery(BaseModel):
    query_id: str
    user_id: str
    name: str
    question: str
    sql: str
    schedule: Optional[str]  # cron expression
    notify_email: bool

# Scheduled execution (Celery task)
@celery.task
def run_scheduled_query(query_id: str):
    query = get_saved_query(query_id)
    result = execute_query(query.sql)
    if query.notify_email:
        send_email(query.user_id, result)
```

---

### Week 15-16: Compliance & Audit

**Tasks:**
- [ ] GDPR compliance (data export, deletion)
- [ ] SOC2 compliance (audit logs, access controls)
- [ ] Audit trail (who queried what, when)
- [ ] Data retention policies
- [ ] Privacy policy and terms of service

**Audit Logging:**
```python
# backend/app/services/audit.py
def log_query_execution(
    user_id: str,
    org_id: str,
    question: str,
    sql: str,
    results: list,
    timestamp: datetime
):
    audit_log.insert({
        "user_id": user_id,
        "org_id": org_id,
        "action": "QUERY_EXECUTION",
        "question": question,
        "sql": sql,
        "row_count": len(results),
        "timestamp": timestamp,
        "ip_address": get_client_ip()
    })
```

---

## Testing Strategy

See [TESTING.md](TESTING.md) for detailed testing plan.

**Summary:**
- Unit tests (80% coverage target)
- Integration tests (API contracts)
- E2E tests (Playwright/Cypress)
- Load tests (Locust, 1000 concurrent users)
- Security tests (OWASP ZAP)
- Penetration testing (external firm)

---

## Deployment Checklist

Before going live:

### Security
- [ ] Authentication enabled
- [ ] Secrets in vault (not code)
- [ ] SQL validation active
- [ ] Rate limiting configured
- [ ] TLS enabled
- [ ] Security headers set
- [ ] Penetration test passed

### Infrastructure
- [ ] Deployed to production environment
- [ ] Load balancer configured
- [ ] Auto-scaling enabled
- [ ] Backup strategy in place
- [ ] Disaster recovery plan documented
- [ ] Monitoring dashboards live
- [ ] Alerts firing to on-call

### Testing
- [ ] All tests passing
- [ ] Load test completed (target RPS achieved)
- [ ] Security scan clean
- [ ] Performance benchmarks met

### Documentation
- [ ] README updated
- [ ] API docs published
- [ ] Runbooks written
- [ ] On-call playbooks ready

### Compliance
- [ ] Privacy policy published
- [ ] Terms of service accepted
- [ ] Audit logging enabled
- [ ] Data retention configured

---

## Risk Register

| Risk | Impact | Probability | Mitigation |
|------|--------|-------------|------------|
| OpenAI API outage | High | Low | Implement retry logic, fallback to cached responses |
| Snowflake downtime | High | Low | Monitor status page, maintain read replicas |
| Security breach | Critical | Medium | Penetration testing, bug bounty program |
| AI hallucination (wrong SQL) | Medium | Medium | Confidence scoring, user review before execution |
| Cost overrun | Medium | High | Budget alerts, per-user spending limits, caching |
| Scaling issues | High | Medium | Load testing, auto-scaling, connection pooling |

---

## Success Criteria

### Technical Metrics
- Uptime: 99.9% (SLA)
- P95 latency: <3 seconds
- Error rate: <0.1%
- Cache hit rate: >40%
- Test coverage: >80%

### Business Metrics
- User adoption: 100 active users (month 3)
- Query volume: 10,000 queries/day
- Cost per query: <$0.01
- User satisfaction: >4.5/5

---

## Budget Estimate

### Infrastructure (Monthly)
- Cloud hosting (AWS/Azure): $500-1,000
- Snowflake: $200-500
- OpenAI API: $50-200
- Monitoring (Datadog): $100-200
- **Total Infrastructure:** ~$1,000-2,000/month

### Development (One-time)
- Engineering time (12-16 weeks): $150-200/hour × 480-640 hours = $72k-128k
- Security audit: $5k-10k
- Load testing service: $1k-2k
- **Total Development:** ~$80k-140k

---

## Timeline Summary

| Phase | Duration | Key Deliverables |
|-------|----------|------------------|
| **Phase 1** | 4 weeks | Authentication, secrets management, SQL validation, TLS |
| **Phase 2** | 4 weeks | Containerization, monitoring, CI/CD |
| **Phase 3** | 4 weeks | Caching, rate limiting, performance optimization |
| **Phase 4** | 4 weeks | Multi-tenancy, advanced features, compliance |
| **Total** | 16 weeks | Production-ready system |

**Fast Track (12 weeks):** Defer Phase 4 to post-launch.

---

## Next Steps

1. **Immediate (Week 1):**
   - Rotate exposed credentials in .env
   - Set up Azure Key Vault
   - Start OAuth2 implementation

2. **Sprint Planning:**
   - Break down Phase 1 into 2-week sprints
   - Assign engineering resources
   - Set up project tracking (Jira/Linear)

3. **Stakeholder Alignment:**
   - Present roadmap to leadership
   - Get budget approval
   - Define success metrics

---

*Document Owner: Staff Engineer/Architect*  
*Next Review: End of Phase 1*

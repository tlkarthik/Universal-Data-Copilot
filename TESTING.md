# Testing Strategy

**Document Owner:** Staff Engineer/Architect  
**Last Updated:** July 2026  
**Status:** MVP (40% backend, 20% frontend coverage)

---

## Current State

### Test Coverage
- **Backend:** ~40% (pytest)
- **Frontend:** ~20% (Jest)
- **E2E:** Not implemented
- **Load Testing:** Not implemented
- **Security Testing:** Not implemented

**Target for Production:**
- Backend: 80%
- Frontend: 70%
- E2E: Critical paths covered
- Load: 1000 concurrent users
- Security: OWASP Top 10 tested

---

## Testing Pyramid

```
         /\
        /E2E\         10% - User flows
       /------\
      /  API   \      30% - Integration tests
     /----------\
    /    Unit    \    60% - Unit tests
   /--------------\
```

---

## Test Strategy by Layer

### Backend (Python)
```bash
cd backend
pytest tests/ --cov --cov-report=html
```

**Test Categories:**
- Unit: Agent logic, token tracking, SQL validation
- Integration: API endpoints, Snowflake connection
- Load: Locust (1000 users, 10 QPS)

**Key Tests Needed:**
- [ ] Intent agent parsing accuracy
- [ ] SQL agent generation correctness
- [ ] Token cost calculation
- [ ] API authentication flow
- [ ] Rate limiting behavior

---

### Frontend (TypeScript/React)
```bash
cd frontend
npm test
npm run test:coverage
```

**Test Categories:**
- Component: React Testing Library
- E2E: Playwright or Cypress

**Key Tests Needed:**
- [ ] Query submission flow
- [ ] History search/filter
- [ ] Telemetry display
- [ ] API error handling
- [ ] Token cost display

---

### Security Testing
```bash
# OWASP ZAP scan
zap-cli quick-scan http://localhost:8000

# SQL injection tests
pytest tests/security/test_sql_injection.py
```

---

## Load Testing Plan

**Tool:** Locust  
**Target:** 1000 concurrent users, 50 QPS  
**Duration:** 10 minutes sustained load

**See PHASE_2_ROADMAP.md for full testing implementation plan.**

---

**Current Priority:** Increase unit test coverage to 80% (backend) and 70% (frontend) before production.

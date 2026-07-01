# Universal Data Copilot - Frontend Guide

## Production-Quality UI Features

### Complete User Journey

```
Login → Onboarding (3 steps) → Main Dashboard → Query Interface with Telemetry
```

---

## Features Implemented

### 1. **Login Page** (Mock)
- **Google OAuth** button (WIP warning)
- **GitHub OAuth** button (WIP warning)
- **Email/Password** form (disabled, coming soon)
- **Skip Authentication** for demo mode
- Professional dark theme
- Proper warning modals for unimplemented features

### 2. **Onboarding Flow** (3 Steps)
- **Step 1**: Welcome & Features overview
- **Step 2**: Data source connection status (mocked as connected)
- **Step 3**: Sample queries to get started
- Progress indicator
- Skip option
- Dark theme with elegant transitions

### 3. **Main Dashboard**
- **Collapsible Sidebar** with navigation
  - Query Interface (fully functional)
  - History (shows last 10 queries)
  - Analytics (WIP badge)
  - Settings (WIP badge)
- **Query History** tracking
- **Professional WIP indicators** for incomplete features

### 4. **Query Interface** (Fully Functional)
- **Natural language input** with sample queries
- **Real-time telemetry panel** (collapsible)
- **Results display** with data table
- **Loading states** with phase indicators
- **Error handling** with troubleshooting tips

### 5. **Telemetry & Debug Panel**
- **Execution Timeline**
  - Intent Extraction phase
  - SQL Generation phase  
  - Query Execution phase
- **Performance Metrics**
  - Total time
  - Individual phase timings
  - Execution breakdown
- **Extracted Intent** (JSON display)
- **Generated SQL** (syntax highlighted)
- **Results Summary**
  - Row count
  - Execution time
  - Confidence score

---

## Design System

### Color Palette
```
Primary: Blue (#2563eb)
Background: Dark grays (#111827, #1f2937, #374151)
Accents: Blue-400, Green-500, Purple-600
Text: White, Gray-300, Gray-400
Borders: Gray-700, Gray-600
```

### Typography
- **Headers**: Bold, 2xl-4xl
- **Body**: Medium, base-lg
- **Code**: Monospace, sm
- **Labels**: Semibold, sm uppercase

### Components Style
- **Rounded corners**: 8-16px
- **Shadows**: Soft elevation
- **Transitions**: 200-300ms
- **Borders**: 1-2px subtle
- **No emojis**: Professional icons only

---

## Running the Frontend

### Prerequisites
```bash
# Backend must be running
cd E:\Universal-Data-Copilot
python run_backend.py
# Should be accessible at http://localhost:8000
```

### Start Development Server
```bash
cd E:\Universal-Data-Copilot\frontend
npm install
npm run dev
```

### Access
```
http://localhost:3000
```

---

## User Flow

### First Time User

1. **Login Page**
   - Click "Skip authentication (Demo mode)" to proceed
   - OR click Google/GitHub (shows WIP warning)

2. **Onboarding**
   - Step through 3 onboarding screens
   - Learn about features
   - See connection status
   - View sample queries
   - Click "Get Started"

3. **Dashboard - Query Interface**
   - See sample queries
   - Click one or type your own
   - Watch real-time telemetry
   - View results in table format

### Returning User

1. **Auto-login** (if previously logged in)
2. **Skip onboarding** (if completed before)
3. **Straight to Dashboard**

---

## Telemetry Panel Details

### Phase Tracking
Shows 3 phases with real-time status:

1. **Intent Extraction** (~300ms)
   - Status: Completed/Running/Error
   - Extracts entities, metrics, filters from question
   
2. **SQL Generation** (~200ms)
   - Status: Completed/Running/Error
   - Generates Snowflake SQL from intent
   
3. **Query Execution** (varies, typically 500-2000ms)
   - Status: Completed/Running/Error
   - Executes SQL in Snowflake database

### Performance Metrics
- **Total Time**: End-to-end query processing
- **Intent Time**: LLM call for intent extraction
- **SQL Time**: LLM call for SQL generation
- **Execution Time**: Database query execution

### Debug Information
- **Extracted Intent**: JSON object with entities, metrics, filters
- **Generated SQL**: Formatted Snowflake SQL query
- **Results Summary**: Row count, timing, confidence

---

## Component Structure

```
app/
├── layout.tsx          # Root layout
└── page.tsx            # Main page (routing logic)

components/
├── LoginPage.tsx       # Authentication (mock)
├── OnboardingFlow.tsx  # 3-step onboarding
├── Dashboard.tsx       # Main dashboard shell
├── Sidebar.tsx         # Navigation sidebar
├── QueryInterface.tsx  # Main query UI
├── QueryInput.tsx      # Input component
├── ResultsDisplay.tsx  # Results table
└── TelemetryPanel.tsx  # Debug/telemetry panel

lib/
└── api.ts              # API client
```

---

## API Integration

### Endpoint
```typescript
POST http://localhost:8000/api/query/
Content-Type: application/json

{
  "question": "Show top 10 suppliers by region"
}
```

### Response
```typescript
{
  "question": string,
  "intent": {
    "entities": string[],
    "metric": string,
    "aggregation": string,
    "dimensions": string[],
    "filters": object[],
    "sort_order": string,
    "limit": number
  },
  "sql": string,
  "explanation": string,
  "results": Array<object>,
  "row_count": number,
  "execution_time_ms": number,
  "confidence": number
}
```

---

## Sample Queries (Built-in)

1. "Show top 10 suppliers by region"
2. "Total spend by supplier for last quarter"
3. "List open POs with delivery delays"
4. "Calculate average payment cycle time"
5. "Show suppliers with high rejection rates"
6. "Find invoices pending approval over 50000"

---

## Features Marked as WIP

### Analytics Dashboard
- Data visualizations
- Chart components
- Trend analysis
- Drill-down capabilities

### Settings Panel
- User preferences
- Theme customization
- API configuration
- Notification settings

### Authentication
- Google OAuth implementation
- GitHub OAuth implementation
- Email/password authentication
- Multi-factor authentication
- SSO integration

---

## Keyboard Shortcuts

- **Enter**: Submit query / Continue onboarding
- **Escape**: Close modals
- **Ctrl/Cmd + K**: Focus search (future)

---

## Responsive Design

- **Desktop**: Full sidebar, expanded telemetry
- **Tablet**: Collapsible sidebar
- **Mobile**: Hidden sidebar, simplified telemetry

---

## Performance Optimizations

- **Lazy loading**: Components loaded on demand
- **Memoization**: Expensive calculations cached
- **Debouncing**: Input handlers optimized
- **Virtual scrolling**: Large result sets (future)

---

## Testing the UI

### Test Login Flow
1. Open http://localhost:3000
2. Click "Skip authentication"
3. Verify onboarding appears

### Test Onboarding
1. Step through all 3 screens
2. Click "Get Started"
3. Verify dashboard loads

### Test Query Interface
1. Click a sample query
2. Watch telemetry panel update
3. Verify results display
4. Check debug information

### Test OAuth Warnings
1. Click "Continue with Google"
2. Verify WIP warning appears
3. Click "Continue (Demo)"
4. Verify onboarding starts

### Test History
1. Run 3-4 queries
2. Click "History" in sidebar
3. Verify queries are listed
4. Check SQL and metrics

---

## Troubleshooting

### Frontend won't start
```bash
# Clear node modules
rm -rf node_modules package-lock.json
npm install
npm run dev
```

### Backend connection error
```bash
# Verify backend is running
curl http://localhost:8000/api/health

# Check CORS settings in backend
# frontend/lib/api.ts has correct baseURL
```

### Telemetry not showing
- Check browser console for errors
- Verify API response includes all fields
- Ensure telemetry state is updating

### Dark theme not applying
- Check tailwind.config.js
- Verify CSS is compiled
- Hard refresh browser (Ctrl+Shift+R)

---

## Future Enhancements

1. **Real-time Collaboration**: Multiple users querying together
2. **Query Sharing**: Share queries via URL
3. **Export Results**: CSV, Excel, PDF export
4. **Saved Queries**: Bookmark frequently used queries
5. **Advanced Filters**: Visual query builder
6. **AI Suggestions**: Query recommendations based on history
7. **Performance Insights**: Query optimization suggestions
8. **Notifications**: Alert on long-running queries

---

## Production Checklist

Before deploying to production:

- [ ] Implement real OAuth (Google, GitHub)
- [ ] Add proper authentication tokens
- [ ] Implement RBAC (Role-Based Access Control)
- [ ] Add request rate limiting
- [ ] Implement proper error logging
- [ ] Add analytics tracking
- [ ] Optimize bundle size
- [ ] Add security headers
- [ ] Implement CSP (Content Security Policy)
- [ ] Add automated tests (Jest, Cypress)
- [ ] Performance monitoring (Lighthouse)
- [ ] Accessibility audit (WCAG 2.1)

---

**Status**: Production-quality UI ready for testing!
**Last Updated**: 2026-07-01

# 5G Feature Page - Complete Implementation Checklist & Widget Patterns

## 📋 COMPREHENSIVE IMPLEMENTATION GUIDE

---

## PART 1: INTERACTIVE WIDGET PATTERNS & CODE PATTERNS

### Pattern 1: Rich Hover Tooltips (Executive-Level Context)

```tsx
// TOOLTIP COMPONENT - Reusable
interface ExecutiveTooltip {
  title: string;
  description: string;
  keyPoints?: string[];
  status?: 'success' | 'warning' | 'critical';
  actions?: Array<{ label: string; onClick: () => void }>;
  learnMoreUrl?: string;
}

<Tooltip
  title="Coverage Growth"
  description="We added 300 cities to 5G coverage in the last 12 months (50% growth). This outpaces the industry average of 28%."
  keyPoints={[
    "More customers can access 5G services",
    "Increased material demand across regions",
    "Revenue opportunities for procurement",
  ]}
  status="success"
  actions={[
    { label: "View Action Checklist", onClick: () => scroll('#checklist') },
    { label: "Learn More", onClick: () => navigate('/docs/5g-growth') },
  ]}
/>

// RENDERED OUTPUT:
// ┌──────────────────────────────────────┐
// │ 📈 Coverage Growth                   │
// ├──────────────────────────────────────┤
// │ We added 300 cities to 5G coverage  │
// │ in the last 12 months (50% growth).  │
// │ This outpaces the industry avg (28%) │
// │                                      │
// │ Key Points:                          │
// │ • More customers access 5G services │
// │ • Increased material demand         │
// │ • Revenue opportunities             │
// │                                      │
// │ [View Checklist] [Learn More ℹ]    │
// └──────────────────────────────────────┘
```

### Pattern 2: Color-Coded Status Badges

```tsx
// STATUS BADGE SYSTEM
const StatusBadge = ({ status, percentage, label }) => {
  const statusConfig = {
    'high': { bg: 'bg-red-100', text: 'text-red-900', icon: '🔴' },
    'medium': { bg: 'bg-yellow-100', text: 'text-yellow-900', icon: '🟡' },
    'low': { bg: 'bg-green-100', text: 'text-green-900', icon: '🟢' },
  };

  const config = statusConfig[status];
  
  return (
    <div className={`inline-flex items-center gap-2 px-3 py-1 rounded-full ${config.bg} ${config.text} font-semibold text-sm`}>
      <span>{config.icon}</span>
      <span>Demand: +{percentage}%</span>
    </div>
  );
};

// USAGE:
<StatusBadge status="high" percentage={150} label="Salvador Phase 2" />
// OUTPUT: 🔴 Demand: +150%
```

### Pattern 3: Progressive Information Disclosure

```tsx
// CARD WITH EXPAND/COLLAPSE FOR DETAILS
<EventCard
  title="Salvador Phase 2 Upgrade"
  date="20/10/2024"
  region="Northeast (Salvador, BA)"
  demandImpact="+150%"
  collapsed={true}
>
  {/* Collapsed State (visible by default) */}
  <div className="p-4 cursor-pointer hover:bg-gray-50" onClick={expand}>
    <h3>Salvador Phase 2 Upgrade</h3>
    <p>20/10/2024 · Northeast</p>
    <p>Demand: +150% (HIGH)</p>
    <p className="text-teal-600">→ View details</p>
  </div>

  {/* Expanded State (on click) */}
  {expanded && (
    <div className="p-4 bg-gradient-to-b from-transparent to-gray-50 border-t">
      {/* Full Details */}
      <h4 className="font-semibold mb-2">What happened:</h4>
      <p>TeleCom Brasil turned on 5G in Salvador's downtown and suburbs.</p>
      
      <h4 className="font-semibold mt-4 mb-2">Why it matters to us:</h4>
      <ul className="list-disc ml-4">
        <li>+150% spike in material demand expected</li>
        <li>65.2M people now have access to 5G</li>
        <li>Estimated R$ 450K revenue opportunity</li>
      </ul>
      
      <h4 className="font-semibold mt-4 mb-2">Materials needed:</h4>
      <ul className="text-sm">
        <li>✓ RF Connectors (500 units) - status: secured</li>
        <li>⏳ Fiber optic cable (2 km) - status: ordering</li>
        <li>🔴 Power supplies (120 units) - status: URGENT</li>
      </ul>
      
      <div className="mt-4 flex gap-2">
        <button>[View Task]</button>
        <button>[Escalate if Delayed]</button>
        <button>[More Info]</button>
      </div>
    </div>
  )}
</EventCard>

// PATTERN: START COLLAPSED (fast loading), EXPAND ON DEMAND (rich context)
```

### Pattern 4: Timeline with Event Filtering

```tsx
// FILTER CONTROLS
<div className="flex gap-2 mb-4">
  <button 
    onClick={() => setFilter('all')}
    className={filter === 'all' ? 'active' : ''}
  >
    All Events
  </button>
  <button 
    onClick={() => setFilter('coverage')}
    className={filter === 'coverage' ? 'active' : ''}
  >
    🌐 Coverage
  </button>
  <button 
    onClick={() => setFilter('license')}
    className={filter === 'license' ? 'active' : ''}
  >
    📋 License
  </button>
  <button 
    onClick={() => setFilter('upgrade')}
    className={filter === 'upgrade' ? 'active' : ''}
  >
    ⚙️ Upgrade
  </button>
</div>

// FILTERED TIMELINE
{filteredEvents.map(event => (
  <EventCard key={event.id} event={event} />
))}

// BENEFIT: C-level users can focus on specific event types
//          "Show me only license-related events" vs scrolling through all
```

### Pattern 5: Department-Based Action Grouping

```tsx
// GROUPED ACTIONS BY OWNER
const ActionsByDepartment = ({ recommendations }) => {
  const grouped = useMemo(() => 
    groupBy(recommendations, 'owner'), 
    [recommendations]
  );

  return (
    <div className="space-y-4">
      {Object.entries(grouped).map(([owner, tasks]) => (
        <Collapsible key={owner} title={`${owner} (${tasks.length})`}>
          {/* Summary Row */}
          <div className="flex gap-2 mb-3 p-2 bg-gray-50 rounded">
            <span>📌 Pending: {tasks.filter(t => t.status === 'pending').length}</span>
            <span>⏳ In Progress: {tasks.filter(t => t.status === 'in-progress').length}</span>
            <span>🔴 At Risk: {tasks.filter(t => t.status === 'at-risk').length}</span>
            <span>✅ Complete: {tasks.filter(t => t.status === 'complete').length}</span>
          </div>

          {/* Task List */}
          <div className="space-y-2">
            {tasks.map(task => (
              <TaskCard key={task.id} task={task} />
            ))}
          </div>

          {/* Department-Level Call-to-Action */}
          {tasks.some(t => t.status === 'at-risk') && (
            <AlertBox severity="warning">
              {tasks.filter(t => t.status === 'at-risk').length} items at risk in {owner}.
              <button className="ml-2">Escalate All →</button>
            </AlertBox>
          )}
        </Collapsible>
      ))}
    </div>
  );
};

// BENEFIT: C-level sees clear ownership and accountability
//          "Procurement has 1 critical issue" is actionable
```

---

## PART 2: CSS UTILITY CLASSES & DESIGN TOKENS

### Executive Dashboard Spacing System
```css
/* Space tokens for breathing room (16px base unit) */
--space-xs: 4px;    /* micro-interactions, icons */
--space-sm: 8px;    /* button padding, card gaps */
--space-md: 16px;   /* section margins, card padding */
--space-lg: 24px;   /* section margins, headers */
--space-xl: 32px;   /* major section breaks */

/* Dashboard Grid */
--grid-cols: 4;     /* 4 columns on desktop */
--grid-gap: 24px;   /* breathing room between widgets */

/* Responsive Breakpoints */
@media (max-width: 1024px) {
  --grid-cols: 2;   /* 2 columns on tablet */
}

@media (max-width: 640px) {
  --grid-cols: 1;   /* 1 column on mobile */
  --grid-gap: 16px; /* tighter on mobile */
}
```

### Color Utility Classes for Status
```css
/* Status Colors - Semantic */
.status-success { background: #dcfce7; color: #166534; border-left: 4px solid #22c55e; }
.status-warning { background: #fef3c7; color: #854d0e; border-left: 4px solid #fbbf24; }
.status-error   { background: #fee2e2; color: #7f1d1d; border-left: 4px solid #ef4444; }
.status-info    { background: #e0f2fe; color: #0c4a6e; border-left: 4px solid #0ea5e9; }

/* Quick Status Badges */
.badge-high    { background: #fee2e2; color: #ef4444; }
.badge-medium  { background: #fef3c7; color: #eab308; }
.badge-low     { background: #dcfce7; color: #22c55e; }
```

### Typography for Executives
```css
/* Readable, professional hierarchy */
.h1-executive { font-size: 28px; font-weight: 600; line-height: 1.4; }
.h2-executive { font-size: 20px; font-weight: 600; line-height: 1.4; }
.h3-executive { font-size: 16px; font-weight: 600; line-height: 1.5; }

/* Data-specific typography */
.metric-large   { font-size: 48px; font-weight: 700; font-family: 'Monaco', monospace; }
.metric-medium  { font-size: 24px; font-weight: 600; font-family: 'Monaco', monospace; }
.label-secondary { font-size: 12px; font-weight: 500; color: #6b7280; text-transform: uppercase; }
```

### Interactive States
```css
/* Hover Effects (Subtle, Professional) */
.card-interactive {
  transition: all 150ms cubic-bezier(0.16, 1, 0.3, 1);
}

.card-interactive:hover {
  box-shadow: 0 4px 6px rgba(0, 0, 0, 0.07);
  transform: translateY(-2px);
}

/* Focus States (Accessibility) */
.btn:focus-visible {
  outline: 2px solid #208090;
  outline-offset: 2px;
}

/* Active/Selected States */
.timeline-event.selected {
  ring: 2px solid #208090;
  background: rgba(32, 128, 144, 0.05);
}
```

---

## PART 3: COMPLETE IMPLEMENTATION CHECKLIST

### ✅ Phase 1: Data & Backend Setup
- [ ] Create TypeScript interfaces for all data types
- [ ] Design `/api/storytelling/features/5g` endpoint
- [ ] Create mock data for development
- [ ] Set up data refresh logic (hourly/daily)
- [ ] Add error handling & retry logic
- [ ] Document API schema in OpenAPI/Swagger

### ✅ Phase 2: Component Library
- [ ] Build KPICard component with tooltips
- [ ] Build CoverageTrendChart (dual-axis Recharts)
- [ ] Build EventsTimeline (horizontal scroll, filterable)
- [ ] Build RegionalImpactMap (with fallback list view)
- [ ] Build ProjectionCard (scenario-based)
- [ ] Build ActionChecklist (department-grouped)
- [ ] Build SalesNarrativeBox
- [ ] Build FilterBar (multi-select, date range)

### ✅ Phase 3: UX Enhancements
- [ ] Add rich hover tooltips to all interactive elements
- [ ] Implement color-coding by severity/status
- [ ] Add smooth animations & transitions
- [ ] Implement progressive disclosure (expand/collapse)
- [ ] Add keyboard navigation (tab, arrow keys, Enter)
- [ ] Add loading skeletons for each section
- [ ] Add error states with retry buttons

### ✅ Phase 4: Accessibility (WCAG 2.1 AA)
- [ ] Test color contrast ratios (≥4.5:1)
- [ ] Add ARIA labels to all interactive elements
- [ ] Ensure keyboard-only navigation works
- [ ] Test with screen readers (NVDA, JAWS)
- [ ] Add focus indicators on all buttons
- [ ] Provide text alternatives for all charts
- [ ] Test with accessibility audit tools

### ✅ Phase 5: Performance & Mobile
- [ ] Optimize chart rendering (virtualization for large datasets)
- [ ] Lazy-load below-the-fold sections
- [ ] Implement responsive breakpoints (mobile/tablet/desktop)
- [ ] Test on mobile touch devices (swipe, pinch)
- [ ] Measure Lighthouse scores (aim for 90+)
- [ ] Profile with DevTools (remove unnecessary re-renders)
- [ ] Optimize image sizes (use WebP, lazy-load)

### ✅ Phase 6: Data Visualization Improvements
- [ ] Add gridlines to charts (subtle, non-obstructing)
- [ ] Add tooltips with context (what this means, next steps)
- [ ] Annotate major events on timeline
- [ ] Use color strategically (not just decoration)
- [ ] Add reference lines for targets/benchmarks
- [ ] Include sparklines in KPI cards
- [ ] Add explanatory text below charts

### ✅ Phase 7: Integration & Testing
- [ ] Connect to real data source (ANATEL API or mock)
- [ ] Test all filter combinations
- [ ] Test responsive design on real devices
- [ ] User acceptance testing with C-level stakeholders
- [ ] Performance testing under load
- [ ] Cross-browser testing (Chrome, Safari, Firefox, Edge)
- [ ] Mobile browser testing (iOS Safari, Chrome Android)

### ✅ Phase 8: Deployment & Monitoring
- [ ] Deploy to staging environment
- [ ] Set up error tracking (Sentry, LogRocket)
- [ ] Add analytics tracking (user interactions, page views)
- [ ] Create runbook for common issues
- [ ] Set up alerts for data anomalies
- [ ] Create user documentation
- [ ] Plan rollout strategy (soft launch, GA)

---

## PART 4: SPECIFIC UI/UX IMPROVEMENTS FOR C-LEVEL

### 1. **Quick Executive Summary (Hero Section)**
```
┌────────────────────────────────────────────────────────┐
│  5G ROLLOUT IMPACT - QUICK SUMMARY (Top of page)       │
│                                                         │
│  [Coverage]      [Investment]    [Demand]   [Actions]   │
│   900 cities      R$ 2.4B         +185%      8 pending   │
│   ↑ 50% growth    ↑ $500M YoY     vs avg     ⚠️ 1 urgent │
│                                                         │
│  ← Scroll ↓ for details                                 │
└────────────────────────────────────────────────────────┘

Benefit: Executives get critical info in <5 seconds
Visual Hierarchy: Largest numbers, color-coded urgency
```

### 2. **Trend Chart with Event Annotations**
```
Chart shows:
- Area: municipality growth (teal, opaque gradient)
- Line: investment spending (orange, smooth curve)
- Markers: event dates with icons (🌐📋⚙️)
- Tooltips: hover reveals full context

Color gradient on area: light teal at bottom → darker at top
Helps executives see acceleration at a glance
```

### 3. **Regional Performance Dashboard**
```
┌─ MAP VIEW (Primary)        ┌─ LIST VIEW (Mobile Fallback)
│                            │
│  ●●● Salvador (HIGH)       │  Salvador (BA)     | +150%
│    ●● Manaus (HIGH)        │  Manaus (AM)       | +120%
│      ●●●●● Recife (MED)    │  Recife (PE)       | +90%
│        ●● Brasília (MED)    │  Brasília (DF)     | +110%
│      ● São Paulo (LOW)      │  São Paulo (SP)    | +45%
│                            │
└────────────────────────────└────────────────────────────

Color intensity = demand severity
Markers = clickable for details
List fallback ensures mobile usability
```

### 4. **Future Projections with Confidence Levels**
```
┌─────────────┬─────────────┬─────────────┐
│   30 DAYS   │   60 DAYS   │   90 DAYS   │
├─────────────┼─────────────┼─────────────┤
│ +45 cities  │ +95 cities  │ +180 cities │
│ +75% demand │ +125% dmd   │ +200% dmd   │
│ ~R$ 320K    │ ~R$ 680K    │ ~R$ 1.2M    │
│             │             │             │
│ Confidence: │ Confidence: │ Confidence: │
│ 95% ████► | 87% ███► | 72% ██►      │
└─────────────┴─────────────┴─────────────┘

Opacity decreases left-to-right (less data = less certain)
Confidence bar shows reliability at a glance
```

### 5. **Actionable Task Checklist**
```
PROCUREMENT (3 tasks, 1 at risk)
├─ ✅ Secure 500 RF connectors     | Due: 15/11 (2 days)
├─ ⏳ Order fiber cable (2 km)      | Due: 20/11 (7 days)
└─ 🔴 URGENT: Power supplies        | Due: TODAY (LATE)
   ├─ Assigned to: [John Smith]
   ├─ Status: 🔴 Overdue
   └─ [View Options] [Escalate] [Complete]

OPERATIONS (2 tasks, on track)
├─ ✅ Schedule site surveys         | Due: 18/11 (5 days)
└─ ⏳ Coordinate regional teams     | Due: 22/11 (9 days)

SALES (3 tasks, all pending)
├─ 📌 Identify upsell opportunities | Due: 15/11 (2 days)
├─ 📌 Prepare customer presentation | Due: 18/11 (5 days)
└─ 📌 Schedule executive calls      | Due: 20/11 (7 days)

Each task:
- Color-coded urgency (red=urgent, yellow=soon, green=ok)
- Quick assignment/escalation
- Connected to related event
```

### 6. **Rich Sales Narrative**
```
💡 SALES OPPORTUNITY: Salvador Expansion

📍 Region: Northeast (Salvador, BA)
📅 Event: 5G Phase 2 Upgrade (20/10/2024)
📊 Impact: +150% material demand

WHAT WE CAN SELL:
• 500 RF Connectors (client procurement)
• 2 km Fiber Optic Cable (infrastructure)
• 120 Power Supplies (system integration)
• Installation & Testing Services (+20% margin)

💰 OPPORTUNITY VALUE: R$ 450K (if closed by 30/11)

NEXT STEPS:
1. Schedule call with customer by 17/11 (exec intro)
2. Send proposal by 20/11 (volume discounts)
3. Close by 30/11 (before phase launch)

[Schedule Call] [Send Proposal] [View Customer Profile]

Benefit: Sales team sees money, knows timeline, has action
```

---

## PART 5: MOBILE RESPONSIVE IMPLEMENTATION

### Breakpoint Strategy
```css
/* Mobile First Approach */

/* Base: Mobile (0-640px) */
--grid-cols: 1;
.card { full-width; }
.chart { height: auto; }
.timeline { scroll-x: yes; }

/* Tablet (640px-1024px) */
@media (min-width: 640px) {
  --grid-cols: 2;
  .card { flex: 0 1 calc(50% - 8px); }
}

/* Desktop (1024px+) */
@media (min-width: 1024px) {
  --grid-cols: 3-4;
  .card { flex: appropriate; }
  .timeline { horizontal scroll or full width }
  .sidebar { may appear on right }
}
```

### Touch-Friendly Interactions
- ✅ Button size: ≥44px x 44px (mobile standard)
- ✅ Tap targets: ≥16px padding
- ✅ Horizontal scroll for timeline (swipe-friendly)
- ✅ Collapsible sections (tap to expand)
- ✅ Dropdown filters (not hover menus)
- ✅ Full-width inputs on mobile
- ✅ Pinch-to-zoom supported on charts

---

## PART 6: PERFORMANCE OPTIMIZATION

### Code Splitting
```jsx
// Lazy-load heavy components
const CoverageTrendChart = lazy(() => import('./CoverageTrendChart'));
const EventsTimeline = lazy(() => import('./EventsTimeline'));
const RegionalImpactMap = lazy(() => import('./RegionalImpactMap'));

// Suspense with skeleton loaders
<Suspense fallback={<ChartSkeleton />}>
  <CoverageTrendChart data={data} />
</Suspense>
```

### Memoization
```jsx
// Prevent unnecessary re-renders
const KPICard = memo(({ value, tooltip }) => (...));
const EventCard = memo(({ event, onClick }) => (...));

// Memoize expensive computations
const groupedTasks = useMemo(() => 
  groupBy(recommendations, 'owner'), 
  [recommendations]
);
```

### Data Fetching Strategy
```jsx
// Parallel requests for speed
Promise.all([
  fetch('/api/5g/coverage-trend'),
  fetch('/api/5g/events'),
  fetch('/api/5g/projections'),
  fetch('/api/5g/recommendations'),
]).then(responses => setData(responses));

// Stale-while-revalidate for freshness
useEffect(() => {
  fetchData(); // Immediate
  const interval = setInterval(fetchData, 3600000); // Every hour
  return () => clearInterval(interval);
}, []);
```

---

## PART 7: STORYTELLING SEQUENCE FOR C-LEVEL

**Desired Experience Flow:**

1. **Page Load (0s)**
   - See KPI cards with trends (GREEN = good growth)
   - Glance at headline: "Coverage up 50%, investment flowing, actions underway"

2. **Scroll Down (5s)**
   - See trend chart showing acceleration
   - Understand: "We're growing faster lately, investment is increasing"
   - Notice: One spike aligns with event (visual connection)

3. **Timeline (10s)**
   - See horizontal scrolling events
   - Hover on one: "OH! This event triggered demand spike"
   - Read narrative: "Salvador expansion = +150% materials needed = R$ 450K opportunity"
   - Color red badge catches eye: "This is URGENT/HIGH impact"

4. **Map/Regions (15s)**
   - See which regions matter most (color intensity)
   - Click one: Full details + what we need to do there

5. **Future Outlook (20s)**
   - Projection cards: "Next 90 days looks strong, here's what we expect"
   - Confidence slider: "We're pretty sure about this (95% confident)"

6. **Action Items (25s)**
   - See all tasks organized by department
   - "Procurement: 3 things to do, 1 is overdue (RED FLAG!)"
   - Can immediately understand accountability

7. **Sales Play (30s)**
   - See revenue opportunity
   - Know deadline: "Close by Nov 30"
   - Next step: "Call customer by Nov 17"

**Result:** Executive walks away with:
- "We're growing well" ✓
- "This is driving real demand" ✓
- "We have 1 urgent issue to fix" ✓
- "Here's a money opportunity" ✓
- "Next actions are clear" ✓

---

## Next Implementation Steps

1. **Week 1:** Set up component library, mock data
2. **Week 2:** Build KPI cards, charts, timeline
3. **Week 3:** Implement filters, responsive design
4. **Week 4:** Add accessibility, performance optimization
5. **Week 5:** User testing, refinement
6. **Week 6:** Deployment, monitoring setup

---

**This comprehensive guide transforms raw 5G data into executive-ready intelligence.**

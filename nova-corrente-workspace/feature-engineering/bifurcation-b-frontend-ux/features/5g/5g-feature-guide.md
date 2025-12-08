# 5G Feature Page - Implementation Guide

## Executive Summary
This guide details the complete implementation of the `/features/5g` page with enhanced UI/UX for C-level users, interactive data visualizations, and data-driven storytelling.

---

## 1. Data Storytelling Flow (User Journey)

### Phase 1: **Quick Executive Summary** (Top of page, 5 seconds)
- **4 KPI Cards** display immediately:
  - 🌐 Coverage Growth: "600 → 900 municipalities (+50%)"
  - 💰 Investment: "R$ 2.4B YTD"
  - 📈 Demand Uplift: "+185% material demand"
  - 🎯 Action Items: "8 pending" (quick action link)

### Phase 2: **Trend Understanding** (10 seconds)
- **Coverage Trend Chart** shows:
  - Area chart: municipalities & population growth over 12 months
  - Secondary axis: investment spending pattern
  - Hover: detailed day-level breakdown
  - Color: teal for coverage, warm orange for investment
  - Annotation: highlight major milestones (license awards, phase launches)

### Phase 3: **Event Context** (15 seconds)
- **Events Timeline** presents:
  - Horizontal scrollable timeline
  - Filter by type: Coverage | License | Upgrade
  - Hover reveals: region, demand impact %, affected materials
  - Cards color-coded by demand severity (red=high, yellow=medium, green=low)

### Phase 4: **Regional Impact** (20 seconds)
- **Impact Map** (or fallback list) shows:
  - Markers for each region
  - Color intensity correlates to demand impact
  - Click/hover: municipality details, procurement recommendations

### Phase 5: **Future Planning** (25 seconds)
- **Projection Cards** summarize:
  - 30-day outlook: +X municipalities, +Y% demand
  - 60-day outlook with scenario
  - 90-day strategic outlook
  - Each card includes narrative and recommended actions

### Phase 6: **Execution Readiness** (30 seconds)
- **Action Checklist** breaks down:
  - By Owner: Procurement | Operations | Sales
  - Status indicators: Pending | In Progress | At Risk
  - Due dates with urgency coloring
  - Quick assignment/follow-up buttons

### Phase 7: **Sales Opportunity** (Final)
- **Sales Narrative Box** highlights:
  - Upselling moments: "5G coverage expansion in Salvador creates demand for 150 RF connectors"
  - Revenue impact: "Estimated R$ 450K opportunity"
  - Call-to-action: "Engage customer today"

---

## 2. Interactive Widgets & UX Patterns

### Widget 1: KPI Cards (Hero Metrics)
```
[Coverage Growth]     [Total Investment]    [Demand Uplift]      [Action Items]
  900 municipalities    R$ 2.4B               +185%                8 pending →
  ↑ 50% growth         ↑ 12M trend           vs. 12M avg          View checklist
  
Hover: Shows historical context
"This is a 50% increase from last quarter. 
Average growth rate in industry: 28%.
Actions taken: See checklist."
```

**UX Enhancements:**
- Large, readable font (48px primary metric)
- Color-coded status (green = on-track, yellow = at-risk, red = critical)
- Micro-animations on load (slide-in from left, slight bounce)
- Sparkline mini-chart inside card (last 30 days trend)
- Contextual tooltips on hover with key insights

### Widget 2: Dual-Axis Coverage Trend Chart
```
[COVERAGE TREND OVER 12 MONTHS]
               ↑ Investment (R$ Millions)
     2500 |═══════════════════════════╗ (Area: Teal = Municipalities)
     2000 |                           ║ (Line: Orange = Investment)
     1500 |═════╗                     ║
     1000 |   ╱   ╲                   ║
      500 | ╱       ╲═══════════════╝
        0 |___________________________|→ Months
            J  F  M  A  M  J  J  A  S  O  N  D

Hover State:
Date: 15/10/2024
Municipalities: 850
Population Covered: 65.2M
Investment: R$ 185M
Events: [Salvador Phase 2 Upgrade]
Actions: [Procurement task pending]
```

**UX Enhancements:**
- Smooth animations on data load
- Gradient fills for area chart (teal + transparency)
- Grid lines (subtle, light gray) for easy reading
- Crosshair cursor indicator on hover
- Tooltip positioned to avoid clipping (smart positioning)
- Double-click to reset zoom (if zooming enabled)
- Legend is interactive (click to hide/show series)

### Widget 3: Events Timeline (Horizontal Scroll)
```
[Filter: ◉ All  ○ Coverage  ○ License  ○ Upgrade]

│  Event 1        Event 2        Event 3        Event 4        Event 5
│  ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐    ┌─────────┐
│  │Salvador │    │License  │    │Manaus   │    │Recife   │    │Brasília │
│  │Phase 2  │    │Auction  │    │Phase 1  │    │Upgrade  │    │Expansion│
│  │Upgrade  │    │NE Region│    │Launch   │    │Complete │    │Planned  │
│  │20/10    │    │05/11    │    │15/10    │    │31/10    │    │15/11    │
│  │+150%    │    │+80%     │    │+120%    │    │+90%     │    │+110%    │
│  └─────────┘    └─────────┘    └─────────┘    └─────────┘    └─────────┘
└──────────────────────────────────────────────────────────────────────────→

[Hover on Event Card]:
┌────────────────────────────────────┐
│ Salvador Phase 2 Upgrade          │
│ 20/10/2024 · Coverage              │
├────────────────────────────────────┤
│ Region: Northeast (Salvador, BA)   │
│ Demand Impact: +150% (HIGH)        │
│                                     │
│ Materials Needed:                  │
│  • RF Connectors (500 units)       │
│  • Fiber optic cable (2 km)        │
│  • Power supplies (120 units)      │
│                                     │
│ Revenue Opportunity: R$ 450K       │
│                                     │
│ Procurement Status: ⏳ Pending      │
│ [View Task] [Assign to Team]       │
└────────────────────────────────────┘
```

**UX Enhancements:**
- Smooth horizontal scroll (touch-friendly on mobile)
- Cards have subtle shadow and scale on hover
- Color-coded borders (red=high impact, yellow=medium, green=low)
- Timeline position indicator (vertical line showing "today")
- Responsive: Desktop = 4 cards visible, Tablet = 3, Mobile = 1-2
- Keyboard navigation (← → arrows)
- Swipe support on touch devices

### Widget 4: Regional Impact Map (or List Fallback)
```
[MAP VIEW] [LIST VIEW] [FILTER: ◉ All  ○ High  ○ Medium  ○ Low Impact]

    MAP REGIONS:
    ┌─────────────────────────────────────┐
    │                                     │
    │  ● Salvador (HIGH - 150%)           │  ← Hover/Click: See details
    │         Manaus (HIGH - 120%)        │
    │    ● Recife (MEDIUM - 90%)          │
    │       ● Brasília (MEDIUM - 110%)    │
    │                                     │
    │    ● São Paulo (LOW - 45%)          │
    │                                     │
    └─────────────────────────────────────┘

    FALLBACK LIST (or MOBILE VIEW):
    ┌─────────────────────────────────────────────────┐
    │ Salvador (BA)           | +150% | HIGH ●●● | →  │
    │ Manaus (AM)             | +120% | HIGH ●●● | →  │
    │ Recife (PE)             | +90%  | MED  ●●  | →  │
    │ Brasília (DF)           | +110% | MED  ●●  | →  │
    │ São Paulo (SP)          | +45%  | LOW  ●   | →  │
    └─────────────────────────────────────────────────┘
```

**UX Enhancements:**
- Map markers scale and pulse on hover
- Color intensity (red → orange → green) indicates severity
- Click marker → expand card with full details
- Fallback to list view ensures mobile usability
- List items highlight on hover with right arrow indicating "interactive"
- Tooltip shows region name + impact % on map hover

### Widget 5: Smart Filters & Controls
```
┌────────────────────────────────────────────────────────────┐
│  FILTERS & VIEWS                                           │
│  Event Type: [All ▼] [Coverage] [License] [Upgrade]       │
│  Department: [All ▼] [Procurement] [Operations] [Sales]   │
│  Time Range: [Last 30 days ▼] [Last 90 days] [YTD] [All]  │
│  Priority: [All ▼] [🔴 High] [🟡 Medium] [🟢 Low]          │
│                                                             │
│  [✓ Show completed tasks]  [Reset all filters]             │
└────────────────────────────────────────────────────────────┘
```

**UX Enhancements:**
- Dropdown filters with multi-select option
- Filter state reflected in URL (shareable dashboards)
- Tag-based filters show selection clearly
- Quick-select chips (last 30 days, etc.)
- "Clear all" button resets to defaults
- Active filter count badge shows "3 filters active"

### Widget 6: Projection Cards (Future Scenarios)
```
[FUTURE OUTLOOK]

┌─────────────────┬─────────────────┬─────────────────┐
│   30-DAY LOOK   │   60-DAY LOOK   │   90-DAY LOOK   │
├─────────────────┼─────────────────┼─────────────────┤
│                 │                 │                 │
│  +45 New        │  +95 New        │  +180 New       │
│  Municipalities │  Municipalities │  Municipalities │
│                 │                 │                 │
│  +75% Material  │  +125% Material │  +200% Material │
│  Demand         │  Demand         │  Demand         │
│                 │                 │                 │
│  Est. Revenue:  │  Est. Revenue:  │  Est. Revenue:  │
│  R$ 320K        │  R$ 680K        │  R$ 1.2M        │
│                 │                 │                 │
│  Actions: 3     │  Actions: 5     │  Actions: 8     │
│  [View Tasks]   │  [View Tasks]   │  [View Tasks]   │
│                 │                 │                 │
│  Confidence:    │  Confidence:    │  Confidence:    │
│  95% ████████   │  87% ███████    │  72% █████      │
│                 │                 │                 │
└─────────────────┴─────────────────┴─────────────────┘
```

**UX Enhancements:**
- Confidence indicator (% confidence with visual bar)
- Cards slightly increase in opacity left-to-right (less data = more uncertain)
- Hover: expand to show underlying assumptions
- Interactive: click to toggle scenario views (best-case, base-case, worst-case)
- Progress bar animations on load

### Widget 7: Action Checklist by Owner
```
[ACTION CHECKLIST - ORGANIZED BY OWNER]

┌─────────────────────────────────────────────────────────────────┐
│ 📦 PROCUREMENT (3 actions, 1 at risk)                      ▼    │
├─────────────────────────────────────────────────────────────────┤
│ ✅ Secure 500 RF connectors              | Due: 15/11 (2 days) │
│ ⏳ Order fiber optic cable (2 km)        | Due: 20/11 (7 days) │
│ 🔴 Expedite power supplies (120 units) | Due: TOMORROW (LATE)  │
│    [View supplier options] [Escalate] [Complete]               │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ ⚙️  OPERATIONS (2 actions, all on track)                   ▼    │
├─────────────────────────────────────────────────────────────────┤
│ ✅ Schedule site surveys (Salvador)      | Due: 18/11 (5 days) │
│ ⏳ Coordinate with regional teams        | Due: 22/11 (9 days) │
└─────────────────────────────────────────────────────────────────┘

┌─────────────────────────────────────────────────────────────────┐
│ 📢 SALES (3 actions)                                       ▼    │
├─────────────────────────────────────────────────────────────────┤
│ 📌 Identify upsell opportunities (Salvador)| Due: 15/11 (2 d)  │
│ 📌 Prepare customer presentation          | Due: 18/11 (5 d)   │
│ 📌 Schedule executive calls                | Due: 20/11 (7 d)   │
│    [All pending - Assign to reps]                              │
└─────────────────────────────────────────────────────────────────┘

Legend:  ✅ Complete  ⏳ In Progress  🔴 At Risk / Overdue  📌 Pending
```

**UX Enhancements:**
- Collapsible sections by department (expandable/collapsible)
- Status icons with color (red = urgent, yellow = warning, green = ok)
- Due date warnings (2 days before = yellow, overdue = red)
- Quick actions inline: [Complete] [Escalate] [Assign]
- Drag-and-drop to reorder tasks (optional)
- Hover → shows assignee avatar and quick chat option
- Count badges show status summary (e.g., "3 actions, 1 at risk")

### Widget 8: Sales Narrative Box
```
┌────────────────────────────────────────────────────────────────┐
│  💡 SALES OPPORTUNITY                                          │
├────────────────────────────────────────────────────────────────┤
│                                                                │
│  5G Coverage Expansion in Salvador Creates Material           │
│  Demand Spike                                                  │
│                                                                │
│  📍 Region: Northeast (Salvador, BA)                           │
│  📅 Timeline: Phase 2 Upgrade | 20/10/2024                    │
│  📊 Impact: +150% material demand expected                     │
│                                                                │
│  🎯 OPPORTUNITY:                                               │
│     Our customer, TeleCom Brasil, is expanding 5G in          │
│     Salvador with Phase 2 deployment. Expected demand:        │
│     • 500 RF Connectors                                        │
│     • 2 km Fiber Optic Cable                                  │
│     • 120 Power Supplies                                       │
│                                                                │
│  💰 REVENUE POTENTIAL: R$ 450K (if closed by 30/11)           │
│                                                                │
│  ✅ NEXT STEPS:                                                 │
│     1. Engage customer by 17/11 (Executive intro call)        │
│     2. Send proposal (with volume discounts) by 20/11         │
│     3. Close deal by 30/11 to capitalize on phase launch     │
│                                                                │
│  [Schedule Call] [Send Proposal] [View Customer Profile]     │
│                                                                │
└────────────────────────────────────────────────────────────────┘
```

**UX Enhancements:**
- Prominent callout box with light background color
- Icons for each section (📍 region, 📅 timeline, etc.)
- Revenue number highlighted in bold/color
- Action buttons at bottom (Schedule Call = primary, Send Proposal = secondary)
- Linkable to CRM (View Customer Profile)
- Narration in plain language (avoid jargon for C-level)

---

## 3. Enhanced Labels & Hover Tooltips (For Non-Technical C-Level)

### Principle: Explain in Business Terms, Not Technical Terms

**BAD (Too Technical):**
```
"Demand Impact: +150% spike in module consumption"
Hover: "SKU velocity increase driven by RF antenna array deployment"
```

**GOOD (Executive-Friendly):**
```
"Demand Impact: +150% (Materials needed)"
Hover: "This city now needs 150% more materials than usual.
We should have these in stock by [date]. 
Our team is already securing supply. Status: On track."
```

### Hover Tooltip Template

Every interactive element (metric, chart point, action card) has a tooltip:

```
┌─────────────────────────────────┐
│ [Icon] PRIMARY LABEL            │
├─────────────────────────────────┤
│ Plain English Explanation        │
│ • Key supporting detail          │
│ • Current status                 │
│ • Recommendation (if needed)     │
├─────────────────────────────────┤
│ [Button 1] [Button 2] [Info ℹ] │
└─────────────────────────────────┘
```

### Examples:

**KPI Card Hover (Coverage Growth):**
```
┌─────────────────────────────────────────┐
│ 📈 Coverage Growth: 900 municipalities   │
├─────────────────────────────────────────┤
│ We added 300 cities to 5G coverage      │
│ in the last 12 months (50% growth).     │
│                                          │
│ Industry average: 28%                   │
│ Our growth: 50% (outpacing market!)     │
│                                          │
│ This means:                              │
│  • More customers can access 5G         │
│  • More demand for our materials        │
│  • More revenue opportunities           │
│                                          │
│ What you should do:                      │
│ → Ensure procurement can scale supply   │
│ → Brief sales team on upsell timing     │
├─────────────────────────────────────────┤
│ [View Action Checklist] [Learn More]    │
└─────────────────────────────────────────┘
```

**Chart Point Hover (Timeline Event):**
```
┌──────────────────────────────────────────────────┐
│ 5G Phase 2 Upgrade - Salvador (BA)               │
│ October 20, 2024 · Coverage Event                │
├──────────────────────────────────────────────────┤
│ What happened:                                    │
│ TeleCom Brasil turned on 5G in Salvador's       │
│ downtown and nearby suburbs (Phase 2).           │
│                                                   │
│ Why it matters to us:                            │
│ • +150% spike in material demand expected        │
│ • 65.2M people now have access to 5G            │
│ • Estimated R$ 450K revenue opportunity         │
│                                                   │
│ What we need to do:                              │
│ ✅ Secure 500 RF connectors (assigned)          │
│ ⏳ Order 2 km fiber optic cable (in progress)   │
│ 🔴 URGENT: Expedite power supplies (overdue)   │
│                                                   │
│ Materials affected:                              │
│ • RF Connectors (500 units)                      │
│ • Fiber optic cable (2 km)                       │
│ • Power supplies (120 units)                     │
│                                                   │
│ Contact responsible team:                        │
│ [Procurement Team] [Operations Lead]             │
├──────────────────────────────────────────────────┤
│ [View Task] [Escalate if Delayed] [More Info]   │
└──────────────────────────────────────────────────┘
```

---

## 4. Visual Design System (Executive Professional)

### Color Palette
- **Primary (Action):** Teal (#208090) - for growth, positive momentum
- **Secondary (Investment):** Warm Orange (#E6814D) - for spending, investment
- **Status Colors:**
  - Green (#22C55E): On track, complete
  - Yellow (#FBBF24): At risk, warning
  - Red (#EF4444): Critical, overdue
- **Neutral:** Charcoal (#1F2121), Light gray (#F5F5F5), Cream (#FFFCF9)

### Typography
- **Headlines:** Bold, 18-24px (sans-serif, high contrast)
- **Labels:** Medium, 12-14px (secondary color, high readability)
- **Body:** Regular, 14px (neutral, good spacing)
- **Numbers:** Bold, 36-48px (primary metrics)

### Spacing & Layout
- **Breathing room:** 16-24px between sections
- **Card padding:** 16px consistent
- **Chart margins:** 16px padding for clarity
- **Mobile:** Stack vertically, full width

---

## 5. Accessibility & Mobile Responsive

### Mobile-First Approach
- **Breakpoints:** 
  - Mobile: 0-640px (single column, full width)
  - Tablet: 640-1024px (2 columns)
  - Desktop: 1024px+ (3+ columns)

### Accessibility
- **Contrast:** All text ≥ 4.5:1 (WCAG AA)
- **Keyboard navigation:** Tab through all interactive elements
- **Screen reader:** All charts have text alternatives
- **Focus indicators:** Visible outline on all buttons
- **Hover states:** Always clear, no hidden interactions

### Touch-Friendly
- **Button size:** Min 44px x 44px (mobile standard)
- **Tap targets:** 16px+ padding
- **Scroll areas:** Smooth, momentum-based
- **Gestures:** Swipe, pinch (if applicable)

---

## 6. Performance & Loading States

### Progressive Disclosure
1. **Skeleton loaders** for each section
2. **KPI cards** load first (most important)
3. **Charts** load with animations
4. **Timeline** loads incrementally
5. **Map** loads last (most complex)

### Error States
```
⚠️ Could not load coverage data
We had trouble fetching the latest information.
[Retry] [Contact Support]
```

---

## 7. Interactive Features to Include

- ✅ Click charts to filter other sections
- ✅ Filter controls affect all widgets in real-time
- ✅ Drag-and-drop tasks in checklist
- ✅ Export dashboard as PDF (for emails/reports)
- ✅ Share dashboard via URL with current filters
- ✅ Real-time data refresh (option to pause)
- ✅ Dark mode toggle (for evening reviews)
- ✅ Customizable widget order (drag panels)
- ✅ Print-optimized layout

---

## 8. Next Steps for Implementation

1. **Backend API:**
   - Create `/api/storytelling/features/5g` endpoint
   - Return typed data per `FiveGFeaturePayload` interface
   - Add query params for filtering (date range, event type, etc.)

2. **Frontend Components:**
   - Recharts for coverage trend (dual-axis)
   - Radix UI for accessible dropdowns/filters
   - Mapbox for regional impact map
   - Custom timeline component (HTML canvas or SVG)
   - Tailwind CSS for responsive design

3. **Data Integration:**
   - Connect to ANATEL API for real 5G milestones
   - Mock data for development/demo
   - Scheduled data refresh (hourly/daily)

4. **Testing:**
   - Usability testing with C-level users
   - Performance testing (Lighthouse 90+)
   - Accessibility audit (WCAG 2.1 AA compliance)
   - Cross-browser testing (Chrome, Safari, Firefox, Edge)

---

## Summary: The Executive Experience

A C-level user opens `/features/5g` and immediately sees:

1. **Top summary:** "We're covering 50% more cities, investment up to R$ 2.4B, demand up +185%, 8 action items pending"
2. **Trend:** "Coverage is accelerating, especially in Northeast region over last 3 months"
3. **Events:** "Major milestone: Salvador Phase 2 created +150% material spike"
4. **Map:** "High-impact regions highlighted; we should focus procurement there"
5. **Future:** "Next 90 days: expect 180 more municipalities, major revenue opportunity"
6. **Action:** "Here are 8 things teams are doing—one is overdue (power supplies)"
7. **Sales:** "R$ 450K opportunity with Salvador expansion—close this by Nov 30"

**All with plain language, rich tooltips, and professional design.**

No jargon. No confusion. Just decision-ready data storytelling.

/* 
=============================================================================
5G FEATURE PAGE - REACT COMPONENT ARCHITECTURE
=============================================================================

This file outlines the component structure for a production-ready 5G feature page
targeting C-level executives with rich data storytelling and interactive widgets.

STACK: React 18+ | TypeScript | Recharts | Tailwind CSS | Radix UI
*/

// ============================================================================
// COMPONENT HIERARCHY
// ============================================================================

FiveGFeaturePage (Main Container)
├── Header / Breadcrumb
├── PageTitle & Description
├── HeroSection
│   ├── KPICard (Coverage Growth)
│   ├── KPICard (Investment)
│   ├── KPICard (Demand Uplift)
│   └── KPICard (Action Items)
├── FilterBar
│   ├── EventTypeFilter (All, Coverage, License, Upgrade)
│   ├── DepartmentFilter (All, Procurement, Operations, Sales)
│   ├── DateRangeFilter
│   └── PriorityFilter
├── CoverageTrendSection
│   ├── ChartTitle & Description
│   └── DualAxisChart (Municipalities + Investment + Events)
├── EventsTimelineSection
│   ├── TimelineTitle
│   └── HorizontalTimeline
│       └── EventCard[] (hoverable, color-coded)
├── RegionalImpactSection
│   ├── MapView (primary) | ListView (fallback)
│   └── RegionCard[] (clickable)
├── ProjectionsSection
│   ├── ProjectionCard (30-day)
│   ├── ProjectionCard (60-day)
│   └── ProjectionCard (90-day)
├── ActionChecklistSection
│   ├── DepartmentGroup (Procurement)
│   │   └── ActionCard[]
│   ├── DepartmentGroup (Operations)
│   │   └── ActionCard[]
│   └── DepartmentGroup (Sales)
│       └── ActionCard[]
├── SalesNarrativeBox
└── Footer (Data Source, Last Updated, Export Options)

// ============================================================================
// DATA STRUCTURE & TYPES
// ============================================================================

interface FiveGFeaturePayload {
  coverageTrend: FiveGCoveragePoint[];
  events: FiveGEvent[];
  projections: ProjectionScenario[];
  recommendations: FiveGRecommendation[];
  metadata: {
    lastUpdated: string;
    dataSource: string;
    confidence: number; // 0-100
  };
}

interface FiveGCoveragePoint {
  date: string;           // "2024-10-15"
  municipalities: number;
  populationCovered: number;
  investmentMillions: number;
}

interface FiveGEvent {
  id: string;
  date: string;           // "2024-10-20"
  type: 'coverage' | 'license' | 'upgrade';
  title: string;          // e.g., "Salvador Phase 2 Upgrade"
  description: string;
  region: string;
  demandImpact: number;   // +150
  demandImpactPercentage: number; // +150%
  severity: 'high' | 'medium' | 'low';
  materialsAffected: {
    name: string;
    quantity: number;
    unit: string;
  }[];
  revenueOpportunity: number; // R$ thousands
  relatedTasks: string[]; // Task IDs
}

interface ProjectionScenario {
  horizon: string;        // "30-day" | "60-day" | "90-day"
  additionalMunicipalities: number;
  demandUplift: number;   // %
  estimatedRevenue: number; // R$ thousands
  confidence: number;     // 0-100%
  narrative: string;
  assumptions: string[];
  recommendedActions: string[];
}

interface FiveGRecommendation {
  id: string;
  title: string;
  owner: 'Procurement' | 'Operations' | 'Sales';
  action: string;
  dueDate: string;
  status: 'pending' | 'in-progress' | 'at-risk' | 'complete';
  priority: 'high' | 'medium' | 'low';
  relatedEvent: string;   // Event ID
  assignee?: {
    name: string;
    email: string;
    avatar?: string;
  };
}

// ============================================================================
// COMPONENT: KPI CARD (Hero Metrics)
// ============================================================================

interface KPICardProps {
  icon: React.ReactNode;
  title: string;
  value: string | number;
  unit?: string;
  trend?: {
    direction: 'up' | 'down';
    percentage: number;
  };
  tooltip: string;
  contextInfo?: string;
  onClick?: () => void;
  action?: {
    label: string;
    onClick: () => void;
  };
}

/*
EXAMPLE USAGE:
<KPICard
  icon={<Globe className="w-6 h-6" />}
  title="Coverage Growth"
  value={900}
  unit="municipalities"
  trend={{ direction: 'up', percentage: 50 }}
  tooltip="This represents a 50% increase from last year..."
  contextInfo="Industry avg: 28%"
  action={{ label: "View Checklist", onClick: scrollToChecklist }}
/>

RENDERING:
┌─────────────────────────────┐
│  🌐 Coverage Growth         │
│                             │
│  900 municipalities         │
│  ↑ 50% growth              │
│                             │
│  Industry avg: 28%         │
│  [View Checklist]           │
│                             │
│  ℹ️ Hover for details...    │
└─────────────────────────────┘

HOVER TOOLTIP:
┌──────────────────────────────────────┐
│ Coverage Growth: 900 municipalities  │
├──────────────────────────────────────┤
│ We added 300 cities to 5G coverage  │
│ in the last 12 months (50% growth). │
│                                      │
│ Industry average: 28%               │
│ Our growth: 50% (outpacing market!) │
│                                      │
│ This means:                          │
│ • More customers can access 5G      │
│ • More demand for our materials    │
│ • More revenue opportunities        │
│                                      │
│ What you should do:                  │
│ → Ensure procurement can scale     │
│ → Brief sales team on upsell       │
├──────────────────────────────────────┤
│ [View Action Checklist] [Learn More] │
└──────────────────────────────────────┘
*/

const KPICard: React.FC<KPICardProps> = ({
  icon,
  title,
  value,
  unit,
  trend,
  tooltip,
  contextInfo,
  onClick,
  action,
}) => {
  const [isHovered, setIsHovered] = React.useState(false);

  return (
    <div
      className="bg-white rounded-lg border border-gray-200 p-6 hover:shadow-md transition-all cursor-pointer"
      onMouseEnter={() => setIsHovered(true)}
      onMouseLeave={() => setIsHovered(false)}
      onClick={onClick}
      role="article"
      aria-label={`${title}: ${value} ${unit || ''}`}
    >
      {/* Icon + Title */}
      <div className="flex items-center gap-2 mb-4">
        <div className="text-teal-600">{icon}</div>
        <h3 className="text-sm font-medium text-gray-700">{title}</h3>
      </div>

      {/* Primary Metric */}
      <div className="mb-2">
        <p className="text-4xl font-bold text-slate-900">{value}</p>
        {unit && <p className="text-xs text-gray-600 mt-1">{unit}</p>}
      </div>

      {/* Trend Indicator */}
      {trend && (
        <div className={`flex items-center gap-1 mb-3 ${trend.direction === 'up' ? 'text-green-600' : 'text-red-600'}`}>
          {trend.direction === 'up' ? '↑' : '↓'} {trend.percentage}%
        </div>
      )}

      {/* Context Info */}
      {contextInfo && <p className="text-xs text-gray-600 mb-3">{contextInfo}</p>}

      {/* Action Button */}
      {action && (
        <button
          className="w-full px-3 py-2 text-xs font-medium text-teal-600 bg-teal-50 rounded hover:bg-teal-100 transition-colors"
          onClick={(e) => {
            e.stopPropagation();
            action.onClick();
          }}
        >
          {action.label} →
        </button>
      )}

      {/* Tooltip Indicator */}
      {isHovered && (
        <div className="absolute bottom-full left-0 mb-2 w-80 bg-gray-900 text-white text-xs rounded-lg p-4 shadow-lg z-50 pointer-events-none">
          <p className="font-semibold mb-2">{title}</p>
          <p className="mb-2">{tooltip}</p>
          {action && <p className="text-teal-300 text-xs">[Click to {action.label}]</p>}
        </div>
      )}
    </div>
  );
};

// ============================================================================
// COMPONENT: COVERAGE TREND CHART (Dual-Axis with Events)
// ============================================================================

interface CoverageTrendChartProps {
  data: FiveGCoveragePoint[];
  events: FiveGEvent[];
  onEventClick?: (eventId: string) => void;
}

/*
FEATURES:
- Left axis: Municipalities (teal area chart)
- Right axis: Investment in R$ Millions (orange line)
- Event markers on timeline
- Smooth hover with context tooltip
- Mobile responsive
- Legend is interactive (click to toggle)
*/

const CoverageTrendChart: React.FC<CoverageTrendChartProps> = ({
  data,
  events,
  onEventClick,
}) => {
  const [activeMetrics, setActiveMetrics] = React.useState<Set<string>>(
    new Set(['municipalities', 'investment'])
  );

  const toggleMetric = (metric: string) => {
    const newActive = new Set(activeMetrics);
    if (newActive.has(metric)) {
      newActive.delete(metric);
    } else {
      newActive.add(metric);
    }
    setActiveMetrics(newActive);
  };

  const CustomTooltip = ({ active, payload }: any) => {
    if (!active || !payload) return null;

    const dataPoint = payload[0]?.payload;
    const relatedEvent = events.find(e => e.date === dataPoint.date);

    return (
      <div className="bg-white border border-gray-200 rounded-lg p-3 shadow-lg">
        <p className="font-semibold text-sm text-gray-900">{dataPoint.date}</p>
        
        {payload.map((item: any) => (
          <p key={item.name} className="text-xs" style={{ color: item.color }}>
            {item.name}: {item.value.toLocaleString()}
          </p>
        ))}

        {relatedEvent && (
          <div className="mt-2 pt-2 border-t border-gray-200">
            <p className="font-semibold text-xs text-gray-900">{relatedEvent.title}</p>
            <p className="text-xs text-gray-600">Demand Impact: +{relatedEvent.demandImpactPercentage}%</p>
            <button
              className="mt-1 text-xs text-teal-600 hover:text-teal-700 font-medium"
              onClick={() => onEventClick?.(relatedEvent.id)}
            >
              View Details →
            </button>
          </div>
        )}
      </div>
    );
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <div className="mb-4">
        <h2 className="text-lg font-semibold text-gray-900 mb-2">Coverage Trend (12 Months)</h2>
        <p className="text-sm text-gray-600 mb-4">
          Municipalities covered and investment spending over time. Hover to see events.
        </p>

        {/* Interactive Legend */}
        <div className="flex gap-4 mb-4">
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={activeMetrics.has('municipalities')}
              onChange={() => toggleMetric('municipalities')}
              className="w-4 h-4"
            />
            <span className="text-sm text-gray-700">Municipalities (Area)</span>
            <div className="w-4 h-4 bg-teal-500 rounded"></div>
          </label>
          <label className="flex items-center gap-2 cursor-pointer">
            <input
              type="checkbox"
              checked={activeMetrics.has('investment')}
              onChange={() => toggleMetric('investment')}
              className="w-4 h-4"
            />
            <span className="text-sm text-gray-700">Investment (Line)</span>
            <div className="w-4 h-4 bg-orange-500 rounded"></div>
          </label>
        </div>
      </div>

      {/* Recharts Chart */}
      <ResponsiveContainer width="100%" height={300}>
        <ComposedChart data={data} margin={{ top: 5, right: 30, left: 0, bottom: 5 }}>
          <CartesianGrid strokeDasharray="3 3" stroke="#e0e0e0" />
          <XAxis dataKey="date" tick={{ fontSize: 12 }} />
          <YAxis
            yAxisId="left"
            label={{ value: 'Municipalities', angle: -90, position: 'insideLeft' }}
            tick={{ fontSize: 12 }}
          />
          <YAxis
            yAxisId="right"
            orientation="right"
            label={{ value: 'Investment (R$ Millions)', angle: 90, position: 'insideRight' }}
            tick={{ fontSize: 12 }}
          />
          <Tooltip content={<CustomTooltip />} />
          <Legend />

          {activeMetrics.has('municipalities') && (
            <Area
              yAxisId="left"
              type="monotone"
              dataKey="municipalities"
              fill="#208090"
              stroke="#208090"
              fillOpacity={0.3}
              name="Municipalities"
            />
          )}

          {activeMetrics.has('investment') && (
            <Line
              yAxisId="right"
              type="monotone"
              dataKey="investmentMillions"
              stroke="#E6814D"
              strokeWidth={2}
              name="Investment"
              dot={false}
            />
          )}

          {/* Event Markers */}
          {events.map((event) => (
            <ReferenceLine
              key={event.id}
              x={event.date}
              stroke={
                event.severity === 'high'
                  ? '#EF4444'
                  : event.severity === 'medium'
                  ? '#FBBF24'
                  : '#22C55E'
              }
              strokeDasharray="5 5"
              onClick={() => onEventClick?.(event.id)}
              label={{
                value: event.title,
                position: 'top',
                fill: '#666',
                fontSize: 10,
                cursor: 'pointer',
              }}
            />
          ))}
        </ComposedChart>
      </ResponsiveContainer>

      {/* Chart Legend */}
      <div className="mt-4 text-xs text-gray-600">
        <p>📌 Vertical lines indicate major events (license awards, upgrades, etc.)</p>
        <p>Color intensity: 🔴 High impact | 🟡 Medium impact | 🟢 Low impact</p>
      </div>
    </div>
  );
};

// ============================================================================
// COMPONENT: EVENTS TIMELINE
// ============================================================================

interface EventsTimelineProps {
  events: FiveGEvent[];
  onEventClick?: (eventId: string) => void;
  selectedEventId?: string;
}

/*
FEATURES:
- Horizontal scrollable timeline
- Color-coded by severity
- Rich hover tooltips with materials, impact, actions
- Filter support (type, priority)
- Touch-friendly scroll
- Keyboard navigation
*/

const EventsTimeline: React.FC<EventsTimelineProps> = ({
  events,
  onEventClick,
  selectedEventId,
}) => {
  const scrollContainerRef = React.useRef<HTMLDivElement>(null);

  const scroll = (direction: 'left' | 'right') => {
    if (scrollContainerRef.current) {
      scrollContainerRef.current.scrollBy({
        left: direction === 'left' ? -300 : 300,
        behavior: 'smooth',
      });
    }
  };

  const getSeverityColor = (severity: 'high' | 'medium' | 'low') => {
    switch (severity) {
      case 'high':
        return 'border-l-4 border-red-500 bg-red-50';
      case 'medium':
        return 'border-l-4 border-yellow-500 bg-yellow-50';
      case 'low':
        return 'border-l-4 border-green-500 bg-green-50';
    }
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-4">5G Events Timeline</h2>

      <div className="relative">
        {/* Scroll Buttons */}
        <button
          onClick={() => scroll('left')}
          className="absolute left-0 top-1/2 -translate-y-1/2 z-10 bg-white border border-gray-200 rounded-full p-2 hover:bg-gray-50"
          aria-label="Scroll left"
        >
          ←
        </button>

        {/* Timeline Container */}
        <div
          ref={scrollContainerRef}
          className="flex gap-4 overflow-x-auto pb-2 px-12"
          style={{ scrollBehavior: 'smooth' }}
        >
          {events.map((event) => (
            <div
              key={event.id}
              className={`flex-shrink-0 w-64 p-4 rounded-lg ${getSeverityColor(event.severity)} cursor-pointer transition-all hover:shadow-lg ${
                selectedEventId === event.id ? 'ring-2 ring-teal-500' : ''
              }`}
              onClick={() => onEventClick?.(event.id)}
              role="button"
              tabIndex={0}
              onKeyDown={(e) => e.key === 'Enter' && onEventClick?.(event.id)}
            >
              {/* Date & Type */}
              <div className="flex items-center justify-between mb-2">
                <span className="text-xs font-semibold text-gray-700">{event.date}</span>
                <span className="text-xs bg-white px-2 py-1 rounded border border-gray-200">
                  {event.type === 'coverage' ? '🌐' : event.type === 'license' ? '📋' : '⚙️'} {event.type}
                </span>
              </div>

              {/* Title & Description */}
              <h3 className="font-semibold text-sm text-gray-900 mb-2">{event.title}</h3>
              <p className="text-xs text-gray-700 mb-2">{event.region}</p>

              {/* Demand Impact Badge */}
              <div className="inline-block mb-2">
                <span
                  className={`text-xs font-bold px-2 py-1 rounded ${
                    event.severity === 'high'
                      ? 'bg-red-200 text-red-900'
                      : event.severity === 'medium'
                      ? 'bg-yellow-200 text-yellow-900'
                      : 'bg-green-200 text-green-900'
                  }`}
                >
                  Demand: +{event.demandImpactPercentage}%
                </span>
              </div>

              {/* Materials Count */}
              <p className="text-xs text-gray-600 mb-2">
                Materials: {event.materialsAffected.length} items
              </p>

              {/* Revenue Opportunity */}
              {event.revenueOpportunity > 0 && (
                <p className="text-xs font-semibold text-teal-600 mb-2">
                  💰 ~R$ {event.revenueOpportunity}K opportunity
                </p>
              )}

              {/* View Details Button */}
              <button className="text-xs text-teal-600 font-medium hover:text-teal-700">
                Details →
              </button>
            </div>
          ))}
        </div>

        {/* Scroll Right Button */}
        <button
          onClick={() => scroll('right')}
          className="absolute right-0 top-1/2 -translate-y-1/2 z-10 bg-white border border-gray-200 rounded-full p-2 hover:bg-gray-50"
          aria-label="Scroll right"
        >
          →
        </button>
      </div>

      {/* Info */}
      <p className="text-xs text-gray-600 mt-4">
        💡 Tip: Click an event to see full details and related action items.
      </p>
    </div>
  );
};

// ============================================================================
// COMPONENT: ACTION CHECKLIST (By Department)
// ============================================================================

interface ActionChecklistProps {
  recommendations: FiveGRecommendation[];
  onTaskUpdate?: (taskId: string, newStatus: string) => void;
}

const ActionChecklist: React.FC<ActionChecklistProps> = ({
  recommendations,
  onTaskUpdate,
}) => {
  const [expandedOwner, setExpandedOwner] = React.useState<string | null>('Procurement');

  const groupedByOwner = React.useMemo(() => {
    return recommendations.reduce((acc, rec) => {
      if (!acc[rec.owner]) acc[rec.owner] = [];
      acc[rec.owner].push(rec);
      return acc;
    }, {} as Record<string, FiveGRecommendation[]>);
  }, [recommendations]);

  const getDaysUntilDue = (dueDate: string): number => {
    const due = new Date(dueDate);
    const today = new Date();
    return Math.ceil((due.getTime() - today.getTime()) / (1000 * 3600 * 24));
  };

  const getUrgencyColor = (daysUntilDue: number, status: string) => {
    if (status === 'complete') return 'bg-green-50 border-l-4 border-green-500';
    if (status === 'at-risk' || daysUntilDue <= 0) return 'bg-red-50 border-l-4 border-red-500';
    if (daysUntilDue <= 2) return 'bg-yellow-50 border-l-4 border-yellow-500';
    return 'bg-gray-50 border-l-4 border-gray-300';
  };

  const statusIcon = (status: string) => {
    switch (status) {
      case 'complete':
        return '✅';
      case 'in-progress':
        return '⏳';
      case 'at-risk':
        return '🔴';
      default:
        return '📌';
    }
  };

  return (
    <div className="bg-white rounded-lg border border-gray-200 p-6">
      <h2 className="text-lg font-semibold text-gray-900 mb-4">Action Checklist</h2>

      {Object.entries(groupedByOwner).map(([owner, tasks]) => {
        const isExpanded = expandedOwner === owner;
        const pendingCount = tasks.filter(t => t.status === 'pending').length;
        const atRiskCount = tasks.filter(t => t.status === 'at-risk').length;

        return (
          <div key={owner} className="mb-4 border border-gray-200 rounded-lg">
            {/* Department Header */}
            <button
              onClick={() => setExpandedOwner(isExpanded ? null : owner)}
              className="w-full px-4 py-3 flex items-center justify-between hover:bg-gray-50 transition-colors"
            >
              <div className="flex items-center gap-2">
                <span className="text-lg">{owner === 'Procurement' ? '📦' : owner === 'Operations' ? '⚙️' : '📢'}</span>
                <span className="font-semibold text-gray-900">{owner}</span>
                <span className="text-sm text-gray-600">({tasks.length} actions)</span>
                {pendingCount > 0 && <span className="text-xs bg-yellow-100 text-yellow-800 px-2 py-1 rounded">{pendingCount} pending</span>}
                {atRiskCount > 0 && <span className="text-xs bg-red-100 text-red-800 px-2 py-1 rounded ml-1">{atRiskCount} at risk</span>}
              </div>
              <span className="text-gray-600">{isExpanded ? '▼' : '▶'}</span>
            </button>

            {/* Task List */}
            {isExpanded && (
              <div className="border-t border-gray-200 divide-y">
                {tasks.map((task) => {
                  const daysUntilDue = getDaysUntilDue(task.dueDate);

                  return (
                    <div
                      key={task.id}
                      className={`p-4 ${getUrgencyColor(daysUntilDue, task.status)}`}
                    >
                      <div className="flex items-start justify-between mb-2">
                        <div className="flex items-start gap-2 flex-1">
                          <span className="text-lg mt-1">{statusIcon(task.status)}</span>
                          <div>
                            <h4 className="font-semibold text-gray-900 text-sm">{task.title}</h4>
                            <p className="text-xs text-gray-600 mt-1">{task.action}</p>
                          </div>
                        </div>
                        <div className="flex gap-2">
                          <select
                            value={task.status}
                            onChange={(e) => onTaskUpdate?.(task.id, e.target.value)}
                            className="text-xs border border-gray-300 rounded px-2 py-1 hover:border-teal-500"
                          >
                            <option value="pending">Pending</option>
                            <option value="in-progress">In Progress</option>
                            <option value="at-risk">At Risk</option>
                            <option value="complete">Complete</option>
                          </select>
                        </div>
                      </div>

                      {/* Due Date & Assignee */}
                      <div className="flex items-center justify-between text-xs text-gray-600 ml-6">
                        <span>
                          📅 Due: {task.dueDate} ({daysUntilDue > 0 ? `in ${daysUntilDue} days` : daysUntilDue === 0 ? 'Today!' : 'OVERDUE'})
                        </span>
                        {task.assignee && (
                          <span className="flex items-center gap-1">
                            {task.assignee.avatar && <img src={task.assignee.avatar} alt="" className="w-4 h-4 rounded-full" />}
                            {task.assignee.name}
                          </span>
                        )}
                      </div>

                      {/* Quick Actions */}
                      <div className="flex gap-2 mt-2 ml-6">
                        <button className="text-xs text-teal-600 font-medium hover:text-teal-700">
                          [View Task]
                        </button>
                        {task.status === 'at-risk' && (
                          <button className="text-xs text-red-600 font-medium hover:text-red-700">
                            [Escalate]
                          </button>
                        )}
                      </div>
                    </div>
                  );
                })}
              </div>
            )}
          </div>
        );
      })}

      {/* Summary Footer */}
      <div className="mt-4 p-3 bg-blue-50 rounded-lg border border-blue-200">
        <p className="text-xs text-blue-900">
          💡 <strong>Next Steps:</strong> {recommendations.filter(r => r.status !== 'complete').length} items pending completion.
          {recommendations.filter(r => r.status === 'at-risk').length > 0 && (
            <> <strong className="text-red-700">{recommendations.filter(r => r.status === 'at-risk').length} items at risk</strong> - escalate if needed.</>
          )}
        </p>
      </div>
    </div>
  );
};

// ============================================================================
// EXPORT: Main Page Component
// ============================================================================

export {
  KPICard,
  CoverageTrendChart,
  EventsTimeline,
  ActionChecklist,
};

export type {
  FiveGFeaturePayload,
  FiveGCoveragePoint,
  FiveGEvent,
  ProjectionScenario,
  FiveGRecommendation,
};

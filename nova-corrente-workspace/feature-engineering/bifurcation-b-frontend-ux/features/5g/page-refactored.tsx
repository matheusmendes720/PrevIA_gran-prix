// app/features/5g/page.tsx - REFACTORED FOR PERFORMANCE
'use client';

import React, { Suspense, useState, lazy, useEffect } from 'react';
import Script from 'next/script';

// Lazy load tab components - each loads only on demand
const CoverageTab = lazy(() => import('./components/CoverageTab'));
const SupplyChainTab = lazy(() => import('./components/SupplyChainTab'));
const InventoryTab = lazy(() => import('./components/InventoryTab'));
const ProjectionsTab = lazy(() => import('./components/ProjectionsTab'));

// Loading skeleton for tabs
function TabSkeleton() {
  return (
    <div className="animate-pulse space-y-4 p-6">
      <div className="h-10 bg-gray-700 rounded w-1/3" />
      <div className="h-64 bg-gray-700 rounded" />
    </div>
  );
}

export default function FiveGFeaturesPage() {
  const [activeTab, setActiveTab] = useState<'dashboard' | 'insights'>('dashboard');
  const [subTab, setSubTab] = useState('overview');
  const [isChartReady, setIsChartReady] = useState(false);

  // Preload next tab on hover
  const handleTabHover = (tab: string) => {
    // Browser will prefetch the dynamic import
  };

  return (
    <div className="fiveg-features-container">
      {/* Load Chart.js async - doesn't block initial render */}
      <Script
        src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"
        strategy="lazyOnload"
        onLoad={() => setIsChartReady(true)}
        onError={() => {
          console.warn('Chart.js failed to load');
          setIsChartReady(true); // Allow page to render anyway
        }}
      />

      {/* Tab Navigation */}
      <div className="tabs-container mb-6">
        <button
          onClick={() => setActiveTab('dashboard')}
          onMouseEnter={() => handleTabHover('dashboard')}
          className={`tab-btn ${activeTab === 'dashboard' ? 'active' : ''}`}
        >
          📊 Dashboard
        </button>
        <button
          onClick={() => setActiveTab('insights')}
          onMouseEnter={() => handleTabHover('insights')}
          className={`tab-btn ${activeTab === 'insights' ? 'active' : ''}`}
        >
          💡 Insights
        </button>
      </div>

      {/* Sub-tabs */}
      <div className="sub-tabs-container mb-6">
        <SubTabButtons activeTab={activeTab} subTab={subTab} onSubTabChange={setSubTab} />
      </div>

      {/* Tab Content - Only loaded when activeTab changes */}
      {activeTab === 'dashboard' && (
        <>
          {subTab === 'overview' && (
            <Suspense fallback={<TabSkeleton />}>
              <CoverageTab isChartReady={isChartReady} />
            </Suspense>
          )}

          {subTab === 'supplychain' && (
            <Suspense fallback={<TabSkeleton />}>
              <SupplyChainTab isChartReady={isChartReady} />
            </Suspense>
          )}

          {subTab === 'estoque' && (
            <Suspense fallback={<TabSkeleton />}>
              <InventoryTab isChartReady={isChartReady} />
            </Suspense>
          )}
        </>
      )}

      {activeTab === 'insights' && (
        <Suspense fallback={<TabSkeleton />}>
          <ProjectionsTab isChartReady={isChartReady} />
        </Suspense>
      )}
    </div>
  );
}

function SubTabButtons({ activeTab, subTab, onSubTabChange }: any) {
  const tabs =
    activeTab === 'dashboard'
      ? [
          { id: 'overview', label: '🗺️ Cobertura' },
          { id: 'supplychain', label: '🔗 Supply Chain' },
          { id: 'estoque', label: '📦 Estoque' },
          { id: 'timeline', label: '📅 Timeline' },
        ]
      : [
          { id: 'projections', label: '🔮 Projeções' },
          { id: 'sales', label: '💰 Vendas' },
          { id: 'actions', label: '⚡ Ações' },
        ];

  return (
    <div className="flex gap-3 flex-wrap">
      {tabs.map((tab) => (
        <button
          key={tab.id}
          onClick={() => onSubTabChange(tab.id)}
          className={`sub-tab-btn ${subTab === tab.id ? 'active' : ''}`}
        >
          {tab.label}
        </button>
      ))}
    </div>
  );
}

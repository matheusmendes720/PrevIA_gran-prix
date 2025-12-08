# Next.js Heavy Page Performance Optimization

## Quick Wins for Your 5G Dashboard

### 1. **Break into Smaller Client Components**

Instead of one massive 274KB client component:

```typescript
// app/features/5g/page.tsx (Server Component)
import { Suspense } from 'react';
import CoverageTab from './components/CoverageTab';
import SupplyChainTab from './components/SupplyChainTab';
import InventoryTab from './components/InventoryTab';

export default function FiveGPage() {
  return (
    <div>
      <Suspense fallback={<TabSkeleton />}>
        <CoverageTab />
      </Suspense>
      
      <Suspense fallback={<TabSkeleton />}>
        <SupplyChainTab />
      </Suspense>
      
      <Suspense fallback={<TabSkeleton />}>
        <InventoryTab />
      </Suspense>
    </div>
  );
}
```

### 2. **Lazy Load Charts on Tab Switch**

```typescript
'use client';
import dynamic from 'next/dynamic';
import { useState } from 'react';

const CoverageChart = dynamic(() => import('./CoverageChart'), {
  loading: () => <ChartSkeleton />
});

export function CoverageTab() {
  const [isVisible, setIsVisible] = useState(false);
  
  return (
    <div onViewportEnter={() => setIsVisible(true)}>
      {isVisible && <CoverageChart />}
    </div>
  );
}
```

### 3. **Extract Chart Configs to Data File**

Move all chart configuration objects out of the component:

```typescript
// lib/chartConfigs.ts
export const COVERAGE_CHART_CONFIG = {
  type: 'line',
  data: { ... },
  options: { ... }
};

export const SUPPLY_CHAIN_CONFIG = { ... };
```

### 4. **Optimize Chart.js Loading**

```typescript
'use client';

// Load Chart.js only once globally
if (typeof window !== 'undefined' && !window.Chart) {
  import('chart.js').then(module => {
    window.Chart = module.Chart;
  });
}

// OR use async/defer properly
export function ChartScript() {
  return (
    <script
      async
      defer
      src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"
      onLoad={() => window.chartReady = true}
    />
  );
}
```

### 5. **Use Intersection Observer for Lazy Rendering**

```typescript
'use client';
import { useRef, useEffect, useState } from 'react';

export function LazyChart({ id, ChartComponent }) {
  const ref = useRef(null);
  const [isVisible, setIsVisible] = useState(false);
  
  useEffect(() => {
    const observer = new IntersectionObserver(([entry]) => {
      if (entry.isIntersecting) {
        setIsVisible(true);
        observer.unobserve(entry.target);
      }
    });
    
    if (ref.current) observer.observe(ref.current);
    return () => observer.disconnect();
  }, []);
  
  return (
    <div ref={ref}>
      {isVisible && <ChartComponent id={id} />}
    </div>
  );
}
```

### 6. **Code Split by Tab**

```typescript
// Split page.tsx into tab-specific files
// features/5g/components/
//   ├── CoverageTab.tsx (only loads coverage chart code)
//   ├── SupplyChainTab.tsx
//   ├── InventoryTab.tsx
//   └── ProjectionsTab.tsx
```

### 7. **Add Route Segment Config**

```typescript
// app/features/5g/layout.tsx
export const dynamic = 'force-dynamic'; // Or 'force-static' if data is cached
export const revalidate = 3600; // ISR revalidation

// Or for specific pages:
export const experimental_ppr = true; // Partial Pre-Rendering
```

### 8. **Memoize Chart Initializers**

```typescript
'use client';
import { useCallback, useMemo } from 'react';

export function useCoverageChart() {
  return useMemo(() => {
    // Expensive chart config/calculation only once
    return computeCoverageChart();
  }, []); // Only compute once on mount
}
```

## Rendering Timeline Optimization

### Before (Current)
```
1. Load page.tsx (274 KB)
2. Request Chart.js script
3. Wait for Chart.js (network request)
4. Parse & evaluate all 28 chart configs
5. Initialize all charts synchronously
6. Display page
⏱ Total: 3-8 seconds (user sees blank page)
```

### After (Optimized)
```
1. Load page.tsx server component (~50 KB chunks)
2. Show page shell immediately
3. Each tab loads on demand (dynamic imports)
4. Chart.js loads in parallel via Script async
5. Charts initialize only when tab visible
6. Next tab preloads on tab hover
⏱ Total: ~500ms to interactive + progressive loading
```

## Performance Metrics

### Current Issues
- **LCP**: 3-8s (waiting for Chart.js + chart render)
- **FCP**: 2-5s (waiting for all initializers)
- **TTI**: 5-8s (all charts must initialize)
- **Bundle**: 268 KB (all charts loaded at once)

### Target After Optimization
- **LCP**: <1s (show page shell + first chart)
- **FCP**: <500ms (show page structure)
- **TTI**: <2s (first tab interactive)
- **Bundle**: ~60 KB initial (rest lazy-loaded)

## Implementation Priority

1. ✅ **URGENT**: Fix syntax error (missing closing braces)
2. 🔴 **HIGH**: Split into tab components + lazy loading
3. 🟡 **MEDIUM**: Optimize Chart.js loading + memoization
4. 🟢 **LOW**: Add Intersection Observer + preloading

## Next.js-Specific Optimizations

```typescript
// next.config.js
const nextConfig = {
  experimental: {
    optimizePackageImports: ["chart.js"],
    dynamicIO: true, // Enable dynamic i/o for better streaming
  },
  compress: true,
  swcMinify: true,
  productionBrowserSourceMaps: false,
  staticPageGenerationTimeout: 300,
};
```

## Monitoring

Add performance monitoring:

```typescript
'use client';
import { useEffect } from 'react';

export function PerformanceMonitor() {
  useEffect(() => {
    // Measure Core Web Vitals
    import('web-vitals').then(({ getCLS, getFID, getFCP, getLCP, getTTFB }) => {
      getCLS(console.log);
      getFID(console.log);
      getFCP(console.log);
      getLCP(console.log);
      getTTFB(console.log);
    });
  }, []);
  
  return null;
}
```

---

## Summary

**Your page is heavy because:**
- 268 KB of unoptimized code loaded immediately
- 28 charts initialized synchronously
- Waiting for external Chart.js library
- No code splitting or lazy loading
- All functionality runs client-side

**Fix it by:**
1. Fix syntax error (missing braces)
2. Split into tab-based components
3. Load charts dynamically on tab switch
4. Use Intersection Observer for viewport-based loading
5. Optimize Chart.js loading strategy
6. Extract configs to separate file
7. Add memoization where needed

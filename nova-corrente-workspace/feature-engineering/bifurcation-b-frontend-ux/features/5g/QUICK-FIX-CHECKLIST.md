# QUICK FIXES - CHECKLIST

## 🔴 IMMEDIATE (Do First)

### 1. Fix Syntax Error
- [ ] Open `page.tsx` at line 2932
- [ ] Find the incomplete `initializeQualityMetricsChart` function
- [ ] Add missing closing brace `}` to close the function
- [ ] Add proper `return (` statement with your JSX
- [ ] Verify file ends with `}`

**Expected fix:**
```typescript
// Before error at line ~2932
  }, []);
} // <- Missing this OR return statement

// After - should have proper return
  }, []);

  return (
    <div ref={containerRef} className="...">
      {/* JSX content */}
    </div>
  );
}
```

### 2. Test the Build
```bash
npm run dev
# Should compile without "Unexpected token `div`" error
```

---

## 🟡 SHORT TERM (Next 30 mins)

### 3. Create Tab Component Structure
```bash
mkdir -p app/features/5g/components
touch app/features/5g/components/CoverageTab.tsx
touch app/features/5g/components/SupplyChainTab.tsx
touch app/features/5g/components/InventoryTab.tsx
touch app/features/5g/components/ProjectionsTab.tsx
```

### 4. Extract Chart Configs
```bash
touch app/features/5g/lib/chartConfigs.ts
```

Move all chart config objects out of the component and into this file.

### 5. Refactor Main Page
- [ ] Use refactored `page-refactored.tsx` as template
- [ ] Replace current page.tsx with refactored version
- [ ] Implement lazy loading with `dynamic()`
- [ ] Add Suspense boundaries

---

## 🟢 MEDIUM TERM (Next session)

### 6. Optimize Chart.js Loading
- [ ] Change Script strategy from `afterInteractive` to `lazyOnload`
- [ ] Add error handling for Chart.js load failure
- [ ] Use state to track Chart.js readiness

### 7. Add Intersection Observer
```typescript
// For any chart that's not immediately visible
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
```

### 8. Add Performance Monitoring
```typescript
import { getCLS, getFID, getFCP, getLCP, getTTFB } from 'web-vitals';

useEffect(() => {
  getCLS(console.log);
  getFID(console.log);
  getFCP(console.log);
  getLCP(console.log);
  getTTFB(console.log);
}, []);
```

---

## 📊 EXPECTED IMPROVEMENTS

| Metric | Before | After |
|--------|--------|-------|
| Initial Load | 3-8s | <1s |
| Time to Interactive | 5-8s | <2s |
| Bundle Size | 268 KB | 60 KB |
| Chart.js Blocking | Yes | No |
| All Charts Loaded | Yes | On Demand |

---

## 🧪 TESTING CHECKLIST

### After Syntax Fix
- [ ] `npm run dev` runs without errors
- [ ] Page loads at `http://localhost:3003/features/5g`
- [ ] No console errors
- [ ] Charts appear (even if slowly)

### After Tab Refactoring
- [ ] Page shell loads in <500ms
- [ ] Clicking tabs shows skeleton, then chart
- [ ] Each chart loads on demand
- [ ] No chart appears until tab is active
- [ ] Chart.js loads in background
- [ ] Performance improved (check DevTools)

### After Full Optimization
- [ ] LCP < 1s (verified in Lighthouse)
- [ ] FCP < 500ms
- [ ] TTI < 2s
- [ ] No layout shift when charts load
- [ ] Mobile performs well too

---

## 🔧 CLI COMMANDS

```bash
# Check current performance
npm run build
# Look at build output size

# Start dev server
npm run dev

# Open DevTools
# - Press F12
# - Go to Performance tab
# - Start recording
# - Navigate to /features/5g
# - Stop recording
# - Analyze timeline

# Check bundle size
npm install -D next-bundle-analyzer
# Add to next.config.js and run
```

---

## 📚 FILES REFERENCE

1. **page-refactored.tsx** - Use this as your new main page.tsx
2. **CoverageTab-example.tsx** - Template for other tab components
3. **next-perf-tips.md** - Detailed performance strategies

---

## ⚠️ COMMON MISTAKES TO AVOID

❌ Don't load all charts at once
✅ Load charts on tab change instead

❌ Don't use `strategy="afterInteractive"` for Chart.js
✅ Use `strategy="lazyOnload"` instead

❌ Don't initialize charts synchronously
✅ Initialize charts asynchronously on demand

❌ Don't put all 28 chart initializers in one effect
✅ Separate them into individual components

❌ Don't block render waiting for Chart.js
✅ Show placeholder/skeleton while loading

❌ Don't import entire data.ts upfront if not needed
✅ Code-split data by feature area

---

## 💡 PRO TIPS

1. **Use React DevTools Profiler** to see which components are slow:
   ```
   Click Components tab → Profiler
   Record your interactions
   Look for long render times
   ```

2. **Chrome DevTools Performance**:
   ```
   F12 → Performance → Record
   Interact with tabs
   Look for Main thread blocking
   ```

3. **Next.js Analytics**:
   ```
   Install: npm install @vercel/analytics
   Import in layout.tsx
   See real Core Web Vitals
   ```

4. **Monitor Bundle Size**:
   ```
   npm run build
   Check .next/static/chunks/
   Look for files > 200KB
   Code-split them
   ```

---

## 📞 IF YOU GET STUCK

1. **Syntax Error persists**: Check for missing closing braces at EOF
2. **Charts still not loading**: Verify Chart.js loaded via Network tab
3. **Tab switching is slow**: Check if all charts initialize on tab change (they shouldn't)
4. **Bundle still large**: Check imports - ensure nothing is re-exporting everything

---

## NEXT STEPS

1. ✅ Fix syntax error (5 mins)
2. ✅ Test build (2 mins)
3. ✅ Create component structure (10 mins)
4. ✅ Split into tab components (30 mins)
5. ✅ Extract chart configs (15 mins)
6. ✅ Test and verify improvements (10 mins)

**Total time: ~1 hour for significant performance gain**

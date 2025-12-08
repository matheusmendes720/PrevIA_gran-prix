'use client';

import { useEffect } from 'react';
import { useRouter } from 'next/navigation';

/**
 * Hook to prefetch routes on hover or when component mounts
 * Improves navigation performance by preloading pages
 */
export function usePrefetch(routes: string[], trigger: 'hover' | 'mount' = 'hover') {
  const router = useRouter();

  useEffect(() => {
    if (trigger === 'mount') {
      // Prefetch all routes on mount
      routes.forEach(route => {
        router.prefetch(route);
      });
    }
  }, [routes, router, trigger]);

  const handleMouseEnter = (route: string) => {
    if (trigger === 'hover') {
      router.prefetch(route);
    }
  };

  return { handleMouseEnter };
}

/**
 * Hook to prefetch feature pages when sidebar is visible
 */
export function usePrefetchFeatures() {
  const router = useRouter();
  
  const featureRoutes = [
    '/features/temporal',
    '/features/climate',
    '/features/economic',
    '/features/5g',
    '/features/lead-time',
    '/features/sla',
    '/features/hierarchical',
    '/features/categorical',
    '/features/business',
    '/features/towers',
  ];

  useEffect(() => {
    // Prefetch all feature routes when component mounts
    // This improves navigation speed when clicking sidebar links
    const prefetchTimer = setTimeout(() => {
      featureRoutes.forEach(route => {
        router.prefetch(route);
      });
    }, 1000); // Delay to avoid blocking initial page load

    return () => clearTimeout(prefetchTimer);
  }, [router]);
}

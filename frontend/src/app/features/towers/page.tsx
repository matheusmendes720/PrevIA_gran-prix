'use client';

import React, { useEffect, useRef, useState } from 'react';
import Script from 'next/script';
import dynamic from 'next/dynamic';
import { towerService } from '@/services/towerService';
import { transformAPITowers, Tower } from './utils/towerTransform';
import WeatherLayer from './components/WeatherLayer';
import WeatherControls from './components/WeatherControls';
import WeatherForecastAnimation from './components/WeatherForecastAnimation';
import WeatherMapLayer from './components/WeatherMapLayer';
import ClimateTrends from './components/ClimateTrends';
import TimeRangeSelector, { TimeRangePreset } from './components/TimeRangeSelector';
import TemporalFilters from './components/TemporalFilters';
import MLFilters from './components/MLFilters';
import TowerCard from './components/TowerCard';
import ExecutiveDashboard from './components/ExecutiveDashboard';
import HeatMapLayer from './components/HeatMapLayer';
import MapLayers from './components/MapLayers';
import AlertPanel from './components/AlertPanel';
import { useTemporalAnimation } from './hooks/useTemporalAnimation';
import { useMapOptimization } from './hooks/useMapOptimization';
import { ErrorBoundary } from './components/ErrorBoundary';
import { exportToCSV, exportToJSON, exportToPDF } from './utils/exportUtils';

// Lazy load heavy components
const PredictiveCharts = dynamic(() => import('./components/PredictiveCharts'), { ssr: false });

export default function TowersPage() {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<any>(null);
  const markersRef = useRef<{ [key: string]: any }>({});
  const markerClusterRef = useRef<any>(null);
  const [isLeafletLoaded, setIsLeafletLoaded] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTowerId, setSelectedTowerId] = useState<string | null>(null);
  
  // Basic filters
  const [filters, setFilters] = useState({
    active: true,
    maintenance: true,
    inactive: true,
    high: true,
    medium: true,
    low: true,
  });
  const [zoneFilters, setZoneFilters] = useState<{ [key: string]: boolean }>({});
  
  // Weather state
  const [weatherEnabled, setWeatherEnabled] = useState(false);
  const [weatherMetric, setWeatherMetric] = useState<'temperature' | 'precipitation' | 'wind' | 'humidity'>('temperature');
  const [weatherTimeRange, setWeatherTimeRange] = useState<'current' | '24h' | '7d' | '30d'>('current');
  const [showWeatherMapLayer, setShowWeatherMapLayer] = useState(false);
  const [showForecastAnimation, setShowForecastAnimation] = useState(false);
  
  // Temporal state
  const [timeRange, setTimeRange] = useState({ start: '', end: '' });
  const [timeRangePreset, setTimeRangePreset] = useState<TimeRangePreset>('30d');
  const [temporalFilters, setTemporalFilters] = useState({
    maintenanceDateRange: null as { start: string; end: string } | null,
    nextMaintenanceDays: null as number | null,
    showOverdue: false,
    seasonalPattern: 'all' as 'all' | 'rainy' | 'summer' | 'dry',
  });
  
  // ML filters state
  const [mlFilters, setMLFilters] = useState({
    maintenanceRiskMin: 0,
    maintenanceRiskMax: 100,
    coverageGap: false,
    highDemand: false,
    lowDemand: false,
    fiveGCandidates: false,
    corrosionRisk: 'all' as 'all' | 'low' | 'medium' | 'high',
    disruptionRisk: 'all' as 'all' | 'low' | 'medium' | 'high',
    highValueRegions: false,
  });
  
  // Map layers state
  const [baseMap, setBaseMap] = useState<'osm' | 'satellite' | 'terrain'>('osm');
  const [showClusters, setShowClusters] = useState(false);
  const [showZoneBoundaries, setShowZoneBoundaries] = useState(false);
  const [showCoverageRadius, setShowCoverageRadius] = useState(false);
  const [heatMapType, setHeatMapType] = useState<'coverage' | 'maintenance' | 'weather' | 'economic' | '5g' | null>(null);
  
  // UI state
  const [showExecutiveDashboard, setShowExecutiveDashboard] = useState(false);
  const [showPredictiveCharts, setShowPredictiveCharts] = useState(false);
  const [sidebarTab, setSidebarTab] = useState<'filters' | 'weather' | 'temporal' | 'ml' | 'layers'>('filters');
  const [towerSortBy, setTowerSortBy] = useState<'recent' | 'priority' | 'status' | 'name'>('recent');
  const [sidebarOpen, setSidebarOpen] = useState(true);
  const [isMobile, setIsMobile] = useState(false);
  
  // Data state
  const [towers, setTowers] = useState<Tower[]>([]);
  const [filteredTowers, setFilteredTowers] = useState<Tower[]>([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState<string | null>(null);
  const [stats, setStats] = useState({
    total: 0,
    active: 0,
    maintenance: 0,
    inactive: 0,
  });
  
  // Alerts state
  const [alerts, setAlerts] = useState<Array<{
    id: string;
    type: 'critical' | 'warning' | 'info';
    title: string;
    message: string;
    timestamp: Date;
    region?: string;
    towerId?: string;
    read: boolean;
  }>>([]);
  const [alertFilter, setAlertFilter] = useState<'all' | 'critical' | 'warning' | 'info'>('all');

  // Color map for status
  const statusColors = {
    active: '#10b981',
    maintenance: '#f97316',
    inactive: '#8892b0'
  };

  // Temporal animation
  const temporalAnimation = useTemporalAnimation({
    startDate: timeRange.start || new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
    endDate: timeRange.end || new Date().toISOString().split('T')[0],
    speed: 2,
    onDateChange: (date) => {
      // Update visualization based on date
    },
  });

  // Generate fallback data when API fails
  const generateFallbackTowers = (): Tower[] => {
    const states = [
      { code: 'SP', name: 'São Paulo' },
      { code: 'RJ', name: 'Rio de Janeiro' },
      { code: 'MG', name: 'Minas Gerais' },
      { code: 'RS', name: 'Rio Grande do Sul' },
      { code: 'PR', name: 'Paraná' },
      { code: 'SC', name: 'Santa Catarina' },
      { code: 'BA', name: 'Bahia' },
      { code: 'GO', name: 'Goiás' },
      { code: 'PE', name: 'Pernambuco' },
      { code: 'CE', name: 'Ceará' },
    ];
    
    const statuses: Array<'active' | 'maintenance' | 'inactive'> = ['active', 'maintenance', 'inactive'];
    const priorities: Array<'High' | 'Medium' | 'Low'> = ['High', 'Medium', 'Low'];
    
    return Array.from({ length: 500 }, (_, i) => {
      const state = states[i % states.length];
      const lat = -14.235 + (Math.random() - 0.5) * 30;
      const lng = -51.925 + (Math.random() - 0.5) * 40;
      
      return {
        id: `NCA-${String(i + 1).padStart(6, '0')}`,
        lat,
        lng,
        zone: `Zone ${(i % 10) + 1}`,
        zoneType: ['Metro', 'Rural', 'Urban'][i % 3],
        region: state.name,
        state: state.code,
        stateName: state.name,
        status: statuses[i % statuses.length],
        height: 30 + Math.random() * 50,
        lastMaintenance: new Date(Date.now() - Math.random() * 180 * 24 * 60 * 60 * 1000).toLocaleDateString('pt-BR'),
        nextMaintenance: new Date(Date.now() + Math.random() * 90 * 24 * 60 * 60 * 1000).toLocaleDateString('pt-BR'),
        operatorCount: Math.floor(Math.random() * 5) + 1,
        signalStrength: 60 + Math.random() * 40,
        uptime: 85 + Math.random() * 15,
        priority: priorities[i % priorities.length],
        towerType: 'Lattice',
      };
    });
  };

  // Load towers from API
  useEffect(() => {
    const loadTowers = async () => {
      try {
        setLoading(true);
        setError(null);
        
        const response = await towerService.getTowers({ limit: 10000 });
        const transformedTowers = transformAPITowers(response.towers);
        setTowers(transformedTowers);
        
        const statsData = await towerService.getStats();
        setStats({
          total: statsData.total_towers,
          active: statsData.by_status?.active || 0,
          maintenance: statsData.by_status?.maintenance || 0,
          inactive: statsData.by_status?.inactive || 0,
        });
        
        const uniqueStates = new Set<string>();
        transformedTowers.forEach(tower => {
          if (tower.state && tower.stateName) {
            uniqueStates.add(`${tower.state} - ${tower.stateName}`);
          }
        });
        
        const initialZoneFilters: { [key: string]: boolean } = {};
        uniqueStates.forEach(state => {
          initialZoneFilters[state] = true;
        });
        setZoneFilters(initialZoneFilters);
        
      } catch (err) {
        console.error('Error loading towers from API, using fallback data:', err);
        // Use fallback data instead of showing error
        const fallbackTowers = generateFallbackTowers();
        setTowers(fallbackTowers);
        
        // Calculate stats from fallback data
        const active = fallbackTowers.filter(t => t.status === 'active').length;
        const maintenance = fallbackTowers.filter(t => t.status === 'maintenance').length;
        const inactive = fallbackTowers.filter(t => t.status === 'inactive').length;
        
        setStats({
          total: fallbackTowers.length,
          active,
          maintenance,
          inactive,
        });
        
        const uniqueStates = new Set<string>();
        fallbackTowers.forEach(tower => {
          if (tower.state && tower.stateName) {
            uniqueStates.add(`${tower.state} - ${tower.stateName}`);
          }
        });
        
        const initialZoneFilters: { [key: string]: boolean } = {};
        uniqueStates.forEach(state => {
          initialZoneFilters[state] = true;
        });
        setZoneFilters(initialZoneFilters);
        
        // Show warning but don't block UI
        setError('Backend offline - usando dados de exemplo');
      } finally {
        setLoading(false);
      }
    };

    loadTowers();
  }, []);

  // Generate mock alerts
  useEffect(() => {
    if (towers.length > 0) {
      const mockAlerts = [
        {
          id: '1',
          type: 'critical' as const,
          title: 'Tower Down',
          message: 'Tower NCA-000123 is offline',
          timestamp: new Date(),
          towerId: 'NCA-000123',
          region: 'São Paulo Metro',
          read: false,
        },
        {
          id: '2',
          type: 'warning' as const,
          title: 'Maintenance Overdue',
          message: '5 towers require immediate maintenance',
          timestamp: new Date(Date.now() - 3600000),
          read: false,
        },
      ];
      setAlerts(mockAlerts);
    }
  }, [towers.length]);

  // Check mobile viewport
  useEffect(() => {
    const checkMobile = () => {
      setIsMobile(window.innerWidth < 768);
      if (window.innerWidth >= 768) {
        setSidebarOpen(true);
      }
    };
    
    checkMobile();
    window.addEventListener('resize', checkMobile);
    return () => window.removeEventListener('resize', checkMobile);
  }, []);

  // Initialize map
  useEffect(() => {
    if (!isLeafletLoaded || !mapContainerRef.current || isInitialized || typeof window === 'undefined') return;

    const L = (window as any).L;
    if (!L) return;

    const map = L.map(mapContainerRef.current).setView([-14.235, -51.925], 4);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 19
    }).addTo(map);

    mapRef.current = map;
    setIsInitialized(true);
  }, [isLeafletLoaded, isInitialized]);

  // Map optimization
  const { visibleTowers } = useMapOptimization({
    map: mapRef.current,
    towers: filteredTowers,
  });

  // Add markers to map with clustering
  const addMarkersToMap = (towersToShow: Tower[]) => {
    if (!mapRef.current || typeof window === 'undefined') return;
    const L = (window as any).L;
    if (!L) return;

    // Remove existing cluster group
    if (markerClusterRef.current) {
      mapRef.current.removeLayer(markerClusterRef.current);
      markerClusterRef.current = null;
    }

    // Clear individual markers
    Object.values(markersRef.current).forEach((marker: any) => {
      if (mapRef.current && mapRef.current.hasLayer(marker)) {
        mapRef.current.removeLayer(marker);
      }
    });
    markersRef.current = {};

    // Create marker cluster group if available
    const MarkerClusterGroup = (L as any).markerClusterGroup;
    const clusterGroup = MarkerClusterGroup ? new MarkerClusterGroup({
      maxClusterRadius: 50,
      spiderfyOnMaxZoom: true,
      showCoverageOnHover: false,
      zoomToBoundsOnClick: true,
      iconCreateFunction: (cluster: any) => {
        const count = cluster.getChildCount();
        let size = 'small';
        if (count > 100) size = 'large';
        else if (count > 50) size = 'medium';
        
        return L.divIcon({
          html: `<div style="background-color: rgba(6, 182, 212, 0.8); color: white; border-radius: 50%; width: ${size === 'large' ? '50px' : size === 'medium' ? '40px' : '30px'}; height: ${size === 'large' ? '50px' : size === 'medium' ? '40px' : '30px'}; display: flex; align-items: center; justify-content: center; font-weight: bold; font-size: ${size === 'large' ? '14px' : '12px'}; border: 2px solid white;">${count}</div>`,
          className: 'marker-cluster',
          iconSize: L.point(size === 'large' ? 50 : size === 'medium' ? 40 : 30, size === 'large' ? 50 : size === 'medium' ? 40 : 30),
        });
      },
    }) : null;

    // Create markers
    towersToShow.forEach(tower => {
      const marker = L.circleMarker([tower.lat, tower.lng], {
        radius: 6,
        fillColor: statusColors[tower.status],
        color: '#fff',
        weight: 2,
        opacity: 0.8,
        fillOpacity: 0.8
      });

      marker.bindPopup(`
        <div style="font-size: 12px; color: #0a192f;">
          <strong>${tower.id}</strong><br>
          Region: ${tower.region}<br>
          Height: ${tower.height}m<br>
          Status: <strong>${tower.status.toUpperCase()}</strong>
        </div>
      `);

      marker.on('click', () => showTowerInfo(tower));
      markersRef.current[tower.id] = marker;
      
      // Add to cluster group if available, otherwise add directly to map
      if (clusterGroup) {
        clusterGroup.addLayer(marker);
      } else {
        marker.addTo(mapRef.current);
      }
    });

    // Add cluster group to map
    if (clusterGroup) {
      clusterGroup.addTo(mapRef.current);
      markerClusterRef.current = clusterGroup;
    }
  };

  const showTowerInfo = (tower: Tower) => {
    setSelectedTowerId(tower.id);
    const marker = markersRef.current[tower.id];
    if (marker) {
      marker.setRadius(10);
      marker.setStyle({ weight: 3 });
      Object.entries(markersRef.current).forEach(([id, m]: [string, any]) => {
        if (id !== tower.id) {
          m.setRadius(6);
          m.setStyle({ weight: 2 });
        }
      });
    }
  };

  // Filter towers with all filters
  useEffect(() => {
    if (!towers || towers.length === 0) {
      setFilteredTowers([]);
      return;
    }
    
    let filtered = towers.filter(tower => {
      const statusMatch = filters[tower.status];
      const priorityMatch = filters[tower.priority.toLowerCase() as 'high' | 'medium' | 'low'];
      
      const stateName = tower.state && tower.stateName 
        ? `${tower.state} - ${tower.stateName}` 
        : tower.zone;
      const zoneMatch = zoneFilters[stateName] ?? true;
      
      const searchMatch = searchTerm === '' || 
        tower.id.toLowerCase().includes(searchTerm.toLowerCase()) || 
        tower.zone.toLowerCase().includes(searchTerm.toLowerCase()) ||
        (tower.stateName && tower.stateName.toLowerCase().includes(searchTerm.toLowerCase()));
      
      // Temporal filters
      let temporalMatch = true;
      if (temporalFilters.maintenanceDateRange && tower.nextMaintenance) {
        try {
          const nextDate = new Date(tower.nextMaintenance.split('/').reverse().join('-'));
          const start = new Date(temporalFilters.maintenanceDateRange.start);
          const end = new Date(temporalFilters.maintenanceDateRange.end);
          if (!isNaN(nextDate.getTime()) && !isNaN(start.getTime()) && !isNaN(end.getTime())) {
            temporalMatch = nextDate >= start && nextDate <= end;
          }
        } catch (e) {
          // Invalid date format, skip this filter
        }
      }
      if (temporalFilters.nextMaintenanceDays && tower.nextMaintenance) {
        try {
          const nextDate = new Date(tower.nextMaintenance.split('/').reverse().join('-'));
          if (!isNaN(nextDate.getTime())) {
            const daysUntil = Math.ceil((nextDate.getTime() - Date.now()) / (1000 * 60 * 60 * 24));
            temporalMatch = temporalMatch && daysUntil <= temporalFilters.nextMaintenanceDays;
          }
        } catch (e) {
          // Invalid date format, skip this filter
        }
      }
      if (temporalFilters.showOverdue && tower.nextMaintenance) {
        try {
          const nextDate = new Date(tower.nextMaintenance.split('/').reverse().join('-'));
          if (!isNaN(nextDate.getTime())) {
            temporalMatch = temporalMatch && nextDate < new Date();
          }
        } catch (e) {
          // Invalid date format, skip this filter
        }
      }
      
      return statusMatch && priorityMatch && zoneMatch && searchMatch && temporalMatch;
    });

    setFilteredTowers(filtered);
    
    if (isInitialized) {
      addMarkersToMap(filtered);
    }
  }, [towers, filters, zoneFilters, searchTerm, temporalFilters, isInitialized]);

  useEffect(() => {
    setStats({
      total: filteredTowers.length,
      active: filteredTowers.filter(t => t.status === 'active').length,
      maintenance: filteredTowers.filter(t => t.status === 'maintenance').length,
      inactive: filteredTowers.filter(t => t.status === 'inactive').length,
    });
  }, [filteredTowers]);

  const selectedTower = towers.find(t => t.id === selectedTowerId);

  return (
    <>
      <Script
        src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"
        onLoad={() => setIsLeafletLoaded(true)}
      />
      <Script
        src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/leaflet.markercluster.min.js"
        onLoad={() => setIsLeafletLoaded(true)}
      />
      <link
        rel="stylesheet"
        href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.css"
      />
      <link
        rel="stylesheet"
        href="https://cdnjs.cloudflare.com/ajax/libs/leaflet.markercluster/1.5.3/MarkerCluster.Default.css"
      />

      <div className="towers-container flex h-[calc(100vh-200px)] relative">
        {/* Mobile Menu Toggle */}
        {isMobile && (
          <button
            onClick={() => setSidebarOpen(!sidebarOpen)}
            className="absolute top-4 left-4 z-[600] bg-brand-navy/90 backdrop-blur-xl border border-brand-cyan/40 rounded-lg p-2 text-brand-cyan hover:bg-brand-navy transition"
          >
            {sidebarOpen ? '✕' : '☰'}
          </button>
        )}

        {/* Loading State */}
        {loading && (
          <div className="absolute inset-0 flex items-center justify-center bg-brand-navy/50 backdrop-blur-sm z-50">
            <div className="text-center">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-brand-cyan mx-auto mb-4"></div>
              <p className="text-brand-cyan">Loading tower data...</p>
            </div>
          </div>
        )}

        {/* Error Banner (non-blocking) */}
        {error && !loading && (
          <div className="absolute bottom-4 right-4 bg-red-500/90 text-white px-4 py-2 rounded-lg text-xs z-50 shadow-lg flex items-center gap-2 max-w-[calc(100vw-2rem)]">
            <span>{error}</span>
            <button
              onClick={() => window.location.reload()}
              className="ml-2 underline hover:no-underline"
            >
              Retry
            </button>
          </div>
        )}

        {/* Sidebar */}
        <div className={`towers-sidebar bg-brand-navy/75 backdrop-blur-xl border-r border-brand-cyan/40 overflow-y-auto p-5 transition-all duration-300 ${
          isMobile 
            ? `fixed inset-y-0 left-0 z-[550] w-80 ${sidebarOpen ? 'translate-x-0' : '-translate-x-full'}`
            : 'w-80'
        }`}>
          <div className="mb-6">
            <h1 className="text-xl font-semibold mb-1 text-brand-cyan">🗼 Nova Corrente</h1>
            <p className="text-xs text-brand-slate">Tower Maintenance Network</p>
            {!loading && (
              <p className="text-xs text-brand-slate mt-1">
                {stats.total.toLocaleString('pt-BR')} towers loaded
                {error && <span className="ml-2 text-orange-400">(exemplo)</span>}
              </p>
            )}
          </div>

          {/* Stats Grid */}
          <div className="grid grid-cols-2 gap-3 mb-6">
            <div className="bg-gradient-to-br from-brand-cyan to-brand-cyan/70 p-4 rounded-lg text-white text-center">
              <div className="text-2xl font-bold mb-1">{stats.total.toLocaleString('pt-BR')}</div>
              <div className="text-xs opacity-90">Total Towers</div>
            </div>
            <div className="bg-gradient-to-br from-[#10b981] to-[#059669] p-4 rounded-lg text-white text-center">
              <div className="text-2xl font-bold mb-1">{stats.active.toLocaleString('pt-BR')}</div>
              <div className="text-xs opacity-90">Active</div>
            </div>
            <div className="bg-gradient-to-br from-[#f97316] to-[#ea580c] p-4 rounded-lg text-white text-center">
              <div className="text-2xl font-bold mb-1">{stats.maintenance.toLocaleString('pt-BR')}</div>
              <div className="text-xs opacity-90">Maintenance</div>
            </div>
            <div className="bg-gradient-to-br from-[#ef4444] to-[#dc2626] p-4 rounded-lg text-white text-center">
              <div className="text-2xl font-bold mb-1">{stats.inactive.toLocaleString('pt-BR')}</div>
              <div className="text-xs opacity-90">Inactive</div>
            </div>
          </div>

          {/* Tab Navigation */}
          <div className="flex gap-2 mb-4 border-b border-brand-cyan/20">
            {(['filters', 'weather', 'temporal', 'ml', 'layers'] as const).map((tab) => (
              <button
                key={tab}
                onClick={() => setSidebarTab(tab)}
                className={`px-3 py-2 text-xs font-semibold transition capitalize ${
                  sidebarTab === tab
                    ? 'text-brand-cyan border-b-2 border-brand-cyan'
                    : 'text-brand-slate hover:text-brand-lightest-slate'
                }`}
              >
                {tab}
              </button>
            ))}
          </div>

          {/* Search */}
          <input
            type="text"
            className="w-full px-3 py-2 mb-4 bg-brand-light-navy/50 border border-brand-cyan/20 rounded-md text-sm text-brand-lightest-slate placeholder-brand-slate focus:outline-none focus:border-brand-cyan focus:ring-2 focus:ring-brand-cyan/20 transition-all"
            placeholder="Search towers..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />

          {/* Tab Content */}
          {sidebarTab === 'filters' && (
            <>
              {/* Status Filter */}
              <div className="mb-6">
                <h3 className="text-xs font-semibold mb-3 uppercase tracking-wider text-brand-slate">Status Filter</h3>
                <div className="flex flex-col gap-2">
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-brand-lightest-slate">
                    <input
                      type="checkbox"
                      checked={filters.active}
                      onChange={(e) => setFilters({ ...filters, active: e.target.checked })}
                      className="accent-brand-cyan cursor-pointer"
                    />
                    Active <span className="ml-auto px-2 py-0.5 bg-[#10b981] text-white rounded text-xs font-semibold">✓</span>
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-brand-lightest-slate">
                    <input
                      type="checkbox"
                      checked={filters.maintenance}
                      onChange={(e) => setFilters({ ...filters, maintenance: e.target.checked })}
                      className="accent-brand-cyan cursor-pointer"
                    />
                    Under Maintenance <span className="ml-auto px-2 py-0.5 bg-[#f97316] text-white rounded text-xs font-semibold">⚙</span>
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-brand-lightest-slate">
                    <input
                      type="checkbox"
                      checked={filters.inactive}
                      onChange={(e) => setFilters({ ...filters, inactive: e.target.checked })}
                      className="accent-brand-cyan cursor-pointer"
                    />
                    Inactive <span className="ml-auto px-2 py-0.5 bg-brand-slate text-white rounded text-xs font-semibold">○</span>
                  </label>
                </div>
              </div>

              {/* Zone Filter */}
              <div className="mb-6">
                <h3 className="text-xs font-semibold mb-3 uppercase tracking-wider text-brand-slate">Zone Filter</h3>
                <div className="flex flex-col gap-2 max-h-48 overflow-y-auto">
                  {Object.keys(zoneFilters).map((zoneName) => (
                    <label key={zoneName} className="flex items-center gap-2 cursor-pointer text-sm text-brand-lightest-slate">
                      <input
                        type="checkbox"
                        checked={zoneFilters[zoneName]}
                        onChange={(e) => setZoneFilters({ ...zoneFilters, [zoneName]: e.target.checked })}
                        className="accent-brand-cyan cursor-pointer"
                      />
                      {zoneName}
                    </label>
                  ))}
                </div>
              </div>

              {/* Priority Filter */}
              <div className="mb-6">
                <h3 className="text-xs font-semibold mb-3 uppercase tracking-wider text-brand-slate">Maintenance Priority</h3>
                <div className="flex flex-col gap-2">
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-brand-lightest-slate">
                    <input
                      type="checkbox"
                      checked={filters.high}
                      onChange={(e) => setFilters({ ...filters, high: e.target.checked })}
                      className="accent-brand-cyan cursor-pointer"
                    />
                    High
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-brand-lightest-slate">
                    <input
                      type="checkbox"
                      checked={filters.medium}
                      onChange={(e) => setFilters({ ...filters, medium: e.target.checked })}
                      className="accent-brand-cyan cursor-pointer"
                    />
                    Medium
                  </label>
                  <label className="flex items-center gap-2 cursor-pointer text-sm text-brand-lightest-slate">
                    <input
                      type="checkbox"
                      checked={filters.low}
                      onChange={(e) => setFilters({ ...filters, low: e.target.checked })}
                      className="accent-brand-cyan cursor-pointer"
                    />
                    Low
                  </label>
                </div>
              </div>
            </>
          )}

          {sidebarTab === 'weather' && (
            <div className="space-y-4">
              <WeatherControls
                enabled={weatherEnabled}
                metric={weatherMetric}
                timeRange={weatherTimeRange}
                showMapLayer={showWeatherMapLayer}
                showForecastAnimation={showForecastAnimation}
                onToggle={setWeatherEnabled}
                onMetricChange={setWeatherMetric}
                onTimeRangeChange={setWeatherTimeRange}
                onMapLayerToggle={setShowWeatherMapLayer}
                onForecastAnimationToggle={setShowForecastAnimation}
              />
              <ClimateTrends
                startDate={timeRange.start || new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]}
                endDate={timeRange.end || new Date().toISOString().split('T')[0]}
              />
            </div>
          )}

          {sidebarTab === 'temporal' && (
            <div className="space-y-4">
              <TimeRangeSelector
                value={timeRange}
                preset={timeRangePreset}
                onChange={(range, preset) => {
                  setTimeRange(range);
                  setTimeRangePreset(preset);
                }}
              />
              <TemporalFilters filters={temporalFilters} onChange={setTemporalFilters} />
            </div>
          )}

          {sidebarTab === 'ml' && (
            <MLFilters filters={mlFilters} onChange={setMLFilters} />
          )}

          {sidebarTab === 'layers' && (
            <MapLayers
              map={mapRef.current}
              baseMap={baseMap}
              showClusters={showClusters}
              showZoneBoundaries={showZoneBoundaries}
              showCoverageRadius={showCoverageRadius}
              onBaseMapChange={setBaseMap}
              onClustersToggle={setShowClusters}
              onZoneBoundariesToggle={setShowZoneBoundaries}
              onCoverageRadiusToggle={setShowCoverageRadius}
            />
          )}

          {/* Recent Towers with Enhanced Cards */}
          <div className="mt-6">
            <div className="flex items-center justify-between mb-3">
              <h3 className="text-xs font-semibold uppercase tracking-wider text-brand-slate">Recent Towers</h3>
              <div className="flex gap-2">
                <select
                  value={towerSortBy}
                  onChange={(e) => setTowerSortBy(e.target.value as any)}
                  className="text-xs bg-brand-light-navy/50 border border-brand-cyan/20 rounded px-2 py-1 text-brand-lightest-slate focus:outline-none focus:border-brand-cyan"
                >
                  <option value="recent">Recent</option>
                  <option value="priority">Priority</option>
                  <option value="status">Status</option>
                  <option value="name">Name</option>
                </select>
                <button
                  onClick={() => setShowExecutiveDashboard(!showExecutiveDashboard)}
                  className="text-xs text-brand-cyan hover:text-brand-cyan/80"
                >
                  {showExecutiveDashboard ? 'Hide' : 'Show'} Dashboard
                </button>
              </div>
            </div>
            
            {/* Export Buttons */}
            {filteredTowers.length > 0 && (
              <div className="flex gap-2 mb-3">
                <button
                  onClick={() => exportToCSV(filteredTowers)}
                  className="flex-1 px-2 py-1 bg-brand-light-navy/50 hover:bg-brand-light-navy text-xs text-brand-lightest-slate rounded transition"
                  title="Export to CSV"
                >
                  📥 CSV
                </button>
                <button
                  onClick={() => exportToJSON(filteredTowers)}
                  className="flex-1 px-2 py-1 bg-brand-light-navy/50 hover:bg-brand-light-navy text-xs text-brand-lightest-slate rounded transition"
                  title="Export to JSON"
                >
                  📥 JSON
                </button>
                <button
                  onClick={() => exportToPDF(filteredTowers)}
                  className="flex-1 px-2 py-1 bg-brand-light-navy/50 hover:bg-brand-light-navy text-xs text-brand-lightest-slate rounded transition"
                  title="Export to PDF"
                >
                  📥 PDF
                </button>
              </div>
            )}
            
            <div className="flex flex-col gap-2">
              {filteredTowers.length > 0 ? (
                (() => {
                  // Sort towers based on selected option
                  let sortedTowers = [...filteredTowers];
                  switch (towerSortBy) {
                    case 'priority':
                      const priorityOrder = { High: 3, Medium: 2, Low: 1 };
                      sortedTowers.sort((a, b) => priorityOrder[b.priority] - priorityOrder[a.priority]);
                      break;
                    case 'status':
                      sortedTowers.sort((a, b) => a.status.localeCompare(b.status));
                      break;
                    case 'name':
                      sortedTowers.sort((a, b) => a.id.localeCompare(b.id));
                      break;
                    case 'recent':
                    default:
                      // Keep original order (most recent first)
                      break;
                  }
                  return sortedTowers.slice(0, 5).map((tower) => (
                    <TowerCard
                      key={tower.id}
                      tower={tower}
                      selected={selectedTowerId === tower.id}
                      onClick={() => showTowerInfo(tower)}
                      onHover={() => showTowerInfo(tower)}
                    />
                  ));
                })()
              ) : (
                <p className="text-xs text-brand-slate text-center py-4">
                  {loading ? 'Loading towers...' : 'No towers found'}
                </p>
              )}
            </div>
          </div>
        </div>

        {/* Mobile Sidebar Overlay */}
        {isMobile && sidebarOpen && (
          <div
            className="fixed inset-0 bg-black/50 z-[540]"
            onClick={() => setSidebarOpen(false)}
          />
        )}

        {/* Map Container */}
        <div className="flex-1 relative min-w-0">
          <div ref={mapContainerRef} className="w-full h-full" />

          {/* Weather Layer */}
          {weatherEnabled && (
            <WeatherLayer
              map={mapRef.current}
              towers={filteredTowers}
              enabled={weatherEnabled}
              metric={weatherMetric}
            />
          )}

          {/* Weather Map Layer */}
          {showWeatherMapLayer && (
            <WeatherMapLayer
              map={mapRef.current}
              enabled={showWeatherMapLayer}
              layerType={weatherMetric === 'temperature' ? 'temperature' : weatherMetric === 'precipitation' ? 'precipitation' : weatherMetric === 'wind' ? 'wind' : 'clouds'}
              opacity={0.6}
            />
          )}

          {/* Forecast Animation */}
          {showForecastAnimation && (
            <WeatherForecastAnimation
              map={mapRef.current}
              towers={filteredTowers}
              enabled={showForecastAnimation}
              animationSpeed={2000}
            />
          )}

          {/* Heat Map Layer */}
          {heatMapType && (
            <HeatMapLayer
              map={mapRef.current}
              towers={filteredTowers}
              enabled={!!heatMapType}
              type={heatMapType}
            />
          )}

          {/* Map Legend */}
          <div className="absolute bottom-5 left-5 bg-brand-navy/90 backdrop-blur-xl border border-brand-cyan/40 rounded-lg p-4 text-xs z-[400] shadow-lg max-w-[calc(100vw-2rem)] md:max-w-none">
            <div className="flex items-center gap-2 mb-2">
              <div className="w-3 h-3 rounded-full bg-[#10b981]"></div>
              <span className="text-brand-lightest-slate">Active Tower</span>
            </div>
            <div className="flex items-center gap-2 mb-2">
              <div className="w-3 h-3 rounded-full bg-[#f97316]"></div>
              <span className="text-brand-lightest-slate">Under Maintenance</span>
            </div>
            <div className="flex items-center gap-2 mb-2">
              <div className="w-3 h-3 rounded-full bg-brand-slate"></div>
              <span className="text-brand-lightest-slate">Inactive</span>
            </div>
            <div className="mt-3 pt-3 border-t border-brand-cyan/20">
              <button
                onClick={() => setHeatMapType(heatMapType === 'coverage' ? null : 'coverage')}
                className={`w-full px-2 py-1 rounded text-xs transition ${
                  heatMapType === 'coverage'
                    ? 'bg-brand-cyan text-white'
                    : 'bg-brand-light-navy/50 text-brand-lightest-slate hover:bg-brand-light-navy'
                }`}
              >
                {heatMapType === 'coverage' ? 'Hide' : 'Show'} Heat Map
              </button>
            </div>
          </div>

          {/* Executive Dashboard */}
          {showExecutiveDashboard && (
            <div className="absolute top-5 left-5 z-[500] max-w-md w-[calc(100vw-2rem)] md:w-auto">
              <ErrorBoundary>
                <ExecutiveDashboard />
              </ErrorBoundary>
            </div>
          )}

          {/* Alert Panel */}
          <div className="absolute top-5 right-5 z-[500] max-w-sm w-[calc(100vw-2rem)] md:w-auto">
            <AlertPanel
              alerts={alerts}
              onDismiss={(id) => setAlerts(alerts.filter(a => a.id !== id))}
              onMarkRead={(id) => setAlerts(alerts.map(a => a.id === id ? { ...a, read: true } : a))}
              filter={alertFilter}
              onFilterChange={setAlertFilter}
            />
          </div>

          {/* Info Panel */}
          {selectedTower && (
            <div className="absolute bottom-5 right-5 bg-brand-navy/90 backdrop-blur-xl border border-brand-cyan/40 rounded-lg p-4 text-xs z-[400] shadow-lg max-w-xs w-[calc(100vw-2rem)] md:w-auto">
              <h3 className="text-sm font-semibold mb-3 text-brand-cyan">{selectedTower.id}</h3>
              <div className="space-y-2">
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Zone:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.zone}</span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Type:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.zoneType}</span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Status:</span>
                  <span className="font-semibold" style={{ color: statusColors[selectedTower.status] }}>
                    {selectedTower.status.toUpperCase()}
                  </span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Priority:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.priority}</span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Height:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.height}m</span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Signal Strength:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.signalStrength}%</span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Uptime:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.uptime}%</span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Operators:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.operatorCount}</span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Last Maintenance:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.lastMaintenance}</span>
                </div>
                <div className="flex justify-between pb-2 border-b border-brand-cyan/20">
                  <span className="text-brand-slate">Next Maintenance:</span>
                  <span className="font-semibold text-brand-lightest-slate">{selectedTower.nextMaintenance}</span>
                </div>
                <div className="flex justify-between">
                  <span className="text-brand-slate">Coordinates:</span>
                  <span className="font-semibold text-brand-lightest-slate">
                    {selectedTower.lat.toFixed(4)}, {selectedTower.lng.toFixed(4)}
                  </span>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
}

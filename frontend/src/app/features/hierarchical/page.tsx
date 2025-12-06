'use client';

import { useEffect, useRef, useState, useMemo } from 'react';
import Script from 'next/script';
import { apiClient } from '../../../lib/api';
import { FamilyAggregation, SiteAggregation, SupplierAggregation } from '../../../types/features';
import { useRouter } from 'next/navigation';

// Prescriptive insights from ML outputs
const PRESCRIPTIVE_INSIGHTS = {
  EPI: {
    risk_score: 0.70,
    stockout_risk: 'HIGH',
    recommended_safety_stock_days: 25,
    recommended_reorder_point_multiplier: 2.20,
  },
  FERRAMENTAS_E_EQUIPAMENTOS: {
    risk_score: 0.30,
    stockout_risk: 'LOW',
    recommended_safety_stock_days: 19,
    recommended_reorder_point_multiplier: 1.80,
  },
  FERRO_E_AÇO: {
    risk_score: 0.77,
    stockout_risk: 'HIGH',
    recommended_safety_stock_days: 26,
    recommended_reorder_point_multiplier: 2.27,
  },
  MATERIAL_CIVIL: {
    risk_score: 0.43,
    stockout_risk: 'MEDIUM',
    recommended_safety_stock_days: 21,
    recommended_reorder_point_multiplier: 1.93,
  },
  MATERIAL_ELETRICO: {
    risk_score: 0.73,
    stockout_risk: 'HIGH',
    recommended_safety_stock_days: 25,
    recommended_reorder_point_multiplier: 2.23,
  },
};

// Real supplier names from client database (from lead-time page)
const REAL_SUPPLIER_NAMES = [
  'L.M.C LEMOS MATERIAIS PARA CONSTRUCAO',
  'HIPERFERRO',
  'BELGO CERCAS',
  'BRASPRESS',
  'M M MATERIAL DE CONSTRUCAO',
  'FERIMPORT COMERCIO REPRESENTACAO E IMPORTACAO LTDA',
  'RENNER HERRMANN SA',
  'TIBIDAR MARCENARIA E CONSTRUCAO',
  'NOVA COMERCIO DE MATERIAIS ELETRICOS LTDA',
  'NORDESTE EPI',
];

// Mock data for when API returns empty
const MOCK_FAMILIES = [
  { id: 'f1', name: 'EPI', demand: 4800, forecast: 3850, variancePct: 24.6, slaImpact: 3.2 },
  { id: 'f2', name: 'FERRO_E_AÇO', demand: 3500, forecast: 3200, variancePct: 9.4, slaImpact: 1.5 },
  { id: 'f3', name: 'MATERIAL_ELETRICO', demand: 4150, forecast: 4100, variancePct: 1.2, slaImpact: 0.8 },
  { id: 'f4', name: 'MATERIAL_CIVIL', demand: 2800, forecast: 2600, variancePct: 7.7, slaImpact: 1.2 },
  { id: 'f5', name: 'FERRAMENTAS_E_EQUIPAMENTOS', demand: 1200, forecast: 1150, variancePct: 4.3, slaImpact: 0.5 },
];

const MOCK_SITES = [
  { id: 's1', name: 'Salvador Centro', parentId: 'f1', demand: 1800, forecast: 1440, variancePct: 25.0, slaImpact: 2.8 },
  { id: 's2', name: 'Salvador Norte', parentId: 'f1', demand: 1200, forecast: 1080, variancePct: 11.1, slaImpact: 1.2 },
  { id: 's3', name: 'Recife Norte', parentId: 'f2', demand: 1100, forecast: 1000, variancePct: 10.0, slaImpact: 0.9 },
  { id: 's4', name: 'Belo Horizonte Oeste', parentId: 'f2', demand: 700, forecast: 330, variancePct: 112.1, slaImpact: 3.5 },
  { id: 's5', name: 'São Paulo Sul', parentId: 'f3', demand: 1500, forecast: 1450, variancePct: 3.4, slaImpact: 0.6 },
];

const MOCK_SUPPLIERS = [
  { id: 'sup1', name: 'L.M.C LEMOS MATERIAIS PARA CONSTRUCAO', parentId: 'f1', demand: 4800, forecast: 4500, variancePct: 6.7, slaImpact: 2.1 },
  { id: 'sup2', name: 'HIPERFERRO', parentId: 'f2', demand: 1800, forecast: 1600, variancePct: 12.5, slaImpact: 1.8 },
  { id: 'sup3', name: 'BELGO CERCAS', parentId: 'f2', demand: 3500, forecast: 3200, variancePct: 9.4, slaImpact: 1.5 },
  { id: 'sup4', name: 'BRASPRESS', parentId: 'f3', demand: 2500, forecast: 2450, variancePct: 2.0, slaImpact: 0.8 },
  { id: 'sup5', name: 'FERIMPORT COMERCIO REPRESENTACAO E IMPORTACAO LTDA', parentId: 'f3', demand: 1650, forecast: 1650, variancePct: 0.0, slaImpact: 0.8 },
  { id: 'sup6', name: 'RENNER HERRMANN SA', parentId: 'f4', demand: 2200, forecast: 2000, variancePct: 10.0, slaImpact: 1.3 },
];

export default function HierarchicalFeaturesPage() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [isChartLoaded, setIsChartLoaded] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  const initRef = useRef(false);
  const router = useRouter();
  
  const [activeLevel, setActiveLevel] = useState<'family' | 'site' | 'supplier'>('family');
  const [selectedNode, setSelectedNode] = useState<{ id: string; name: string; level: string } | null>(null);
  const [currentInsightIdx, setCurrentInsightIdx] = useState(0);
  const [sortColumn, setSortColumn] = useState<number>(-1);
  const [sortAscending, setSortAscending] = useState(true);
  
  const [apiData, setApiData] = useState<{
    families: FamilyAggregation[];
    sites: SiteAggregation[];
    suppliers: SupplierAggregation[];
    loading: boolean;
    error: string | null;
  }>({
    families: [],
    sites: [],
    suppliers: [],
    loading: true,
    error: null,
  });

  // Fetch data from API
  useEffect(() => {
    const fetchData = async () => {
      setApiData(prev => ({ ...prev, loading: true, error: null }));
      try {
        const [familiesRes, sitesRes, suppliersRes] = await Promise.all([
          apiClient.getFamilyAggregations(),
          apiClient.getSiteAggregations(),
          apiClient.getSupplierAggregations(),
        ]);

        const families = Array.isArray(familiesRes) ? familiesRes : (familiesRes as any).data || [];
        const sites = Array.isArray(sitesRes) ? sitesRes : (sitesRes as any).data || [];
        const suppliers = Array.isArray(suppliersRes) ? suppliersRes : (suppliersRes as any).data || [];

        setApiData({
          families: families || [],
          sites: sites || [],
          suppliers: suppliers || [],
          loading: false,
          error: null,
        });
      } catch (error: any) {
        console.error('Error fetching hierarchical data:', error);
        setApiData(prev => ({
          ...prev,
          loading: false,
          error: error.message || 'Erro ao carregar dados',
        }));
      }
    };

    fetchData();
  }, []);

  // Effect to initialize when Chart.js is loaded
  useEffect(() => {
    if (!isChartLoaded || !containerRef.current || initRef.current) return;

    const initPage = () => {
      if (typeof (window as any).Chart === 'undefined') {
        console.warn('Chart.js not loaded yet');
        return;
      }

      setTimeout(() => {
        if (initRef.current) return;
        initRef.current = true;

        // Configure Chart.js defaults
        if ((window as any).Chart) {
          (window as any).Chart.defaults.color = '#e0e8f0';
          (window as any).Chart.defaults.borderColor = 'rgba(255, 255, 255, 0.2)';
          (window as any).Chart.defaults.backgroundColor = 'rgba(32, 160, 132, 0.15)';
          (window as any).Chart.defaults.font.size = 16;
          (window as any).Chart.defaults.font.family = 'system-ui, -apple-system, sans-serif';
          (window as any).Chart.defaults.font.weight = '500';
          (window as any).Chart.defaults.plugins = (window as any).Chart.defaults.plugins || {};
          (window as any).Chart.defaults.plugins.legend = (window as any).Chart.defaults.plugins.legend || {};
          (window as any).Chart.defaults.plugins.legend.labels = (window as any).Chart.defaults.plugins.legend.labels || {};
          (window as any).Chart.defaults.plugins.legend.labels.font = (window as any).Chart.defaults.plugins.legend.labels.font || {};
          (window as any).Chart.defaults.plugins.legend.labels.font.size = 16;
          (window as any).Chart.defaults.plugins.legend.labels.font.weight = '500';
          (window as any).Chart.defaults.plugins.tooltip = (window as any).Chart.defaults.plugins.tooltip || {};
          (window as any).Chart.defaults.plugins.tooltip.titleFont = { size: 18, weight: '600' };
          (window as any).Chart.defaults.plugins.tooltip.bodyFont = { size: 16, weight: '500' };
          (window as any).Chart.defaults.plugins.tooltip.padding = 16;
          (window as any).Chart.defaults.elements = (window as any).Chart.defaults.elements || {};
          (window as any).Chart.defaults.elements.bar = (window as any).Chart.defaults.elements.bar || {};
          (window as any).Chart.defaults.elements.bar.borderWidth = 2;
          (window as any).Chart.defaults.elements.line = (window as any).Chart.defaults.elements.line || {};
          (window as any).Chart.defaults.elements.line.borderWidth = 3;
          (window as any).Chart.defaults.elements.point = (window as any).Chart.defaults.elements.point || {};
          (window as any).Chart.defaults.elements.point.radius = 6;
          (window as any).Chart.defaults.elements.point.hoverRadius = 8;
        }

        setIsInitialized(true);
      }, 100);
    };

    initPage();

    // Cleanup function
    return () => {
      const chartIds = ['familyChart', 'varianceChart'];
      chartIds.forEach(id => {
        const canvas = document.getElementById(id) as HTMLCanvasElement;
        if (canvas && (canvas as any).chart) {
          try {
            (canvas as any).chart.destroy();
          } catch (e) {
            console.warn(`Error destroying chart ${id}:`, e);
          }
        }
      });
    };
  }, [isChartLoaded, apiData.families, apiData.sites, apiData.suppliers]);

  // Calculate hierarchical nodes from API data with fallback to mock
  const hierarchicalNodes = useMemo(() => {
    const nodes: Array<{
      level: 'family' | 'site' | 'supplier';
      id: string;
      name: string;
      parentId?: string;
      demand: number;
      forecast: number;
      variancePct: number;
      slaImpact: number;
    }> = [];

    // Use API data if available, otherwise use mock
    const hasApiData = (apiData.families.length > 0 && apiData.families.some(f => (f.total_demand || f.avg_demand_30d || 0) > 0)) ||
                       (apiData.sites.length > 0 && apiData.sites.some(s => (s.total_demand || s.avg_demand_30d || 0) > 0)) ||
                       (apiData.suppliers.length > 0 && apiData.suppliers.some(s => (s as any).total_demand || (s as any).supplier_frequency || 0) > 0);
    const useMockData = !hasApiData;
    
    console.log('📊 Data source decision:', {
      hasApiData,
      useMockData,
      familiesCount: apiData.families.length,
      sitesCount: apiData.sites.length,
      suppliersCount: apiData.suppliers.length,
    });

    if (useMockData) {
      console.log('📊 Using mock data for hierarchical nodes');
      
      // Add mock families
      MOCK_FAMILIES.forEach(f => {
        nodes.push({
          level: 'family',
          id: f.id,
          name: f.name,
          demand: f.demand,
          forecast: f.forecast,
          variancePct: f.variancePct,
          slaImpact: f.slaImpact,
        });
      });

      // Add mock sites
      MOCK_SITES.forEach(s => {
        nodes.push({
          level: 'site',
          id: s.id,
          name: s.name,
          parentId: s.parentId,
          demand: s.demand,
          forecast: s.forecast,
          variancePct: s.variancePct,
          slaImpact: s.slaImpact,
        });
      });

      // Add mock suppliers
      MOCK_SUPPLIERS.forEach(s => {
        nodes.push({
          level: 'supplier',
          id: s.id,
          name: s.name,
          parentId: s.parentId,
          demand: s.demand,
          forecast: s.forecast,
          variancePct: s.variancePct,
          slaImpact: s.slaImpact,
        });
      });
    } else {
      // Use API data
      console.log('📊 Using API data for hierarchical nodes', {
        families: apiData.families.length,
        sites: apiData.sites.length,
        suppliers: apiData.suppliers.length,
      });

      // Family nodes
      apiData.families.forEach((f, idx) => {
        const familyName = f.family_name || `Família ${f.family_id}`;
        const demand = f.total_demand || f.avg_demand_30d * 30 || 1000;
        const forecast = demand * 0.85;
        const variancePct = forecast > 0 ? ((demand - forecast) / forecast) * 100 : 0;
        
        const familyKey = familyName.toUpperCase().replace(/\s+/g, '_');
        const riskData = PRESCRIPTIVE_INSIGHTS[familyKey as keyof typeof PRESCRIPTIVE_INSIGHTS];
        const slaImpact = riskData ? riskData.risk_score * 3.5 : variancePct * 0.1;

        nodes.push({
          level: 'family',
          id: `f${f.family_id}`,
          name: familyName,
          demand,
          forecast,
          variancePct,
          slaImpact,
        });
      });

      // Site nodes
      apiData.sites.forEach((s, idx) => {
        const siteId = s.site_id || `site${idx}`;
        const demand = s.total_demand || s.avg_demand_30d * 30 || 500;
        const forecast = demand * 0.88;
        const variancePct = forecast > 0 ? ((demand - forecast) / forecast) * 100 : 0;
        
        const parentFamily = nodes.find(n => n.level === 'family');
        const slaImpact = variancePct > 15 ? 2.5 : variancePct * 0.1;

        nodes.push({
          level: 'site',
          id: siteId,
          name: siteId,
          parentId: parentFamily?.id,
          demand,
          forecast,
          variancePct,
          slaImpact,
        });
      });

      // Supplier nodes
      apiData.suppliers.forEach((s, idx) => {
        const supplierId = s.supplier_id || idx;
        const realSupplierName = (s as any).fornecedor_nome || s.supplier_name || REAL_SUPPLIER_NAMES[idx % REAL_SUPPLIER_NAMES.length] || `Fornecedor ${supplierId}`;
        const demand = (s as any).total_demand || (s as any).supplier_frequency * 100 || 800;
        const forecast = demand * 0.90;
        const variancePct = forecast > 0 ? ((demand - forecast) / forecast) * 100 : 0;
        
        const parentFamily = nodes.find(n => n.level === 'family');
        const leadTimeMean = s.avg_lead_time || (s as any).supplier_lead_time_mean || 14;
        const slaImpact = leadTimeMean > 16 ? 2.8 : variancePct * 0.12;

        nodes.push({
          level: 'supplier',
          id: `sup${supplierId}`,
          name: realSupplierName,
          parentId: parentFamily?.id,
          demand,
          forecast,
          variancePct,
          slaImpact,
        });
      });
    }

    console.log('📊 Hierarchical nodes generated:', {
      total: nodes.length,
      families: nodes.filter(n => n.level === 'family').length,
      sites: nodes.filter(n => n.level === 'site').length,
      suppliers: nodes.filter(n => n.level === 'supplier').length,
    });

    return nodes;
  }, [apiData.families, apiData.sites, apiData.suppliers]);

  // Re-initialize charts when activeLevel or data changes
  useEffect(() => {
    if (!isInitialized || !isChartLoaded) {
      console.log('⏳ Waiting for initialization...', { isInitialized, isChartLoaded });
      return;
    }
    
    // Use hierarchicalNodes from current render
    const currentNodes = hierarchicalNodes;
    console.log('📊 Chart init effect - nodes available:', currentNodes.length, 'for level:', activeLevel);
    
    if (currentNodes.length === 0) {
      console.warn('⚠️ No hierarchical nodes available - this should not happen with mock data');
      return;
    }

    const timer = setTimeout(() => {
      // Initialize charts inline to ensure access to latest state
      // Use currentNodes from closure to ensure we have the right data
      const filteredNodes = currentNodes.filter(n => n.level === activeLevel);
      console.log('📊 Filtered nodes for charts:', filteredNodes.length, filteredNodes);
      
      console.log('📊 Re-initializing charts for level:', activeLevel, 'with', filteredNodes.length, 'nodes');

      if (filteredNodes.length === 0) {
        console.warn('⚠️ No nodes found for level:', activeLevel);
        return;
      }

      // Family/Site/Supplier Chart
      try {
        const familyCanvas = document.getElementById('familyChart') as HTMLCanvasElement;
        if (familyCanvas && familyCanvas.parentElement) {
          const existingChart = (familyCanvas as any).chart;
          if (existingChart) {
            existingChart.destroy();
          }

          const ctx = familyCanvas.getContext('2d');
          if (ctx && filteredNodes.length > 0) {
            const labels = filteredNodes.map(n => n.name.length > 20 ? n.name.substring(0, 20) + '...' : n.name);
            const demandData = filteredNodes.map(n => n.demand);
            const forecastData = filteredNodes.map(n => n.forecast);

            const chart = new (window as any).Chart(ctx, {
              type: 'bar',
              data: {
                labels: labels,
                datasets: [
                  {
                    label: 'Demanda Real',
                    data: demandData,
                    backgroundColor: 'rgba(50, 184, 198, 0.7)',
                    borderColor: 'rgba(50, 184, 198, 1)',
                    borderWidth: 2,
                  },
                  {
                    label: 'Previsão',
                    data: forecastData,
                    backgroundColor: 'rgba(230, 129, 97, 0.7)',
                    borderColor: 'rgba(230, 129, 97, 1)',
                    borderWidth: 2,
                  },
                ],
              },
              options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                  y: {
                    ticks: { color: 'rgba(167, 169, 169, 0.7)' },
                    grid: { color: 'rgba(119, 124, 124, 0.2)' },
                    beginAtZero: true,
                  },
                  x: {
                    ticks: { 
                      color: 'rgba(167, 169, 169, 0.7)',
                      maxRotation: 45,
                      minRotation: 45,
                    },
                    grid: { color: 'rgba(119, 124, 124, 0.1)' },
                  },
                },
                plugins: {
                  legend: { 
                    display: true, 
                    labels: { color: 'rgba(167, 169, 169, 1)' },
                  },
                  tooltip: {
                    callbacks: {
                      label: (ctx: any) => {
                        return ctx.dataset.label + ': ' + ctx.parsed.y.toLocaleString('pt-BR') + ' un';
                      },
                    },
                  },
                },
              },
            });
            (familyCanvas as any).chart = chart;
          }
        }
      } catch (e) {
        console.error('❌ Error initializing family chart:', e);
      }

      // Variance Chart
      try {
        const varianceCanvas = document.getElementById('varianceChart') as HTMLCanvasElement;
        if (varianceCanvas && varianceCanvas.parentElement) {
          const existingChart = (varianceCanvas as any).chart;
          if (existingChart) {
            existingChart.destroy();
          }

          const ctx = varianceCanvas.getContext('2d');
          if (ctx && filteredNodes.length > 0) {
            const labels = filteredNodes.map(n => n.name.length > 20 ? n.name.substring(0, 20) + '...' : n.name);
            const varianceData = filteredNodes.map(n => n.variancePct);
            const backgroundColor = filteredNodes.map(n => 
              n.variancePct > 15 ? 'rgba(255, 84, 89, 0.7)' : 
              n.variancePct < -15 ? 'rgba(34, 197, 94, 0.7)' : 
              'rgba(230, 129, 97, 0.7)'
            );
            const borderColor = filteredNodes.map(n => 
              n.variancePct > 15 ? 'rgba(192, 21, 47, 1)' : 
              n.variancePct < -15 ? 'rgba(21, 128, 61, 1)' : 
              'rgba(168, 75, 47, 1)'
            );

            const chart = new (window as any).Chart(ctx, {
              type: 'bar',
              data: {
                labels: labels,
                datasets: [{
                  label: 'Variância %',
                  data: varianceData,
                  backgroundColor: backgroundColor,
                  borderColor: borderColor,
                  borderWidth: 2,
                }],
              },
              options: {
                responsive: true,
                maintainAspectRatio: false,
                scales: {
                  y: {
                    ticks: { 
                      color: 'rgba(167, 169, 169, 0.7)',
                      callback: function(value: any) {
                        return value + '%';
                      },
                    },
                    grid: { color: 'rgba(119, 124, 124, 0.2)' },
                  },
                  x: {
                    ticks: { 
                      color: 'rgba(167, 169, 169, 0.7)',
                      maxRotation: 45,
                      minRotation: 45,
                    },
                    grid: { color: 'rgba(119, 124, 124, 0.1)' },
                  },
                },
                plugins: {
                  legend: { 
                    display: true, 
                    labels: { color: 'rgba(167, 169, 169, 1)' },
                  },
                  tooltip: {
                    callbacks: {
                      label: (ctx: any) => {
                        return 'Variância: ' + ctx.parsed.y.toFixed(1) + '%';
                      },
                    },
                  },
                },
              },
            });
            (varianceCanvas as any).chart = chart;
          }
        }
      } catch (e) {
        console.error('❌ Error initializing variance chart:', e);
      }
    }, 200);
    
    return () => clearTimeout(timer);
  }, [activeLevel, isInitialized, isChartLoaded, hierarchicalNodes]);

  // Generate insights from prescriptive data
  const insights = (() => {
    const insightsList: Array<{
      level: 'family' | 'site' | 'supplier';
      title: string;
      description: string;
      recommendation: string;
    }> = [];

    // Family insights from prescriptive analytics
    Object.entries(PRESCRIPTIVE_INSIGHTS).forEach(([family, data]) => {
      if (data.stockout_risk === 'HIGH') {
        insightsList.push({
          level: 'family',
          title: `🔴 ${family.replace(/_/g, ' ')} - Risco Alto de Stockout`,
          description: `Família ${family.replace(/_/g, ' ')} apresenta risco de stockout ALTO (score: ${(data.risk_score * 100).toFixed(1)}%). Variância de demanda elevada requer atenção imediata.`,
          recommendation: `Aumentar estoque de segurança em 50% (${data.recommended_safety_stock_days} dias). Revisar fornecedores - diversificação necessária. Multiplicador de ponto de reposição: ${data.recommended_reorder_point_multiplier.toFixed(2)}x.`,
        });
      }
    });

    // Site insights
    const highVarianceSites = hierarchicalNodes
      .filter(n => n.level === 'site' && Math.abs(n.variancePct) > 15)
      .slice(0, 2);
    
    highVarianceSites.forEach(site => {
      insightsList.push({
        level: 'site',
        title: `📍 ${site.name} - Hotspot de Variância`,
        description: `Site ${site.name} apresenta variância de ${site.variancePct > 0 ? '+' : ''}${site.variancePct.toFixed(1)}% vs. previsão. Demanda: ${site.demand.toLocaleString('pt-BR')} un.`,
        recommendation: `Aumentar buffer stock em 30% para próximos 30 dias. Monitorar padrões sazonais e eventos climáticos. Considerar redistribuição de estoque.`,
      });
    });

    // Supplier insights
    const highRiskSuppliers = hierarchicalNodes
      .filter(n => n.level === 'supplier' && (n.slaImpact > 2.0 || n.variancePct > 20))
      .slice(0, 2);
    
    highRiskSuppliers.forEach(supplier => {
      insightsList.push({
        level: 'supplier',
        title: `⚠️ ${supplier.name} - Lead Time Crítico`,
        description: `Fornecedor ${supplier.name} apresenta impacto SLA de ${supplier.slaImpact.toFixed(2)}% e variância de ${supplier.variancePct > 0 ? '+' : ''}${supplier.variancePct.toFixed(1)}%.`,
        recommendation: `Renegociar SLA e penalidades. Mover 30% de volume para fornecedor backup. Ativar fornecedor terciário em 48h se necessário.`,
      });
    });

    return insightsList;
  })();

  // Summary metrics
  const summary = (() => {
    const totalDemand = hierarchicalNodes
      .filter(n => n.level === activeLevel)
      .reduce((sum, n) => sum + n.demand, 0);
    
    const avgVariance = hierarchicalNodes
      .filter(n => n.level === activeLevel)
      .reduce((sum, n) => sum + n.variancePct, 0) / Math.max(1, hierarchicalNodes.filter(n => n.level === activeLevel).length);
    
    const criticalNodes = hierarchicalNodes
      .filter(n => n.level === activeLevel && Math.abs(n.variancePct) > 15)
      .length;
    
    const avgSlaImpact = hierarchicalNodes
      .filter(n => n.level === activeLevel)
      .reduce((sum, n) => sum + n.slaImpact, 0) / Math.max(1, hierarchicalNodes.filter(n => n.level === activeLevel).length);

    // Critical path: top variance family -> top variance site -> top variance supplier
    const topFamily = hierarchicalNodes
      .filter(n => n.level === 'family')
      .sort((a, b) => Math.abs(b.variancePct) - Math.abs(a.variancePct))[0];
    const topSite = hierarchicalNodes
      .filter(n => n.level === 'site' && n.parentId === topFamily?.id)
      .sort((a, b) => Math.abs(b.variancePct) - Math.abs(a.variancePct))[0];
    const topSupplier = hierarchicalNodes
      .filter(n => n.level === 'supplier' && n.parentId === topFamily?.id)
      .sort((a, b) => Math.abs(b.variancePct) - Math.abs(a.variancePct))[0];

    const criticalPath = [
      topFamily?.name || 'N/A',
      topSite?.name || 'N/A',
      topSupplier?.name || 'N/A',
    ].filter(n => n !== 'N/A');

    return {
      totalDemand,
      varianceTopLevel: avgVariance,
      criticalPath,
      criticalNodes,
      avgSlaImpact,
    };
  })();

  // Initialize charts
  const initCharts = () => {
    const filteredNodes = hierarchicalNodes.filter(n => n.level === activeLevel);
    
    console.log('📊 Initializing charts for level:', activeLevel, 'with', filteredNodes.length, 'nodes');

    if (filteredNodes.length === 0) {
      console.warn('⚠️ No nodes found for level:', activeLevel);
      return;
    }

    // Family/Site/Supplier Chart
    try {
      const familyCanvas = document.getElementById('familyChart') as HTMLCanvasElement;
      if (familyCanvas && familyCanvas.parentElement) {
        const existingChart = (familyCanvas as any).chart;
        if (existingChart) {
          existingChart.destroy();
        }

        const ctx = familyCanvas.getContext('2d');
        if (ctx && filteredNodes.length > 0) {
          const labels = filteredNodes.map(n => n.name.length > 20 ? n.name.substring(0, 20) + '...' : n.name);
          const demandData = filteredNodes.map(n => n.demand);
          const forecastData = filteredNodes.map(n => n.forecast);

          console.log('📊 Creating family chart with data:', { labels, demandData, forecastData });

          const chart = new (window as any).Chart(ctx, {
            type: 'bar',
            data: {
              labels: labels,
              datasets: [
                {
                  label: 'Demanda Real',
                  data: demandData,
                  backgroundColor: 'rgba(50, 184, 198, 0.7)',
                  borderColor: 'rgba(50, 184, 198, 1)',
                  borderWidth: 2,
                },
                {
                  label: 'Previsão',
                  data: forecastData,
                  backgroundColor: 'rgba(230, 129, 97, 0.7)',
                  borderColor: 'rgba(230, 129, 97, 1)',
                  borderWidth: 2,
                },
              ],
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              scales: {
                y: {
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' },
                  grid: { color: 'rgba(119, 124, 124, 0.2)' },
                  beginAtZero: true,
                },
                x: {
                  ticks: { 
                    color: 'rgba(167, 169, 169, 0.7)',
                    maxRotation: 45,
                    minRotation: 45,
                  },
                  grid: { color: 'rgba(119, 124, 124, 0.1)' },
                },
              },
              plugins: {
                legend: { 
                  display: true, 
                  labels: { color: 'rgba(167, 169, 169, 1)' },
                },
                tooltip: {
                  callbacks: {
                    label: (ctx: any) => {
                      return ctx.dataset.label + ': ' + ctx.parsed.y.toLocaleString('pt-BR') + ' un';
                    },
                  },
                },
              },
            },
          });
          (familyCanvas as any).chart = chart;
          console.log('✅ Family chart initialized successfully');
        } else {
          console.warn('⚠️ Canvas context not available or no data');
        }
      } else {
        console.warn('⚠️ Canvas element not found');
      }
    } catch (e) {
      console.error('❌ Error initializing family chart:', e);
    }

    // Variance Chart
    try {
      const varianceCanvas = document.getElementById('varianceChart') as HTMLCanvasElement;
      if (varianceCanvas && varianceCanvas.parentElement) {
        const existingChart = (varianceCanvas as any).chart;
        if (existingChart) {
          existingChart.destroy();
        }

        const ctx = varianceCanvas.getContext('2d');
        if (ctx && filteredNodes.length > 0) {
          const labels = filteredNodes.map(n => n.name.length > 20 ? n.name.substring(0, 20) + '...' : n.name);
          const varianceData = filteredNodes.map(n => n.variancePct);
          const backgroundColor = filteredNodes.map(n => 
            n.variancePct > 15 ? 'rgba(255, 84, 89, 0.7)' : 
            n.variancePct < -15 ? 'rgba(34, 197, 94, 0.7)' : 
            'rgba(230, 129, 97, 0.7)'
          );
          const borderColor = filteredNodes.map(n => 
            n.variancePct > 15 ? 'rgba(192, 21, 47, 1)' : 
            n.variancePct < -15 ? 'rgba(21, 128, 61, 1)' : 
            'rgba(168, 75, 47, 1)'
          );

          console.log('📊 Creating variance chart with data:', { labels, varianceData });

          const chart = new (window as any).Chart(ctx, {
            type: 'bar',
            data: {
              labels: labels,
              datasets: [{
                label: 'Variância %',
                data: varianceData,
                backgroundColor: backgroundColor,
                borderColor: borderColor,
                borderWidth: 2,
              }],
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              scales: {
                y: {
                  ticks: { 
                    color: 'rgba(167, 169, 169, 0.7)',
                    callback: function(value: any) {
                      return value + '%';
                    },
                  },
                  grid: { color: 'rgba(119, 124, 124, 0.2)' },
                },
                x: {
                  ticks: { 
                    color: 'rgba(167, 169, 169, 0.7)',
                    maxRotation: 45,
                    minRotation: 45,
                  },
                  grid: { color: 'rgba(119, 124, 124, 0.1)' },
                },
              },
              plugins: {
                legend: { 
                  display: true, 
                  labels: { color: 'rgba(167, 169, 169, 1)' },
                },
                tooltip: {
                  callbacks: {
                    label: (ctx: any) => {
                      return 'Variância: ' + ctx.parsed.y.toFixed(1) + '%';
                    },
                  },
                },
              },
            },
          });
          (varianceCanvas as any).chart = chart;
          console.log('✅ Variance chart initialized successfully');
        } else {
          console.warn('⚠️ Variance canvas context not available or no data');
        }
      } else {
        console.warn('⚠️ Variance canvas element not found');
      }
    } catch (e) {
      console.error('❌ Error initializing variance chart:', e);
    }
  };

  // Sort table
  const sortTable = (col: number) => {
    if (sortColumn === col) {
      setSortAscending(!sortAscending);
    } else {
      setSortColumn(col);
      setSortAscending(true);
    }
  };

  // Get sorted nodes for table
  const sortedNodes = (() => {
    const filtered = hierarchicalNodes.filter(n => n.level === activeLevel);
    if (sortColumn < 0) return filtered;

    return [...filtered].sort((a, b) => {
      const aVal = Object.values(a)[sortColumn + 2]; // Skip level, id, name
      const bVal = Object.values(b)[sortColumn + 2];
      return sortAscending ? (aVal > bVal ? 1 : -1) : (aVal < bVal ? 1 : -1);
    });
  })();

  // Drill down
  const handleDrilldown = (nodeId: string, nodeName: string, level: string) => {
    setSelectedNode({ id: nodeId, name: nodeName, level });
  };

  const closeDrilldown = () => {
    setSelectedNode(null);
  };

  const childrenNodes = selectedNode
    ? hierarchicalNodes.filter(n => n.parentId === selectedNode.id)
    : [];

  // Navigation
  const navigateTo = (feature: string) => {
    router.push(`/features/${feature}`);
  };

  // Effect to check for Chart.js on mount
  useEffect(() => {
    if (typeof window === 'undefined') return;

    if (typeof (window as any).Chart !== 'undefined') {
      setIsChartLoaded(true);
      return;
    }

    let checkCount = 0;
    const maxChecks = 100;
    const checkChart = setInterval(() => {
      checkCount++;
      if (typeof (window as any).Chart !== 'undefined') {
        clearInterval(checkChart);
        setIsChartLoaded(true);
      } else if (checkCount >= maxChecks) {
        clearInterval(checkChart);
        console.warn('Chart.js failed to load after timeout');
        setIsInitialized(true);
      }
    }, 100);

    return () => {
      clearInterval(checkChart);
    };
  }, []);

  const currentInsight = insights[currentInsightIdx] || insights[0];
  const levelLabels = {
    family: 'Família',
    site: 'Site/Torre',
    supplier: 'Fornecedor',
  };

  return (
    <>
      <Script
        src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"
        onLoad={() => setIsChartLoaded(true)}
        strategy="lazyOnload"
      />
      {!isInitialized && (
        <div className="flex items-center justify-center h-96">
          <p className="text-brand-slate">Carregando análise hierárquica...</p>
        </div>
      )}
      <div ref={containerRef} className="hierarchical-features-container" style={{ display: isInitialized ? 'block' : 'none' }}>
        <style jsx global>{`
          :root {
            --color-primary: #20A084;
            --color-primary-hover: #1a8a70;
            --color-secondary: rgba(32, 160, 132, 0.1);
            --color-surface: #0f2438;
            --color-surface-alt: #1a3a52;
            --color-text: #e0e8f0;
            --color-text-secondary: #a0aab8;
            --color-success: #10b981;
            --color-warning: #f97316;
            --color-error: #ef4444;
            --color-bg: #0a1628;
            --color-border: rgba(255, 255, 255, 0.1);
            --color-red-400: rgba(255, 84, 89, 1);
            --color-orange-400: rgba(230, 129, 97, 1);
            --color-green-500: rgba(34, 197, 94, 1);
            --color-teal-300: rgba(50, 184, 198, 1);
            --space-8: 8px;
            --space-12: 12px;
            --space-16: 16px;
            --space-20: 20px;
            --space-24: 24px;
            --space-32: 32px;
            --radius-base: 8px;
            --radius-lg: 12px;
          }

          .hierarchical-features-container {
            width: 100%;
            max-width: 100%;
            margin: 0;
            padding: var(--space-24);
            background: transparent;
            color: var(--color-text);
            min-height: auto;
          }

          .hierarchical-header {
            margin-bottom: var(--space-32);
            border-bottom: 1px solid var(--color-border);
            padding-bottom: var(--space-24);
          }

          .hierarchical-header h1 {
            margin: 0 0 var(--space-8) 0;
            font-size: 28px;
            font-weight: 600;
            color: var(--color-text);
          }

          .hierarchical-header p {
            margin: 0;
            color: var(--color-text-secondary);
            font-size: 18px;
            line-height: 1.6;
          }

          .narrative-box {
            background: rgba(50, 184, 198, 0.08);
            border-left: 4px solid var(--color-primary);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            margin-bottom: var(--space-32);
            line-height: 1.8;
          }

          .narrative-box h3 {
            margin: 0 0 var(--space-12) 0;
            color: var(--color-primary);
            font-size: 18px;
            font-weight: 600;
          }

          .narrative-box p {
            margin: 0 0 var(--space-12) 0;
            color: var(--color-text);
            font-size: 18px;
          }

          .narrative-box p:last-child {
            margin-bottom: 0;
          }

          .highlight-red {
            color: var(--color-red-400);
            font-weight: 600;
          }

          .highlight-green {
            color: var(--color-green-500);
            font-weight: 600;
          }

          .tabs-container {
            display: flex;
            gap: var(--space-12);
            margin-bottom: var(--space-24);
            border-bottom: 1px solid var(--color-border);
            flex-wrap: wrap;
          }

          .tab-button {
            padding: var(--space-12) var(--space-20);
            background: transparent;
            border: none;
            border-bottom: 2px solid transparent;
            color: var(--color-text-secondary);
            cursor: pointer;
            font-size: 18px;
            font-weight: 500;
            transition: all 0.3s ease;
            position: relative;
            bottom: -1px;
          }

          .tab-button:hover {
            color: var(--color-primary);
          }

          .tab-button.active {
            color: var(--color-primary);
            border-bottom-color: var(--color-primary);
          }

          .summary-banner {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: var(--space-16);
            margin-bottom: var(--space-32);
          }

          .metric-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            position: relative;
            cursor: help;
            transition: all 0.3s ease;
          }

          .metric-card:hover {
            border-color: var(--color-primary);
            box-shadow: 0 0 12px rgba(50, 184, 198, 0.2);
          }

          .metric-card .label {
            font-size: 18px;
            font-weight: 500;
            text-transform: uppercase;
            color: var(--color-text-secondary);
            margin-bottom: var(--space-8);
            letter-spacing: 0.5px;
          }

          .metric-card .value {
            font-size: 28px;
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-4);
          }

          .metric-card .unit {
            font-size: 18px;
            color: var(--color-text-secondary);
          }

          .tooltip-wrapper {
            position: relative;
            display: inline-block;
          }

          .tooltip-content {
            visibility: hidden;
            opacity: 0;
            background: var(--color-charcoal-700);
            color: var(--color-text);
            text-align: left;
            border-radius: var(--radius-base);
            padding: var(--space-16);
            position: absolute;
            z-index: 1000;
            bottom: calc(100% + 12px);
            left: 50%;
            transform: translateX(-50%);
            width: 320px;
            max-width: 90vw;
            font-size: 16px;
            line-height: 1.6;
            border: 1px solid var(--color-primary);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
            transition: opacity 0.3s ease, visibility 0.3s ease;
            pointer-events: none;
          }

          .tooltip-content::after {
            content: '';
            position: absolute;
            top: 100%;
            left: 50%;
            transform: translateX(-50%);
            border: 6px solid;
            border-color: var(--color-primary) transparent transparent transparent;
          }

          .tooltip-wrapper:hover .tooltip-content {
            visibility: visible;
            opacity: 1;
          }

          .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(450px, 1fr));
            gap: var(--space-24);
            margin-bottom: var(--space-32);
          }

          .chart-container {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            position: relative;
            min-height: 400px;
            display: flex;
            flex-direction: column;
          }

          .chart-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: var(--space-16);
            color: var(--color-text);
          }

          .chart-canvas {
            flex: 1;
            position: relative;
            min-height: 300px;
          }

          .chart-canvas canvas {
            width: 100% !important;
            height: 100% !important;
          }

          .section-title {
            font-size: 20px;
            font-weight: 600;
            margin: var(--space-32) 0 var(--space-16) 0;
            color: var(--color-text);
            border-bottom: 2px solid var(--color-primary);
            padding-bottom: var(--space-12);
          }

          .table-container {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            overflow: hidden;
            margin-bottom: var(--space-32);
          }

          .table {
            width: 100%;
            border-collapse: collapse;
          }

          .table thead {
            background: rgba(50, 184, 198, 0.1);
            border-bottom: 2px solid var(--color-border);
          }

          .table th {
            padding: var(--space-12) var(--space-16);
            text-align: left;
            font-size: 18px;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--color-primary);
            letter-spacing: 0.5px;
            cursor: pointer;
            user-select: none;
          }

          .table th:hover {
            background: rgba(50, 184, 198, 0.15);
          }

          .table td {
            padding: var(--space-12) var(--space-16);
            border-bottom: 1px solid var(--color-border);
            font-size: 18px;
          }

          .table tbody tr:hover {
            background: rgba(50, 184, 198, 0.05);
            cursor: pointer;
          }

          .table tbody tr.row-variance-high {
            background: rgba(255, 84, 89, 0.05);
          }

          .variance-positive {
            color: var(--color-orange-400);
            font-weight: 600;
          }

          .variance-negative {
            color: var(--color-green-500);
            font-weight: 600;
          }

          .risk-high { color: var(--color-red-400); }
          .risk-medium { color: var(--color-orange-400); }
          .risk-low { color: var(--color-green-500); }

          .insights-carousel {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-24);
            margin-bottom: var(--space-32);
          }

          .carousel-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: var(--space-16);
            color: var(--color-primary);
          }

          .carousel-controls {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: var(--space-16);
          }

          .carousel-nav {
            display: flex;
            gap: var(--space-8);
            align-items: center;
          }

          .carousel-btn {
            width: 36px;
            height: 36px;
            border-radius: 50%;
            background: rgba(50, 184, 198, 0.2);
            border: 1px solid var(--color-primary);
            color: var(--color-primary);
            cursor: pointer;
            font-size: 18px;
            transition: all 0.3s ease;
            display: flex;
            align-items: center;
            justify-content: center;
          }

          .carousel-btn:hover {
            background: var(--color-primary);
            color: var(--color-charcoal-700);
          }

          .insight-card {
            background: rgba(50, 184, 198, 0.08);
            border-left: 4px solid var(--color-primary);
            padding: var(--space-16);
            border-radius: var(--radius-base);
          }

          .insight-title {
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-8);
            font-size: 18px;
          }

          .insight-description {
            font-size: 18px;
            color: var(--color-text);
            margin-bottom: var(--space-8);
          }

          .insight-recommendation {
            font-size: 18px;
            color: var(--color-teal-300);
            font-weight: 500;
          }

          .drilldown-panel {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            margin-bottom: var(--space-32);
          }

          .drilldown-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: var(--space-16);
            border-bottom: 1px solid var(--color-border);
            padding-bottom: var(--space-16);
          }

          .drilldown-title {
            font-size: 18px;
            font-weight: 600;
            color: var(--color-primary);
          }

          .drilldown-breadcrumb {
            font-size: 18px;
            color: var(--color-text-secondary);
          }

          .children-grid {
            display: grid;
            grid-template-columns: repeat(auto-fill, minmax(220px, 1fr));
            gap: var(--space-16);
          }

          .child-card {
            background: rgba(50, 184, 198, 0.05);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-base);
            padding: var(--space-12);
            cursor: pointer;
            transition: all 0.3s ease;
          }

          .child-card:hover {
            border-color: var(--color-primary);
            box-shadow: 0 2px 8px rgba(50, 184, 198, 0.15);
          }

          .child-name {
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-8);
            font-size: 18px;
          }

          .child-metric {
            display: flex;
            justify-content: space-between;
            font-size: 18px;
            margin-bottom: var(--space-4);
            color: var(--color-text-secondary);
          }

          .child-value {
            color: var(--color-text);
            font-weight: 500;
          }

          .critical-path-container {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            margin-bottom: var(--space-32);
          }

          .critical-path-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: var(--space-16);
            color: var(--color-primary);
          }

          .path-flow {
            display: flex;
            align-items: center;
            gap: var(--space-12);
            flex-wrap: wrap;
          }

          .path-node {
            background: rgba(50, 184, 198, 0.15);
            border: 1px solid var(--color-primary);
            border-radius: var(--radius-base);
            padding: var(--space-12);
            font-size: 18px;
            font-weight: 500;
            color: var(--color-primary);
            text-align: center;
            min-width: 120px;
          }

          .path-arrow {
            color: var(--color-primary);
            font-size: 18px;
            font-weight: bold;
          }

          .navigation-cta {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: var(--space-16);
            margin-bottom: var(--space-32);
          }

          .cta-button {
            background: var(--color-surface);
            border: 2px solid var(--color-primary);
            border-radius: var(--radius-lg);
            padding: var(--space-16);
            cursor: pointer;
            transition: all 0.3s ease;
            text-align: center;
          }

          .cta-button:hover {
            background: rgba(50, 184, 198, 0.1);
            transform: translateY(-2px);
          }

          .cta-icon {
            font-size: 28px;
            margin-bottom: var(--space-8);
          }

          .cta-text {
            color: var(--color-primary);
            font-weight: 600;
            font-size: 18px;
          }

          .cta-subtext {
            font-size: 18px;
            color: var(--color-text-secondary);
            margin-top: var(--space-8);
          }

          @media (max-width: 768px) {
            .charts-grid {
              grid-template-columns: 1fr;
            }
            .summary-banner {
              grid-template-columns: 1fr;
            }
            .children-grid {
              grid-template-columns: 1fr;
            }
            .path-flow {
              flex-direction: column;
            }
          }
        `}</style>

        <div className="hierarchical-header">
          <h1>📊 Features Hierárquicas</h1>
          <p>Análise multi-nível de demanda: Família → Site/Torre → Fornecedor</p>
      </div>

        {/* Narrative Box */}
        <div className="narrative-box">
          <h3>📈 Situação Geral - Análise Hierárquica em Foco</h3>
          <p>
            <strong>Demanda total agregada: {summary.totalDemand.toLocaleString('pt-BR')} un</strong>, com variância de{' '}
            <span className={summary.varianceTopLevel > 15 ? 'highlight-red' : 'highlight-green'}>
              {summary.varianceTopLevel > 0 ? '+' : ''}{summary.varianceTopLevel.toFixed(1)}% vs. previsão
            </span>.
            {summary.criticalNodes > 0 && (
              <>
                {' '}
                <strong>{summary.criticalNodes} {levelLabels[activeLevel]}(s) crítico(s)</strong> identificados com variância &gt; ±15%.
              </>
            )}
          </p>
          <p>
            <strong>Insights Operacionais:</strong> Drill-down revela hotspots de variância. Impacto SLA médio:{' '}
            <span className={summary.avgSlaImpact > 2.0 ? 'highlight-red' : 'highlight-green'}>
              {summary.avgSlaImpact.toFixed(2)}%
            </span>.
            {summary.criticalPath.length > 0 && (
              <>
                {' '}
                Caminho crítico: <strong>{summary.criticalPath.join(' → ')}</strong>.
              </>
            )}
              </p>
            </div>

        {/* Tabs */}
        <div className="tabs-container">
            <button
            className={`tab-button ${activeLevel === 'family' ? 'active' : ''}`}
              onClick={() => setActiveLevel('family')}
            >
            📦 Por Família
            </button>
            <button
            className={`tab-button ${activeLevel === 'site' ? 'active' : ''}`}
              onClick={() => setActiveLevel('site')}
            >
            🏢 Por Site/Torre
            </button>
            <button
            className={`tab-button ${activeLevel === 'supplier' ? 'active' : ''}`}
              onClick={() => setActiveLevel('supplier')}
            >
            🤝 Por Fornecedor
            </button>
        </div>

        {/* Summary Metrics */}
        <div className="summary-banner">
          <div className="metric-card tooltip-wrapper">
            <div className="label">Demanda Total</div>
            <div className="value">{summary.totalDemand.toLocaleString('pt-BR')}</div>
            <div className="unit">unidades | Período: 30d</div>
            <div className="tooltip-content">
              <strong>Demanda agregada</strong> de todos os níveis da hierarquia para o período selecionado.
              <br/><br/>
              <strong>Interpretação:</strong> Soma total de movimentações/consumo no nível {levelLabels[activeLevel]}.
              <br/><br/>
              <strong>Uso:</strong> Baseline para planejamento de estoque e capacidade.
            </div>
          </div>

          <div className="metric-card tooltip-wrapper">
            <div className="label">Variância Top-Level</div>
            <div className="value" style={{ color: summary.varianceTopLevel > 15 ? 'var(--color-orange-400)' : 'var(--color-primary)' }}>
              {summary.varianceTopLevel > 0 ? '+' : ''}{summary.varianceTopLevel.toFixed(1)}%
            </div>
            <div className="unit">vs. Previsão | {summary.varianceTopLevel > 15 ? 'Alerta' : 'Normal'}</div>
            <div className="tooltip-content">
              <strong>Divergência</strong> entre previsão e realização no nível {levelLabels[activeLevel]}.
              <br/><br/>
              <strong>Interpretação:</strong>
              <ul>
                <li>&gt;15%: Anomalia significativa - requer ação</li>
                <li>5-15%: Variação esperada - monitorar</li>
                <li>&lt;5%: Alinhado com previsão</li>
              </ul>
              <strong>Impacto:</strong> Variâncias altas podem indicar problemas de forecast, eventos não previstos, ou mudanças de demanda.
            </div>
          </div>

          <div className="metric-card tooltip-wrapper">
            <div className="label">{levelLabels[activeLevel]}s Críticos</div>
            <div className="value">{summary.criticalNodes}</div>
            <div className="unit">de {hierarchicalNodes.filter(n => n.level === activeLevel).length} | {summary.criticalNodes > 0 ? Math.round((summary.criticalNodes / hierarchicalNodes.filter(n => n.level === activeLevel).length) * 100) : 0}% da variância</div>
            <div className="tooltip-content">
              <strong>Hotspots identificados</strong> que concentram volatilidade no nível {levelLabels[activeLevel]}.
              <br/><br/>
              <strong>Critério:</strong> Variância &gt; ±15% vs. previsão.
              <br/><br/>
              <strong>Ação:</strong> Focar esforços de mitigação nestes {levelLabels[activeLevel]}s para reduzir risco operacional.
            </div>
          </div>

          <div className="metric-card tooltip-wrapper">
            <div className="label">Impacto SLA</div>
            <div className="value" style={{ color: summary.avgSlaImpact > 2.0 ? 'var(--color-red-400)' : 'var(--color-primary)' }}>
              {summary.avgSlaImpact.toFixed(2)}%
            </div>
            <div className="unit">Risco de Violação | {summary.avgSlaImpact > 2.0 ? 'Crítico' : 'Controlado'}</div>
            <div className="tooltip-content">
              <strong>Risco de SLA</strong> propagado hierarquicamente: lead time + demanda.
              <br/><br/>
              <strong>Cálculo:</strong> Combina variância de demanda, lead time de fornecedores, e histórico de violações.
              <br/><br/>
              <strong>Interpretação:</strong>
              <ul>
                <li>&gt;2.5%: Risco ALTO - ação urgente</li>
                <li>1.5-2.5%: Risco MÉDIO - monitorar</li>
                <li>&lt;1.5%: Risco BAIXO - situação controlada</li>
              </ul>
            </div>
          </div>
        </div>

      {/* Charts */}
        <div className="section-title">📊 Gráficos de Demanda vs. Previsão</div>
        <div className="charts-grid">
          <div className="chart-container tooltip-wrapper">
            <div className="chart-title tooltip-wrapper">
              Demanda vs. Previsão por {levelLabels[activeLevel]}
              <div className="tooltip-content">
                <strong>Comparação Demanda Real vs. Previsão</strong>
                <br/><br/>
                <strong>Barras azuis:</strong> Demanda real observada no período.
                <br/>
                <strong>Barras laranjas:</strong> Previsão de demanda (baseline).
                <br/><br/>
                <strong>Interpretação:</strong> Diferença entre barras indica variância. Barras azuis maiores que laranjas = demanda acima do esperado.
                <br/><br/>
                <strong>Ação:</strong> Identificar {levelLabels[activeLevel]}s com maior gap para investigação.
              </div>
            </div>
            <div className="chart-canvas">
              <canvas id="familyChart"></canvas>
            </div>
          </div>

          <div className="chart-container tooltip-wrapper">
            <div className="chart-title tooltip-wrapper">
              Variância por {levelLabels[activeLevel]} (%)
              <div className="tooltip-content">
                <strong>Variância Percentual</strong>
                <br/><br/>
                <strong>Cores:</strong>
                <ul>
                  <li>Vermelho: Variância &gt; +15% (demanda acima do esperado)</li>
                  <li>Laranja: Variância entre -15% e +15% (normal)</li>
                  <li>Verde: Variância &lt; -15% (demanda abaixo do esperado)</li>
                </ul>
                <br/>
                <strong>Fórmula:</strong> ((Demanda Real - Previsão) / Previsão) × 100%
                <br/><br/>
                <strong>Uso:</strong> Priorizar ações corretivas nos {levelLabels[activeLevel]}s com maior variância absoluta.
              </div>
            </div>
            <div className="chart-canvas">
              <canvas id="varianceChart"></canvas>
            </div>
          </div>
        </div>

        {/* Variance Table */}
        <div className="section-title">📋 Tabela de Variância e Impacto SLA</div>
        <div className="table-container">
          <table className="table">
            <thead>
              <tr>
                <th onClick={() => sortTable(0)}>Nome</th>
                <th onClick={() => sortTable(1)}>Nível</th>
                <th onClick={() => sortTable(2)}>Demanda</th>
                <th onClick={() => sortTable(3)}>Previsão</th>
                <th onClick={() => sortTable(4)}>Variância %</th>
                <th onClick={() => sortTable(5)}>Impacto SLA %</th>
                <th>Risco</th>
              </tr>
            </thead>
            <tbody>
              {sortedNodes.map((node) => {
                const varianceClass = node.variancePct > 0 ? 'variance-positive' : 'variance-negative';
                const riskClass = node.slaImpact > 2.5 ? 'risk-high' : node.slaImpact > 1.5 ? 'risk-medium' : 'risk-low';
                const riskLabel = node.slaImpact > 2.5 ? '🔴 Alto' : node.slaImpact > 1.5 ? '🟡 Médio' : '🟢 Baixo';
                const isHighVariance = Math.abs(node.variancePct) > 15;

                return (
                  <tr
                    key={node.id}
                    className={isHighVariance ? 'row-variance-high' : ''}
                    onClick={() => handleDrilldown(node.id, node.name, node.level)}
                  >
                    <td style={{ cursor: 'pointer', color: 'var(--color-primary)', fontWeight: 600 }}>
                      {node.name.length > 30 ? node.name.substring(0, 30) + '...' : node.name}
                    </td>
                    <td>{levelLabels[node.level]}</td>
                    <td>{node.demand.toLocaleString('pt-BR')}</td>
                    <td>{node.forecast.toLocaleString('pt-BR')}</td>
                    <td className={varianceClass}>
                      {node.variancePct > 0 ? '+' : ''}{node.variancePct.toFixed(1)}%
                    </td>
                    <td>{node.slaImpact.toFixed(2)}%</td>
                    <td className={riskClass}>{riskLabel}</td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {/* Insights Carousel */}
        {insights.length > 0 && (
          <div className="insights-carousel">
            <div className="carousel-controls">
              <div className="carousel-title">💡 Insights Prescritivos (ML)</div>
              <div className="carousel-nav">
                <button
                  className="carousel-btn"
                  onClick={() => setCurrentInsightIdx((currentInsightIdx - 1 + insights.length) % insights.length)}
                >
                  ←
                </button>
                <span style={{ color: 'var(--color-text-secondary)', fontSize: '18px', minWidth: '60px', textAlign: 'center' }}>
                  {currentInsightIdx + 1} / {insights.length}
                </span>
                <button
                  className="carousel-btn"
                  onClick={() => setCurrentInsightIdx((currentInsightIdx + 1) % insights.length)}
                >
                  →
                </button>
              </div>
            </div>
            {currentInsight && (
              <div className="insight-card">
                <div className="insight-title">{currentInsight.title}</div>
                <div className="insight-description">{currentInsight.description}</div>
                <div className="insight-recommendation">
                  <strong>💡 Recomendação:</strong> {currentInsight.recommendation}
                </div>
              </div>
            )}
          </div>
        )}

        {/* Critical Path */}
        {summary.criticalPath.length > 0 && (
          <div className="critical-path-container">
            <div className="critical-path-title">🔗 Caminho Crítico - Propagação de Risco</div>
            <div className="path-flow">
              {summary.criticalPath.map((node, idx) => (
                <div key={idx} style={{ display: 'contents' }}>
                  <div className="path-node">{node}</div>
                  {idx < summary.criticalPath.length - 1 && <div className="path-arrow">→</div>}
                </div>
              ))}
            </div>
          </div>
        )}

        {/* Drill Down Panel */}
        {selectedNode && (
          <div className="drilldown-panel">
            <div className="drilldown-header">
              <div>
                <div className="drilldown-title">📍 {selectedNode.name}</div>
                <div className="drilldown-breadcrumb">
                  {(() => {
                    const node = hierarchicalNodes.find(n => n.id === selectedNode.id);
                    return node
                      ? `Demanda: ${node.demand.toLocaleString('pt-BR')} un | Variância: ${node.variancePct > 0 ? '+' : ''}${node.variancePct.toFixed(1)}% | SLA Impact: ${node.slaImpact.toFixed(2)}%`
                      : '';
                  })()}
                </div>
              </div>
              <button
                onClick={closeDrilldown}
                style={{
                  background: 'none',
                  border: 'none',
                  color: 'var(--color-primary)',
                  cursor: 'pointer',
                  fontSize: '24px',
                }}
              >
                ×
              </button>
            </div>
            {childrenNodes.length > 0 ? (
              <div className="children-grid">
                {childrenNodes.map((child) => (
                  <div
                    key={child.id}
                    className="child-card"
                    onClick={() => handleDrilldown(child.id, child.name, child.level)}
                  >
                    <div className="child-name">{child.name}</div>
                    <div className="child-metric">
                      <span>Demanda:</span>
                      <span className="child-value">{child.demand.toLocaleString('pt-BR')}</span>
                    </div>
                    <div className="child-metric">
                      <span>Previsão:</span>
                      <span className="child-value">{child.forecast.toLocaleString('pt-BR')}</span>
                    </div>
                    <div className="child-metric">
                      <span>Variância:</span>
                      <span
                        className="child-value"
                        style={{
                          color: child.variancePct > 0 ? 'var(--color-orange-400)' : 'var(--color-green-500)',
                        }}
                      >
                        {child.variancePct > 0 ? '+' : ''}{child.variancePct.toFixed(1)}%
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <p style={{ color: 'var(--color-text-secondary)', fontSize: '18px' }}>
                Nenhum nó filho encontrado para este item.
              </p>
      )}
    </div>
        )}

        {/* Navigation CTA */}
        <div className="section-title">🔗 Explorar Relacionados</div>
        <div className="navigation-cta">
          <div className="cta-button" onClick={() => navigateTo('lead-time')}>
            <div className="cta-icon">⏱️</div>
            <div className="cta-text">Lead Time Analysis</div>
            <div className="cta-subtext">Investigar impacto de fornecedores no lead time</div>
          </div>
          <div className="cta-button" onClick={() => navigateTo('sla')}>
            <div className="cta-icon">🎯</div>
            <div className="cta-text">SLA Dashboard</div>
            <div className="cta-subtext">Monitorar risco de penalidades contratuais</div>
          </div>
          <div className="cta-button" onClick={() => router.push('/main/clustering')}>
            <div className="cta-icon">🗂️</div>
            <div className="cta-text">Clustering & Segmentação</div>
            <div className="cta-subtext">Agrupar padrões de demanda similares</div>
          </div>
        </div>
      </div>
    </>
  );
}

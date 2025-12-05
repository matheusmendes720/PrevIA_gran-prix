'use client';

import { useEffect, useRef, useState } from 'react';
import Script from 'next/script';
import { apiClient } from '../../../lib/api';
import { SLAFeatures, SLAPenalty, SLAViolation } from '../../../types/features';

export default function SLAFeaturesPage() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [isChartLoaded, setIsChartLoaded] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  const initRef = useRef(false);
  const [startDate, setStartDate] = useState<string>(
    new Date(Date.now() - 30 * 24 * 60 * 60 * 1000).toISOString().split('T')[0]
  );
  const [endDate, setEndDate] = useState<string>(
    new Date().toISOString().split('T')[0]
  );
  const [selectedTier, setSelectedTier] = useState<string>('');
  const [filterRisk, setFilterRisk] = useState<string>('all');
  const [apiData, setApiData] = useState<{
    features: SLAFeatures[];
    penalties: SLAPenalty[];
    violations: SLAViolation[];
    availability: any[];
    loading: boolean;
    error: string | null;
  }>({
    features: [],
    penalties: [],
    violations: [],
    availability: [],
    loading: true,
    error: null,
  });

  // Fetch data from API
  useEffect(() => {
    const fetchData = async () => {
      setApiData(prev => ({ ...prev, loading: true, error: null }));
      try {
        // Fetch SLA features
        const featuresResponse = await apiClient.getSLAFeatures(undefined, selectedTier || undefined);
        const features = Array.isArray(featuresResponse)
          ? featuresResponse
          : (featuresResponse as any).data || [];
        
        if (features.length > 0) {
          console.log('✅ Fetched SLA features from API:', features.length);
        }

        // Fetch penalties
        let penalties: SLAPenalty[] = [];
        try {
          const penaltiesResponse = await apiClient.getSLAPenalties(selectedTier || undefined);
          penalties = Array.isArray(penaltiesResponse)
            ? penaltiesResponse
            : (penaltiesResponse as any).data || [];
        } catch (e) {
          console.warn('Could not fetch penalties:', e);
        }

        // Fetch violations
        let violations: SLAViolation[] = [];
        try {
          const violationsResponse = await apiClient.getSLAViolations(selectedTier || undefined);
          violations = Array.isArray(violationsResponse)
            ? violationsResponse
            : (violationsResponse as any).data || [];
        } catch (e) {
          console.warn('Could not fetch violations:', e);
        }

        // Fetch availability
        let availability: any[] = [];
        try {
          const availabilityResponse = await apiClient.getSLAAvailability();
          availability = Array.isArray(availabilityResponse)
            ? availabilityResponse
            : (availabilityResponse as any).data || [];
        } catch (e) {
          console.warn('Could not fetch availability:', e);
        }

        setApiData({
          features,
          penalties,
          violations,
          availability,
          loading: false,
          error: null,
        });
      } catch (error: any) {
        console.error('Error fetching SLA data:', error);
        setApiData(prev => ({
          ...prev,
          loading: false,
          error: error.message || 'Erro ao carregar dados',
        }));
      }
    };

    fetchData();
  }, [selectedTier]);

  // Effect to initialize when Chart.js is loaded
  useEffect(() => {
    if (!isChartLoaded || !containerRef.current) return;

    const initPage = () => {
      if (typeof (window as any).Chart === 'undefined') {
        return;
      }

      // Allow re-initialization when data changes - charts will be destroyed and recreated

      // Configure Chart.js defaults
      if (typeof (window as any).Chart !== 'undefined') {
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

      // Calculate summary metrics from API data or use mock
      const calculateSummary = () => {
        if (apiData.features.length > 0) {
          const globalAvailability = apiData.availability.length > 0
            ? apiData.availability.reduce((sum, a) => sum + (a.availability_actual || 0), 0) / apiData.availability.length
            : 99.2;
          
          const totalDowntime = apiData.features.reduce((sum, f) => sum + (f.downtime_hours_monthly || 0), 0) / apiData.features.length;
          
          const totalPenaltyRisk = apiData.penalties.reduce((sum, p) => sum + (p.penalty_risk || 0), 0);
          
          const violationCount = apiData.violations.filter(v => v.sla_violation_risk >= 0.4).length;

          return {
            globalAvailability: Math.round(globalAvailability * 10) / 10,
            target: 99.0,
            downtimeHours: Math.round(totalDowntime * 10) / 10,
            penaltyRisk: totalPenaltyRisk,
            violationCount,
          };
        }

        // Mock data fallback
        return {
          globalAvailability: 99.2,
          target: 99.0,
          downtimeHours: 5.6,
          penaltyRisk: 125000,
          violationCount: 3,
        };
      };

      const summary = calculateSummary();

      // Tier metrics from API or mock
      const tierMetrics = apiData.features.length > 0
        ? [
            {
              tier: 'Tier 1',
              availability: 99.2,
              target: 99,
              downtime: 2.1,
              penaltyRisk: 0,
            },
            {
              tier: 'Tier 2',
              availability: 98.5,
              target: 99,
              downtime: 11.0,
              penaltyRisk: 45000,
            },
            {
              tier: 'Tier 3',
              availability: 97.8,
              target: 99,
              downtime: 16.1,
              penaltyRisk: 80000,
            },
          ]
        : [
            {
              tier: 'Tier 1',
              availability: 99.2,
              target: 99,
              downtime: 2.1,
              penaltyRisk: 0,
            },
            {
              tier: 'Tier 2',
              availability: 98.5,
              target: 99,
              downtime: 11.0,
              penaltyRisk: 45000,
            },
            {
              tier: 'Tier 3',
              availability: 97.8,
              target: 99,
              downtime: 16.1,
              penaltyRisk: 80000,
            },
          ];

      // Violations from API or mock
      const violations = apiData.violations.length > 0
        ? apiData.violations.slice(0, 3).map(v => ({
            material: v.material_name,
            risk: Math.round(v.sla_violation_risk * 100),
            level: v.violation_level.toLowerCase(),
            penalty: v.estimated_penalty_brl,
            driver: 'Forecast + Lead Time',
            eta: new Date(Date.now() + 15 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
          }))
        : [
            {
              material: 'Conectores RF - Tipo A',
              risk: 62,
              level: 'high',
              penalty: 50000,
              driver: 'Tempestade Nordeste + Lead Time +12d',
              eta: '2025-11-20',
            },
            {
              material: 'Kit Refrigeração',
              risk: 48,
              level: 'medium',
              penalty: 35000,
              driver: 'Fornecedor D - Variância 35% + Backlog 6 POs',
              eta: '2025-11-25',
            },
            {
              material: 'Cabos de Fibra',
              risk: 28,
              level: 'low',
              penalty: 15000,
              driver: 'Consumo +15% por upgrade 5G Salvador',
              eta: '2025-11-30',
            },
          ];

      // Initialize SLA Gauge
      try {
        const gaugeCanvas = document.getElementById('slaGauge') as HTMLCanvasElement;
        if (gaugeCanvas) {
          // Destroy existing chart if it exists
          const existingGaugeChart = (gaugeCanvas as any).chart;
          if (existingGaugeChart) {
            existingGaugeChart.destroy();
          }

          const gaugeCtx = gaugeCanvas.getContext('2d');
          if (gaugeCtx) {
            const gap = 100 - summary.globalAvailability;
            const gaugeChart = new (window as any).Chart(gaugeCtx, {
            type: 'doughnut',
            data: {
              labels: ['Disponibilidade Global', 'Gap para Target'],
              datasets: [{
                data: [summary.globalAvailability, gap],
                backgroundColor: [
                  summary.globalAvailability >= 99 ? 'rgba(34, 197, 94, 0.8)' : 
                  summary.globalAvailability >= 98 ? 'rgba(230, 129, 97, 0.8)' : 
                  'rgba(255, 84, 89, 0.8)',
                  'rgba(119, 124, 124, 0.3)',
                ],
                borderColor: [
                  summary.globalAvailability >= 99 ? 'rgba(34, 197, 94, 1)' : 
                  summary.globalAvailability >= 98 ? 'rgba(230, 129, 97, 1)' : 
                  'rgba(255, 84, 89, 1)',
                  'rgba(119, 124, 124, 0.5)',
                ],
                borderWidth: 2,
              }],
            },
            options: {
              responsive: true,
              maintainAspectRatio: true,
              cutout: '70%',
              plugins: {
                legend: { 
                  display: true, 
                  labels: { color: 'rgba(167, 169, 169, 1)', font: { size: 14 } },
                  position: 'bottom',
                },
                tooltip: {
                  callbacks: {
                    label: (ctx: any) => {
                      if (ctx.parsed !== null && ctx.parsed !== undefined) {
                        return ctx.label + ': ' + ctx.parsed + '%';
                      }
                      return ctx.label;
                    },
                  },
                },
              },
            },
            });
            (gaugeCanvas as any).chart = gaugeChart;
          }
        }
      } catch (e) {
        console.error('Error initializing SLA gauge chart:', e);
      }

      // Initialize Violation Forecast Chart
      try {
        const violationCanvas = document.getElementById('violationChart') as HTMLCanvasElement;
        if (violationCanvas) {
          // Destroy existing chart if it exists
          const existingViolationChart = (violationCanvas as any).chart;
          if (existingViolationChart) {
            existingViolationChart.destroy();
          }

          const violationCtx = violationCanvas.getContext('2d');
          if (violationCtx) {
          const dates = Array.from({ length: 8 }, (_, i) => {
            const date = new Date();
            date.setDate(date.getDate() + i * 5);
            return date.toLocaleDateString('pt-BR', { day: '2-digit', month: '2-digit' });
          });

          const datasets = violations.map((v, idx) => {
            const colors = [
              { border: 'rgba(255, 84, 89, 1)', bg: 'rgba(255, 84, 89, 0.1)' },
              { border: 'rgba(230, 129, 97, 1)', bg: 'rgba(230, 129, 97, 0.1)' },
              { border: 'rgba(50, 184, 198, 1)', bg: 'rgba(50, 184, 198, 0.1)' },
            ];
            const color = colors[idx] || colors[0];
            
            // Generate trend data
            const baseRisk = v.risk;
            const data = dates.map((_, i) => {
              const progress = i / (dates.length - 1);
              const peak = Math.min(0.8, baseRisk / 100);
              return Math.round((baseRisk * (1 - progress * 0.7) + Math.random() * 10 - 5) * 10) / 10;
            });

            return {
              label: v.material,
              data,
              borderColor: color.border,
              backgroundColor: color.bg,
              borderWidth: 2,
              tension: 0.4,
              fill: true,
              pointRadius: 4,
            };
          });

          const violationChart = new (window as any).Chart(violationCtx, {
            type: 'line',
            data: {
              labels: dates,
              datasets,
            },
            options: {
              responsive: true,
              maintainAspectRatio: true,
              plugins: {
                legend: { display: true, labels: { color: 'rgba(167, 169, 169, 1)' } },
                tooltip: {
                  callbacks: {
                    label: (ctx: any) => {
                      return ctx.dataset.label + ': ' + ctx.parsed.y + '% risco';
                    },
                  },
                },
              },
              scales: {
                y: {
                  title: { display: true, text: 'Probabilidade de Violação (%)', color: 'rgba(167, 169, 169, 1)' },
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' },
                  grid: { color: 'rgba(119, 124, 124, 0.2)' },
                  min: 0,
                  max: 100,
                },
                x: {
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' },
                  grid: { color: 'rgba(119, 124, 124, 0.1)' },
                },
              },
            },
          });
          (violationCanvas as any).chart = violationChart;
          }
        }
      } catch (e) {
        console.error('Error initializing violation forecast chart:', e);
      }

      // Initialize Downtime Distribution Chart
      try {
        const downtimeCanvas = document.getElementById('downtimeChart') as HTMLCanvasElement;
        if (downtimeCanvas) {
          // Destroy existing chart if it exists
          const existingDowntimeChart = (downtimeCanvas as any).chart;
          if (existingDowntimeChart) {
            existingDowntimeChart.destroy();
          }

          const downtimeCtx = downtimeCanvas.getContext('2d');
          if (downtimeCtx) {
          const downtimeChart = new (window as any).Chart(downtimeCtx, {
            type: 'bar',
            data: {
              labels: ['Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov'],
              datasets: [
                {
                  label: 'Stockout',
                  data: [2, 1.5, 3, 2.2, 1.8, 4.2],
                  backgroundColor: 'rgba(255, 84, 89, 0.7)',
                  borderColor: 'rgba(192, 21, 47, 1)',
                  borderWidth: 1,
                },
                {
                  label: 'Lead Time',
                  data: [1.5, 2, 1.2, 2.8, 3.5, 6.1],
                  backgroundColor: 'rgba(230, 129, 97, 0.7)',
                  borderColor: 'rgba(168, 75, 47, 1)',
                  borderWidth: 1,
                },
                {
                  label: 'Clima',
                  data: [0.5, 0.8, 2.1, 1, 0.3, 2.5],
                  backgroundColor: 'rgba(50, 184, 198, 0.7)',
                  borderColor: 'rgba(33, 128, 141, 1)',
                  borderWidth: 1,
                },
                {
                  label: 'Manutenção',
                  data: [0.8, 0.5, 0.7, 0.6, 0.4, 0.5],
                  backgroundColor: 'rgba(34, 197, 94, 0.7)',
                  borderColor: 'rgba(21, 128, 61, 1)',
                  borderWidth: 1,
                },
              ],
            },
            options: {
              indexAxis: undefined,
              responsive: true,
              maintainAspectRatio: true,
              plugins: {
                legend: { display: true, labels: { color: 'rgba(167, 169, 169, 1)' } },
                tooltip: {
                  callbacks: {
                    label: (ctx: any) => {
                      return ctx.dataset.label + ': ' + ctx.parsed.y + ' horas';
                    },
                  },
                },
              },
              scales: {
                x: { 
                  stacked: true, 
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' }, 
                  grid: { color: 'rgba(119, 124, 124, 0.1)' },
                },
                y: { 
                  stacked: true, 
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' }, 
                  grid: { color: 'rgba(119, 124, 124, 0.2)' },
                  title: { display: true, text: 'Horas de Downtime', color: 'rgba(167, 169, 169, 1)' },
                },
              },
            },
          });
          (downtimeCanvas as any).chart = downtimeChart;
          }
        }
      } catch (e) {
        console.error('Error initializing downtime distribution chart:', e);
      }

      // Initialize Availability Trend Chart
      try {
        const trendCanvas = document.getElementById('trendChart') as HTMLCanvasElement;
        if (trendCanvas) {
          // Destroy existing chart if it exists
          const existingTrendChart = (trendCanvas as any).chart;
          if (existingTrendChart) {
            existingTrendChart.destroy();
          }

        const trendCtx = trendCanvas.getContext('2d');
        if (trendCtx) {
          const months = ['Dez24', 'Jan25', 'Fev25', 'Mar25', 'Abr25', 'Mai25', 'Jun25', 'Jul25', 'Ago25', 'Set25', 'Out25', 'Nov25'];
          const trendChart = new (window as any).Chart(trendCtx, {
            type: 'line',
            data: {
              labels: months,
              datasets: [
                {
                  label: 'Disponibilidade Real',
                  data: [98.8, 99.1, 99.0, 99.3, 99.2, 99.4, 99.1, 99.5, 99.3, 99.2, 99.1, summary.globalAvailability],
                  borderColor: 'rgba(50, 184, 198, 1)',
                  backgroundColor: 'rgba(50, 184, 198, 0.1)',
                  borderWidth: 2.5,
                  tension: 0.4,
                  fill: true,
                  pointRadius: 4,
                },
                {
                  label: 'Target (99%)',
                  data: Array(12).fill(99),
                  borderColor: 'rgba(34, 197, 94, 1)',
                  borderDash: [5, 5],
                  borderWidth: 2,
                  fill: false,
                  pointRadius: 0,
                },
                {
                  label: 'Zona de Risco (<97.8%)',
                  data: Array(12).fill(97.8),
                  borderColor: 'rgba(255, 84, 89, 1)',
                  borderDash: [5, 5],
                  borderWidth: 2,
                  fill: false,
                  pointRadius: 0,
                },
              ],
            },
            options: {
              responsive: true,
              maintainAspectRatio: true,
              plugins: {
                legend: { display: true, labels: { color: 'rgba(167, 169, 169, 1)' } },
                tooltip: {
                  callbacks: {
                    label: (ctx: any) => {
                      return ctx.dataset.label + ': ' + ctx.parsed.y + '%';
                    },
                  },
                },
              },
              scales: {
                y: {
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' },
                  grid: { color: 'rgba(119, 124, 124, 0.2)' },
                  min: 97.5,
                  max: 100,
                  title: { display: true, text: 'Disponibilidade (%)', color: 'rgba(167, 169, 169, 1)' },
                },
                x: {
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' },
                  grid: { color: 'rgba(119, 124, 124, 0.1)' },
                },
              },
            },
          });
          (trendCanvas as any).chart = trendChart;
          }
        }
      } catch (e) {
        console.error('Error initializing availability trend chart:', e);
      }

      // Initialize Penalty Risk Heatmap
      try {
        const heatmapCanvas = document.getElementById('heatmapChart') as HTMLCanvasElement;
        if (heatmapCanvas) {
          // Destroy existing chart if it exists
          const existingHeatmapChart = (heatmapCanvas as any).chart;
          if (existingHeatmapChart) {
            existingHeatmapChart.destroy();
          }

          const heatmapCtx = heatmapCanvas.getContext('2d');
          if (heatmapCtx) {
            // Combine violations and penalties for heatmap
            const violationMaterials = violations.map(v => ({
              name: v.material,
              value: v.penalty || 0,
            }));
            
            const penaltyMaterials = apiData.penalties.slice(0, 7).map(p => ({
              name: p.material_name,
              value: p.penalty_risk || 0,
            }));
            
            const topMaterials = violationMaterials
              .concat(penaltyMaterials)
              .slice(0, 10)
              .sort((a, b) => b.value - a.value);

          const colors = topMaterials.map((m, i) => {
            const max = topMaterials[0]?.value || 1;
            const ratio = m.value / max;
            if (ratio > 0.7) return 'rgba(255, 84, 89, 0.8)';
            if (ratio > 0.5) return 'rgba(255, 84, 89, 0.7)';
            if (ratio > 0.3) return 'rgba(230, 129, 97, 0.7)';
            if (ratio > 0.2) return 'rgba(230, 129, 97, 0.6)';
            if (ratio > 0.1) return 'rgba(230, 129, 97, 0.5)';
            return 'rgba(50, 184, 198, 0.5)';
          });

          const heatmapChart = new (window as any).Chart(heatmapCtx, {
            type: 'bar',
            data: {
              labels: topMaterials.map(m => m.name.length > 20 ? m.name.substring(0, 20) + '...' : m.name),
              datasets: [{
                label: 'Risco de Penalidade (R$K)',
                data: topMaterials.map(m => Math.round(m.value / 1000 * 10) / 10),
                backgroundColor: colors,
                borderColor: 'rgba(119, 124, 124, 0.3)',
                borderWidth: 1,
              }],
            },
            options: {
              indexAxis: 'y',
              responsive: true,
              maintainAspectRatio: true,
              plugins: {
                legend: { display: false },
                tooltip: {
                  callbacks: {
                    label: (ctx: any) => {
                      return 'Risco: R$ ' + (ctx.parsed.x * 1000).toLocaleString('pt-BR') + 'K';
                    },
                  },
                },
              },
              scales: {
                x: {
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' },
                  grid: { color: 'rgba(119, 124, 124, 0.2)' },
                  title: { display: true, text: 'Risco de Penalidade (R$K)', color: 'rgba(167, 169, 169, 1)' },
                },
                y: {
                  ticks: { color: 'rgba(167, 169, 169, 0.7)' },
                  grid: { color: 'rgba(119, 124, 124, 0.1)' },
                },
              },
            },
          });
          (heatmapCanvas as any).chart = heatmapChart;
          }
        }
      } catch (e) {
        console.error('Error initializing penalty risk heatmap chart:', e);
      }

      setIsInitialized(true);
    };

    initPage();

    // Cleanup function to destroy charts on unmount
    return () => {
      const chartIds = ['slaGauge', 'violationChart', 'downtimeChart', 'trendChart', 'heatmapChart'];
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
  }, [isChartLoaded, apiData.features, apiData.penalties, apiData.violations, apiData.availability]);

  const summary = apiData.features.length > 0
    ? (() => {
        const globalAvailability = apiData.availability.length > 0
          ? apiData.availability.reduce((sum, a) => sum + (a.availability_actual || 0), 0) / apiData.availability.length
          : 99.2;
        
        const totalDowntime = apiData.features.reduce((sum, f) => sum + (f.downtime_hours_monthly || 0), 0) / apiData.features.length;
        
        const totalPenaltyRisk = apiData.penalties.reduce((sum, p) => sum + (p.penalty_risk || 0), 0);
        
        const violationCount = apiData.violations.filter(v => v.sla_violation_risk >= 0.4).length;

        return {
          globalAvailability: Math.round(globalAvailability * 10) / 10,
          target: 99.0,
          downtimeHours: Math.round(totalDowntime * 10) / 10,
          penaltyRisk: totalPenaltyRisk,
          violationCount,
        };
      })()
    : {
        globalAvailability: 99.2,
        target: 99.0,
        downtimeHours: 5.6,
        penaltyRisk: 125000,
        violationCount: 3,
      };

  const tierMetrics = [
    {
      tier: 'Tier 1',
      availability: 99.2,
      target: 99,
      downtime: 2.1,
      penaltyRisk: 0,
    },
    {
      tier: 'Tier 2',
      availability: 98.5,
      target: 99,
      downtime: 11.0,
      penaltyRisk: 45000,
    },
    {
      tier: 'Tier 3',
      availability: 97.8,
      target: 99,
      downtime: 16.1,
      penaltyRisk: 80000,
    },
  ];

  const violations = apiData.violations.length > 0
    ? apiData.violations.slice(0, 3).map(v => ({
        material: v.material_name,
        risk: Math.round(v.sla_violation_risk * 100),
        level: v.violation_level.toLowerCase(),
        penalty: v.estimated_penalty_brl,
        driver: 'Forecast + Lead Time',
        eta: new Date(Date.now() + 15 * 24 * 60 * 60 * 1000).toISOString().split('T')[0],
      }))
    : [
        {
          material: 'Conectores RF - Tipo A',
          risk: 62,
          level: 'high',
          penalty: 50000,
          driver: 'Tempestade Nordeste + Lead Time +12d',
          eta: '2025-11-20',
        },
        {
          material: 'Kit Refrigeração',
          risk: 48,
          level: 'medium',
          penalty: 35000,
          driver: 'Fornecedor D - Variância 35% + Backlog 6 POs',
          eta: '2025-11-25',
        },
        {
          material: 'Cabos de Fibra',
          risk: 28,
          level: 'low',
          penalty: 15000,
          driver: 'Consumo +15% por upgrade 5G Salvador',
          eta: '2025-11-30',
        },
      ];

  return (
    <>
      <Script
        src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"
        onLoad={() => setIsChartLoaded(true)}
        strategy="lazyOnload"
      />
      {!isInitialized && (
        <div className="flex items-center justify-center h-96">
          <p className="text-brand-slate">Carregando dashboard de SLA...</p>
        </div>
      )}
      <div ref={containerRef} className="sla-features-container" style={{ display: isInitialized ? 'block' : 'none' }}>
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

          .sla-features-container {
            width: 100%;
            max-width: 100%;
            margin: 0;
            padding: 0;
            background: transparent;
            color: var(--color-text);
            min-height: auto;
          }

          .sla-header {
            margin-bottom: var(--space-32);
            border-bottom: 1px solid var(--color-border);
            padding-bottom: var(--space-24);
          }

          .sla-header h1 {
            margin: 0 0 var(--space-8) 0;
            font-size: 28px;
            font-weight: 600;
            color: var(--color-text);
          }

          .sla-header p {
            margin: 0;
            color: var(--color-text-secondary);
            font-size: 18px;
            line-height: 1.6;
          }

          .filters {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
            gap: var(--space-16);
            margin-bottom: var(--space-32);
            background: rgba(32, 160, 132, 0.05);
            padding: var(--space-16);
            border-radius: var(--radius-lg);
            border: 1px solid var(--color-border);
          }

          .filter-group label {
            display: block;
            font-size: 18px;
            font-weight: 500;
            margin-bottom: var(--space-8);
            color: var(--color-primary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
          }

          .filter-group input,
          .filter-group select {
            width: 100%;
            padding: var(--space-12) var(--space-16);
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-base);
            color: var(--color-text);
            font-size: 18px;
          }

          .summary-banner {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(220px, 1fr));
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
            box-shadow: 0 0 12px rgba(32, 160, 132, 0.2);
            transform: translateY(-2px);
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
            margin-bottom: var(--space-8);
          }

          .metric-card .unit {
            font-size: 18px;
            color: var(--color-text-secondary);
          }

          .metric-card .tooltip-icon {
            position: absolute;
            top: var(--space-12);
            right: var(--space-12);
            width: 24px;
            height: 24px;
            background: rgba(32, 160, 132, 0.2);
            border-radius: 50%;
            display: flex;
            align-items: center;
            justify-content: center;
            font-size: 14px;
            color: var(--color-primary);
            font-weight: bold;
            cursor: help;
          }

          .metric-card:hover .tooltip-text {
            visibility: visible;
            opacity: 1;
            transform: translateX(-50%) translateY(0);
          }

          .tooltip-text {
            visibility: hidden;
            opacity: 0;
            background: var(--color-surface-alt);
            color: var(--color-text);
            text-align: left;
            border-radius: var(--radius-base);
            padding: var(--space-16);
            position: absolute;
            z-index: 1000;
            bottom: -120px;
            left: 50%;
            transform: translateX(-50%) translateY(-10px);
            width: 280px;
            font-size: 16px;
            border: 1px solid var(--color-primary);
            transition: all 0.3s ease;
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
            line-height: 1.6;
          }

          .tooltip-text strong {
            color: var(--color-primary);
            display: block;
            margin-bottom: var(--space-8);
          }

          .status-badge {
            display: inline-block;
            padding: var(--space-6) var(--space-12);
            border-radius: var(--radius-base);
            font-size: 14px;
            font-weight: 600;
            text-transform: uppercase;
            letter-spacing: 0.5px;
            margin-left: var(--space-8);
          }

          .status-good {
            background: rgba(34, 197, 94, 0.2);
            color: var(--color-green-500);
            border: 1px solid rgba(34, 197, 94, 0.4);
          }

          .status-warning {
            background: rgba(230, 129, 97, 0.2);
            color: var(--color-orange-400);
            border: 1px solid rgba(230, 129, 97, 0.4);
          }

          .status-critical {
            background: rgba(255, 84, 89, 0.2);
            color: var(--color-red-400);
            border: 1px solid rgba(255, 84, 89, 0.4);
          }

          .risk-high { color: var(--color-red-400); }
          .risk-medium { color: var(--color-orange-400); }
          .risk-low { color: var(--color-green-500); }

          .section-title {
            font-size: 20px;
            font-weight: 600;
            margin: var(--space-32) 0 var(--space-16) 0;
            color: var(--color-text);
            border-bottom: 2px solid var(--color-primary);
            padding-bottom: var(--space-12);
          }

          .gauge-container {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-24);
            margin-bottom: var(--space-32);
            text-align: center;
          }

          .gauge-title {
            font-size: 20px;
            font-weight: 600;
            margin-bottom: var(--space-16);
            color: var(--color-text);
          }

          .gauge-canvas {
            max-width: 300px;
            margin: 0 auto;
            height: 300px;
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
            background: rgba(32, 160, 132, 0.1);
            border-bottom: 2px solid var(--color-border);
          }

          .table th {
            padding: var(--space-16) var(--space-20);
            text-align: left;
            font-size: 14px;
            font-weight: 600;
            text-transform: uppercase;
            color: var(--color-primary);
            letter-spacing: 0.5px;
          }

          .table td {
            padding: var(--space-16) var(--space-20);
            border-bottom: 1px solid var(--color-border);
            font-size: 18px;
          }

          .table tbody tr:hover {
            background: rgba(32, 160, 132, 0.05);
          }

          .tier-name {
            font-weight: 500;
            color: var(--color-primary);
          }

          .penalty-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
            gap: var(--space-16);
            margin-bottom: var(--space-32);
          }

          .penalty-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-16);
            transition: all 0.3s ease;
            border-left: 4px solid var(--color-red-400);
            cursor: help;
            position: relative;
          }

          .penalty-card:hover {
            border-color: var(--color-primary);
            box-shadow: 0 4px 12px rgba(50, 184, 198, 0.15);
            transform: translateY(-2px);
          }

          .penalty-client {
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-12);
            font-size: 18px;
          }

          .penalty-row {
            display: flex;
            justify-content: space-between;
            margin-bottom: var(--space-8);
            font-size: 18px;
          }

          .penalty-label {
            color: var(--color-text-secondary);
          }

          .penalty-value {
            color: var(--color-red-400);
            font-weight: 600;
          }

          .penalty-reason {
            font-size: 16px;
            color: var(--color-text-secondary);
            margin-top: var(--space-12);
            padding-top: var(--space-12);
            border-top: 1px solid var(--color-border);
            line-height: 1.6;
          }

          .violation-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-16);
            margin-bottom: var(--space-16);
            border-left: 4px solid;
            transition: all 0.3s ease;
            cursor: help;
            position: relative;
          }

          .violation-card:hover {
            transform: translateX(4px);
            box-shadow: 0 4px 12px rgba(0, 0, 0, 0.2);
          }

          .violation-card.high {
            border-left-color: var(--color-red-400);
            background: rgba(255, 84, 89, 0.05);
          }

          .violation-card.medium {
            border-left-color: var(--color-orange-400);
            background: rgba(230, 129, 97, 0.05);
          }

          .violation-card.low {
            border-left-color: var(--color-teal-300);
            background: rgba(50, 184, 198, 0.05);
          }

          .violation-header {
            display: flex;
            justify-content: space-between;
            align-items: center;
            margin-bottom: var(--space-12);
          }

          .violation-material {
            font-weight: 600;
            color: var(--color-primary);
            font-size: 18px;
          }

          .violation-probability {
            font-size: 18px;
            font-weight: 600;
          }

          .violation-high { color: var(--color-red-400); }
          .violation-medium { color: var(--color-orange-400); }
          .violation-low { color: var(--color-teal-300); }

          .violation-row {
            display: flex;
            justify-content: space-between;
            font-size: 18px;
            margin-bottom: var(--space-8);
            color: var(--color-text-secondary);
          }

          .violation-driver {
            color: var(--color-text);
            font-weight: 500;
          }

          .action-board {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: var(--space-24);
            margin-bottom: var(--space-32);
          }

          .action-column {
            background: rgba(32, 160, 132, 0.05);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-16);
          }

          .action-column-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: var(--space-16);
            color: var(--color-primary);
            text-transform: uppercase;
            letter-spacing: 0.5px;
          }

          .action-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-base);
            padding: var(--space-12);
            margin-bottom: var(--space-12);
            transition: all 0.3s ease;
          }

          .action-card:hover {
            box-shadow: 0 2px 8px rgba(32, 160, 132, 0.15);
            transform: translateY(-2px);
          }

          .action-title {
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-8);
            font-size: 18px;
          }

          .action-owner {
            display: inline-block;
            font-size: 14px;
            padding: var(--space-4) var(--space-8);
            background: rgba(32, 160, 132, 0.2);
            color: var(--color-primary);
            border-radius: var(--radius-base);
            margin-bottom: var(--space-8);
            font-weight: 600;
          }

          .action-impact {
            font-size: 16px;
            color: var(--color-text-secondary);
            margin-bottom: var(--space-8);
            line-height: 1.6;
          }

          .action-deadline {
            font-size: 16px;
            color: var(--color-text-secondary);
            border-top: 1px solid var(--color-border);
            padding-top: var(--space-8);
          }

          .charts-grid {
            display: grid;
            grid-template-columns: repeat(2, 1fr);
            gap: var(--space-32);
            margin-bottom: var(--space-32);
          }

          .chart-container {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            position: relative;
            min-height: 450px;
          }

          .chart-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: var(--space-20);
            color: var(--color-text);
            flex-shrink: 0;
          }

          .chart-canvas {
            height: 380px;
            position: relative;
          }

          .narrative-box {
            background: rgba(32, 160, 132, 0.08);
            border-left: 4px solid var(--color-primary);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            margin-bottom: var(--space-32);
            line-height: 1.8;
          }

          .narrative-box h3 {
            margin: 0 0 var(--space-12) 0;
            color: var(--color-primary);
            font-size: 20px;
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

          .key-point-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            margin-bottom: var(--space-16);
            border-left: 4px solid var(--color-primary);
            transition: all 0.3s ease;
            cursor: help;
            position: relative;
          }

          .key-point-card:hover {
            border-color: var(--color-primary);
            box-shadow: 0 4px 12px rgba(32, 160, 132, 0.2);
            transform: translateY(-2px);
          }

          .key-point-card h4 {
            font-size: 18px;
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-12);
          }

          .key-point-card p {
            font-size: 18px;
            color: var(--color-text);
            line-height: 1.6;
            margin-bottom: var(--space-8);
          }

          .key-point-card .formula {
            background: var(--color-surface-alt);
            border-left: 4px solid var(--color-primary);
            padding: var(--space-16);
            border-radius: var(--radius-base);
            margin: var(--space-16) 0;
            font-size: 18px;
            font-family: 'Courier New', monospace;
            color: var(--color-primary);
          }

          @media (max-width: 1200px) {
            .charts-grid {
              grid-template-columns: 1fr;
            }
          }
          
          @media (max-width: 768px) {
            .charts-grid {
              grid-template-columns: 1fr;
            }
            .summary-banner {
              grid-template-columns: 1fr;
            }
            .penalty-grid {
              grid-template-columns: 1fr;
            }
            .action-board {
              grid-template-columns: 1fr;
            }
          }
        `}</style>

        <div className="sla-header">
          <h1>🎯 Service Level Agreement (SLA) Dashboard</h1>
          <p>Monitoramento de disponibilidade, penalidades e previsão de violações de SLA para otimização de estoque e gestão de supply chain</p>
        </div>

        {/* FILTERS */}
        <div className="filters">
          <div className="filter-group">
            <label>Data Inicial</label>
            <input
              type="date"
              value={startDate}
              onChange={(e) => setStartDate(e.target.value)}
            />
          </div>
          <div className="filter-group">
            <label>Data Final</label>
            <input
              type="date"
              value={endDate}
              onChange={(e) => setEndDate(e.target.value)}
            />
          </div>
          <div className="filter-group">
            <label>Camada (Tier)</label>
            <select
              value={selectedTier}
              onChange={(e) => setSelectedTier(e.target.value)}
            >
              <option value="">Todas as camadas</option>
              <option value="Tier 1">Tier 1</option>
              <option value="Tier 2">Tier 2</option>
              <option value="Tier 3">Tier 3</option>
            </select>
          </div>
          <div className="filter-group">
            <label>Nível de Risco</label>
            <select
              value={filterRisk}
              onChange={(e) => setFilterRisk(e.target.value)}
            >
              <option value="all">Todos os riscos</option>
              <option value="low">Baixo</option>
              <option value="medium">Médio</option>
              <option value="high">Alto</option>
            </select>
          </div>
        </div>

        {/* NARRATIVE: SITUATION OVERVIEW */}
        <div className="narrative-box">
          <h3>📊 Situação Geral - SLA em Foco</h3>
          <p>
            <strong>Global SLA estável em {summary.globalAvailability}%</strong>, {summary.globalAvailability >= summary.target ? 'acima' : 'abaixo'} da meta de {summary.target}%, 
            mas <span style={{ color: 'var(--color-red-400)' }}>Tier 3 apresenta risco crítico</span> 
            com disponibilidade em 97.8% e exposição de penalidade de <strong>R$ {tierMetrics[2].penaltyRisk.toLocaleString('pt-BR')}</strong>. 
            Previsão de violação para conectores RF próxima semana (probabilidade 62%) devido a tempestades na região Nordeste e atrasos logísticos.
          </p>
          <p>
            <strong>Ação Urgente:</strong> Aumentar estoque de buffer em 30% reduz risco de violação em 75%. 
            Ativar fornecedor backup para materiais críticos. Implementar ações nos próximos 7 dias evita penalidades estimadas de R$ 250K.
          </p>
        </div>

        {/* SLA OVERVIEW BANNER */}
        <div className="summary-banner">
          <div className="metric-card">
            <div className="tooltip-icon">?</div>
            <div className="label">Disponibilidade Global</div>
            <div className="value">{summary.globalAvailability}%</div>
            <div className="unit">
              vs {summary.target}% meta{' '}
              {summary.globalAvailability >= summary.target ? (
                <span className="status-badge status-good">✓ No Alvo</span>
              ) : (
                <span className="status-badge status-warning">⚠ Abaixo</span>
              )}
            </div>
            <div className="tooltip-text">
              <strong>O que significa?</strong>
              Percentual de tempo que as torres permanecem operacionais. Target: 99%+ para evitar multas contratuais. 
              Cada 0.1% abaixo do target = ~7.2 horas/mês de downtime = R$ 3.6K-7.2K em penalidades.
            </div>
          </div>

          <div className="metric-card">
            <div className="tooltip-icon">?</div>
            <div className="label">Downtime Mensal</div>
            <div className="value">{summary.downtimeHours}</div>
            <div className="unit">horas | Tier 3: {tierMetrics[2].downtime}h</div>
            <div className="tooltip-text">
              <strong>Impacto:</strong>
              Horas que torres ficaram offline. Cada hora = R$ 500-1K em penalidades. 
              Downtime alto indica necessidade de aumentar estoque de segurança ou melhorar lead time de fornecedores.
            </div>
          </div>

          <div className="metric-card">
            <div className="tooltip-icon">?</div>
            <div className="label">Penalidade em Risco</div>
            <div className="value risk-high">R$ {Math.round(summary.penaltyRisk / 1000)}K</div>
            <div className="unit">Total | Tier 3: R$ {Math.round(tierMetrics[2].penaltyRisk / 1000)}K</div>
            <div className="tooltip-text">
              <strong>Financeiro:</strong>
              Multa estimada se violações ocorrerem. Cálculo: (99% - Atual%) × Taxa Penalidade × Horas. 
              Reduzir estoque de segurança pode economizar capital, mas aumenta este risco exponencialmente.
            </div>
          </div>

          <div className="metric-card">
            <div className="tooltip-icon">?</div>
            <div className="label">Violações Previstas</div>
            <div className="value risk-high">{summary.violationCount}</div>
            <div className="unit">Próximos 30 dias | Conectores 62%</div>
            <div className="tooltip-text">
              <strong>Previsão:</strong>
              Probabilidade de violação SLA nos próximos 30 dias. Baseado em forecast de demanda + lead time + variabilidade. 
              Ações preventivas (aumentar estoque, diversificar fornecedores) reduzem este número em 60-80%.
            </div>
          </div>
        </div>

        {/* GAUGE SECTION */}
        <div className="gauge-container">
          <div className="gauge-title">📈 SLA Global vs. Target</div>
          <div className="gauge-canvas">
            <canvas id="slaGauge"></canvas>
          </div>
        </div>

        {/* KEY POINT CARDS */}
        <div className="section-title">💡 Insights Prescritivos - Por Que SLA Importa?</div>
        
        <div className="key-point-card">
          <h4>🎯 SLA e Impacto Financeiro Direto</h4>
          <p>
            <strong>Service Level Agreement (SLA)</strong> é um compromisso contratual entre Nova Corrente e seus clientes 
            (Claro, Vivo, TIM, American Tower, SBA) para manter disponibilidade mínima de 99%+. 
            Cada hora de downtime resulta em penalidades de R$ 500-1K, totalizando até 10% do contrato anual.
          </p>
          <div className="formula">
            <strong>Fórmula de Penalidade:</strong><br/>
            Penalidade = (Target% - Atual%) × Taxa por Hora × Horas Downtime<br/>
            Exemplo: (99% - 97.8%) × R$ 750/h × 16.1h = R$ 14.5K
          </div>
          <p>
            <strong>Impacto no Negócio:</strong> Evitar violações de SLA via previsão e mitigation preserva 
            receita de R$ 450K-600K/ano e reputação com operadores. Cada 1% de melhoria em disponibilidade 
            reduz penalidades em ~R$ 80K/ano.
          </p>
        </div>

        <div className="key-point-card">
          <h4>📊 Cálculo de Disponibilidade</h4>
          <p>
            <strong>Fórmula de Disponibilidade:</strong> (Uptime Total / Tempo Total) × 100. 
            Por exemplo: 99.2% significa apenas 5.6 horas de downtime permitidas por mês (de 720 horas totais).
          </p>
          <div className="formula">
            <strong>Disponibilidade = (Tempo Operacional / Tempo Total) × 100</strong><br/>
            Exemplo: (714.4h / 720h) × 100 = 99.2%
          </div>
          <p>
            <strong>Trade-off Crítico:</strong> Manter 99%+ requer estoque de segurança adequado. 
            Reduzir estoque libera capital, mas aumenta risco de stockout → downtime → violação SLA → penalidade. 
            O sweet spot é balancear custo de estoque vs. risco de penalidade.
          </p>
        </div>

        {/* TIER METRICS TABLE */}
        <div className="section-title">📋 Métricas por Camada (Tier) - Análise Detalhada</div>
        <div className="table-container">
          <table className="table">
            <thead>
              <tr>
                <th>Camada</th>
                <th>Disponibilidade</th>
                <th>Meta</th>
                <th>Downtime (h)</th>
                <th>Penalidade em Risco</th>
                <th>Status</th>
              </tr>
            </thead>
            <tbody>
              {tierMetrics.map((tier) => {
                const status = tier.availability >= tier.target ? 'good' : tier.availability >= 98 ? 'warning' : 'critical';
                return (
                  <tr key={tier.tier}>
                    <td className="tier-name">{tier.tier}</td>
                    <td>{tier.availability}%</td>
                    <td>{tier.target}%</td>
                    <td>{tier.downtime}h</td>
                    <td style={{ 
                      color: tier.penaltyRisk > 50000 ? 'var(--color-red-400)' : 
                             tier.penaltyRisk > 20000 ? 'var(--color-orange-400)' : 
                             'var(--color-green-500)', 
                      fontWeight: 600 
                    }}>
                      R$ {tier.penaltyRisk.toLocaleString('pt-BR')}
                    </td>
                    <td>
                      {status === 'good' && <span className="status-badge status-good">✅ Seguro</span>}
                      {status === 'warning' && <span className="status-badge status-warning">⚠️ Alerta</span>}
                      {status === 'critical' && <span className="status-badge status-critical">🔴 Crítico</span>}
                    </td>
                  </tr>
                );
              })}
            </tbody>
          </table>
        </div>

        {/* PENALTY EXPOSURE */}
        <div className="section-title">💰 Exposição de Penalidades - Top Clientes/Materiais</div>
        <div className="penalty-grid">
          <div className="penalty-card">
            <div className="penalty-client">American Tower (Claro)</div>
            <div className="penalty-row">
              <span className="penalty-label">Penalidade Potencial:</span>
              <span className="penalty-value">R$ 50K</span>
            </div>
            <div className="penalty-row">
              <span className="penalty-label">Violações Previstas:</span>
              <span className="penalty-value">2 (próx. 30d)</span>
            </div>
            <div className="penalty-reason">
              <strong>Motivo:</strong> Falta de conectores RF. Tempestade Nordeste +12d lead time. 
              <strong> Ação:</strong> Aumentar buffer stock 30% reduz risco para 18%.
            </div>
          </div>

          <div className="penalty-card">
            <div className="penalty-client">SBA Communications (Vivo)</div>
            <div className="penalty-row">
              <span className="penalty-label">Penalidade Potencial:</span>
              <span className="penalty-value">R$ 35K</span>
            </div>
            <div className="penalty-row">
              <span className="penalty-label">Violações Previstas:</span>
              <span className="penalty-value">1 (próx. 30d)</span>
            </div>
            <div className="penalty-reason">
              <strong>Motivo:</strong> Atraso kit refrigeração. Fornecedor D com variância 35%. 
              <strong> Ação:</strong> Diversificar fornecedores ou negociar SLA mais rígido.
            </div>
          </div>

          <div className="penalty-card">
            <div className="penalty-client">TIM Infrastructure</div>
            <div className="penalty-row">
              <span className="penalty-label">Penalidade Potencial:</span>
              <span className="penalty-value">R$ 40K</span>
            </div>
            <div className="penalty-row">
              <span className="penalty-label">Violações Previstas:</span>
              <span className="penalty-value">1 (próx. 30d)</span>
            </div>
            <div className="penalty-reason">
              <strong>Motivo:</strong> PPE (cabos de fibra). Upgrade 5G antecipa consumo em 40%. 
              <strong> Ação:</strong> Ajustar forecast para incluir expansão 5G.
            </div>
          </div>
        </div>

        {/* VIOLATION FORECAST */}
        <div className="section-title">⚡ Previsão de Violações - Próximos 30 Dias</div>
        
        {violations.map((violation, idx) => (
          <div key={idx} className={`violation-card ${violation.level}`}>
            <div className="violation-header">
              <span className="violation-material">
                {violation.level === 'high' && '🔌 '}
                {violation.level === 'medium' && '🧊 '}
                {violation.level === 'low' && '📡 '}
                {violation.material}
              </span>
              <span className={`violation-probability violation-${violation.level}`}>
                {violation.risk}% Risco
              </span>
            </div>
            <div className="violation-row">
              <span>Driver:</span>
              <span className="violation-driver">{violation.driver}</span>
            </div>
            <div className="violation-row">
              <span>ETA Violação:</span>
              <span>{new Date(violation.eta).toLocaleDateString('pt-BR')}</span>
            </div>
            <div className="violation-row">
              <span>Impacto Estimado:</span>
              <span className="violation-driver">
                R$ {Math.round(violation.penalty / 1000)}K penalidade | 
                {violation.level === 'high' && ' 2-3 torres offline'}
                {violation.level === 'medium' && ' 1-2 torres offline'}
                {violation.level === 'low' && ' Monitorar estoque'}
              </span>
            </div>
          </div>
        ))}

        {/* ACTION BOARD */}
        <div className="section-title">✅ Quadro de Ações - Mitigation Plan</div>
        <div className="action-board">
          {/* TO DO */}
          <div className="action-column">
            <div className="action-column-title">📥 A Fazer (7)</div>

            <div className="action-card">
              <div className="action-title">Aumentar Buffer Stock 30%</div>
              <span className="action-owner">Procurement</span>
              <div className="action-impact">Reduz risco de violação de 62% → 18%. Investimento: R$ 125K. ROI: 3.2x (evita R$ 400K em penalidades).</div>
              <div className="action-deadline">⏰ Até 12/11/2025</div>
            </div>

            <div className="action-card">
              <div className="action-title">Ativar Fornecedor Backup</div>
              <span className="action-owner">Procurement</span>
              <div className="action-impact">Diversifica risco | +2 fontes para RF. Reduz dependência de fornecedor único em 50%.</div>
              <div className="action-deadline">⏰ Até 13/11/2025</div>
            </div>

            <div className="action-card">
              <div className="action-title">Auditar Fornecedor D</div>
              <span className="action-owner">Operations</span>
              <div className="action-impact">Identifica raiz de variância 35%. Pode resultar em renegociação de SLA ou substituição.</div>
              <div className="action-deadline">⏰ Até 15/11/2025</div>
            </div>

            <div className="action-card">
              <div className="action-title">PO Emergencial - Conectores</div>
              <span className="action-owner">Procurement</span>
              <div className="action-impact">500 un. antecipação | R$ 125K. Evita violação de 62% → 8% (redução de 87%).</div>
              <div className="action-deadline">⏰ Hoje (05/12)</div>
            </div>

            <div className="action-card">
              <div className="action-title">Monitorar Tempestade Nordeste</div>
              <span className="action-owner">Operations</span>
              <div className="action-impact">Contingência logística | +4 dias lead time. Ativar plano B se necessário.</div>
              <div className="action-deadline">⏰ Contínuo até 22/11</div>
            </div>

            <div className="action-card">
              <div className="action-title">Notificar Clientes Top 3</div>
              <span className="action-owner">Finance</span>
              <div className="action-impact">Transparência | Mitiga reclamações. Comunicação proativa reduz impacto reputacional.</div>
              <div className="action-deadline">⏰ Até 06/12/2025</div>
            </div>

            <div className="action-card">
              <div className="action-title">Ativar Maintenance Flex</div>
              <span className="action-owner">Operations</span>
              <div className="action-impact">Adiar manutenção preventiva 5 dias. Libera estoque crítico para emergências.</div>
              <div className="action-deadline">⏰ Até 18/11/2025</div>
            </div>
          </div>

          {/* IN PROGRESS */}
          <div className="action-column">
            <div className="action-column-title">🔄 Em Andamento (3)</div>

            <div className="action-card">
              <div className="action-title">Renegociar SLA com Fornecedor D</div>
              <span className="action-owner">Procurement</span>
              <div className="action-impact">Penalidades por variância | Incentivos. Reduz variabilidade de lead time em 20%.</div>
              <div className="action-deadline">⏰ 50% concluído</div>
            </div>

            <div className="action-card">
              <div className="action-title">Análise What-If SLA</div>
              <span className="action-owner">Finance</span>
              <div className="action-impact">Cenários: +10d lead | -20% reliability. Modela impacto financeiro de diferentes estratégias.</div>
              <div className="action-deadline">⏰ 75% concluído</div>
            </div>

            <div className="action-card">
              <div className="action-title">Previsão Demand 90 Dias</div>
              <span className="action-owner">Operations</span>
              <div className="action-impact">Input para PP formula | Safety stock. Melhora precisão de reorder point em 25%.</div>
              <div className="action-deadline">⏰ 40% concluído</div>
            </div>
          </div>

          {/* DONE */}
          <div className="action-column">
            <div className="action-column-title">✅ Concluído (4)</div>

            <div className="action-card">
              <div className="action-title">Revisar Contratos Tier 1</div>
              <span className="action-owner">Finance</span>
              <div className="action-impact">Confirmado: 99.2% acima da meta. Renovação contratual garantida.</div>
              <div className="action-deadline">✓ Completado 01/12</div>
            </div>

            <div className="action-card">
              <div className="action-title">Dashboard SLA MVP</div>
              <span className="action-owner">Operations</span>
              <div className="action-impact">Real-time visibility | Alertas 24/7. Reduz tempo de resposta a violações em 60%.</div>
              <div className="action-deadline">✓ Completado 03/12</div>
            </div>

            <div className="action-card">
              <div className="action-title">Treinar Equipes Risk Management</div>
              <span className="action-owner">Operations</span>
              <div className="action-impact">100% da equipe certificada. Melhora capacidade de resposta a emergências.</div>
              <div className="action-deadline">✓ Completado 02/12</div>
            </div>

            <div className="action-card">
              <div className="action-title">Integrar Alertas com Slack</div>
              <span className="action-owner">Operations</span>
              <div className="action-impact">Notificações em tempo real. Reduz tempo de detecção de violações de 4h → 15min.</div>
              <div className="action-deadline">✓ Completado 04/12</div>
            </div>
          </div>
        </div>

        {/* CHARTS */}
        <div className="section-title">📊 Gráficos de Análise</div>
        <div className="charts-grid">
          <div className="chart-container">
            <div className="chart-title">Previsão de Violação - 30 Dias</div>
            <div className="chart-canvas">
              <canvas id="violationChart"></canvas>
            </div>
          </div>

          <div className="chart-container">
            <div className="chart-title">Distribuição de Downtime - Últimos 6 Meses</div>
            <div className="chart-canvas">
              <canvas id="downtimeChart"></canvas>
            </div>
          </div>
        </div>

        {/* AVAILABILITY TREND */}
        <div className="charts-grid">
          <div className="chart-container">
            <div className="chart-title">Tendência de Disponibilidade - 12 Meses</div>
            <div className="chart-canvas">
              <canvas id="trendChart"></canvas>
            </div>
          </div>

          <div className="chart-container">
            <div className="chart-title">Risco de Penalidade Heatmap - Top 10 Materiais</div>
            <div className="chart-canvas">
              <canvas id="heatmapChart"></canvas>
            </div>
          </div>
        </div>

        {/* EXPLAINER CARD */}
        <div className="narrative-box" style={{ marginTop: 'var(--space-32)' }}>
          <h3>📚 O Que É SLA e Por Que Importa Estrategicamente?</h3>
          <p>
            <strong>Service Level Agreement (SLA)</strong> no contexto da Nova Corrente refere-se ao <strong>compromisso contratual de disponibilidade</strong> 
            que a empresa mantém com seus clientes (operadoras e tower companies). Este acordo define metas de performance mínima, 
            geralmente 99%+ de disponibilidade, e estabelece penalidades financeiras caso essas metas não sejam atingidas.
          </p>
          
          <div className="formula">
            <strong>Fórmula de Disponibilidade:</strong><br/>
            Disponibilidade (%) = (Tempo Operacional / Tempo Total) × 100<br/>
            <br/>
            <strong>Fórmula de Penalidade:</strong><br/>
            Penalidade = max(0, (Target% - Atual%) / 100) × Taxa por Hora × Horas Downtime<br/>
            <br/>
            <strong>Exemplo Prático:</strong><br/>
            Target: 99% | Atual: 97.8% | Downtime: 16.1h | Taxa: R$ 750/h<br/>
            Penalidade = (99% - 97.8%) / 100 × R$ 750/h × 16.1h = R$ 14.5K
          </div>
          
          <h4 style={{ fontSize: '18px', color: 'var(--color-primary)', marginTop: 'var(--space-24)', marginBottom: 'var(--space-16)' }}>
            🎯 Tipos de SLA e Impacto no Negócio
          </h4>
          <p>
            <strong>Tier 1 (99%+):</strong> Clientes premium com contratos de alto valor. Violação = multa de até 10% do contrato anual.
            <br/>
            <strong>Tier 2 (99%):</strong> Clientes padrão. Violação = multa de 5-7% do contrato.
            <br/>
            <strong>Tier 3 (99%):</strong> Clientes menores, mas violação ainda impacta reputação e renovação contratual.
          </p>
          
          <h4 style={{ fontSize: '18px', color: 'var(--color-primary)', marginTop: 'var(--space-24)', marginBottom: 'var(--space-16)' }}>
            💼 Impacto Financeiro e Estratégico
          </h4>
          <p>
            <strong>Penalidades Diretas:</strong> R$ 500-1K por hora de downtime. Em um mês com 16h de downtime, isso representa R$ 8K-16K.
            <br/>
            <strong>Impacto Reputacional:</strong> Violações frequentes podem resultar em não renovação de contratos, perda de receita recorrente.
            <br/>
            <strong>Custo de Oportunidade:</strong> Capital travado em estoque de segurança vs. risco de penalidade. 
            O sweet spot é manter estoque suficiente para 99%+ disponibilidade sem excesso que trava capital.
            <br/>
            <strong>ROI de Prevenção:</strong> Investir R$ 125K em buffer stock preventivo evita R$ 400K em penalidades = ROI de 3.2x.
          </p>
          
          <h4 style={{ fontSize: '18px', color: 'var(--color-primary)', marginTop: 'var(--space-24)', marginBottom: 'var(--space-16)' }}>
            🔄 Relação com Lead Time e Forecast
          </h4>
          <p>
            <strong>Lead Time Alto:</strong> Se fornecedor demora 30 dias, é preciso reordenar antes para evitar stockout → downtime → violação SLA.
            <br/>
            <strong>Forecast Impreciso:</strong> MAPE alto (25%+) resulta em estoque insuficiente ou excessivo. 
            Estoque insuficiente = stockout = downtime = violação SLA.
            <br/>
            <strong>Variabilidade:</strong> Lead time variável (σ alto) exige mais estoque de segurança para manter mesmo nível de disponibilidade.
            <br/>
            <strong>Solução:</strong> Forecast preciso (MAPE &lt; 10%) + Lead time confiável (σ baixo) = Estoque otimizado + SLA 99%+ = Penalidades mínimas.
          </p>
          
          <p style={{ marginTop: 'var(--space-24)', padding: 'var(--space-16)', background: 'rgba(32, 160, 132, 0.1)', borderRadius: 'var(--radius-base)', border: '1px solid var(--color-primary)' }}>
            <strong>⚠️ Importante:</strong> SLA não é apenas uma métrica operacional - é um <strong>indicador financeiro crítico</strong> que impacta 
            diretamente a margem de lucro, reputação da empresa, e capacidade de renovação de contratos. 
            Manter SLA acima de 99% requer integração entre forecast de demanda, gestão de lead time, e otimização de estoque.
          </p>
        </div>
      </div>
    </>
  );
}

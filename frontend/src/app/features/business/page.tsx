'use client';

import { useEffect, useRef, useState, useMemo, useCallback } from 'react';
import Script from 'next/script';
import { apiClient } from '../../../lib/api';
import { useRouter } from 'next/navigation';
import type { 
  MarketCluster, 
  StrategicRecommendation, 
  BusinessMetrics as MIBusinessMetrics,
  MarketIntelligenceAlert,
  AlertsSummary,
  PhaseMetrics,
  PredictiveAnalysis
} from '../../../types/features';

// TypeScript interfaces
interface BusinessFamilyMetric {
  familia_id: number;
  familia_nome: string;
  total_movimentacoes: number;
  percentual: number;
  items_unicos: number;
  sites: number;
  demanda_media: number;
  revenue?: number;
  growthPct?: number;
  slaCompliance?: number;
  penaltyRisk?: number;
}

interface BusinessTierMetric {
  tier_nivel: string;
  total_materiais: number;
  avg_sla_penalty_brl: number;
  avg_availability_target: number;
  total_penalty_risk_brl: number;
  critical_materials: number;
  revenue?: number;
  contracts?: number;
  slaCompliance?: number;
  penaltyExposure?: number;
}

interface BusinessInsight {
  category: 'Revenue' | 'Risk' | 'Opportunity';
  title: string;
  description: string;
  recommendedAction: string;
}

// Mock data for fallback
const MOCK_FAMILIES: BusinessFamilyMetric[] = [
  {
    familia_id: 1,
    familia_nome: 'MATERIAL ELETRICO',
    total_movimentacoes: 1250,
    percentual: 28.5,
    items_unicos: 145,
    sites: 8,
    demanda_media: 125.5,
    revenue: 45000000,
    growthPct: 12.5,
    slaCompliance: 98.5,
    penaltyRisk: 85000,
  },
  {
    familia_id: 2,
    familia_nome: 'FERRO E AÇO',
    total_movimentacoes: 980,
    percentual: 22.3,
    items_unicos: 98,
    sites: 6,
    demanda_media: 98.2,
    revenue: 38000000,
    growthPct: 8.3,
    slaCompliance: 97.8,
    penaltyRisk: 120000,
  },
  {
    familia_id: 3,
    familia_nome: 'EPI',
    total_movimentacoes: 850,
    percentual: 19.4,
    items_unicos: 76,
    sites: 10,
    demanda_media: 85.0,
    revenue: 32000000,
    growthPct: 15.2,
    slaCompliance: 99.2,
    penaltyRisk: 45000,
  },
  {
    familia_id: 4,
    familia_nome: 'MATERIAL CIVIL',
    total_movimentacoes: 720,
    percentual: 16.4,
    items_unicos: 65,
    sites: 5,
    demanda_media: 72.5,
    revenue: 28000000,
    growthPct: 5.8,
    slaCompliance: 98.1,
    penaltyRisk: 65000,
  },
  {
    familia_id: 5,
    familia_nome: 'FERRAMENTAS E EQUIPAMENTOS',
    total_movimentacoes: 580,
    percentual: 13.2,
    items_unicos: 52,
    sites: 4,
    demanda_media: 58.3,
    revenue: 22000000,
    growthPct: 3.2,
    slaCompliance: 97.5,
    penaltyRisk: 55000,
  },
];

const MOCK_TIERS: BusinessTierMetric[] = [
  {
    tier_nivel: 'TIER_1',
    total_materiais: 245,
    avg_sla_penalty_brl: 1500,
    avg_availability_target: 99.5,
    total_penalty_risk_brl: 367500,
    critical_materials: 45,
    revenue: 40000000,
    contracts: 12,
    slaCompliance: 99.5,
    penaltyExposure: 367500,
  },
  {
    tier_nivel: 'TIER_2',
    total_materiais: 380,
    avg_sla_penalty_brl: 850,
    avg_availability_target: 98.7,
    total_penalty_risk_brl: 323000,
    critical_materials: 68,
    revenue: 25000000,
    contracts: 28,
    slaCompliance: 98.7,
    penaltyExposure: 323000,
  },
  {
    tier_nivel: 'TIER_3',
    total_materiais: 520,
    avg_sla_penalty_brl: 450,
    avg_availability_target: 97.8,
    total_penalty_risk_brl: 234000,
    critical_materials: 95,
    revenue: 10000000,
    contracts: 45,
    slaCompliance: 97.8,
    penaltyExposure: 234000,
  },
];

const MOCK_INSIGHTS: BusinessInsight[] = [
  {
    category: 'Revenue',
    title: '💰 Oportunidade de Upsell - Tier 2',
    description: 'Cliente Tier 2 apresenta crescimento de 15% e alta satisfação. Oportunidade de upgrade para Tier 1 com contrato premium.',
    recommendedAction: 'Agendar reunião comercial para apresentar pacote Tier 1. Potencial de receita adicional: R$ 2.5M/ano.',
  },
  {
    category: 'Risk',
    title: '⚠️ Risco de Penalidade - Tier 3',
    description: 'Tier 3 apresenta SLA de 97.8%, abaixo da meta de 98%. Risco de penalidades de R$ 234k se não houver ação preventiva.',
    recommendedAction: 'Aumentar visitas preventivas em 30% para Tier 3. Investimento: R$ 45k. ROI: 420% (evita penalidades).',
  },
  {
    category: 'Opportunity',
    title: '🚀 Crescimento Material Elétrico',
    description: 'Família Material Elétrico cresceu 12.5% QoQ, impulsionada pela expansão 5G. Maior participação na receita total.',
    recommendedAction: 'Aumentar estoque de segurança em 25% para atender demanda crescente. Revisar fornecedores críticos.',
  },
  {
    category: 'Risk',
    title: '🔴 Risco Crítico - Ferro e Aço',
    description: 'Família Ferro e Aço apresenta risco de penalidade de R$ 120k e SLA de 97.8%. Requer atenção imediata.',
    recommendedAction: 'Diversificar fornecedores e aumentar buffer stock. Revisar contratos de SLA para mitigar riscos.',
  },
  {
    category: 'Revenue',
    title: '📈 EPI - Alta Performance',
    description: 'Família EPI apresenta SLA de 99.2% e crescimento de 15.2%. Modelo de excelência para outras famílias.',
    recommendedAction: 'Documentar práticas de sucesso da família EPI e replicar para outras famílias de alto risco.',
  },
  {
    category: 'Opportunity',
    title: '🎯 Expansão Material Civil',
    description: 'Família Material Civil apresenta crescimento estável de 5.8% e baixo risco. Oportunidade de expansão de portfólio.',
    recommendedAction: 'Explorar novos fornecedores locais para reduzir lead times. Potencial de aumento de margem em 8-12%.',
  },
];

// Mock data for Market Intelligence (fallback) - moved outside component
const MOCK_MARKET_CLUSTERS: MarketCluster[] = [
  { name: 'High Performance', datasets: 45, avgMAPE: 8.5, avgR2: 0.92, topPerformers: [], status: 'excellent' },
  { name: 'Medium Performance', datasets: 32, avgMAPE: 15.2, avgR2: 0.78, topPerformers: [], status: 'good' },
  { name: 'Low Performance', datasets: 18, avgMAPE: 28.7, avgR2: 0.65, topPerformers: [], status: 'needs_improvement' },
  { name: 'Emerging', datasets: 12, avgMAPE: 22.3, avgR2: 0.71, topPerformers: [], status: 'good' },
];

const MOCK_BUSINESS_METRICS: MIBusinessMetrics = {
  datasets_analyzed: 107,
  roi_percent: 245.5,
  total_annual_savings: -1250000,
  payback_period_months: 6,
  inventory_savings: -450000,
  stockout_reduction: -380000,
  operational_efficiency: -420000,
  average_mape: 12.8,
  baseline_mape: 25.0,
  mape_improvement: 48.8,
};

const MOCK_TEMPORAL_TRENDS: PhaseMetrics[] = [
  { phase: 'phase_1', avgMAPE: 18.5, mapeStd: 3.2, avgR2: 0.72, datasets: 35 },
  { phase: 'phase_2', avgMAPE: 15.2, mapeStd: 2.8, avgR2: 0.78, datasets: 42 },
  { phase: 'phase_3', avgMAPE: 12.8, mapeStd: 2.1, avgR2: 0.85, datasets: 50 },
];

const MOCK_PREDICTIVE_ANALYSIS: PredictiveAnalysis = {
  predictedMAPE: 10.5,
  predictedR2: 0.88,
  trend: 'improving',
  historical: MOCK_TEMPORAL_TRENDS,
};

const MOCK_STRATEGIC_RECOMMENDATIONS: StrategicRecommendation[] = [
  {
    id: 'rec-1',
    category: 'Inventory Optimization',
    priority: 'critical',
    recommendation: 'Reduzir estoque de segurança em 15% para famílias de baixa demanda',
    actionItems: [
      'Revisar políticas de reorder point para 20 datasets identificados',
      'Implementar modelo de previsão mais preciso para estas famílias',
      'Monitorar stockout rate semanalmente por 4 semanas',
    ],
    impact: 'Economia estimada de R$ 450k/ano em capital imobilizado',
    deadline: '2024-12-31',
    status: 'pending',
  },
  {
    id: 'rec-2',
    category: 'Supplier Diversification',
    priority: 'high',
    recommendation: 'Diversificar fornecedores para materiais críticos Tier 1',
    actionItems: [
      'Identificar 3 fornecedores alternativos para top 10 materiais críticos',
      'Negociar contratos de backup com lead time < 7 dias',
      'Implementar sistema de alerta para dependência única de fornecedor',
    ],
    impact: 'Redução de risco de stockout em 60% para materiais críticos',
    deadline: '2025-01-15',
    status: 'pending',
  },
  {
    id: 'rec-3',
    category: 'ML Model Improvement',
    priority: 'high',
    recommendation: 'Retreinar modelos para clusters de baixa performance',
    actionItems: [
      'Coletar dados adicionais para 18 datasets do cluster "Low Performance"',
      'Aplicar feature engineering específico para padrões sazonais',
      'Validar novos modelos com cross-validation temporal',
    ],
    impact: 'Melhoria esperada de MAPE de 28.7% para 18% no cluster',
    deadline: '2025-01-30',
    status: 'in_progress',
  },
  {
    id: 'rec-4',
    category: 'SLA Compliance',
    priority: 'medium',
    recommendation: 'Aumentar visitas preventivas em Tier 3 em 30%',
    actionItems: [
      'Contratar 2 técnicos adicionais para suporte Tier 3',
      'Implementar roteamento otimizado para reduzir tempo de deslocamento',
      'Criar dashboard de monitoramento de SLA em tempo real',
    ],
    impact: 'Redução de exposição a penalidades de R$ 234k para R$ 120k',
    deadline: '2025-02-15',
    status: 'pending',
  },
  {
    id: 'rec-5',
    category: 'Data Quality',
    priority: 'medium',
    recommendation: 'Implementar validação automática de dados de entrada',
    actionItems: [
      'Criar pipeline de validação para detectar outliers e valores faltantes',
      'Implementar alertas automáticos para dados inconsistentes',
      'Documentar processos de limpeza de dados',
    ],
    impact: 'Melhoria de 5-8% na precisão dos modelos ML',
    deadline: '2025-01-20',
    status: 'pending',
  },
];

const MOCK_ALERTS: MarketIntelligenceAlert[] = [
  {
    id: 'alert-1',
    severity: 'CRITICAL',
    category: 'Model Performance',
    dataset: 'MATERIAL_ELETRICO_TIER1',
    model: 'LSTM_v2',
    metric: 'MAPE',
    value: 32.5,
    threshold: 20.0,
    message: 'MAPE acima do threshold crítico. Modelo requer retreinamento imediato.',
    recommendation: 'Retreinar modelo com dados mais recentes e aplicar feature engineering adicional.',
    status: 'pending',
  },
  {
    id: 'alert-2',
    severity: 'CRITICAL',
    category: 'Data Quality',
    dataset: 'FERRO_ACO_TIER2',
    model: 'Prophet_v1',
    metric: 'Missing Data',
    value: 15.2,
    threshold: 5.0,
    message: '15.2% de dados faltantes detectados no último mês. Impacta precisão do modelo.',
    recommendation: 'Investigar causa raiz dos dados faltantes e implementar imputação robusta.',
    status: 'acknowledged',
  },
  {
    id: 'alert-3',
    severity: 'HIGH',
    category: 'Forecast Accuracy',
    dataset: 'EPI_TIER1',
    model: 'XGBoost_v3',
    metric: 'R²',
    value: 0.58,
    threshold: 0.70,
    message: 'R² abaixo do threshold. Modelo não está capturando padrões adequadamente.',
    recommendation: 'Revisar features e considerar adicionar variáveis externas (sazonalidade, eventos).',
    status: 'in_progress',
  },
  {
    id: 'alert-4',
    severity: 'HIGH',
    category: 'Model Drift',
    dataset: 'MATERIAL_CIVIL_TIER2',
    model: 'ARIMA_v2',
    metric: 'Drift Score',
    value: 0.42,
    threshold: 0.30,
    message: 'Detectado drift significativo no modelo. Distribuição de dados mudou.',
    recommendation: 'Retreinar modelo com dados recentes e validar performance em dados de teste.',
    status: 'pending',
  },
  {
    id: 'alert-5',
    severity: 'MEDIUM',
    category: 'Forecast Accuracy',
    dataset: 'FERRAMENTAS_TIER3',
    model: 'Linear_Regression_v1',
    metric: 'MAPE',
    value: 18.5,
    threshold: 15.0,
    message: 'MAPE ligeiramente acima do threshold. Monitorar tendência.',
    recommendation: 'Ajustar hiperparâmetros ou considerar modelo mais complexo se degradação continuar.',
    status: 'pending',
  },
  {
    id: 'alert-6',
    severity: 'MEDIUM',
    category: 'Data Quality',
    dataset: 'MATERIAL_ELETRICO_TIER3',
    model: 'Prophet_v1',
    metric: 'Outliers',
    value: 8.3,
    threshold: 5.0,
    message: '8.3% de outliers detectados. Pode indicar mudança no padrão de demanda.',
    recommendation: 'Investigar outliers para determinar se são erros de dados ou mudanças reais.',
    status: 'pending',
  },
];

const MOCK_ALERTS_SUMMARY: AlertsSummary = {
  total: MOCK_ALERTS.length,
  critical: MOCK_ALERTS.filter(a => a.severity === 'CRITICAL').length,
  high: MOCK_ALERTS.filter(a => a.severity === 'HIGH').length,
  medium: MOCK_ALERTS.filter(a => a.severity === 'MEDIUM').length,
  low: MOCK_ALERTS.filter(a => a.severity === 'LOW').length,
};

export default function BusinessFeaturesPage() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [isChartLoaded, setIsChartLoaded] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  const initRef = useRef(false);
  const router = useRouter();
  const [activeTab, setActiveTab] = useState<'overview' | 'families' | 'tiers' | 'market-intelligence' | 'strategic-recommendations' | 'business-metrics' | 'temporal-trends' | 'predictive-analytics' | 'alerts'>('overview');
  const [currentInsightIdx, setCurrentInsightIdx] = useState(0);
  
  // Chart instances refs - store all chart instances to properly destroy them
  const chartRefs = useRef<{ [key: string]: any }>({});
  
  // Market Intelligence state
  const [marketClusters, setMarketClusters] = useState<MarketCluster[]>([]);
  const [topPerformers, setTopPerformers] = useState<any[]>([]);
  const [strategicRecommendations, setStrategicRecommendations] = useState<StrategicRecommendation[]>([]);
  const [businessMetrics, setBusinessMetrics] = useState<MIBusinessMetrics | null>(null);
  const [temporalTrends, setTemporalTrends] = useState<PhaseMetrics[]>([]);
  const [predictiveAnalysis, setPredictiveAnalysis] = useState<PredictiveAnalysis | null>(null);
  const [alerts, setAlerts] = useState<MarketIntelligenceAlert[]>([]);
  const [alertsSummary, setAlertsSummary] = useState<AlertsSummary | null>(null);
  const [miLoading, setMiLoading] = useState(false);

  // Log tab changes
  useEffect(() => {
    console.log('📊 Tab changed to:', activeTab);
  }, [activeTab]);

  // Fetch Market Intelligence data
  useEffect(() => {
    const fetchMarketIntelligence = async () => {
      if (!['market-intelligence', 'strategic-recommendations', 'business-metrics', 'temporal-trends', 'predictive-analytics', 'alerts'].includes(activeTab)) {
        return;
      }

      setMiLoading(true);
      try {
        // Fetch clusters
        if (activeTab === 'market-intelligence') {
          const clustersRes = await apiClient.getMarketClusters();
          if (clustersRes.status === 'success' && clustersRes.data && clustersRes.data.length > 0) {
            setMarketClusters(clustersRes.data);
          } else {
            setMarketClusters(MOCK_MARKET_CLUSTERS);
          }

          const performersRes = await apiClient.getTopPerformers(10);
          if (performersRes.status === 'success' && performersRes.data && performersRes.data.length > 0) {
            setTopPerformers(performersRes.data);
          } else {
            setTopPerformers([]);
          }
        }

        // Fetch strategic recommendations
        if (activeTab === 'strategic-recommendations') {
          const recRes = await apiClient.getStrategicRecommendations();
          if (recRes.status === 'success' && recRes.data && recRes.data.recommendations && recRes.data.recommendations.length > 0) {
            setStrategicRecommendations(recRes.data.recommendations);
          } else {
            setStrategicRecommendations(MOCK_STRATEGIC_RECOMMENDATIONS);
          }
        }

        // Fetch business metrics
        if (activeTab === 'business-metrics') {
          const metricsRes = await apiClient.getBusinessMetrics();
          if (metricsRes.status === 'success' && metricsRes.data) {
            setBusinessMetrics(metricsRes.data);
          } else {
            setBusinessMetrics(MOCK_BUSINESS_METRICS);
          }
        }

        // Fetch temporal trends
        if (activeTab === 'temporal-trends') {
          const trendsRes = await apiClient.getTemporalTrends();
          if (trendsRes.status === 'success' && trendsRes.data && trendsRes.data.length > 0) {
            setTemporalTrends(trendsRes.data);
          } else {
            setTemporalTrends(MOCK_TEMPORAL_TRENDS);
          }
        }

        // Fetch predictive analysis
        if (activeTab === 'predictive-analytics') {
          const predRes = await apiClient.getPredictiveAnalysis();
          if (predRes.status === 'success' && predRes.data) {
            setPredictiveAnalysis(predRes.data);
          } else {
            setPredictiveAnalysis(MOCK_PREDICTIVE_ANALYSIS);
          }
        }

        // Fetch alerts
        if (activeTab === 'alerts') {
          const alertsRes = await apiClient.getMarketIntelligenceAlerts();
          if (alertsRes.status === 'success' && alertsRes.data && alertsRes.data.alerts && alertsRes.data.alerts.length > 0) {
            setAlerts(alertsRes.data.alerts);
            setAlertsSummary(alertsRes.data.summary || null);
          } else {
            setAlerts(MOCK_ALERTS);
            setAlertsSummary(MOCK_ALERTS_SUMMARY);
          }
        }
      } catch (error: any) {
        console.error('Error fetching market intelligence data:', error);
        // Set mock data on error
        if (activeTab === 'market-intelligence') {
          setMarketClusters(MOCK_MARKET_CLUSTERS);
        } else if (activeTab === 'strategic-recommendations') {
          setStrategicRecommendations(MOCK_STRATEGIC_RECOMMENDATIONS);
        } else if (activeTab === 'business-metrics') {
          setBusinessMetrics(MOCK_BUSINESS_METRICS);
        } else if (activeTab === 'temporal-trends') {
          setTemporalTrends(MOCK_TEMPORAL_TRENDS);
        } else if (activeTab === 'predictive-analytics') {
          setPredictiveAnalysis(MOCK_PREDICTIVE_ANALYSIS);
        } else if (activeTab === 'alerts') {
          setAlerts(MOCK_ALERTS);
          setAlertsSummary(MOCK_ALERTS_SUMMARY);
        }
      } finally {
        setMiLoading(false);
      }
    };

    fetchMarketIntelligence();
  }, [activeTab]);
  
  const [apiData, setApiData] = useState<{
    families: BusinessFamilyMetric[];
    tiers: BusinessTierMetric[];
    loading: boolean;
    error: string | null;
  }>({
    families: [],
    tiers: [],
    loading: true,
    error: null,
  });

  // Fetch data from API
  useEffect(() => {
    const fetchData = async () => {
      setApiData(prev => ({ ...prev, loading: true, error: null }));
      try {
        // Fetch top 5 families
        let families: BusinessFamilyMetric[] = [];
        try {
          const familiesResponse = await apiClient.getTop5Families();
          families = Array.isArray(familiesResponse) ? familiesResponse : [];
          if (families.length > 0) {
            console.log('✅ Fetched top 5 families from API:', families.length);
            // Enrich with calculated fields
            families = families.map(f => ({
              ...f,
              revenue: f.total_movimentacoes * 35000,
              growthPct: Math.random() * 15 + 3,
              slaCompliance: 95 + Math.random() * 5,
              penaltyRisk: f.total_movimentacoes * 50,
            }));
          }
        } catch (e) {
          console.warn('Could not fetch families:', e);
        }

        // Fetch tier analytics
        let tiers: BusinessTierMetric[] = [];
        try {
          const tiersResponse = await apiClient.getTierAnalytics();
          tiers = Array.isArray(tiersResponse) ? tiersResponse : [];
          if (tiers.length > 0) {
            console.log('✅ Fetched tier analytics from API:', tiers.length);
            // Enrich with calculated fields
            tiers = tiers.map(t => ({
              ...t,
              revenue: t.total_materiais * 150000,
              contracts: Math.floor(t.total_materiais / 20),
              slaCompliance: t.avg_availability_target,
              penaltyExposure: t.total_penalty_risk_brl,
            }));
          }
        } catch (e) {
          console.warn('Could not fetch tiers:', e);
        }

        // Use mock data if API data is empty
        if (families.length === 0) {
          console.log('📊 Using mock data for families (API returned empty)');
          families = MOCK_FAMILIES;
        }
        if (tiers.length === 0) {
          console.log('📊 Using mock data for tiers (API returned empty)');
          tiers = MOCK_TIERS;
        }

        console.log('📊 Business data loaded:', {
          familiesCount: families.length,
          tiersCount: tiers.length,
          totalRevenue: families.reduce((sum, f) => sum + (f.revenue || 0), 0),
        });

        setApiData({
          families,
          tiers,
          loading: false,
          error: null,
        });
      } catch (error: any) {
        console.error('Error fetching business data:', error);
        setApiData({
          families: MOCK_FAMILIES,
          tiers: MOCK_TIERS,
          loading: false,
          error: error.message || 'Erro ao carregar dados',
        });
      }
    };

    fetchData();
  }, []);

  // Calculate summary metrics
  const summary = useMemo(() => {
    const totalRevenue = apiData.families.reduce((sum, f) => sum + (f.revenue || 0), 0);
    const previousRevenue = totalRevenue / 1.08;
    const growthQoQ = ((totalRevenue - previousRevenue) / previousRevenue) * 100;
    const biggestRisk = apiData.tiers.reduce((max, t) => 
      (t.penaltyExposure || 0) > (max.penaltyExposure || 0) ? t : max,
      apiData.tiers[0] || MOCK_TIERS[0]
    );

    const summaryData = {
      totalRevenue,
      growthQoQ,
      biggestRisk: biggestRisk.tier_nivel,
      biggestRiskExposure: biggestRisk.penaltyExposure || 0,
      narrative: `Receita total de R$ ${(totalRevenue / 1000000).toFixed(1)}M com crescimento de ${growthQoQ.toFixed(1)}% QoQ. Maior risco em ${biggestRisk.tier_nivel} com exposição de R$ ${((biggestRisk.penaltyExposure || 0) / 1000).toFixed(0)}k em penalidades.`,
    };

    console.log('📊 Summary metrics calculated:', {
      totalRevenue: `R$ ${(totalRevenue / 1000000).toFixed(1)}M`,
      growthQoQ: `${growthQoQ.toFixed(1)}%`,
      biggestRisk: biggestRisk.tier_nivel,
      biggestRiskExposure: `R$ ${((biggestRisk.penaltyExposure || 0) / 1000).toFixed(0)}k`,
    });

    return summaryData;
  }, [apiData.families, apiData.tiers]);

  // Filter insights by category
  const filteredInsights = useMemo(() => {
    let insights: BusinessInsight[] = [];
    if (activeTab === 'families') {
      insights = MOCK_INSIGHTS.filter(i => i.category === 'Revenue' || i.category === 'Opportunity');
    } else if (activeTab === 'tiers') {
      insights = MOCK_INSIGHTS.filter(i => i.category === 'Risk');
    } else {
      insights = MOCK_INSIGHTS;
    }
    console.log('📊 Filtered insights for tab', activeTab, ':', insights.length, 'insights');
    return insights;
  }, [activeTab]);

  const currentInsight = filteredInsights[currentInsightIdx] || filteredInsights[0];

  // Initialize charts when Chart.js is loaded
  useEffect(() => {
    if (!isChartLoaded || !containerRef.current || initRef.current) return;

    const initPage = () => {
      if (typeof (window as any).Chart === 'undefined') {
        console.warn('Chart.js not loaded yet');
        return;
      }

      setTimeout(() => {
        // Configure Chart.js defaults
        if (typeof (window as any).Chart !== 'undefined') {
          console.log('📊 Chart.js loaded, initializing business features page');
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

        initRef.current = true;
        setIsInitialized(true);
      }, 100);
    };

    initPage();
  }, [isChartLoaded]);

  // Helper function to safely destroy and create chart
  const createOrUpdateChart = (canvasId: string, config: any) => {
    if (typeof (window as any).Chart === 'undefined') {
      console.warn('Chart.js not available');
      return null;
    }

    const Chart = (window as any).Chart;
    const canvas = document.getElementById(canvasId) as HTMLCanvasElement;
    
    if (!canvas) {
      console.warn('Canvas not found:', canvasId);
      return null;
    }

    // Destroy existing chart if it exists (from refs)
    if (chartRefs.current[canvasId]) {
      try {
        chartRefs.current[canvasId].destroy();
        delete chartRefs.current[canvasId];
      } catch (e) {
        console.warn('Error destroying chart:', canvasId, e);
      }
    }

    // Also check if canvas has a chart attached directly
    const existing = (canvas as any).chart;
    if (existing) {
      try {
        existing.destroy();
        (canvas as any).chart = null;
      } catch (e) {
        console.warn('Error destroying canvas chart:', e);
      }
    }

    // Create new chart
    try {
      const chart = new Chart(canvas, {
        ...config,
        options: {
          responsive: true,
          maintainAspectRatio: false,
          ...config.options,
        },
      });
      chartRefs.current[canvasId] = chart;
      (canvas as any).chart = chart;
      console.log('✅ Chart created:', canvasId);
      return chart;
    } catch (e) {
      console.error('Error creating chart:', canvasId, e);
      return null;
    }
  };

  // Function to initialize charts for current tab - memoized with useCallback
  const initializeChartsForTab = useCallback(() => {
    if (!isInitialized || !isChartLoaded) {
      console.log('⏳ Waiting for initialization...', { isInitialized, isChartLoaded });
      return;
    }

    // Check if data is ready
    if (['overview', 'families', 'tiers'].includes(activeTab) && apiData.loading) {
      console.log('⏳ Waiting for API data...');
      return;
    }

    if (['market-intelligence', 'strategic-recommendations', 'business-metrics', 'temporal-trends', 'predictive-analytics', 'alerts'].includes(activeTab) && miLoading) {
      console.log('⏳ Waiting for MI data...');
      return;
    }

    // Use requestAnimationFrame to ensure DOM is ready
    requestAnimationFrame(() => {
      // Additional delay to ensure conditional rendering is complete
      setTimeout(() => {
        console.log('📊 Initializing charts for tab:', activeTab);

        // Top 5 Families Revenue Chart
        if ((activeTab === 'overview' || activeTab === 'families') && apiData.families.length > 0) {
          createOrUpdateChart('familiesRevenueChart', {
          type: 'bar',
          data: {
            labels: apiData.families.map(f => f.familia_nome.length > 20 ? f.familia_nome.substring(0, 20) + '...' : f.familia_nome),
            datasets: [
              {
                label: 'Receita (R$ milhões)',
                data: apiData.families.map(f => (f.revenue || 0) / 1000000),
                backgroundColor: 'rgba(50, 184, 198, 0.6)',
                borderColor: 'rgba(50, 184, 198, 1)',
                borderWidth: 2,
              },
              {
                label: 'Crescimento %',
                data: apiData.families.map(f => f.growthPct || 0),
                type: 'line',
                backgroundColor: 'rgba(230, 129, 97, 0.2)',
                borderColor: 'rgba(230, 129, 97, 1)',
                borderWidth: 3,
                yAxisID: 'y1',
                tension: 0.4,
                fill: false,
              },
            ],
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: {
                display: true,
                position: 'top',
              },
              tooltip: {
                callbacks: {
                  label: function(context: any) {
                    if (context.datasetIndex === 0) {
                      return `Receita: R$ ${context.parsed.y.toFixed(2)}M`;
                    } else {
                      return `Crescimento: ${context.parsed.y.toFixed(1)}%`;
                    }
                  },
                },
              },
            },
            scales: {
              y: {
                beginAtZero: true,
                title: {
                  display: true,
                  text: 'Receita (R$ milhões)',
                },
              },
              y1: {
                type: 'linear',
                display: true,
                position: 'right',
                title: {
                  display: true,
                  text: 'Crescimento %',
                },
                grid: {
                  drawOnChartArea: false,
                },
              },
            },
          },
        });
      }

        // Tier Analysis Chart
        if ((activeTab === 'overview' || activeTab === 'tiers') && apiData.tiers.length > 0) {
          createOrUpdateChart('tiersMatrixChart', {
          type: 'scatter',
          data: {
            datasets: apiData.tiers.map((tier, idx) => ({
              label: tier.tier_nivel,
              data: [{
                x: (tier.revenue || 0) / 1000000,
                y: (tier.penaltyExposure || 0) / 1000,
              }],
              backgroundColor: idx === 0 ? 'rgba(50, 184, 198, 0.7)' : idx === 1 ? 'rgba(230, 129, 97, 0.7)' : 'rgba(255, 84, 89, 0.7)',
              borderColor: idx === 0 ? 'rgba(50, 184, 198, 1)' : idx === 1 ? 'rgba(230, 129, 97, 1)' : 'rgba(255, 84, 89, 1)',
              borderWidth: 2,
              pointRadius: 12,
              pointHoverRadius: 16,
            })),
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: {
                display: true,
                position: 'top',
              },
              tooltip: {
                callbacks: {
                  label: function(context: any) {
                    const tier = apiData.tiers[context.datasetIndex];
                    return [
                      `Tier: ${tier.tier_nivel}`,
                      `Receita: R$ ${context.parsed.x.toFixed(2)}M`,
                      `Exposição Penalidade: R$ ${context.parsed.y.toFixed(0)}k`,
                      `SLA: ${tier.slaCompliance?.toFixed(1)}%`,
                      `Materiais Críticos: ${tier.critical_materials}`,
                    ];
                  },
                },
              },
            },
            scales: {
              x: {
                title: {
                  display: true,
                  text: 'Receita (R$ milhões)',
                },
              },
              y: {
                title: {
                  display: true,
                  text: 'Exposição Penalidade (R$ mil)',
                },
              },
            },
          },
        });
      }

        // Growth Trend Chart (if overview tab)
        if (activeTab === 'overview') {
          createOrUpdateChart('growthTrendChart', {
            type: 'line',
            data: {
              labels: ['Q1', 'Q2', 'Q3', 'Q4 (Atual)'],
              datasets: [
                {
                  label: 'Receita (R$ milhões)',
                  data: [
                    summary.totalRevenue * 0.22 / 1000000,
                    summary.totalRevenue * 0.24 / 1000000,
                    summary.totalRevenue * 0.26 / 1000000,
                    summary.totalRevenue * 0.28 / 1000000,
                  ],
                  backgroundColor: 'rgba(50, 184, 198, 0.2)',
                  borderColor: 'rgba(50, 184, 198, 1)',
                  borderWidth: 3,
                  fill: true,
                  tension: 0.4,
                },
              ],
            },
            options: {
              responsive: true,
              maintainAspectRatio: false,
              plugins: {
                legend: {
                  display: true,
                  position: 'top',
                },
                tooltip: {
                  callbacks: {
                    label: function(context: any) {
                      return `Receita: R$ ${context.parsed.y.toFixed(2)}M`;
                    },
                  },
                },
              },
              scales: {
                y: {
                  beginAtZero: true,
                  title: {
                    display: true,
                    text: 'Receita (R$ milhões)',
                  },
                },
              },
            },
          });
      }

        // Market Intelligence Charts
        if (activeTab === 'market-intelligence' && marketClusters.length > 0) {
          createOrUpdateChart('clustersMatrixChart', {
          type: 'scatter',
          data: {
            datasets: marketClusters.map((cluster, idx) => ({
              label: cluster.name,
              data: [{ x: cluster.datasets, y: cluster.avgMAPE }],
              backgroundColor: idx === 0 ? 'rgba(50, 184, 198, 0.7)' : idx === 1 ? 'rgba(230, 129, 97, 0.7)' : idx === 2 ? 'rgba(255, 84, 89, 0.7)' : 'rgba(34, 197, 94, 0.7)',
              borderColor: idx === 0 ? 'rgba(50, 184, 198, 1)' : idx === 1 ? 'rgba(230, 129, 97, 1)' : idx === 2 ? 'rgba(255, 84, 89, 1)' : 'rgba(34, 197, 94, 1)',
              borderWidth: 2,
              pointRadius: 12,
              pointHoverRadius: 16,
            })),
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { display: true, position: 'top' },
              tooltip: {
                callbacks: {
                  label: function(context: any) {
                    const cluster = marketClusters[context.datasetIndex];
                    return [`Cluster: ${cluster.name}`, `Datasets: ${cluster.datasets}`, `MAPE: ${cluster.avgMAPE.toFixed(2)}%`, `R²: ${cluster.avgR2.toFixed(2)}`];
                  },
                },
              },
            },
            scales: {
              x: { title: { display: true, text: 'Número de Datasets' } },
              y: { title: { display: true, text: 'MAPE Médio (%)' } },
            },
          },
        });
      }

        // Business Metrics Charts
        if (activeTab === 'business-metrics' && businessMetrics) {
          createOrUpdateChart('roiBreakdownChart', {
          type: 'bar',
          data: {
            labels: ['Economia de Inventário', 'Redução de Stockout', 'Eficiência Operacional'],
            datasets: [{
              label: 'Economia Anual (R$)',
              data: [Math.abs(businessMetrics.inventory_savings), Math.abs(businessMetrics.stockout_reduction), Math.abs(businessMetrics.operational_efficiency)],
              backgroundColor: ['rgba(50, 184, 198, 0.6)', 'rgba(230, 129, 97, 0.6)', 'rgba(34, 197, 94, 0.6)'],
              borderColor: ['rgba(50, 184, 198, 1)', 'rgba(230, 129, 97, 1)', 'rgba(34, 197, 94, 1)'],
              borderWidth: 2,
            }],
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { display: false },
              tooltip: {
                callbacks: {
                  label: function(context: any) {
                    return `R$ ${Math.abs(context.parsed.y).toFixed(2)}`;
                  },
                },
              },
            },
            scales: {
              y: { beginAtZero: true, title: { display: true, text: 'Economia (R$)' } },
            },
          },
        });
      }

        // Temporal Trends Charts
        if (activeTab === 'temporal-trends' && temporalTrends.length > 0) {
          createOrUpdateChart('temporalTrendsChart', {
          type: 'line',
          data: {
            labels: temporalTrends.map(t => t.phase.replace('phase_', 'Phase ').toUpperCase()),
            datasets: [
              {
                label: 'MAPE Médio (%)',
                data: temporalTrends.map(t => t.avgMAPE),
                backgroundColor: 'rgba(50, 184, 198, 0.2)',
                borderColor: 'rgba(50, 184, 198, 1)',
                borderWidth: 3,
                fill: true,
                tension: 0.4,
              },
              {
                label: 'R² Médio',
                data: temporalTrends.map(t => t.avgR2),
                backgroundColor: 'rgba(230, 129, 97, 0.2)',
                borderColor: 'rgba(230, 129, 97, 1)',
                borderWidth: 3,
                yAxisID: 'y1',
                fill: false,
                tension: 0.4,
              },
            ],
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { display: true, position: 'top' },
            },
            scales: {
              y: { title: { display: true, text: 'MAPE (%)' } },
              y1: { type: 'linear', display: true, position: 'right', title: { display: true, text: 'R²' }, grid: { drawOnChartArea: false } },
            },
          },
        });
      }

        // Predictive Analytics Charts
        if (activeTab === 'predictive-analytics' && predictiveAnalysis) {
          const historical = predictiveAnalysis.historical || [];
          const labels = [...historical.map(h => h.phase.replace('phase_', 'Phase ').toUpperCase()), 'Phase 4 (Predicted)'];
          createOrUpdateChart('predictiveChart', {
          type: 'line',
          data: {
            labels,
            datasets: [
              {
                label: 'MAPE Histórico',
                data: historical.map(h => h.avgMAPE),
                backgroundColor: 'rgba(50, 184, 198, 0.2)',
                borderColor: 'rgba(50, 184, 198, 1)',
                borderWidth: 3,
                fill: false,
                tension: 0.4,
              },
              {
                label: 'MAPE Previsto',
                data: [...historical.map(() => null), predictiveAnalysis.predictedMAPE],
                backgroundColor: 'rgba(230, 129, 97, 0.2)',
                borderColor: 'rgba(230, 129, 97, 1)',
                borderWidth: 3,
                borderDash: [5, 5],
                fill: false,
                tension: 0.4,
                pointRadius: 8,
                pointHoverRadius: 10,
              },
            ],
          },
          options: {
            responsive: true,
            maintainAspectRatio: false,
            plugins: {
              legend: { display: true, position: 'top' },
            },
            scales: {
              y: { title: { display: true, text: 'MAPE (%)' } },
            },
          },
        });
      }
      }, 500); // Delay to ensure DOM is ready
    });
  }, [isInitialized, isChartLoaded, activeTab, apiData.loading, apiData.families, apiData.tiers, miLoading, marketClusters, businessMetrics, temporalTrends, predictiveAnalysis, summary.totalRevenue]);

  // Effect to initialize charts when tab or data changes
  useEffect(() => {
    initializeChartsForTab();
  }, [initializeChartsForTab]);

  // Cleanup: destroy all charts on unmount
  useEffect(() => {
    const charts = chartRefs.current;
    return () => {
      Object.keys(charts).forEach(canvasId => {
        try {
          if (charts[canvasId]) {
            charts[canvasId].destroy();
            delete charts[canvasId];
          }
        } catch (e) {
          console.warn('Error destroying chart on cleanup:', canvasId, e);
        }
      });
    };
  }, []);

  // Navigation helper
  const navigateTo = (page: string) => {
    router.push(`/features/${page}`);
  };

  // Tooltip management - ensure only one tooltip shows at a time
  useEffect(() => {
    const handleTooltipHover = (e: MouseEvent) => {
      const target = e.target as HTMLElement;
      const tooltipWrapper = target.closest('.tooltip-wrapper');
      if (tooltipWrapper) {
        // Hide all other tooltips
        document.querySelectorAll('.tooltip-content').forEach(tooltip => {
          if (tooltip !== tooltipWrapper.querySelector('.tooltip-content')) {
            (tooltip as HTMLElement).style.visibility = 'hidden';
            (tooltip as HTMLElement).style.opacity = '0';
          }
        });
      }
    };

    document.addEventListener('mouseover', handleTooltipHover);
    return () => {
      document.removeEventListener('mouseover', handleTooltipHover);
    };
  }, []);

  return (
    <>
      <Script
        src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"
        onLoad={() => setIsChartLoaded(true)}
        strategy="lazyOnload"
      />
      {!isInitialized && (
        <div className="flex items-center justify-center h-96">
          <p className="text-brand-slate">Carregando análise de negócio...</p>
        </div>
      )}
      <div ref={containerRef} className="business-features-container" style={{ display: isInitialized ? 'block' : 'none' }}>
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

          .business-features-container {
            width: 100%;
            max-width: 100%;
            margin: 0;
            padding: var(--space-24);
            background: transparent;
            color: var(--color-text);
            min-height: auto;
          }

          .business-header {
            margin-bottom: var(--space-32);
            border-bottom: 1px solid var(--color-border);
            padding-bottom: var(--space-24);
          }

          .business-header h1 {
            margin: 0 0 var(--space-8) 0;
            font-size: 28px;
            font-weight: 600;
            color: var(--color-text);
          }

          .business-header p {
            margin: 0;
            color: var(--color-text-secondary);
            font-size: 18px;
            line-height: 1.6;
          }

          .summary-banner {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(240px, 1fr));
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
            margin: 0;
            color: var(--color-text);
            font-size: 18px;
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

          .charts-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(480px, 1fr));
            gap: var(--space-24);
            margin-bottom: var(--space-32);
          }

          .chart-container {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-20);
            position: relative;
            min-height: 420px;
            display: flex;
            flex-direction: column;
            width: 100%;
            box-sizing: border-box;
          }

          .chart-title {
            font-size: 18px;
            font-weight: 600;
            margin-bottom: var(--space-16);
            color: var(--color-text);
            width: 100%;
            flex-shrink: 0;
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
            width: 100%;
            display: block;
          }

          .penalty-opportunity-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: var(--space-20);
            margin-bottom: var(--space-32);
          }

          .penalty-card,
          .opportunity-card {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-16);
            transition: all 0.3s ease;
            border-left: 4px solid;
            cursor: help;
            position: relative;
          }

          .penalty-card {
            border-left-color: var(--color-red-400);
          }

          .opportunity-card {
            border-left-color: var(--color-green-500);
          }

          .penalty-card:hover,
          .opportunity-card:hover {
            border-color: var(--color-primary);
            box-shadow: 0 4px 12px rgba(50, 184, 198, 0.15);
            transform: translateY(-2px);
          }

          .card-title {
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-12);
            font-size: 18px;
          }

          .card-value {
            font-size: 24px;
            font-weight: 600;
            margin-bottom: var(--space-8);
          }

          .penalty-card .card-value {
            color: var(--color-red-400);
          }

          .opportunity-card .card-value {
            color: var(--color-green-500);
          }

          .card-description {
            font-size: 16px;
            color: var(--color-text-secondary);
            margin-top: var(--space-12);
            padding-top: var(--space-12);
            border-top: 1px solid var(--color-border);
            line-height: 1.6;
          }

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

          .insight-category-revenue {
            border-left-color: var(--color-green-500);
          }

          .insight-category-risk {
            border-left-color: var(--color-red-400);
          }

          .insight-category-opportunity {
            border-left-color: var(--color-orange-400);
          }

          .table-container {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            overflow: hidden;
            margin-bottom: var(--space-32);
            box-shadow: 0 1px 3px rgba(0, 0, 0, 0.1);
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
            background: rgba(50, 184, 198, 0.05);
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

          .tooltip-wrapper {
            position: relative;
            display: inline-block;
          }

          .tooltip-content {
            visibility: hidden;
            opacity: 0;
            background: rgba(31, 33, 33, 0.98);
            backdrop-filter: blur(8px);
            color: var(--color-text);
            text-align: left;
            border-radius: var(--radius-base);
            padding: var(--space-20);
            position: absolute;
            z-index: 10000;
            bottom: calc(100% + 12px);
            left: 50%;
            transform: translateX(-50%) translateY(-5px);
            width: 360px;
            max-width: 90vw;
            font-size: 16px;
            line-height: 1.7;
            border: 2px solid var(--color-primary);
            box-shadow: 0 8px 24px rgba(0, 0, 0, 0.5), 0 0 0 1px rgba(50, 184, 198, 0.2);
            transition: opacity 0.2s ease, visibility 0.2s ease, transform 0.2s ease;
            pointer-events: none;
          }

          .tooltip-content strong {
            color: var(--color-primary);
            font-weight: 600;
          }

          .tooltip-wrapper:hover > .tooltip-content {
            visibility: visible;
            opacity: 1;
            transform: translateX(-50%) translateY(0);
          }

          .tooltip-content::after {
            content: '';
            position: absolute;
            top: 100%;
            left: 50%;
            transform: translateX(-50%);
            border: 6px solid;
            border-color: var(--color-primary) transparent transparent transparent;
            pointer-events: none;
          }

          .educational-section {
            background: var(--color-surface);
            border: 1px solid var(--color-border);
            border-radius: var(--radius-lg);
            padding: var(--space-32);
            margin-bottom: var(--space-32);
          }

          .educational-title {
            font-size: 24px;
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-24);
            border-bottom: 2px solid var(--color-primary);
            padding-bottom: var(--space-12);
          }

          .educational-grid {
            display: grid;
            grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
            gap: var(--space-24);
          }

          .educational-card {
            background: rgba(50, 184, 198, 0.05);
            border: 1px solid var(--color-border);
            border-left: 4px solid var(--color-primary);
            border-radius: var(--radius-base);
            padding: var(--space-20);
            transition: all 0.3s ease;
          }

          .educational-card:hover {
            background: rgba(50, 184, 198, 0.1);
            border-color: var(--color-primary);
            box-shadow: 0 4px 12px rgba(50, 184, 198, 0.2);
          }

          .educational-card-title {
            font-size: 20px;
            font-weight: 600;
            color: var(--color-primary);
            margin-bottom: var(--space-12);
          }

          .educational-text {
            font-size: 18px;
            color: var(--color-text);
            line-height: 1.7;
            margin-bottom: var(--space-12);
          }

          .educational-text:last-child {
            margin-bottom: 0;
          }

          .educational-list {
            font-size: 18px;
            color: var(--color-text);
            line-height: 1.8;
            margin: var(--space-12) 0;
            padding-left: var(--space-24);
          }

          .educational-list li {
            margin-bottom: var(--space-8);
          }

          .educational-list li:last-child {
            margin-bottom: 0;
          }

          @media (max-width: 768px) {
            .charts-grid {
              grid-template-columns: 1fr;
            }
            .summary-banner {
              grid-template-columns: 1fr;
            }
            .penalty-opportunity-grid {
              grid-template-columns: 1fr;
            }
            .educational-grid {
              grid-template-columns: 1fr;
            }
          }
        `}</style>

        <div className="business-header">
          <h1>💼 Features de Negócio</h1>
          <p>Inteligência de negócio consolidada: famílias, tiers, penalidades e receita para decisões estratégicas</p>
        </div>

        {/* Summary Banner */}
        <div className="summary-banner">
          <div className="metric-card tooltip-wrapper">
            <div className="label">Receita Total</div>
            <div className="value">R$ {(summary.totalRevenue / 1000000).toFixed(1)}M</div>
            <div className="unit">Consolidada</div>
            <div className="tooltip-content">
              <strong>Receita Total Consolidada</strong>
              <br/><br/>
              Soma da receita estimada de todas as famílias de produtos. Baseada em movimentações e métricas de volume.
              <br/><br/>
              <strong>Uso:</strong> Use esta métrica para entender o tamanho total do negócio e comparar com períodos anteriores.
            </div>
          </div>
          <div className="metric-card tooltip-wrapper">
            <div className="label">Crescimento QoQ</div>
            <div className="value" style={{ color: summary.growthQoQ > 0 ? 'var(--color-green-500)' : 'var(--color-red-400)' }}>
              {summary.growthQoQ > 0 ? '+' : ''}{summary.growthQoQ.toFixed(1)}%
            </div>
            <div className="unit">Quarter-over-Quarter</div>
            <div className="tooltip-content">
              <strong>Crescimento Quarter-over-Quarter</strong>
              <br/><br/>
              Percentual de crescimento da receita comparado ao trimestre anterior. Valores positivos indicam expansão do negócio.
              <br/><br/>
              <strong>Uso:</strong> Monitore esta métrica para identificar tendências de crescimento e ajustar estratégias comerciais.
            </div>
          </div>
          <div className="metric-card tooltip-wrapper">
            <div className="label">Maior Risco</div>
            <div className="value">{summary.biggestRisk}</div>
            <div className="unit">R$ {((summary.biggestRiskExposure) / 1000).toFixed(0)}k exposição</div>
            <div className="tooltip-content">
              <strong>Maior Risco de Penalidade</strong>
              <br/><br/>
              Tier que apresenta maior exposição financeira a penalidades contratuais. Requer atenção imediata para mitigação.
              <br/><br/>
              <strong>Uso:</strong> Foque esforços de prevenção e otimização neste tier para reduzir risco financeiro.
            </div>
          </div>
        </div>

        {/* Narrative Box */}
        <div className="narrative-box tooltip-wrapper">
          <h3 className="tooltip-wrapper">
            📊 Situação Geral - Visão Executiva
            <div className="tooltip-content">
              <strong>Visão Executiva da Análise de Negócio</strong>
              <br/><br/>
              Esta seção fornece um resumo executivo da situação atual, destacando métricas-chave, oportunidades e riscos identificados.
              <br/><br/>
              <strong>Uso:</strong> Use esta visão geral para entender rapidamente o estado do negócio e identificar áreas que requerem atenção imediata.
            </div>
          </h3>
          <p>{summary.narrative}</p>
        </div>

        {/* Tabs */}
        <div className="tabs-container">
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'overview' ? 'active' : ''}`}
            onClick={() => {
              setActiveTab('overview');
              setCurrentInsightIdx(0);
            }}
          >
            📊 Visão Geral
            <div className="tooltip-content">
              <strong>Visão Geral</strong>
              <br/><br/>
              Resumo consolidado de todas as métricas de negócio: receita, crescimento, riscos e oportunidades.
            </div>
          </button>
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'families' ? 'active' : ''}`}
            onClick={() => {
              setActiveTab('families');
              setCurrentInsightIdx(0);
            }}
          >
            🏆 Top 5 Famílias
            <div className="tooltip-content">
              <strong>Top 5 Famílias</strong>
              <br/><br/>
              Análise detalhada das 5 famílias de produtos com maior movimentação, receita e impacto no negócio.
            </div>
          </button>
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'tiers' ? 'active' : ''}`}
            onClick={() => {
              setActiveTab('tiers');
              setCurrentInsightIdx(0);
            }}
          >
            📋 Análise de Tiers
            <div className="tooltip-content">
              <strong>Análise de Tiers</strong>
              <br/><br/>
              Analytics por tier: materiais, penalidades, disponibilidade e exposição a riscos contratuais.
            </div>
          </button>
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'market-intelligence' ? 'active' : ''}`}
            onClick={() => setActiveTab('market-intelligence')}
          >
            🌐 Market Intelligence
            <div className="tooltip-content">
              <strong>Market Intelligence</strong>
              <br/><br/>
              Análise de clusters de mercado, performance de datasets e top performers do pipeline ML.
            </div>
          </button>
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'strategic-recommendations' ? 'active' : ''}`}
            onClick={() => setActiveTab('strategic-recommendations')}
          >
            💡 Recomendações
            <div className="tooltip-content">
              <strong>Recomendações Estratégicas</strong>
              <br/><br/>
              Recomendações priorizadas baseadas em análise ML, oportunidades e riscos identificados.
            </div>
          </button>
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'business-metrics' ? 'active' : ''}`}
            onClick={() => setActiveTab('business-metrics')}
          >
            📈 Métricas & ROI
            <div className="tooltip-content">
              <strong>Métricas de Negócio & ROI</strong>
              <br/><br/>
              Análise financeira, ROI, economia de custos e impacto operacional do pipeline ML.
            </div>
          </button>
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'temporal-trends' ? 'active' : ''}`}
            onClick={() => setActiveTab('temporal-trends')}
          >
            📊 Tendências
            <div className="tooltip-content">
              <strong>Tendências Temporais</strong>
              <br/><br/>
              Evolução de performance ao longo das fases do pipeline, melhorias e degradações.
            </div>
          </button>
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'predictive-analytics' ? 'active' : ''}`}
            onClick={() => setActiveTab('predictive-analytics')}
          >
            🔮 Preditivo
            <div className="tooltip-content">
              <strong>Análise Preditiva</strong>
              <br/><br/>
              Previsões de performance futura, cenários e projeções baseadas em tendências históricas.
            </div>
          </button>
          <button
            className={`tab-button tooltip-wrapper ${activeTab === 'alerts' ? 'active' : ''}`}
            onClick={() => setActiveTab('alerts')}
          >
            🚨 Alertas
            <div className="tooltip-content">
              <strong>Alertas & Monitoramento</strong>
              <br/><br/>
              Alertas críticos, de alta prioridade e médios identificados no pipeline ML.
            </div>
          </button>
        </div>

        {/* Charts Grid - Overview Tab */}
        {activeTab === 'overview' && (
          <div className="charts-grid">
            <div className="chart-container tooltip-wrapper">
              <div className="chart-title tooltip-wrapper">
                📊 Top 5 Famílias - Receita e Crescimento
                <div className="tooltip-content">
                  <strong>Análise de Receita por Família</strong>
                  <br/><br/>
                  Gráfico combinado mostrando receita total (barras) e percentual de crescimento (linha) para as top 5 famílias de produtos.
                  <br/><br/>
                  <strong>Interpretação:</strong> Famílias com maior receita e crescimento positivo são oportunidades de expansão. Famílias com crescimento negativo requerem atenção.
                </div>
              </div>
              <div className="chart-canvas">
                <canvas id="familiesRevenueChart"></canvas>
              </div>
            </div>
            <div className="chart-container tooltip-wrapper">
              <div className="chart-title tooltip-wrapper">
                🎯 Análise de Tiers - Receita vs. Risco de Penalidade
                <div className="tooltip-content">
                  <strong>Matriz de Risco por Tier</strong>
                  <br/><br/>
                  Gráfico de dispersão mostrando a relação entre receita (eixo X) e exposição a penalidades (eixo Y) para cada tier.
                  <br/><br/>
                  <strong>Interpretação:</strong> Tiers no quadrante superior direito (alta receita, alto risco) requerem atenção prioritária. Tiers no quadrante inferior esquerdo são mais seguros.
                </div>
              </div>
              <div className="chart-canvas">
                <canvas id="tiersMatrixChart"></canvas>
              </div>
            </div>
            <div className="chart-container tooltip-wrapper">
              <div className="chart-title tooltip-wrapper">
                📈 Tendência de Crescimento Trimestral
                <div className="tooltip-content">
                  <strong>Tendência de Receita Trimestral</strong>
                  <br/><br/>
                  Evolução da receita ao longo dos últimos 4 trimestres, mostrando tendência de crescimento ou declínio.
                  <br/><br/>
                  <strong>Interpretação:</strong> Linha ascendente indica crescimento sustentável. Linha descendente requer análise de causas e ações corretivas.
                </div>
              </div>
              <div className="chart-canvas">
                <canvas id="growthTrendChart"></canvas>
              </div>
            </div>
          </div>
        )}

        {/* Top 5 Families Table */}
        {activeTab === 'families' && (
          <div className="table-container">
            <table className="table">
              <thead>
                <tr>
                  <th className="tooltip-wrapper">
                    Família
                    <div className="tooltip-content">
                      <strong>Nome da Família</strong>
                      <br/><br/>
                      Categoria de produtos agrupados por características similares. Clique para ver detalhes.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    Receita (R$)
                    <div className="tooltip-content">
                      <strong>Receita Estimada</strong>
                      <br/><br/>
                      Receita total estimada baseada em movimentações e volume de vendas desta família.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    Crescimento %
                    <div className="tooltip-content">
                      <strong>Percentual de Crescimento</strong>
                      <br/><br/>
                      Taxa de crescimento da receita comparada ao período anterior. Valores positivos indicam expansão.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    SLA %
                    <div className="tooltip-content">
                      <strong>Compliance de SLA</strong>
                      <br/><br/>
                      Percentual de conformidade com os acordos de nível de serviço contratuais para esta família.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    Risco Penalidade
                    <div className="tooltip-content">
                      <strong>Risco de Penalidade Financeira</strong>
                      <br/><br/>
                      Valor estimado de penalidades contratuais em risco caso haja violações de SLA.
                    </div>
                  </th>
                </tr>
              </thead>
              <tbody>
                {apiData.families.map((family) => (
                  <tr key={family.familia_id} className="tooltip-wrapper">
                    <td style={{ fontWeight: 500, color: 'var(--color-primary)' }}>{family.familia_nome}</td>
                    <td>R$ {((family.revenue || 0) / 1000000).toFixed(2)}M</td>
                    <td style={{ color: (family.growthPct || 0) > 0 ? 'var(--color-green-500)' : 'var(--color-red-400)' }}>
                      {(family.growthPct || 0) > 0 ? '+' : ''}{(family.growthPct || 0).toFixed(1)}%
                    </td>
                    <td>{(family.slaCompliance || 0).toFixed(1)}%</td>
                    <td style={{ color: 'var(--color-red-400)' }}>R$ {((family.penaltyRisk || 0) / 1000).toFixed(0)}k</td>
                    <div className="tooltip-content">
                      <strong>{family.familia_nome} - Detalhes</strong>
                      <br/><br/>
                      <strong>Receita:</strong> R$ {((family.revenue || 0) / 1000000).toFixed(2)}M
                      <br/>
                      <strong>Crescimento:</strong> {(family.growthPct || 0) > 0 ? '+' : ''}{(family.growthPct || 0).toFixed(1)}%
                      <br/>
                      <strong>SLA:</strong> {(family.slaCompliance || 0).toFixed(1)}%
                      <br/>
                      <strong>Risco:</strong> R$ {((family.penaltyRisk || 0) / 1000).toFixed(0)}k
                      <br/>
                      <strong>Itens Únicos:</strong> {family.items_unicos}
                      <br/>
                      <strong>Sites:</strong> {family.sites}
                    </div>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Tier Analysis Table */}
        {activeTab === 'tiers' && (
          <div className="table-container">
            <table className="table">
              <thead>
                <tr>
                  <th className="tooltip-wrapper">
                    Tier
                    <div className="tooltip-content">
                      <strong>Nível de Tier</strong>
                      <br/><br/>
                      Classificação de clientes baseada em valor de contrato e criticidade. Tier 1 = premium, Tier 3 = padrão.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    Receita (R$)
                    <div className="tooltip-content">
                      <strong>Receita por Tier</strong>
                      <br/><br/>
                      Receita total estimada gerada por materiais deste tier.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    Contratos
                    <div className="tooltip-content">
                      <strong>Número de Contratos</strong>
                      <br/><br/>
                      Quantidade estimada de contratos ativos neste tier.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    SLA %
                    <div className="tooltip-content">
                      <strong>Compliance de SLA</strong>
                      <br/><br/>
                      Percentual médio de conformidade com acordos de nível de serviço para este tier.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    Exposição Penalidade
                    <div className="tooltip-content">
                      <strong>Risco Total de Penalidade</strong>
                      <br/><br/>
                      Valor total estimado de penalidades contratuais em risco para este tier.
                    </div>
                  </th>
                  <th className="tooltip-wrapper">
                    Materiais Críticos
                    <div className="tooltip-content">
                      <strong>Materiais de Alta Importância</strong>
                      <br/><br/>
                      Quantidade de materiais com score de importância acima de 80, considerados críticos.
                    </div>
                  </th>
                </tr>
              </thead>
              <tbody>
                {apiData.tiers.map((tier) => (
                  <tr key={tier.tier_nivel} className="tooltip-wrapper">
                    <td style={{ fontWeight: 500, color: 'var(--color-primary)' }}>{tier.tier_nivel}</td>
                    <td>R$ {((tier.revenue || 0) / 1000000).toFixed(2)}M</td>
                    <td>{tier.contracts || 0}</td>
                    <td>{(tier.slaCompliance || 0).toFixed(1)}%</td>
                    <td style={{ color: 'var(--color-red-400)' }}>R$ {((tier.penaltyExposure || 0) / 1000).toFixed(0)}k</td>
                    <td>{tier.critical_materials}</td>
                    <div className="tooltip-content">
                      <strong>{tier.tier_nivel} - Detalhes</strong>
                      <br/><br/>
                      <strong>Receita:</strong> R$ {((tier.revenue || 0) / 1000000).toFixed(2)}M
                      <br/>
                      <strong>Contratos:</strong> {tier.contracts || 0}
                      <br/>
                      <strong>SLA:</strong> {(tier.slaCompliance || 0).toFixed(1)}%
                      <br/>
                      <strong>Exposição:</strong> R$ {((tier.penaltyExposure || 0) / 1000).toFixed(0)}k
                      <br/>
                      <strong>Materiais Críticos:</strong> {tier.critical_materials}
                      <br/>
                      <strong>Total Materiais:</strong> {tier.total_materiais}
                    </div>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        )}

        {/* Penalty & Opportunity Cards */}
        <div className="section-title tooltip-wrapper">
          ⚠️ Riscos e Oportunidades
          <div className="tooltip-content">
            <strong>Análise de Riscos e Oportunidades</strong>
            <br/><br/>
            Cards destacando principais riscos de penalidade e oportunidades de crescimento identificados pela análise de negócio.
            <br/><br/>
            <strong>Uso:</strong> Use estes cards para priorizar ações estratégicas e alocar recursos de forma eficiente.
          </div>
        </div>
        <div className="penalty-opportunity-grid">
          {apiData.tiers.map((tier) => {
            const isHighRisk = (tier.penaltyExposure || 0) > 300000;
            return (
              <div key={tier.tier_nivel} className={isHighRisk ? 'penalty-card tooltip-wrapper' : 'opportunity-card tooltip-wrapper'}>
                <div className="card-title">{tier.tier_nivel}</div>
                <div className="card-value">
                  {isHighRisk ? '⚠️ Risco Alto' : '✅ Baixo Risco'}
                </div>
                <div className="card-description">
                  <strong>SLA:</strong> {(tier.slaCompliance || 0).toFixed(1)}%
                  <br/>
                  <strong>Exposição:</strong> R$ {((tier.penaltyExposure || 0) / 1000).toFixed(0)}k
                  <br/>
                  <strong>Materiais Críticos:</strong> {tier.critical_materials}
                </div>
                <div className="tooltip-content">
                  <strong>{tier.tier_nivel} - Análise Detalhada</strong>
                  <br/><br/>
                  {isHighRisk 
                    ? `Tier com alto risco de penalidades. SLA atual de ${(tier.slaCompliance || 0).toFixed(1)}% está abaixo da meta. Ação preventiva recomendada para evitar penalidades de R$ ${((tier.penaltyExposure || 0) / 1000).toFixed(0)}k.`
                    : `Tier com baixo risco. SLA de ${(tier.slaCompliance || 0).toFixed(1)}% está dentro das metas. Continue monitorando para manter performance.`
                  }
                  <br/><br/>
                  <strong>Recomendação:</strong> {isHighRisk 
                    ? 'Aumentar visitas preventivas e revisar contratos de SLA para mitigar riscos.'
                    : 'Manter estratégia atual e explorar oportunidades de upsell.'
                  }
                </div>
              </div>
            );
          })}
        </div>

        {/* Insights Carousel */}
        <div className="section-title tooltip-wrapper">
          💡 Insights Prescritivos (ML)
          <div className="tooltip-content">
            <strong>Insights Gerados por Machine Learning</strong>
            <br/><br/>
            Recomendações prescritivas baseadas em análise de padrões de receita, risco e oportunidades identificadas pelos modelos ML.
            <br/><br/>
            <strong>Uso:</strong> Use as setas para navegar entre insights. Cada insight inclui descrição e recomendação acionável.
          </div>
        </div>
        <div className="insights-carousel">
          <div className="carousel-controls">
            <div className="carousel-title tooltip-wrapper">
              Insights de {activeTab === 'families' ? 'Receita e Oportunidades' : activeTab === 'tiers' ? 'Riscos' : 'Negócio'}
              <div className="tooltip-content">
                <strong>Filtro de Insights</strong>
                <br/><br/>
                Insights são filtrados automaticamente baseado na aba ativa. Visão Geral mostra todos os insights, Famílias mostra receita e oportunidades, Tiers mostra riscos.
              </div>
            </div>
            <div className="carousel-nav">
              <button
                className="carousel-btn"
                onClick={() => setCurrentInsightIdx((currentInsightIdx - 1 + filteredInsights.length) % filteredInsights.length)}
              >
                ←
              </button>
              <span style={{ color: 'var(--color-text-secondary)', fontSize: '18px', minWidth: '60px', textAlign: 'center' }}>
                {currentInsightIdx + 1} / {filteredInsights.length}
              </span>
              <button
                className="carousel-btn"
                onClick={() => setCurrentInsightIdx((currentInsightIdx + 1) % filteredInsights.length)}
              >
                →
              </button>
            </div>
          </div>
          {currentInsight && (
            <div className={`insight-card insight-category-${currentInsight.category.toLowerCase()} tooltip-wrapper`}>
              <div className="insight-title">{currentInsight.title}</div>
              <div className="insight-description">{currentInsight.description}</div>
              <div className="insight-recommendation">
                <strong>💡 Recomendação:</strong> {currentInsight.recommendedAction}
              </div>
              <div className="tooltip-content">
                <strong>Categoria: {currentInsight.category}</strong>
                <br/><br/>
                {currentInsight.category === 'Revenue' && 'Insight relacionado a oportunidades de aumento de receita e crescimento do negócio.'}
                {currentInsight.category === 'Risk' && 'Insight relacionado a riscos que requerem atenção e mitigação para evitar perdas financeiras.'}
                {currentInsight.category === 'Opportunity' && 'Insight relacionado a oportunidades estratégicas de expansão e otimização.'}
                <br/><br/>
                <strong>Próximos Passos:</strong> Revise a recomendação e considere implementar as ações sugeridas para maximizar o impacto positivo no negócio.
              </div>
            </div>
          )}
        </div>

        {/* Market Intelligence Tab Content */}
        {activeTab === 'market-intelligence' && (
          <div>
            <div className="section-title">🌐 Market Intelligence - Clusters de Mercado</div>
            {miLoading ? (
              <div style={{ textAlign: 'center', padding: 'var(--space-32)' }}>
                <p>Carregando dados de Market Intelligence...</p>
              </div>
            ) : (
              <>
                <div className="charts-grid">
                  <div className="chart-container tooltip-wrapper">
                    <div className="chart-title">📊 Clusters de Mercado - Performance</div>
                    <div className="chart-canvas">
                      <canvas id="clustersMatrixChart"></canvas>
                    </div>
                  </div>
                </div>
                <div className="summary-banner">
                  {marketClusters.map((cluster) => (
                    <div key={cluster.name} className="metric-card tooltip-wrapper">
                      <div className="label">{cluster.name.toUpperCase()}</div>
                      <div className="value">{cluster.datasets} datasets</div>
                      <div className="unit">MAPE: {cluster.avgMAPE.toFixed(1)}%</div>
                    </div>
                  ))}
                </div>
                <div className="table-container">
                  <table className="table">
                    <thead>
                      <tr>
                        <th>Dataset</th>
                        <th>Cluster</th>
                        <th>MAPE (%)</th>
                        <th>R²</th>
                        <th>Status</th>
                      </tr>
                    </thead>
                    <tbody>
                      {topPerformers.map((perf) => (
                        <tr key={perf.name}>
                          <td>{perf.name}</td>
                          <td>{perf.cluster || 'other'}</td>
                          <td>{perf.mape?.toFixed(2) || 'N/A'}</td>
                          <td>{perf.r2?.toFixed(2) || 'N/A'}</td>
                          <td>
                            <span className={`risk-${perf.status === 'excellent' ? 'low' : perf.status === 'good' ? 'medium' : 'high'}`}>
                              {perf.status === 'excellent' ? '🌟' : perf.status === 'good' ? '👍' : '📊'} {perf.status}
                            </span>
                          </td>
                        </tr>
                      ))}
                    </tbody>
                  </table>
                </div>
              </>
            )}
          </div>
        )}

        {/* Strategic Recommendations Tab Content */}
        {activeTab === 'strategic-recommendations' && (
          <div>
            <div className="section-title">💡 Recomendações Estratégicas</div>
            {miLoading ? (
              <div style={{ textAlign: 'center', padding: 'var(--space-32)' }}>
                <p>Carregando recomendações estratégicas...</p>
              </div>
            ) : strategicRecommendations.length > 0 ? (
              <div className="penalty-opportunity-grid">
                {strategicRecommendations.map((rec) => (
                  <div key={rec.id} className={`${rec.priority === 'critical' || rec.priority === 'high' ? 'penalty-card' : 'opportunity-card'} tooltip-wrapper`}>
                    <div className="card-title">{rec.category}</div>
                    <div className="card-value">{rec.priority.toUpperCase()}</div>
                    <div className="card-description">
                      <strong>{rec.recommendation}</strong>
                      {rec.impact && (
                        <div style={{ marginTop: 'var(--space-8)', color: 'var(--color-primary)', fontWeight: 500 }}>
                          💰 Impacto: {rec.impact}
                        </div>
                      )}
                      {rec.deadline && (
                        <div style={{ marginTop: 'var(--space-8)', color: 'var(--color-text-secondary)', fontSize: '16px' }}>
                          📅 Prazo: {rec.deadline}
                        </div>
                      )}
                      <ul style={{ marginTop: 'var(--space-12)', paddingLeft: 'var(--space-20)' }}>
                        {rec.actionItems.map((item, idx) => (
                          <li key={idx}>{item}</li>
                        ))}
                      </ul>
                    </div>
                  </div>
                ))}
              </div>
            ) : (
              <div style={{ textAlign: 'center', padding: 'var(--space-32)', color: 'var(--color-text-secondary)' }}>
                <p>Nenhuma recomendação estratégica disponível no momento.</p>
              </div>
            )}
          </div>
        )}

        {/* Business Metrics Tab Content */}
        {activeTab === 'business-metrics' && (
          <div>
            <div className="section-title">📈 Métricas de Negócio & ROI</div>
            {miLoading ? (
              <div style={{ textAlign: 'center', padding: 'var(--space-32)' }}>
                <p>Carregando métricas de negócio...</p>
              </div>
            ) : businessMetrics && (
              <>
                <div className="summary-banner">
                  <div className="metric-card tooltip-wrapper">
                    <div className="label">ROI</div>
                    <div className="value" style={{ color: businessMetrics.roi_percent > 0 ? 'var(--color-green-500)' : 'var(--color-red-400)' }}>
                      {businessMetrics.roi_percent.toFixed(1)}%
                    </div>
                    <div className="unit">Return on Investment</div>
                  </div>
                  <div className="metric-card tooltip-wrapper">
                    <div className="label">Economia Anual</div>
                    <div className="value">R$ {(Math.abs(businessMetrics.total_annual_savings) / 1000).toFixed(0)}k</div>
                    <div className="unit">Total</div>
                  </div>
                  <div className="metric-card tooltip-wrapper">
                    <div className="label">MAPE Médio</div>
                    <div className="value">{businessMetrics.average_mape.toFixed(1)}%</div>
                    <div className="unit">Baseline: {businessMetrics.baseline_mape}%</div>
                  </div>
                </div>
                <div className="charts-grid">
                  <div className="chart-container tooltip-wrapper">
                    <div className="chart-title">📊 Breakdown de Economia</div>
                    <div className="chart-canvas">
                      <canvas id="roiBreakdownChart"></canvas>
                    </div>
                  </div>
                </div>
              </>
            )}
          </div>
        )}

        {/* Temporal Trends Tab Content */}
        {activeTab === 'temporal-trends' && (
          <div>
            <div className="section-title">📊 Tendências Temporais</div>
            {miLoading ? (
              <div style={{ textAlign: 'center', padding: 'var(--space-32)' }}>
                <p>Carregando tendências temporais...</p>
              </div>
            ) : (
              <div className="charts-grid">
                <div className="chart-container tooltip-wrapper">
                  <div className="chart-title">📈 Evolução de Performance por Fase</div>
                  <div className="chart-canvas">
                    <canvas id="temporalTrendsChart"></canvas>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Predictive Analytics Tab Content */}
        {activeTab === 'predictive-analytics' && (
          <div>
            <div className="section-title">🔮 Análise Preditiva</div>
            {miLoading ? (
              <div style={{ textAlign: 'center', padding: 'var(--space-32)' }}>
                <p>Carregando análise preditiva...</p>
              </div>
            ) : predictiveAnalysis && (
              <div className="charts-grid">
                <div className="chart-container tooltip-wrapper">
                  <div className="chart-title">🔮 Previsão de Performance Futura</div>
                  <div className="chart-canvas">
                    <canvas id="predictiveChart"></canvas>
                  </div>
                </div>
              </div>
            )}
          </div>
        )}

        {/* Alerts Tab Content */}
        {activeTab === 'alerts' && (
          <div>
            <div className="section-title">🚨 Alertas & Monitoramento</div>
            {miLoading ? (
              <div style={{ textAlign: 'center', padding: 'var(--space-32)' }}>
                <p>Carregando alertas...</p>
              </div>
            ) : (
              <>
                {alertsSummary && (
                  <div className="summary-banner">
                    <div className="metric-card tooltip-wrapper">
                      <div className="label">🔴 Críticos</div>
                      <div className="value" style={{ color: 'var(--color-red-400)' }}>{alertsSummary.critical}</div>
                    </div>
                    <div className="metric-card tooltip-wrapper">
                      <div className="label">🟠 Alta Prioridade</div>
                      <div className="value" style={{ color: 'var(--color-orange-400)' }}>{alertsSummary.high}</div>
                    </div>
                    <div className="metric-card tooltip-wrapper">
                      <div className="label">🟡 Média Prioridade</div>
                      <div className="value" style={{ color: 'var(--color-warning)' }}>{alertsSummary.medium}</div>
                    </div>
                    <div className="metric-card tooltip-wrapper">
                      <div className="label">Total</div>
                      <div className="value">{alertsSummary.total}</div>
                    </div>
                  </div>
                )}
                {alerts.length > 0 ? (
                  <div className="table-container">
                    <table className="table">
                      <thead>
                        <tr>
                          <th>Severidade</th>
                          <th>Dataset</th>
                          <th>Categoria</th>
                          <th>Métrica</th>
                          <th>Valor</th>
                          <th>Threshold</th>
                          <th>Status</th>
                          <th>Recomendação</th>
                        </tr>
                      </thead>
                      <tbody>
                        {alerts.filter(a => a.severity === 'CRITICAL' || a.severity === 'HIGH').map((alert) => (
                          <tr key={alert.id}>
                            <td>
                              <span className={`risk-${alert.severity === 'CRITICAL' ? 'high' : 'medium'}`}>
                                {alert.severity}
                              </span>
                            </td>
                            <td>{alert.dataset}</td>
                            <td>{alert.category}</td>
                            <td>{alert.metric}</td>
                            <td>{alert.value.toFixed(2)}</td>
                            <td>{alert.threshold}</td>
                            <td>
                              <span style={{ 
                                color: alert.status === 'resolved' ? 'var(--color-green-500)' : 
                                       alert.status === 'in_progress' ? 'var(--color-orange-400)' : 
                                       'var(--color-text-secondary)',
                                textTransform: 'capitalize'
                              }}>
                                {alert.status}
                              </span>
                            </td>
                            <td>{alert.recommendation}</td>
                          </tr>
                        ))}
                      </tbody>
                    </table>
                  </div>
                ) : (
                  <div style={{ textAlign: 'center', padding: 'var(--space-32)', color: 'var(--color-text-secondary)' }}>
                    <p>Nenhum alerta crítico ou de alta prioridade no momento.</p>
                  </div>
                )}
              </>
            )}
          </div>
        )}

        {/* Navigation CTA */}
        <div className="section-title tooltip-wrapper">
          🔗 Explorar Relacionados
          <div className="tooltip-content">
            <strong>Navegação para Páginas Relacionadas</strong>
            <br/><br/>
            Use estes botões para aprofundar a análise em aspectos relacionados às features de negócio.
          </div>
        </div>
        <div className="navigation-cta">
          <div className="cta-button tooltip-wrapper" onClick={() => navigateTo('sla')}>
            <div className="cta-icon">🎯</div>
            <div className="cta-text">SLA Dashboard</div>
            <div className="cta-subtext">Ver análise detalhada de SLA e penalidades</div>
            <div className="tooltip-content">
              <strong>SLA Dashboard</strong>
              <br/><br/>
              Explore análise detalhada de acordos de nível de serviço, penalidades contratuais e disponibilidade por tier.
            </div>
          </div>
          <div className="cta-button tooltip-wrapper" onClick={() => navigateTo('hierarchical')}>
            <div className="cta-icon">🌳</div>
            <div className="cta-text">Análise Hierárquica</div>
            <div className="cta-subtext">Explorar estrutura hierárquica de demanda</div>
            <div className="tooltip-content">
              <strong>Análise Hierárquica</strong>
              <br/><br/>
              Explore como as categorias se relacionam hierarquicamente e impactam a demanda agregada.
            </div>
          </div>
          <div className="cta-button tooltip-wrapper" onClick={() => navigateTo('lead-time')}>
            <div className="cta-icon">⏱️</div>
            <div className="cta-text">Lead Time Analysis</div>
            <div className="cta-subtext">Analisar tempos de entrega e fornecedores</div>
            <div className="tooltip-content">
              <strong>Análise de Lead Time</strong>
              <br/><br/>
              Veja como os fornecedores impactam os tempos de entrega e identifique oportunidades de otimização.
            </div>
          </div>
        </div>

        {/* Educational Section */}
        <div className="section-title tooltip-wrapper">
          📚 Guia Educacional - Features de Negócio
          <div className="tooltip-content">
            <strong>Seção Educacional</strong>
            <br/><br/>
            Esta seção fornece explicações detalhadas sobre features de negócio e seu impacto nas decisões estratégicas.
          </div>
        </div>
        <div className="educational-section">
          {activeTab === 'overview' && (
            <div className="educational-content">
              <div className="educational-title">📊 Visão Geral - Conceitos Fundamentais</div>
              <div className="educational-grid">
                <div className="educational-card">
                  <div className="educational-card-title">💰 Receita Total Consolidada</div>
                  <div className="educational-text">
                    A receita total consolidada representa a soma de todas as receitas estimadas das famílias de produtos. Esta métrica é fundamental para entender o tamanho total do negócio e comparar performance entre períodos.
                  </div>
                  <div className="educational-text">
                    <strong>Como interpretar:</strong> Valores crescentes indicam expansão do negócio. Valores decrescentes requerem análise de causas e ações corretivas.
                  </div>
                </div>
                <div className="educational-card">
                  <div className="educational-card-title">📈 Crescimento Quarter-over-Quarter</div>
                  <div className="educational-text">
                    O crescimento QoQ mede a variação percentual da receita comparada ao trimestre anterior. É uma métrica chave para identificar tendências de crescimento ou declínio.
                  </div>
                  <div className="educational-text">
                    <strong>Como interpretar:</strong> Valores positivos indicam expansão. Valores acima de 10% indicam crescimento acelerado. Valores negativos requerem atenção imediata.
                  </div>
                </div>
                <div className="educational-card">
                  <div className="educational-card-title">⚠️ Risco de Penalidade</div>
                  <div className="educational-text">
                    O risco de penalidade representa a exposição financeira total a multas contratuais caso haja violações de SLA. É calculado baseado na diferença entre SLA atual e meta contratual.
                  </div>
                  <div className="educational-text">
                    <strong>Como interpretar:</strong> Valores altos indicam necessidade de ações preventivas. Foque esforços nos tiers com maior exposição para maximizar ROI de mitigação.
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'families' && (
            <div className="educational-content">
              <div className="educational-title">🏆 Top 5 Famílias - Análise Detalhada</div>
              <div className="educational-grid">
                <div className="educational-card">
                  <div className="educational-card-title">📊 Receita por Família</div>
                  <div className="educational-text">
                    A receita por família é calculada baseada em movimentações, volume de vendas e métricas de demanda. Famílias com maior receita são prioritárias para estratégias de crescimento.
                  </div>
                  <div className="educational-text">
                    <strong>Ações recomendadas:</strong>
                    <ul className="educational-list">
                      <li>Focar esforços de marketing nas famílias de maior receita</li>
                      <li>Otimizar estoque e supply chain para famílias críticas</li>
                      <li>Explorar oportunidades de upsell e cross-sell</li>
                    </ul>
                  </div>
                </div>
                <div className="educational-card">
                  <div className="educational-card-title">📈 Crescimento e Tendências</div>
                  <div className="educational-text">
                    O percentual de crescimento indica a direção e velocidade de expansão de cada família. Famílias com crescimento positivo são oportunidades de investimento.
                  </div>
                  <div className="educational-text">
                    <strong>Ações recomendadas:</strong>
                    <ul className="educational-list">
                      <li>Investir em famílias com crescimento acima de 10%</li>
                      <li>Investigar causas de crescimento negativo</li>
                      <li>Replicar práticas de sucesso de famílias de alto crescimento</li>
                    </ul>
                  </div>
                </div>
                <div className="educational-card">
                  <div className="educational-card-title">🎯 SLA e Risco de Penalidade</div>
                  <div className="educational-text">
                    O compliance de SLA e risco de penalidade indicam a saúde operacional de cada família. Famílias com baixo SLA requerem atenção para evitar perdas financeiras.
                  </div>
                  <div className="educational-text">
                    <strong>Ações recomendadas:</strong>
                    <ul className="educational-list">
                      <li>Priorizar ações preventivas em famílias de alto risco</li>
                      <li>Revisar contratos de SLA para famílias críticas</li>
                      <li>Documentar e replicar práticas de famílias com alto SLA</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          )}

          {activeTab === 'tiers' && (
            <div className="educational-content">
              <div className="educational-title">📋 Análise de Tiers - Estratégia Contratual</div>
              <div className="educational-grid">
                <div className="educational-card">
                  <div className="educational-card-title">🏢 Estrutura de Tiers</div>
                  <div className="educational-text">
                    Os tiers classificam clientes baseado em valor de contrato e criticidade. Tier 1 representa clientes premium, Tier 2 clientes padrão, e Tier 3 clientes menores.
                  </div>
                  <div className="educational-text">
                    <strong>Estratégia por Tier:</strong>
                    <ul className="educational-list">
                      <li><strong>Tier 1:</strong> Máxima atenção, SLA premium, visitas preventivas frequentes</li>
                      <li><strong>Tier 2:</strong> Atenção padrão, SLA balanceado, oportunidades de upsell</li>
                      <li><strong>Tier 3:</strong> Operação eficiente, SLA básico, foco em escalabilidade</li>
                    </ul>
                  </div>
                </div>
                <div className="educational-card">
                  <div className="educational-card-title">💰 Receita e Contratos</div>
                  <div className="educational-text">
                    A receita por tier e número de contratos indicam a distribuição de valor do negócio. Tiers com maior receita são prioritários para estratégias de retenção e crescimento.
                  </div>
                  <div className="educational-text">
                    <strong>Ações recomendadas:</strong>
                    <ul className="educational-list">
                      <li>Focar retenção em tiers de alta receita</li>
                      <li>Explorar upsell de Tier 2 para Tier 1</li>
                      <li>Otimizar operação para escalar Tier 3</li>
                    </ul>
                  </div>
                </div>
                <div className="educational-card">
                  <div className="educational-card-title">⚠️ Gestão de Riscos</div>
                  <div className="educational-text">
                    A exposição a penalidades e materiais críticos indicam o nível de risco de cada tier. Tiers com alta exposição requerem ações preventivas prioritárias.
                  </div>
                  <div className="educational-text">
                    <strong>Ações recomendadas:</strong>
                    <ul className="educational-list">
                      <li>Implementar ações preventivas em tiers de alto risco</li>
                      <li>Revisar contratos de SLA para mitigar exposição</li>
                      <li>Monitorar materiais críticos com frequência aumentada</li>
                    </ul>
                  </div>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </>
  );
}

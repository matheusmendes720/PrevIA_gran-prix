'use client';

import { useEffect, useRef, useState } from 'react';
import Script from 'next/script';

export default function FiveGFeaturesPage() {
  const containerRef = useRef<HTMLDivElement>(null);
  const [isChartLoaded, setIsChartLoaded] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  const [activeTab, setActiveTab] = useState('overview');
  const [scenario, setScenario] = useState('base');
  const initRef = useRef(false);

  // Effect to load Chart.js
  useEffect(() => {
    const checkChart = setInterval(() => {
      if (typeof (window as any).Chart !== 'undefined') {
        setIsChartLoaded(true);
        clearInterval(checkChart);
      }
    }, 100);

    const timeout = setTimeout(() => {
      clearInterval(checkChart);
      if (typeof (window as any).Chart === 'undefined') {
        console.warn('Chart.js failed to load');
      }
    }, 10000);

    return () => {
      clearInterval(checkChart);
      clearTimeout(timeout);
    };
  }, []);

  // Effect to initialize when Chart.js is loaded
  useEffect(() => {
    if (!isChartLoaded || !containerRef.current || initRef.current) return;

    const initPage = () => {
      if (typeof (window as any).Chart === 'undefined') {
        return;
      }

      if (initRef.current) return;
      initRef.current = true;

      // Initialize all charts and components
      initializeCoverageChart();
      initializeKPIs();
      initializeMap();
      initializeTimeline();
      initializeProjections();
      initializeChecklist();
      initializeSalesBox();

      setIsInitialized(true);
    };

    // Small delay to ensure DOM is ready
    const timer = setTimeout(initPage, 100);
    return () => clearTimeout(timer);
  }, [isChartLoaded, activeTab]);

  // Tab change handler
  useEffect(() => {
    if (isInitialized && activeTab === 'coverage') {
      setTimeout(() => {
        initializeCoverageChart();
      }, 100);
    }
  }, [activeTab, isInitialized]);

  // Initialize Coverage Chart
  const initializeCoverageChart = () => {
    const canvas = document.getElementById('coverageChart') as HTMLCanvasElement;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Destroy existing chart if it exists
    const existingChart = (canvas as any).chart;
    if (existingChart) {
      existingChart.destroy();
    }

    const coverageData = {
      months: ["Jan", "Fev", "Mar", "Abr", "Mai", "Jun", "Jul", "Ago", "Set", "Out", "Nov", "Dez"],
      municipalities: [600, 630, 670, 700, 740, 760, 790, 810, 830, 870, 880, 900],
      population: [45, 48, 51, 53, 55, 56, 57, 59, 60, 63, 65, 67],
      investment: [110, 105, 140, 135, 130, 150, 160, 165, 170, 182, 181, 187]
    };

    const Chart = (window as any).Chart;
    const chart = new Chart(ctx, {
      type: 'line',
      data: {
        labels: coverageData.months,
        datasets: [
          {
            label: 'Municípios cobertos',
            data: coverageData.municipalities,
            borderColor: '#20A084',
            backgroundColor: 'rgba(32, 160, 132, 0.14)',
            borderWidth: 2.5,
            pointRadius: 4,
            tension: 0.35,
            fill: true,
            yAxisID: 'y'
          },
          {
            label: 'População coberta (M)',
            data: coverageData.population,
            borderColor: '#10b981',
            backgroundColor: 'rgba(16, 185, 129, 0.12)',
            borderWidth: 2.2,
            pointRadius: 4,
            tension: 0.35,
            fill: true,
            yAxisID: 'y1'
          },
          {
            label: 'Investimento (milhões R$)',
            data: coverageData.investment,
            borderColor: '#f97316',
            backgroundColor: 'rgba(249, 115, 22, 0.10)',
            borderWidth: 2.2,
            pointRadius: 4,
            tension: 0.35,
            fill: false,
            yAxisID: 'y2'
          }
        ]
      },
      options: {
        responsive: true,
        maintainAspectRatio: false,
        interaction: { intersect: false, mode: 'index' },
        plugins: {
          legend: {
            labels: {
              color: '#a0aab8',
              font: { size: 12 },
              usePointStyle: true,
              padding: 16
            }
          },
          tooltip: {
            backgroundColor: 'rgba(15, 36, 56, 0.95)',
            titleColor: '#e0e8f0',
            bodyColor: '#a0aab8',
            borderColor: '#20A084',
            borderWidth: 1,
            padding: 12
          }
        },
        scales: {
          x: {
            ticks: { color: '#a0aab8', maxTicksLimit: 6 },
            grid: { color: 'rgba(255,255,255,0.05)' }
          },
          y: {
            type: 'linear',
            display: true,
            position: 'left',
            ticks: { color: '#a0aab8', maxTicksLimit: 5 },
            grid: { color: 'rgba(255,255,255,0.05)' },
            title: { display: true, text: 'Municípios', color: '#a0aab8' }
          },
          y1: {
            type: 'linear',
            display: true,
            position: 'right',
            ticks: { color: '#a0aab8', maxTicksLimit: 5 },
            grid: { drawOnChartArea: false },
            title: { display: true, text: 'População (M)', color: '#a0aab8' }
          },
          y2: {
            type: 'linear',
            display: true,
            position: 'right',
            ticks: { color: '#a0aab8', maxTicksLimit: 5 },
            grid: { drawOnChartArea: false },
            title: { display: true, text: 'Investimento (R$)', color: '#a0aab8' }
          }
        }
      }
    });

    (canvas as any).chart = chart;
  };

  // Initialize other components
  const initializeKPIs = () => {
    // KPIs are rendered via JSX, no initialization needed
  };

  const initializeMap = () => {
    // Map interactions
    const stateBoxes = document.querySelectorAll('.state-box');
    const stateInfo = document.getElementById('stateInfo');
    
    stateBoxes.forEach((box) => {
      box.addEventListener('mouseenter', (e) => {
        const target = e.currentTarget as HTMLElement;
        const state = target.dataset.state;
        const impact = target.dataset.impact;
        const severity = target.dataset.severity;
        
        if (stateInfo && state && impact) {
          stateInfo.innerHTML = `
            <strong>${state}</strong><br>
            Impacto: +${impact}%<br>
            Severidade: ${severity === 'high' ? '🔴 Alta' : severity === 'medium' ? '🟡 Média' : '🟢 Baixa'}
          `;
          stateInfo.classList.add('active');
        }
      });

      box.addEventListener('mouseleave', () => {
        if (stateInfo) {
          stateInfo.classList.remove('active');
        }
      });
    });
  };

  const initializeTimeline = () => {
    // Timeline interactions are handled via JSX
  };

  const initializeProjections = () => {
    // Projections are rendered via JSX based on scenario state
  };

  const initializeChecklist = () => {
    // Checklist toggle functionality
    const headers = document.querySelectorAll('.checklist-header');
    headers.forEach((header) => {
      header.addEventListener('click', () => {
        const items = header.nextElementSibling as HTMLElement;
        if (items) {
          items.classList.toggle('collapsed');
          const toggle = header.querySelector('.checklist-toggle');
          if (toggle) {
            toggle.classList.toggle('collapsed');
          }
        }
      });
    });
  };

  const initializeSalesBox = () => {
    // Sales box interactions
  };

  if (!isChartLoaded) {
    return (
      <div style={{ 
        display: 'flex', 
        justifyContent: 'center', 
        alignItems: 'center', 
        minHeight: '400px',
        color: '#e0e8f0',
        fontSize: '16px'
      }}>
        Carregando visualizações 5G...
      </div>
    );
  }

  // Data structures
  const kpis = [
    { icon: '🌐', label: 'Cobertura', value: '900', unit: 'municípios', trend: '+50%', tooltip: 'Adicionamos 300 cidades à cobertura 5G nos últimos 12 meses.' },
    { icon: '💰', label: 'Investimento', value: 'R$ 2.4B', unit: 'YTD', trend: '+500M', tooltip: 'Investimento total em infraestrutura 5G este ano.' },
    { icon: '📈', label: 'Demanda', value: '+185%', unit: 'picos', trend: 'vs. média', tooltip: 'Aumento esperado de demanda de materiais em regiões ativas.' },
    { icon: '🎯', label: 'Ações', value: '8', unit: 'pendentes', trend: '1 urgente', tooltip: 'Tarefas pendentes de conclusão. 1 item crítico requer atenção.' }
  ];

  const mockMilestones = [
    { date: "2025-02-10", type: "coverage", description: "Novo rollout - Sudeste", region: "Sudeste", demand: 7, materials: ["RF Kit", "Switch"], impact: "high" },
    { date: "2025-03-22", type: "upgrade", description: "Upgrade Salvador Fase 2 (+150 kits RF)", region: "Nordeste", demand: 4, materials: ["RF Kit", "Conn"], impact: "med" },
    { date: "2025-05-08", type: "coverage", description: "Cobertura em 25 cidades", region: "Norte", demand: 2, materials: ["Antena", "Fibra"], impact: "low" },
    { date: "2025-06-03", type: "license", description: "Novas licenças 700MHz ANATEL", region: "Sul", demand: 5, materials: ["Licença", "RF Kit"], impact: "med" },
    { date: "2025-09-15", type: "upgrade", description: "Upgrade RF BRASIL", region: "Centro-Oeste", demand: 3, materials: ["RF Kit"], impact: "med" }
  ];

  const regionDemand = [
    { region: "Sudeste", demand: "Alto", level: "high", value: 9 },
    { region: "Nordeste", demand: "Médio", level: "med", value: 5 },
    { region: "Norte", demand: "Baixo", level: "low", value: 2 },
    { region: "Sul", demand: "Médio", level: "med", value: 6 },
    { region: "Centro-Oeste", demand: "Alto", level: "high", value: 8 }
  ];

  const projections = {
    base: [
      { period: "30 dias", volume: 900, coverage: 918, demandUplift: "+5%", desc: "Expansão moderada, estoques OK!" },
      { period: "60 dias", volume: 1150, coverage: 980, demandUplift: "+7%", desc: "Nova janela de upgrades em Salvador." },
      { period: "90 dias", volume: 1380, coverage: 1030, demandUplift: "+9%", desc: "Chave para antecipar compras de RF kits." }
    ],
    adverse: [
      { period: "30 dias", volume: 750, coverage: 900, demandUplift: "+3%", desc: "Expansão lenta por emissão ANATEL." },
      { period: "60 dias", volume: 900, coverage: 950, demandUplift: "+5%", desc: "Recomenda revisão estratégica." },
      { period: "90 dias", volume: 1020, coverage: 980, demandUplift: "+6%", desc: "Estoques apertados - rever logística." }
    ],
    optimistic: [
      { period: "30 dias", volume: 1100, coverage: 925, demandUplift: "+7%", desc: "Avanço acelerado, liberar caixa p/ compras." },
      { period: "60 dias", volume: 1300, coverage: 990, demandUplift: "+10%", desc: "Nova expansão - Sudeste/Sul." },
      { period: "90 dias", volume: 1600, coverage: 1050, demandUplift: "+14%", desc: "Otimizar giro de estoque para RF kits." }
    ]
  };

  const actions = [
    { title: "Financeiro: Contratar hedge importação RF", owner: "Financeiro", due: "2025-12-06", type: "finance" },
    { title: "Procurement: Verificar estoque switch", owner: "Procurement", due: "2025-11-26", type: "procurement" },
    { title: "Sales: Upsell IoT em regiões novas", owner: "Sales", due: "2025-12-10", type: "sales" },
    { title: "Operações: Planejar manutenção torre", owner: "Operations", due: "2025-11-20", type: "operations" },
    { title: "Procurement: Antecipar compra fibras", owner: "Procurement", due: "2025-12-05", type: "procurement" },
    { title: "Operations: Revisar cronograma centro-oeste", owner: "Operations", due: "2025-12-15", type: "operations" }
  ];

  const states = [
    { abbr: 'BA', name: 'Bahia', impact: 150, severity: 'high', x: 280, y: 350 },
    { abbr: 'AM', name: 'Amazonas', impact: 120, severity: 'high', x: 180, y: 150 },
    { abbr: 'PE', name: 'Pernambuco', impact: 90, severity: 'medium', x: 320, y: 320 },
    { abbr: 'DF', name: 'Distrito Federal', impact: 110, severity: 'medium', x: 260, y: 280 },
    { abbr: 'SP', name: 'São Paulo', impact: 45, severity: 'low', x: 300, y: 400 },
    { abbr: 'RJ', name: 'Rio de Janeiro', impact: 35, severity: 'low', x: 330, y: 390 },
    { abbr: 'MG', name: 'Minas Gerais', impact: 60, severity: 'low', x: 300, y: 350 }
  ];

  const events = [
    { date: '20/10', title: 'Salvador Fase 2', region: 'Northeast', impact: 150, severity: 'high', materials: '500 RF Conectores, 2km Fibra, 120 PSUs', revenue: 450 },
    { date: '15/10', title: 'Manaus Fase 1', region: 'North', impact: 120, severity: 'high', materials: '300 RF Conectores, 1.5km Fibra', revenue: 320 },
    { date: '31/10', title: 'Recife Upgrade', region: 'Northeast', impact: 90, severity: 'medium', materials: '250 RF Conectores, 1km Fibra', revenue: 280 },
    { date: '22/11', title: 'Brasília Expansão', region: 'Central', impact: 110, severity: 'medium', materials: '400 RF Conectores, 1.8km Fibra', revenue: 380 },
    { date: '05/11', title: 'Leilão Licenças', region: 'Multiple', impact: 85, severity: 'medium', materials: 'Diversos', revenue: 250 }
  ];

  const checklist = [
    {
      owner: '📦 Procurement',
      tasks: [
        { status: '✅', title: 'Garantir 500 RF Conectores', due: '15/11', info: '2 dias' },
        { status: '⏳', title: 'Pedir Cabo Fibra Óptica (2km)', due: '20/11', info: '7 dias' },
        { status: '🔴', title: 'URGENTE: PSUs (120 unidades)', due: 'HOJE', info: 'ATRASADO' }
      ]
    },
    {
      owner: '⚙️ Operations',
      tasks: [
        { status: '✅', title: 'Agendar levantamentos (Salvador)', due: '18/11', info: '5 dias' },
        { status: '⏳', title: 'Coordenar com times regionais', due: '22/11', info: '9 dias' }
      ]
    },
    {
      owner: '📢 Sales',
      tasks: [
        { status: '📌', title: 'Identificar oportunidades (Salvador)', due: '15/11', info: '2 dias' },
        { status: '📌', title: 'Preparar apresentação cliente', due: '18/11', info: '5 dias' },
        { status: '📌', title: 'Agendar chamadas executivas', due: '20/11', info: '7 dias' }
      ]
    }
  ];

  return (
    <div ref={containerRef} className="fiveg-features-container">
      <Script
        src="https://cdn.jsdelivr.net/npm/chart.js@4.4.0/dist/chart.umd.min.js"
        strategy="afterInteractive"
        onLoad={() => setIsChartLoaded(true)}
        onError={() => console.error('Failed to load Chart.js')}
      />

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
          --space-8: 8px;
          --space-12: 12px;
          --space-16: 16px;
          --space-24: 24px;
          --space-32: 32px;
          --radius-base: 8px;
          --radius-lg: 12px;
        }

        .fiveg-features-container {
          width: 100%;
          max-width: 100%;
          margin: 0;
          padding: var(--space-24);
          background: transparent;
          color: var(--color-text);
          min-height: auto;
        }

        .fiveg-header {
          margin-bottom: var(--space-32);
          border-bottom: 1px solid var(--color-border);
          padding-bottom: var(--space-24);
        }

        .fiveg-header h1 {
          margin: 0 0 var(--space-8) 0;
          font-size: 36px;
          font-weight: 700;
          color: var(--color-text);
          letter-spacing: -0.5px;
        }

        .fiveg-header p {
          margin: 0;
          color: var(--color-text-secondary);
          font-size: 17px;
          line-height: 1.6;
        }

        .card {
          background: var(--color-surface);
          border: 1px solid var(--color-border);
          border-radius: var(--radius-lg);
          padding: var(--space-24);
          margin-bottom: var(--space-24);
          transition: all 0.3s;
        }

        .card:hover {
          border-color: var(--color-primary);
          box-shadow: 0 8px 24px rgba(32, 160, 132, 0.15);
        }

        .card-header {
          display: flex;
          align-items: center;
          gap: var(--space-12);
          margin-bottom: var(--space-16);
          padding-bottom: var(--space-12);
          border-bottom: 1px solid var(--color-border);
        }

        .card-icon {
          width: 32px;
          height: 32px;
          background: var(--color-secondary);
          border-radius: 8px;
          display: flex;
          align-items: center;
          justify-content: center;
          font-size: 18px;
        }

        .card-title {
          font-size: 22px;
          font-weight: 700;
          margin: 0;
          flex: 1;
          letter-spacing: -0.3px;
        }

        .card-subtitle {
          font-size: 15px;
          color: var(--color-text-secondary);
          margin: 0;
          line-height: 1.5;
        }

        .tabs {
          display: flex;
          gap: var(--space-8);
          margin-bottom: var(--space-24);
          flex-wrap: wrap;
          border-bottom: 1px solid var(--color-border);
          padding-bottom: var(--space-8);
        }

        .tab {
          padding: var(--space-14) var(--space-24);
          background: transparent;
          border: 1px solid transparent;
          color: var(--color-text-secondary);
          border-radius: var(--radius-base);
          cursor: pointer;
          font-size: 16px;
          font-weight: 600;
          transition: all 0.3s;
          letter-spacing: 0.2px;
        }

        .tab:hover {
          background: var(--color-surface-alt);
          color: var(--color-text);
        }

        .tab.active {
          background: var(--color-primary);
          color: white;
          border-color: var(--color-primary);
        }

        .tab-content {
          display: none;
        }

        .tab-content.active {
          display: block;
        }

        .kpi-grid {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(250px, 1fr));
          gap: var(--space-20);
          margin-bottom: var(--space-32);
        }

        .kpi-card {
          background: linear-gradient(135deg, rgba(32, 160, 132, 0.1) 0%, rgba(16, 185, 129, 0.05) 100%);
          border: 1px solid var(--color-border);
          border-radius: var(--radius-lg);
          padding: var(--space-24);
          transition: all 0.3s;
          cursor: pointer;
          position: relative;
        }

        .kpi-card:hover {
          border-color: var(--color-primary);
          box-shadow: 0 8px 24px rgba(32, 160, 132, 0.2);
          transform: translateY(-4px);
        }

        .kpi-icon {
          font-size: 32px;
          margin-bottom: var(--space-12);
        }

        .kpi-label {
          font-size: 14px;
          color: var(--color-text-secondary);
          text-transform: uppercase;
          letter-spacing: 0.8px;
          margin-bottom: var(--space-10);
          font-weight: 700;
        }

        .kpi-value {
          font-size: 42px;
          font-weight: 700;
          color: var(--color-primary);
          margin-bottom: var(--space-10);
          font-family: 'Monaco', 'Courier New', monospace;
          line-height: 1.2;
          text-shadow: 0 0 20px rgba(32, 160, 132, 0.3);
        }

        .kpi-trend {
          font-size: 15px;
          color: var(--color-success);
          font-weight: 700;
          letter-spacing: 0.3px;
        }

        .kpi-trend.warning {
          color: var(--color-warning);
        }

        .kpi-trend.critical {
          color: var(--color-error);
        }

        .chart-wrapper {
          position: relative;
          height: 350px;
          margin-top: var(--space-16);
        }

        .milestone-list {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
          gap: var(--space-16);
        }

        .milestone-event {
          background: var(--color-surface-alt);
          border-left: 5px solid var(--color-primary);
          border-radius: var(--radius-base);
          padding: var(--space-20);
          transition: all 0.3s;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        }

        .milestone-event:hover {
          border-left-color: var(--color-primary);
          box-shadow: 0 4px 12px rgba(32, 160, 132, 0.2);
        }

        .milestone-event.high {
          border-left-color: var(--color-error);
        }

        .milestone-event.med {
          border-left-color: var(--color-warning);
        }

        .milestone-event.low {
          border-left-color: var(--color-success);
        }

        .map-container {
          position: relative;
          width: 100%;
          min-height: 500px;
          background: linear-gradient(135deg, rgba(15, 36, 56, 0.8) 0%, rgba(26, 58, 82, 0.6) 100%);
          border-radius: var(--radius-lg);
          overflow: visible;
          border: 2px solid var(--color-border);
          margin-bottom: var(--space-24);
          padding: var(--space-24);
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(120px, 1fr));
          gap: var(--space-20);
          align-items: start;
          justify-items: center;
        }

        .state-box {
          position: relative;
          display: flex;
          flex-direction: column;
          align-items: center;
          justify-content: center;
          font-weight: 700;
          font-size: 16px;
          border-radius: var(--radius-base);
          cursor: pointer;
          transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
          border: 3px solid transparent;
          width: 100px;
          height: 100px;
          padding: var(--space-8);
          text-align: center;
        }

        .state-box:hover {
          transform: scale(1.1) translateY(-4px);
          z-index: 10;
          filter: drop-shadow(0 8px 24px rgba(32, 160, 132, 0.5));
          box-shadow: 0 8px 32px rgba(0, 0, 0, 0.4);
        }

        .state-box .state-code {
          font-size: 20px;
          font-weight: 800;
          margin-bottom: var(--space-4);
          text-shadow: 0 2px 8px rgba(0, 0, 0, 0.5);
        }

        .state-box .state-impact {
          font-size: 12px;
          font-weight: 600;
          opacity: 0.9;
          text-shadow: 0 1px 4px rgba(0, 0, 0, 0.5);
        }

        .state-high {
          background: linear-gradient(135deg, rgba(239, 68, 68, 0.4) 0%, rgba(239, 68, 68, 0.2) 100%);
          border-color: #ef4444;
          color: #ffffff;
          box-shadow: 0 4px 16px rgba(239, 68, 68, 0.3);
        }

        .state-high:hover {
          background: linear-gradient(135deg, rgba(239, 68, 68, 0.6) 0%, rgba(239, 68, 68, 0.4) 100%);
          border-color: #ff4444;
          box-shadow: 0 8px 32px rgba(239, 68, 68, 0.5);
        }

        .state-medium {
          background: linear-gradient(135deg, rgba(251, 191, 36, 0.4) 0%, rgba(251, 191, 36, 0.2) 100%);
          border-color: #fbbf24;
          color: #ffffff;
          box-shadow: 0 4px 16px rgba(251, 191, 36, 0.3);
        }

        .state-medium:hover {
          background: linear-gradient(135deg, rgba(251, 191, 36, 0.6) 0%, rgba(251, 191, 36, 0.4) 100%);
          border-color: #fcd34d;
          box-shadow: 0 8px 32px rgba(251, 191, 36, 0.5);
        }

        .state-low {
          background: linear-gradient(135deg, rgba(34, 197, 94, 0.4) 0%, rgba(34, 197, 94, 0.2) 100%);
          border-color: #22c55e;
          color: #ffffff;
          box-shadow: 0 4px 16px rgba(34, 197, 94, 0.3);
        }

        .state-low:hover {
          background: linear-gradient(135deg, rgba(34, 197, 94, 0.6) 0%, rgba(34, 197, 94, 0.4) 100%);
          border-color: #4ade80;
          box-shadow: 0 8px 32px rgba(34, 197, 94, 0.5);
        }

        .state-info {
          position: fixed;
          bottom: 40px;
          left: 50%;
          transform: translateX(-50%) translateY(20px);
          background: rgba(15, 36, 56, 0.98);
          color: var(--color-text);
          padding: var(--space-16) var(--space-20);
          border-radius: var(--radius-lg);
          font-size: 15px;
          border: 2px solid var(--color-primary);
          opacity: 0;
          transition: all 0.3s cubic-bezier(0.4, 0, 0.2, 1);
          pointer-events: none;
          max-width: 350px;
          box-shadow: 0 12px 40px rgba(0, 0, 0, 0.5);
          z-index: 1000;
          backdrop-filter: blur(10px);
        }

        .state-info.active {
          opacity: 1;
          transform: translateX(-50%) translateY(0);
        }

        .state-info strong {
          font-size: 18px;
          color: var(--color-primary);
          display: block;
          margin-bottom: var(--space-8);
        }

        .region-markers {
          display: flex;
          gap: var(--space-16);
          flex-wrap: wrap;
          margin-top: var(--space-24);
          justify-content: center;
          padding: var(--space-16);
          background: var(--color-surface-alt);
          border-radius: var(--radius-lg);
          border: 1px solid var(--color-border);
        }

        .region-marker {
          padding: var(--space-10) var(--space-16);
          border-radius: var(--radius-base);
          display: inline-flex;
          align-items: center;
          gap: var(--space-8);
          color: #fff;
          font-weight: 700;
          font-size: 15px;
          box-shadow: 0 4px 12px rgba(0, 0, 0, 0.3);
          transition: all 0.3s;
        }

        .region-marker:hover {
          transform: translateY(-2px);
          box-shadow: 0 6px 20px rgba(0, 0, 0, 0.4);
        }

        .region-marker.low {
          background: var(--color-success);
        }

        .region-marker.med {
          background: var(--color-warning);
        }

        .region-marker.high {
          background: var(--color-error);
        }

        .scenario-slider {
          display: flex;
          gap: var(--space-12);
          margin-bottom: var(--space-24);
          flex-wrap: wrap;
        }

        .scenario-btn {
          background: var(--color-surface-alt);
          color: var(--color-primary);
          border: 1px solid var(--color-primary);
          border-radius: var(--radius-base);
          padding: var(--space-12) var(--space-20);
          cursor: pointer;
          font-size: 15px;
          font-weight: 600;
          transition: all 0.2s;
        }

        .scenario-btn:hover {
          background: var(--color-primary);
          color: white;
        }

        .scenario-btn.active {
          background: var(--color-primary);
          color: white;
        }

        .projection-cards {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
          gap: var(--space-16);
        }

        .projection-card {
          background: linear-gradient(135deg, var(--color-surface-alt) 0%, rgba(32, 160, 132, 0.05) 100%);
          border: 2px solid var(--color-border);
          border-radius: var(--radius-lg);
          padding: var(--space-20);
          transition: all 0.3s;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        }

        .projection-card:hover {
          border-color: var(--color-primary);
          box-shadow: 0 4px 12px rgba(32, 160, 132, 0.2);
        }

        .action-list {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(280px, 1fr));
          gap: var(--space-16);
        }

        .action-card {
          background: var(--color-surface-alt);
          border-left: 5px solid var(--color-success);
          border-radius: var(--radius-base);
          padding: var(--space-20);
          transition: all 0.3s;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        }

        .action-card:hover {
          border-left-color: var(--color-primary);
          box-shadow: 0 4px 12px rgba(32, 160, 132, 0.2);
        }

        .action-card.procurement {
          border-left-color: var(--color-warning);
        }

        .action-card.sales {
          border-left-color: var(--color-primary);
        }

        .action-card.operations {
          border-left-color: var(--color-success);
        }

        .timeline-container {
          display: flex;
          gap: var(--space-16);
          overflow-x: auto;
          padding-bottom: var(--space-16);
          scroll-behavior: smooth;
        }

        .event-card {
          flex: 0 0 300px;
          background: linear-gradient(135deg, var(--color-surface-alt) 0%, rgba(32, 160, 132, 0.05) 100%);
          border: 2px solid var(--color-border);
          border-radius: var(--radius-lg);
          padding: var(--space-20);
          cursor: pointer;
          transition: all 0.3s;
          box-shadow: 0 2px 8px rgba(0, 0, 0, 0.2);
        }

        .event-card:hover {
          border-color: var(--color-primary);
          transform: translateY(-4px);
          box-shadow: 0 8px 24px rgba(32, 160, 132, 0.2);
        }

        .event-card.high {
          border-color: rgba(239, 68, 68, 0.3);
        }

        .event-card.medium {
          border-color: rgba(251, 191, 36, 0.3);
        }

        .event-date {
          font-size: 12px;
          color: var(--color-primary);
          font-weight: 700;
          margin-bottom: var(--space-8);
          text-transform: uppercase;
        }

        .event-title {
          font-size: 18px;
          font-weight: 700;
          color: var(--color-text);
          margin-bottom: var(--space-10);
          line-height: 1.4;
        }

        .event-region {
          font-size: 14px;
          color: var(--color-text-secondary);
          margin-bottom: var(--space-10);
          font-weight: 500;
        }

        .event-badge {
          display: inline-block;
          font-size: 12px;
          font-weight: 700;
          padding: var(--space-4) var(--space-8);
          border-radius: 4px;
          margin-bottom: var(--space-8);
        }

        .event-badge.high {
          background: rgba(239, 68, 68, 0.2);
          color: #fca5a5;
        }

        .event-badge.medium {
          background: rgba(251, 191, 36, 0.2);
          color: #fcd34d;
        }

        .checklist-groups {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(300px, 1fr));
          gap: var(--space-16);
        }

        .checklist-group {
          border: 1px solid var(--color-border);
          border-radius: var(--radius-base);
          overflow: hidden;
        }

        .checklist-header {
          background: var(--color-surface-alt);
          padding: var(--space-16);
          cursor: pointer;
          display: flex;
          align-items: center;
          justify-content: space-between;
          transition: all 0.3s;
        }

        .checklist-header:hover {
          background: rgba(32, 160, 132, 0.1);
        }

        .checklist-header-title {
          font-weight: 700;
          color: var(--color-text);
          display: flex;
          align-items: center;
          gap: var(--space-8);
        }

        .checklist-toggle {
          font-size: 18px;
          transition: transform 0.3s;
        }

        .checklist-toggle.collapsed {
          transform: rotate(-90deg);
        }

        .checklist-items {
          max-height: 500px;
          overflow: hidden;
          transition: max-height 0.3s;
        }

        .checklist-items.collapsed {
          max-height: 0;
        }

        .checklist-item {
          padding: var(--space-12) var(--space-16);
          border-top: 1px solid var(--color-border);
          display: flex;
          align-items: flex-start;
          gap: var(--space-12);
        }

        .checklist-status {
          font-size: 18px;
          flex: 0 0 24px;
        }

        .checklist-content {
          flex: 1;
        }

        .checklist-title {
          font-size: 14px;
          font-weight: 600;
          color: var(--color-text);
          margin-bottom: var(--space-4);
        }

        .checklist-info {
          font-size: 12px;
          color: var(--color-text-secondary);
        }

        .sales-box {
          background: linear-gradient(135deg, rgba(32, 160, 132, 0.12) 0%, rgba(16, 185, 129, 0.06) 100%);
          border: 2px solid var(--color-primary);
          border-radius: var(--radius-lg);
          padding: var(--space-24);
          margin-top: var(--space-24);
        }

        .sales-title {
          font-size: 20px;
          font-weight: 700;
          color: var(--color-text);
          margin-bottom: var(--space-12);
        }

        .sales-details {
          display: grid;
          grid-template-columns: repeat(auto-fit, minmax(200px, 1fr));
          gap: var(--space-16);
          margin-bottom: var(--space-16);
        }

        .sales-detail {
          background: rgba(255, 255, 255, 0.02);
          padding: var(--space-12);
          border-radius: var(--radius-base);
          border: 1px solid var(--color-border);
        }

        .sales-detail-label {
          font-size: 12px;
          color: var(--color-text-secondary);
          font-weight: 600;
          text-transform: uppercase;
          margin-bottom: var(--space-4);
        }

        .sales-detail-value {
          font-size: 18px;
          font-weight: 700;
          color: var(--color-success);
          font-family: 'Monaco', monospace;
        }

        .sales-actions {
          display: flex;
          gap: var(--space-12);
          flex-wrap: wrap;
          margin-top: var(--space-16);
        }

        .btn {
          padding: var(--space-12) var(--space-20);
          border: none;
          border-radius: var(--radius-base);
          font-weight: 600;
          font-size: 14px;
          cursor: pointer;
          transition: all 0.3s;
        }

        .btn-primary {
          background: var(--color-primary);
          color: white;
        }

        .btn-primary:hover {
          background: var(--color-primary-hover);
          transform: translateY(-2px);
          box-shadow: 0 4px 12px rgba(32, 160, 132, 0.3);
        }

        .btn-secondary {
          background: transparent;
          border: 1px solid var(--color-primary);
          color: var(--color-primary);
        }

        .btn-secondary:hover {
          background: var(--color-primary);
          color: white;
        }

        @media (max-width: 768px) {
          .fiveg-features-container {
            padding: var(--space-16);
          }

          .fiveg-header h1 {
            font-size: 28px;
          }

          .kpi-grid {
            grid-template-columns: 1fr;
          }

          .kpi-value {
            font-size: 36px;
          }

          .tabs {
            flex-direction: row;
            overflow-x: auto;
            flex-wrap: nowrap;
          }

          .tab {
            font-size: 14px;
            padding: var(--space-10) var(--space-16);
            white-space: nowrap;
          }

          .chart-wrapper {
            height: 300px;
          }

          .map-container {
            min-height: auto;
            grid-template-columns: repeat(auto-fit, minmax(100px, 1fr));
            gap: var(--space-12);
            padding: var(--space-16);
          }

          .state-box {
            width: 80px;
            height: 80px;
          }

          .state-box .state-code {
            font-size: 16px;
          }

          .state-box .state-impact {
            font-size: 10px;
          }

          .projection-cards {
            grid-template-columns: 1fr;
          }

          .action-list {
            grid-template-columns: 1fr;
          }

          .checklist-groups {
            grid-template-columns: 1fr;
          }

          .event-card {
            flex: 0 0 260px;
          }
        }
      `}</style>

      <div className="fiveg-header">
        <h1>📡 Features 5G - Expansão Brasil</h1>
        <p>Visualização executiva do rollout 5G: cobertura, milestones ANATEL, impacto em demanda/material, checklist prescritivo.</p>
      </div>

      {/* Tabs */}
      <div className="tabs">
        <div className={`tab ${activeTab === 'overview' ? 'active' : ''}`} onClick={() => setActiveTab('overview')}>
          📊 Overview
        </div>
        <div className={`tab ${activeTab === 'coverage' ? 'active' : ''}`} onClick={() => setActiveTab('coverage')}>
          🗺️ Cobertura & Expansão
        </div>
        <div className={`tab ${activeTab === 'regional' ? 'active' : ''}`} onClick={() => setActiveTab('regional')}>
          📍 Impacto Regional
        </div>
        <div className={`tab ${activeTab === 'timeline' ? 'active' : ''}`} onClick={() => setActiveTab('timeline')}>
          ⏰ Eventos & Timeline
        </div>
        <div className={`tab ${activeTab === 'projections' ? 'active' : ''}`} onClick={() => setActiveTab('projections')}>
          🔮 Projeções Futuras
        </div>
        <div className={`tab ${activeTab === 'actions' ? 'active' : ''}`} onClick={() => setActiveTab('actions')}>
          ✅ Ações Prescritivas
        </div>
        <div className={`tab ${activeTab === 'sales' ? 'active' : ''}`} onClick={() => setActiveTab('sales')}>
          💡 Oportunidades de Venda
        </div>
      </div>

      {/* Overview Tab */}
      <div className={`tab-content ${activeTab === 'overview' ? 'active' : ''}`} id="tab-overview">
        <div className="kpi-grid">
          {kpis.map((kpi, idx) => (
            <div key={idx} className="kpi-card" title={kpi.tooltip}>
              <div className="kpi-icon">{kpi.icon}</div>
              <div className="kpi-label">{kpi.label}</div>
              <div className="kpi-value">{kpi.value}</div>
              <div className="kpi-trend">{kpi.trend}</div>
              <div style={{ fontSize: '12px', color: 'var(--color-text-secondary)', marginTop: 'var(--space-8)' }}>
                {kpi.unit}
              </div>
            </div>
          ))}
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-icon">📡</div>
        <div>
              <h3 className="card-title">Sobre Features de 5G</h3>
              <p className="card-subtitle">A expansão da rede 5G no Brasil impacta diretamente a demanda de materiais</p>
            </div>
          </div>
          <p style={{ fontSize: '15px', lineHeight: '1.6', color: 'var(--color-text-secondary)' }}>
            Monitoramos cobertura, investimento e marcos de expansão da rede 5G através de dados da ANATEL. 
            A cada novo município coberto, observamos um aumento médio de 3.2% na demanda de torres e RF kits.
          </p>
        </div>
      </div>

      {/* Coverage Tab */}
      <div className={`tab-content ${activeTab === 'coverage' ? 'active' : ''}`} id="tab-coverage">
        <div className="card">
          <div className="card-header">
            <div className="card-icon">📈</div>
            <div>
              <h3 className="card-title">Cobertura x Investimento - Brasil 5G</h3>
              <p className="card-subtitle">Últimos 12 meses de expansão</p>
            </div>
          </div>
          <div className="chart-wrapper">
            <canvas id="coverageChart"></canvas>
          </div>
          <div style={{ marginTop: 'var(--space-16)', fontSize: '14px', color: 'var(--color-warning)' }}>
            💡 A cada novo município +3.2% demanda nas torres e RF kits.
          </div>
        </div>
      </div>

      {/* Regional Impact Tab */}
      <div className={`tab-content ${activeTab === 'regional' ? 'active' : ''}`} id="tab-regional">
        <div className="card">
          <div className="card-header">
            <div className="card-icon">🗺️</div>
            <div>
              <h3 className="card-title">Mapa Interativo - Impacto Regional & Demanda</h3>
              <p className="card-subtitle">Regiões com maior impacto na demanda de materiais</p>
            </div>
          </div>
          <div className="map-container" id="mapContainer">
            <div className="state-info" id="stateInfo"></div>
            {states.map((state, idx) => (
              <div
                key={idx}
                className={`state-box state-${state.severity}`}
                data-state={state.name}
                data-impact={state.impact}
                data-severity={state.severity}
              >
                <div className="state-code">{state.abbr}</div>
                <div className="state-impact">+{state.impact}%</div>
              </div>
            ))}
          </div>
          <div className="region-markers">
            <span className="region-marker low">🟢 Baixo</span>
            <span className="region-marker med">🟡 Médio</span>
            <span className="region-marker high">🔴 Alto</span>
          </div>
          <div style={{ marginTop: 'var(--space-24)', display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(220px, 1fr))', gap: 'var(--space-20)' }}>
            {regionDemand.map((region, idx) => (
              <div 
                key={idx} 
                style={{ 
                  background: 'linear-gradient(135deg, var(--color-surface-alt) 0%, rgba(32, 160, 132, 0.05) 100%)', 
                  padding: 'var(--space-20)', 
                  borderRadius: 'var(--radius-lg)', 
                  border: '2px solid var(--color-border)',
                  boxShadow: '0 4px 12px rgba(0, 0, 0, 0.2)',
                  transition: 'all 0.3s'
                }}
                onMouseEnter={(e) => {
                  e.currentTarget.style.transform = 'translateY(-4px)';
                  e.currentTarget.style.boxShadow = '0 8px 24px rgba(32, 160, 132, 0.3)';
                  e.currentTarget.style.borderColor = 'var(--color-primary)';
                }}
                onMouseLeave={(e) => {
                  e.currentTarget.style.transform = 'translateY(0)';
                  e.currentTarget.style.boxShadow = '0 4px 12px rgba(0, 0, 0, 0.2)';
                  e.currentTarget.style.borderColor = 'var(--color-border)';
                }}
              >
                <div style={{ fontSize: '18px', fontWeight: '700', marginBottom: 'var(--space-12)', color: 'var(--color-text)' }}>{region.region}</div>
                <div className={`region-marker ${region.level}`} style={{ display: 'inline-flex', marginTop: 'var(--space-8)' }}>
                  {region.demand} (+{region.value}%)
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Timeline Tab */}
      <div className={`tab-content ${activeTab === 'timeline' ? 'active' : ''}`} id="tab-timeline">
        <div className="card">
          <div className="card-header">
            <div className="card-icon">⏰</div>
            <div>
              <h3 className="card-title">Timeline - Milestones ANATEL</h3>
              <p className="card-subtitle">Eventos principais que impactam a demanda</p>
            </div>
          </div>
          <div className="milestone-list">
            {mockMilestones.map((milestone, idx) => (
              <div key={idx} className={`milestone-event ${milestone.impact}`}>
                <div style={{ fontSize: '14px', color: 'var(--color-primary)', marginBottom: 'var(--space-10)', fontWeight: '700' }}>
                  <strong>{milestone.date}</strong> <span style={{ color: 'var(--color-text-secondary)', fontWeight: '500' }}>({milestone.type})</span> - {milestone.region}
                </div>
                <div style={{ marginBottom: 'var(--space-12)', fontSize: '17px', fontWeight: '700', lineHeight: '1.4', color: 'var(--color-text)' }}>{milestone.description}</div>
                <div style={{ fontSize: '14px', color: 'var(--color-text-secondary)', lineHeight: '1.6' }}>
                  Impacto: <span className={`region-marker ${milestone.impact}`} style={{ marginLeft: 'var(--space-8)', marginRight: 'var(--space-8)' }}>{milestone.impact[0].toUpperCase() + milestone.impact.slice(1)}</span> | 
                  +{milestone.demand}% demanda | Materiais: <strong style={{ color: 'var(--color-text)' }}>{milestone.materials.join(', ')}</strong>
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-icon">📌</div>
            <div>
              <h3 className="card-title">Eventos 5G Recentes</h3>
              <p className="card-subtitle">Passe o mouse para detalhes completos</p>
            </div>
          </div>
          <div className="timeline-container">
            {events.map((event, idx) => (
              <div key={idx} className={`event-card ${event.severity}`}>
                <div className="event-date">{event.date}</div>
                <div className="event-title">{event.title}</div>
                <div className="event-region">{event.region}</div>
                <div className={`event-badge ${event.severity}`}>Impacto: +{event.impact}%</div>
                <div style={{ fontSize: '12px', color: 'var(--color-text-secondary)', marginBottom: 'var(--space-8)' }}>
                  {event.materials}
                </div>
                <div style={{ fontSize: '13px', color: 'var(--color-success)', fontWeight: '600' }}>
                  💰 R$ {event.revenue}K
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Projections Tab */}
      <div className={`tab-content ${activeTab === 'projections' ? 'active' : ''}`} id="tab-projections">
        <div className="card">
          <div className="card-header">
            <div className="card-icon">🔮</div>
            <div>
              <h3 className="card-title">Projeção Demandas 5G - Próximos 90 dias</h3>
              <p className="card-subtitle">Cenários de expansão e impacto esperado</p>
            </div>
          </div>
          <div className="scenario-slider">
            <button
              className={`scenario-btn ${scenario === 'base' ? 'active' : ''}`}
              onClick={() => setScenario('base')}
            >
              Base
            </button>
            <button
              className={`scenario-btn ${scenario === 'adverse' ? 'active' : ''}`}
              onClick={() => setScenario('adverse')}
            >
              Adverso
            </button>
            <button
              className={`scenario-btn ${scenario === 'optimistic' ? 'active' : ''}`}
              onClick={() => setScenario('optimistic')}
            >
              Otimista
            </button>
          </div>
          <div className="projection-cards">
            {projections[scenario as keyof typeof projections].map((proj, idx) => (
              <div key={idx} className="projection-card">
                <div style={{ fontSize: '15px', color: 'var(--color-primary)', fontWeight: '700', marginBottom: 'var(--space-16)', textTransform: 'uppercase', letterSpacing: '0.5px' }}>
                  {proj.period}
                </div>
                <div style={{ fontSize: '18px', color: 'var(--color-success)', marginBottom: 'var(--space-12)', fontWeight: '700', lineHeight: '1.4' }}>
                  Volume: <strong style={{ fontSize: '20px' }}>{proj.volume}</strong> | Cobertura: <strong style={{ fontSize: '20px' }}>{proj.coverage}</strong>
                </div>
                <div style={{ fontSize: '16px', color: 'var(--color-warning)', marginBottom: 'var(--space-12)', fontWeight: '700' }}>
                  Demanda Uplift: <strong style={{ fontSize: '18px' }}>{proj.demandUplift}</strong>
                </div>
                <div style={{ fontSize: '14px', color: 'var(--color-text-secondary)', marginTop: 'var(--space-12)', lineHeight: '1.6', paddingTop: 'var(--space-12)', borderTop: '1px solid var(--color-border)' }}>
                  {proj.desc}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Actions Tab */}
      <div className={`tab-content ${activeTab === 'actions' ? 'active' : ''}`} id="tab-actions">
        <div className="card">
          <div className="card-header">
            <div className="card-icon">✅</div>
            <div>
              <h3 className="card-title">Ações Prescritivas</h3>
              <p className="card-subtitle">Tarefas organizadas por departamento</p>
            </div>
          </div>
          <div className="checklist-groups">
            {checklist.map((group, groupIdx) => (
              <div key={groupIdx} className="checklist-group">
                <div className="checklist-header">
                  <div className="checklist-header-title">
                    {group.owner}
                  </div>
                  <div className="checklist-toggle">▼</div>
                </div>
                <div className="checklist-items">
                  {group.tasks.map((task, taskIdx) => (
                    <div key={taskIdx} className="checklist-item">
                      <div className="checklist-status">{task.status}</div>
                      <div className="checklist-content">
                        <div className="checklist-title">{task.title}</div>
                        <div className="checklist-info">📅 {task.due} ({task.info})</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </div>

        <div className="card">
          <div className="card-header">
            <div className="card-icon">📋</div>
            <div>
              <h3 className="card-title">Ações por Tipo</h3>
              <p className="card-subtitle">Lista completa de ações pendentes</p>
            </div>
          </div>
          <div className="action-list">
            {actions.map((action, idx) => (
              <div key={idx} className={`action-card ${action.type}`}>
                <div style={{ fontSize: '17px', color: 'var(--color-primary)', fontWeight: '700', marginBottom: 'var(--space-12)', lineHeight: '1.4' }}>
                  {action.title}
                </div>
                <div style={{ fontSize: '14px', color: 'var(--color-text-secondary)', marginBottom: 'var(--space-8)', fontWeight: '500' }}>
                  Owner: <strong style={{ color: 'var(--color-text)' }}>{action.owner}</strong>
                </div>
                <div style={{ fontSize: '15px', color: 'var(--color-warning)', fontWeight: '700' }}>
                  📅 {action.due}
                </div>
              </div>
            ))}
          </div>
        </div>
      </div>

      {/* Sales Tab */}
      <div className={`tab-content ${activeTab === 'sales' ? 'active' : ''}`} id="tab-sales">
        <div className="sales-box">
          <h2 className="sales-title">💡 Oportunidade de Venda: Salvador 5G</h2>
          <p style={{ fontSize: '14px', color: 'var(--color-text-secondary)', marginBottom: 'var(--space-16)' }}>
            A expansão da cobertura 5G em Salvador criou uma oportunidade imediata de demanda de materiais.
          </p>
          <div className="sales-details">
            <div className="sales-detail">
              <div className="sales-detail-label">📍 Região</div>
              <div className="sales-detail-value">Salvador, BA</div>
            </div>
            <div className="sales-detail">
              <div className="sales-detail-label">📅 Evento</div>
              <div className="sales-detail-value">Fase 2 (20/10)</div>
            </div>
            <div className="sales-detail">
              <div className="sales-detail-label">💰 Oportunidade</div>
              <div className="sales-detail-value">R$ 450K</div>
            </div>
            <div className="sales-detail">
              <div className="sales-detail-label">⏰ Prazo</div>
              <div className="sales-detail-value">até 30/11</div>
            </div>
          </div>
          <div style={{ background: 'rgba(0,0,0,0.2)', borderRadius: 'var(--radius-base)', padding: 'var(--space-16)', marginTop: 'var(--space-16)' }}>
            <div style={{ fontSize: '13px', color: 'var(--color-text-secondary)', marginBottom: 'var(--space-12)', fontWeight: '600', textTransform: 'uppercase' }}>
              Materiais Necessários
            </div>
            <div style={{ display: 'grid', gridTemplateColumns: 'repeat(auto-fit, minmax(150px, 1fr))', gap: 'var(--space-12)' }}>
              <div>
                <div style={{ fontSize: '18px', color: 'var(--color-warning)', fontWeight: '700' }}>500 un.</div>
                <div style={{ color: 'var(--color-text-secondary)', fontSize: '12px' }}>Conectores RF</div>
              </div>
              <div>
                <div style={{ fontSize: '18px', color: 'var(--color-warning)', fontWeight: '700' }}>2 km</div>
                <div style={{ color: 'var(--color-text-secondary)', fontSize: '12px' }}>Cabos Fibra Óptica</div>
              </div>
              <div>
                <div style={{ fontSize: '18px', color: 'var(--color-warning)', fontWeight: '700' }}>120 un.</div>
                <div style={{ color: 'var(--color-text-secondary)', fontSize: '12px' }}>Fontes de Energia</div>
              </div>
            </div>
          </div>
          <div className="sales-actions">
            <button className="btn btn-primary" onClick={() => alert('Agendar chamada com cliente...')}>
              📞 Agendar Chamada
            </button>
            <button className="btn btn-secondary" onClick={() => alert('Enviar proposta...')}>
              📧 Enviar Proposta
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}

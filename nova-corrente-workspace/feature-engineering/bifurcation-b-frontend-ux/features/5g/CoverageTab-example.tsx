// app/features/5g/components/CoverageTab.tsx - EXAMPLE TAB COMPONENT
'use client';

import React, { useEffect, useRef, useState, useCallback, useMemo } from 'react';
import { kpis, regionDemand, projections } from '../data';

interface CoverageTabProps {
  isChartReady: boolean;
}

export default function CoverageTab({ isChartReady }: CoverageTabProps) {
  const containerRef = useRef(null);
  const [isInitialized, setIsInitialized] = useState(false);
  const initRef = useRef(false);

  // Memoize chart config to avoid recalculation
  const coverageChartConfig = useMemo(
    () => ({
      type: 'line',
      data: {
        labels: ['Jan', 'Fev', 'Mar', 'Abr', 'Mai', 'Jun', 'Jul', 'Ago', 'Set', 'Out', 'Nov', 'Dez'],
        datasets: [
          {
            label: 'Municípios cobertos',
            data: [600, 630, 670, 700, 740, 760, 790, 810, 830, 870, 880, 900],
            borderColor: '#20A084',
            backgroundColor: 'rgba(32, 160, 132, 0.14)',
            borderWidth: 2.5,
            pointRadius: 4,
            tension: 0.35,
            fill: true,
            yAxisID: 'y',
          },
          {
            label: 'População coberta (M)',
            data: [45, 48, 51, 53, 55, 56, 57, 59, 60, 63, 65, 67],
            borderColor: '#10b981',
            backgroundColor: 'rgba(16, 185, 129, 0.12)',
            borderWidth: 2.2,
            pointRadius: 4,
            tension: 0.35,
            fill: true,
            yAxisID: 'y1',
          },
          {
            label: 'Investimento (milhões R$)',
            data: [110, 105, 140, 135, 130, 150, 160, 165, 170, 182, 181, 187],
            borderColor: '#f97316',
            backgroundColor: 'rgba(249, 115, 22, 0.10)',
            borderWidth: 2.2,
            pointRadius: 4,
            tension: 0.35,
            fill: false,
            yAxisID: 'y2',
          },
        ],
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
              padding: 16,
            },
          },
          tooltip: {
            backgroundColor: 'rgba(15, 36, 56, 0.98)',
            titleColor: '#f0f4f8',
            bodyColor: '#cbd5e1',
            borderColor: '#20A084',
            borderWidth: 2,
            padding: 16,
            titleFont: { size: 16, weight: 'bold' },
            bodyFont: { size: 14 },
          },
        },
        scales: {
          x: {
            ticks: { color: '#a0aab8', maxTicksLimit: 6 },
            grid: { color: 'rgba(255,255,255,0.05)' },
          },
          y: {
            type: 'linear',
            display: true,
            position: 'left',
            ticks: { color: '#a0aab8', maxTicksLimit: 5 },
            grid: { color: 'rgba(255,255,255,0.05)' },
            title: { display: true, text: 'Municípios', color: '#a0aab8' },
          },
          y1: {
            type: 'linear',
            display: true,
            position: 'right',
            ticks: { color: '#a0aab8', maxTicksLimit: 5 },
            grid: { drawOnChartArea: false },
            title: { display: true, text: 'População (M)', color: '#a0aab8' },
          },
          y2: {
            type: 'linear',
            display: true,
            position: 'right',
            ticks: { color: '#a0aab8', maxTicksLimit: 5 },
            grid: { drawOnChartArea: false },
            title: { display: true, text: 'Investimento (R$)', color: '#a0aab8' },
          },
        },
      },
    }),
    []
  );

  // Initialize chart only once when Chart.js is ready
  const initializeCoverageChart = useCallback(() => {
    const canvas = document.getElementById('coverageChart') as HTMLCanvasElement;
    if (!canvas) return;

    const ctx = canvas.getContext('2d');
    if (!ctx) return;

    // Destroy existing chart if it exists
    const existingChart = (canvas as any).chart;
    if (existingChart) {
      existingChart.destroy();
    }

    const Chart = (window as any).Chart;
    if (!Chart) return; // Wait for Chart.js

    try {
      const chart = new Chart(ctx, coverageChartConfig);
      (canvas as any).chart = chart;
      setIsInitialized(true);
    } catch (error) {
      console.error('Failed to initialize coverage chart:', error);
    }
  }, [coverageChartConfig]);

  // Effect to initialize when Chart.js is loaded
  useEffect(() => {
    if (!isChartReady || !containerRef.current || initRef.current) return;

    // Small delay to ensure Chart.js is ready
    const timer = setTimeout(() => {
      if (initRef.current) return;
      initRef.current = true;
      initializeCoverageChart();
    }, 50);

    return () => clearTimeout(timer);
  }, [isChartReady, initializeCoverageChart]);

  return (
    <div ref={containerRef} className="coverage-tab-container">
      <h2 className="text-2xl font-bold mb-6">📊 Análise de Cobertura 5G</h2>

      <div className="grid grid-cols-3 gap-4 mb-8">
        <KPICard title="Municípios" value={900} change="+50%" />
        <KPICard title="População Coberta" value="67M" change="+22%" />
        <KPICard title="Investimento" value="R$ 1.87B" change="+70%" />
      </div>

      {isChartReady ? (
        <div className="chart-container h-96 bg-gray-800 rounded-lg p-4">
          <canvas id="coverageChart" />
        </div>
      ) : (
        <div className="chart-placeholder h-96 bg-gray-700 rounded-lg flex items-center justify-center">
          <div className="animate-pulse">Carregando visualização...</div>
        </div>
      )}

      {/* Regional Demand */}
      <h3 className="text-xl font-bold mt-8 mb-4">🗺️ Demanda Regional</h3>
      <div className="chart-container h-80 bg-gray-800 rounded-lg p-4">
        <canvas id="regionalDemandChart" />
      </div>
    </div>
  );
}

function KPICard({ title, value, change }: { title: string; value: string; change: string }) {
  return (
    <div className="bg-gray-700 p-4 rounded-lg">
      <div className="text-gray-400 text-sm">{title}</div>
      <div className="text-2xl font-bold text-white mt-2">{value}</div>
      <div className="text-green-400 text-sm mt-2">{change}</div>
    </div>
  );
}

'use client';

import React, { useEffect, useRef, useState } from 'react';
import { weatherService, WeatherData, ClimateRisk } from '@/services/weatherService';

interface WeatherLayerProps {
  map: any; // Leaflet map instance
  towers: Array<{ lat: number; lng: number; id: string }>;
  enabled: boolean;
  metric: 'temperature' | 'precipitation' | 'wind' | 'humidity';
}

interface WeatherStation {
  lat: number;
  lng: number;
  data: WeatherData;
  risk: ClimateRisk;
}

export default function WeatherLayer({ map, towers, enabled, metric }: WeatherLayerProps) {
  const [weatherStations, setWeatherStations] = useState<WeatherStation[]>([]);
  const [loading, setLoading] = useState(false);
  const markersRef = useRef<{ [key: string]: any }>({});
  const layersRef = useRef<any[]>([]);

  // Load weather data for tower locations
  useEffect(() => {
    if (!enabled || !map || towers.length === 0) {
      clearLayers();
      return;
    }

    const loadWeatherData = async () => {
      setLoading(true);
      try {
        // Sample towers for weather stations (every 10th tower to avoid overload)
        const sampledTowers = towers.filter((_, index) => index % 10 === 0).slice(0, 50);
        
        const stations: WeatherStation[] = await Promise.all(
          sampledTowers.map(async (tower) => {
            try {
              const [weather, risk] = await Promise.all([
                weatherService.getRealtimeWeather(tower.lat, tower.lng),
                weatherService.getClimateRisks(tower.lat, tower.lng),
              ]);
              
              return {
                lat: tower.lat,
                lng: tower.lng,
                data: weather,
                risk,
              };
            } catch (error) {
              console.error(`Error loading weather for tower ${tower.id}:`, error);
              return null;
            }
          })
        );

        setWeatherStations(stations.filter((s): s is WeatherStation => s !== null));
      } catch (error) {
        console.error('Error loading weather data:', error);
      } finally {
        setLoading(false);
      }
    };

    loadWeatherData();
  }, [enabled, map, towers]);

  // Render weather indicators on map
  useEffect(() => {
    if (!enabled || !map || weatherStations.length === 0) {
      clearLayers();
      return;
    }

    const L = (window as any).L;
    if (!L) return;

    clearLayers();

    weatherStations.forEach((station) => {
      renderWeatherIndicator(L, map, station, metric);
    });

    return () => {
      clearLayers();
    };
  }, [enabled, map, weatherStations, metric]);

  const clearLayers = () => {
    layersRef.current.forEach((layer) => {
      if (map) map.removeLayer(layer);
    });
    layersRef.current = [];
    
    Object.values(markersRef.current).forEach((marker: any) => {
      if (map) map.removeLayer(marker);
    });
    markersRef.current = {};
  };

  const renderWeatherIndicator = (
    L: any,
    map: any,
    station: WeatherStation,
    metric: string
  ) => {
    const { data, risk } = station;

    // Color based on metric and severity
    let color = '#10b981'; // green (normal)
    let radius = 8;
    let opacity = 0.6;

    switch (metric) {
      case 'temperature':
        if (data.temperature > 35) {
          color = '#ef4444'; // red (extreme heat)
          opacity = 0.8;
        } else if (data.temperature > 30) {
          color = '#f97316'; // orange (hot)
          opacity = 0.7;
        } else if (data.temperature < 15) {
          color = '#3b82f6'; // blue (cold)
        }
        radius = Math.max(5, Math.min(15, (data.temperature / 40) * 15));
        break;

      case 'precipitation':
        if (data.precipitation > 50) {
          color = '#1e40af'; // dark blue (heavy rain)
          opacity = 0.9;
        } else if (data.precipitation > 20) {
          color = '#3b82f6'; // blue (moderate rain)
          opacity = 0.7;
        } else if (data.precipitation > 0) {
          color = '#60a5fa'; // light blue (light rain)
        }
        radius = Math.max(5, Math.min(20, (data.precipitation / 100) * 20));
        break;

      case 'wind':
        if (data.windSpeed > 50) {
          color = '#dc2626'; // dark red (strong wind)
          opacity = 0.9;
        } else if (data.windSpeed > 30) {
          color = '#f97316'; // orange (moderate wind)
          opacity = 0.7;
        }
        radius = Math.max(5, Math.min(15, (data.windSpeed / 60) * 15));
        break;

      case 'humidity':
        if (data.humidity > 80) {
          color = '#1e40af'; // dark blue (high humidity)
          opacity = 0.8;
        } else if (data.humidity > 60) {
          color = '#3b82f6'; // blue (moderate humidity)
        }
        radius = Math.max(5, Math.min(12, (data.humidity / 100) * 12));
        break;
    }

    // Add risk overlay
    if (risk.corrosion_risk === 'high' || risk.field_work_disruption === 'high') {
      const riskCircle = L.circle([station.lat, station.lng], {
        radius: radius * 2,
        color: '#ef4444',
        fillColor: '#ef4444',
        fillOpacity: 0.2,
        weight: 2,
        dashArray: '5, 5',
      });
      riskCircle.addTo(map);
      layersRef.current.push(riskCircle);
    }

    // Create weather marker
    const marker = L.circleMarker([station.lat, station.lng], {
      radius,
      fillColor: color,
      color: '#fff',
      weight: 2,
      opacity: 1,
      fillOpacity: opacity,
    });

    // Add popup with weather info
    const popupContent = `
      <div style="font-size: 12px; color: #0a192f; min-width: 150px;">
        <strong>Weather Station</strong><br>
        <div style="margin-top: 8px;">
          <div><strong>Temperature:</strong> ${data.temperature.toFixed(1)}°C</div>
          <div><strong>Precipitation:</strong> ${data.precipitation.toFixed(1)}mm</div>
          <div><strong>Humidity:</strong> ${data.humidity.toFixed(0)}%</div>
          <div><strong>Wind Speed:</strong> ${data.windSpeed.toFixed(1)} km/h</div>
        </div>
        ${risk.corrosion_risk !== 'low' || risk.field_work_disruption !== 'low' ? `
          <div style="margin-top: 8px; padding-top: 8px; border-top: 1px solid #e0e0e0;">
            <div style="color: ${risk.corrosion_risk === 'high' ? '#ef4444' : '#f97316'};">
              <strong>Corrosion Risk:</strong> ${risk.corrosion_risk.toUpperCase()}
            </div>
            <div style="color: ${risk.field_work_disruption === 'high' ? '#ef4444' : '#f97316'};">
              <strong>Field Work Risk:</strong> ${risk.field_work_disruption.toUpperCase()}
            </div>
          </div>
        ` : ''}
      </div>
    `;

    marker.bindPopup(popupContent);
    marker.addTo(map);
    markersRef.current[`${station.lat}-${station.lng}`] = marker;
    layersRef.current.push(marker);

    // Add weather icon from OpenWeatherMap if available
    if (data.icon) {
      const iconUrl = `https://openweathermap.org/img/wn/${data.icon}@2x.png`;
      const iconMarker = L.marker([station.lat, station.lng], {
        icon: L.icon({
          iconUrl,
          iconSize: [50, 50],
          iconAnchor: [25, 25],
        }),
        zIndexOffset: 1000,
      });
      iconMarker.bindPopup(popupContent);
      iconMarker.addTo(map);
      markersRef.current[`${station.lat}-${station.lng}-icon`] = iconMarker;
      layersRef.current.push(iconMarker);
    }

    // Add wind direction arrow if wind data available
    if (metric === 'wind' && data.windDirection !== undefined) {
      const arrow = L.marker([station.lat, station.lng], {
        icon: L.divIcon({
          className: 'wind-arrow',
          html: `<div style="transform: rotate(${data.windDirection}deg); font-size: 20px;">→</div>`,
          iconSize: [20, 20],
        }),
      });
      arrow.addTo(map);
      layersRef.current.push(arrow);
    }
  };

  if (!enabled) return null;

  return (
    <div className="absolute top-20 right-5 bg-brand-navy/90 backdrop-blur-xl border border-brand-cyan/40 rounded-lg p-3 text-xs z-[500] shadow-lg">
      {loading ? (
        <div className="flex items-center gap-2 text-brand-cyan">
          <div className="animate-spin rounded-full h-4 w-4 border-b-2 border-brand-cyan"></div>
          <span>Loading weather...</span>
        </div>
      ) : (
        <div className="text-brand-lightest-slate">
          <div className="font-semibold mb-2">Weather Layer: {metric}</div>
          <div className="text-brand-slate text-xs">
            {weatherStations.length} stations active
          </div>
        </div>
      )}
    </div>
  );
}


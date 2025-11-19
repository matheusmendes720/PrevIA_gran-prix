'use client';

import React, { useEffect, useRef, useState } from 'react';
import Script from 'next/script';
import dynamic from 'next/dynamic';

interface Tower {
  id: string;
  lat: number;
  lng: number;
  zone: string;
  zoneType: string;
  region: string;
  status: 'active' | 'maintenance' | 'inactive';
  height: number;
  lastMaintenance: string;
  nextMaintenance: string;
  operatorCount: number;
  signalStrength: number;
  uptime: number;
  priority: 'High' | 'Medium' | 'Low';
}

interface MaintenanceZone {
  name: string;
  center: [number, number];
  radius: number;
  towers: number;
  type: string;
}

export default function TowersPage() {
  const mapContainerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<any>(null);
  const markersRef = useRef<{ [key: string]: any }>({});
  const [isLeafletLoaded, setIsLeafletLoaded] = useState(false);
  const [isInitialized, setIsInitialized] = useState(false);
  const [searchTerm, setSearchTerm] = useState('');
  const [selectedTowerId, setSelectedTowerId] = useState<string | null>(null);
  const [filters, setFilters] = useState({
    active: true,
    maintenance: true,
    inactive: true,
    high: true,
    medium: true,
    low: true,
  });
  const [zoneFilters, setZoneFilters] = useState<{ [key: string]: boolean }>({});
  const [towers, setTowers] = useState<Tower[]>([]);
  const [filteredTowers, setFilteredTowers] = useState<Tower[]>([]);

  // Nova Corrente maintenance zones - CONSTRAINED to Southeast, South, Northeast, Central-West (NO North Region)
  const maintenanceZones: MaintenanceZone[] = [
    // SOUTHEAST (54% of network)
    { name: 'São Paulo Metro', center: [-23.5505, -46.6333], radius: 1.8, towers: 3123, type: 'metropolitan' },
    { name: 'São Paulo Interior', center: [-22.9056, -47.0608], radius: 1.2, towers: 830, type: 'tech' },
    { name: 'Santos Litoral', center: [-23.9608, -46.3334], radius: 0.9, towers: 553, type: 'logistics' },
    { name: 'Minas Gerais Centro', center: [-19.9167, -43.9345], radius: 1.6, towers: 1938, type: 'industrial' },
    { name: 'Minas Gerais Sul', center: [-21.2, -44.8], radius: 1.0, towers: 830, type: 'regional' },
    { name: 'Rio de Janeiro', center: [-22.9068, -43.1729], radius: 1.2, towers: 1523, type: 'metropolitan' },
    { name: 'Espírito Santo', center: [-20.3155, -40.3128], radius: 0.9, towers: 623, type: 'regional' },
    // SOUTH (29% of network)
    { name: 'São Paulo Sudoeste', center: [-24.5, -48.5], radius: 1.1, towers: 1038, type: 'metropolitan' },
    { name: 'Paraná', center: [-25.4290, -49.2671], radius: 1.3, towers: 1246, type: 'metropolitan' },
    { name: 'Santa Catarina', center: [-27.5969, -48.5494], radius: 1.2, towers: 1107, type: 'metropolitan' },
    { name: 'Rio Grande do Sul', center: [-30.0277, -51.2287], radius: 1.4, towers: 1176, type: 'metropolitan' },
    // NORTHEAST (11% of network)
    { name: 'Bahia', center: [-12.9714, -38.5014], radius: 1.1, towers: 1038, type: 'metropolitan' },
    { name: 'Pernambuco', center: [-8.0476, -34.8770], radius: 0.95, towers: 761, type: 'metropolitan' },
    { name: 'Ceará', center: [-3.7319, -38.5269], radius: 1.0, towers: 692, type: 'metropolitan' },
    // CENTRAL-WEST (6% of network)
    { name: 'Brasília DF', center: [-15.7942, -47.8822], radius: 0.8, towers: 623, type: 'institutional' },
    { name: 'Goiás', center: [-15.8267, -48.9385], radius: 0.7, towers: 415, type: 'regional' },
    { name: 'Mato Grosso do Sul', center: [-20.0, -55.5], radius: 0.8, towers: 484, type: 'regional' }
  ];

  // Color map for status - adapted to brand colors
  const statusColors = {
    active: '#10b981', // brand success
    maintenance: '#f97316', // brand warning
    inactive: '#8892b0' // brand-slate
  };

  // Gaussian random distribution helper
  const gaussianRandom = (mean = 0, stdev = 1) => {
    const u = 1 - Math.random();
    const v = Math.random();
    const z = Math.sqrt(-2.0 * Math.log(u)) * Math.cos(2.0 * Math.PI * v);
    return z * stdev + mean;
  };

  // Generate synthetic tower data with maintenance zone clustering
  const generateTowerData = (): Tower[] => {
    const towers: Tower[] = [];
    let id = 1;

    maintenanceZones.forEach(zone => {
      for (let i = 0; i < zone.towers; i++) {
        // Gaussian distribution around zone center
        const angle = Math.random() * 2 * Math.PI;
        const distance = Math.abs(gaussianRandom(0, zone.radius / 3));
        
        const lat = zone.center[0] + (distance * Math.cos(angle));
        const lng = zone.center[1] + (distance * Math.sin(angle));
        
        // Status distribution weighted toward maintenance
        const rand = Math.random();
        let status: 'active' | 'maintenance' | 'inactive';
        if (rand < 0.70) status = 'maintenance';
        else if (rand < 0.95) status = 'active';
        else status = 'inactive';

        towers.push({
          id: `NCA-${String(id).padStart(6, '0')}`,
          lat: parseFloat(lat.toFixed(5)),
          lng: parseFloat(lng.toFixed(5)),
          zone: zone.name,
          zoneType: zone.type,
          region: zone.name.split(' ')[0],
          status: status,
          height: 18 + Math.floor(Math.random() * 47),
          lastMaintenance: `${String(Math.floor(Math.random() * 12) + 1).padStart(2, '0')}/${String(Math.floor(Math.random() * 28) + 1).padStart(2, '0')}/2024`,
          nextMaintenance: `${String(Math.floor(Math.random() * 12) + 1).padStart(2, '0')}/${String(Math.floor(Math.random() * 28) + 1).padStart(2, '0')}/2025`,
          operatorCount: Math.floor(Math.random() * 5) + 2,
          signalStrength: Math.floor(Math.random() * 34) + 65,
          uptime: Math.round((Math.random() * 7.8 + 92) * 10) / 10,
          priority: ['High', 'Medium', 'Low'][Math.floor(Math.random() * 3)] as 'High' | 'Medium' | 'Low'
        });
        id++;
      }
    });

    return towers;
  };

  // Initialize zone filters
  useEffect(() => {
    const stateMap: { [key: string]: string } = {
      'São Paulo Metro': 'SP - São Paulo',
      'São Paulo Interior': 'SP - São Paulo',
      'Santos Litoral': 'SP - Santos',
      'Minas Gerais Centro': 'MG - Minas Gerais',
      'Minas Gerais Sul': 'MG - Minas Gerais',
      'Rio de Janeiro': 'RJ - Rio de Janeiro',
      'Espírito Santo': 'ES - Espírito Santo',
      'São Paulo Sudoeste': 'SP - São Paulo',
      'Paraná': 'PR - Paraná',
      'Santa Catarina': 'SC - Santa Catarina',
      'Rio Grande do Sul': 'RS - Rio Grande do Sul',
      'Bahia': 'BA - Bahia',
      'Pernambuco': 'PE - Pernambuco',
      'Ceará': 'CE - Ceará',
      'Brasília DF': 'DF - Brasília',
      'Goiás': 'GO - Goiás',
      'Mato Grosso do Sul': 'MS - Mato Grosso do Sul'
    };

    const initialZoneFilters: { [key: string]: boolean } = {};
    const uniqueStates = new Map<string, string>();
    
    maintenanceZones.forEach(zone => {
      const stateName = stateMap[zone.name] || zone.name;
      if (!uniqueStates.has(stateName)) {
        uniqueStates.set(stateName, zone.name);
      }
    });

    uniqueStates.forEach((zoneName) => {
      initialZoneFilters[zoneName] = true;
    });

    setZoneFilters(initialZoneFilters);
    setTowers(generateTowerData());
  }, []);

  // Initialize map when Leaflet is loaded
  useEffect(() => {
    if (!isLeafletLoaded || !mapContainerRef.current || isInitialized || typeof window === 'undefined') return;

    const L = (window as any).L;
    if (!L) return;

    // Initialize map
    const map = L.map(mapContainerRef.current).setView([-14.235, -51.925], 4);
    L.tileLayer('https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png', {
      attribution: '© OpenStreetMap contributors',
      maxZoom: 19
    }).addTo(map);

    mapRef.current = map;
    setIsInitialized(true);
  }, [isLeafletLoaded, isInitialized]);

  // Add markers to map
  const addMarkersToMap = (towersToShow: Tower[]) => {
    if (!mapRef.current || typeof window === 'undefined') return;
    const L = (window as any).L;
    if (!L) return;

    // Clear existing markers
    Object.values(markersRef.current).forEach((marker: any) => {
      mapRef.current.removeLayer(marker);
    });
    markersRef.current = {};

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
      marker.addTo(mapRef.current);
    });
  };

  // Show tower information
  const showTowerInfo = (tower: Tower) => {
    setSelectedTowerId(tower.id);
    
    // Highlight marker
    const marker = markersRef.current[tower.id];
    if (marker) {
      marker.setRadius(10);
      marker.setStyle({ weight: 3 });
      
      // Reset other markers
      Object.entries(markersRef.current).forEach(([id, m]: [string, any]) => {
        if (id !== tower.id) {
          m.setRadius(6);
          m.setStyle({ weight: 2 });
        }
      });
    }
  };

  // Filter towers
  useEffect(() => {
    const filtered = towers.filter(tower => {
      const statusMatch = filters[tower.status];
      const priorityMatch = filters[tower.priority.toLowerCase() as 'high' | 'medium' | 'low'];
      
      // Find zone match
      const stateMap: { [key: string]: string } = {
        'São Paulo Metro': 'SP - São Paulo',
        'São Paulo Interior': 'SP - São Paulo',
        'Santos Litoral': 'SP - Santos',
        'Minas Gerais Centro': 'MG - Minas Gerais',
        'Minas Gerais Sul': 'MG - Minas Gerais',
        'Rio de Janeiro': 'RJ - Rio de Janeiro',
        'Espírito Santo': 'ES - Espírito Santo',
        'São Paulo Sudoeste': 'SP - São Paulo',
        'Paraná': 'PR - Paraná',
        'Santa Catarina': 'SC - Santa Catarina',
        'Rio Grande do Sul': 'RS - Rio Grande do Sul',
        'Bahia': 'BA - Bahia',
        'Pernambuco': 'PE - Pernambuco',
        'Ceará': 'CE - Ceará',
        'Brasília DF': 'DF - Brasília',
        'Goiás': 'GO - Goiás',
        'Mato Grosso do Sul': 'MS - Mato Grosso do Sul'
      };
      
      const stateName = stateMap[tower.zone] || tower.zone;
      const zoneMatch = zoneFilters[stateName] ?? true;
      
      const searchMatch = tower.id.toLowerCase().includes(searchTerm.toLowerCase()) || 
                        tower.zone.toLowerCase().includes(searchTerm.toLowerCase());
      
      return statusMatch && priorityMatch && zoneMatch && searchMatch;
    });

    setFilteredTowers(filtered);
    
    if (isInitialized) {
      addMarkersToMap(filtered);
    }
  }, [towers, filters, zoneFilters, searchTerm, isInitialized]);

  const stats = {
    total: filteredTowers.length,
    active: filteredTowers.filter(t => t.status === 'active').length,
    maintenance: filteredTowers.filter(t => t.status === 'maintenance').length,
    inactive: filteredTowers.filter(t => t.status === 'inactive').length,
  };

  const selectedTower = towers.find(t => t.id === selectedTowerId);

  return (
    <>
      <Script
        src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"
        onLoad={() => setIsLeafletLoaded(true)}
      />
      <link
        rel="stylesheet"
        href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.css"
      />

      <div className="towers-container flex h-[calc(100vh-200px)]">
        {/* Sidebar */}
        <div className="towers-sidebar w-80 bg-brand-navy/75 backdrop-blur-xl border-r border-brand-cyan/40 overflow-y-auto p-5">
          <div className="mb-6">
            <h1 className="text-xl font-semibold mb-1 text-brand-cyan">🗼 Nova Corrente</h1>
            <p className="text-xs text-brand-slate">Tower Maintenance Network</p>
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

          {/* Search */}
          <input
            type="text"
            className="w-full px-3 py-2 mb-4 bg-brand-light-navy/50 border border-brand-cyan/20 rounded-md text-sm text-brand-lightest-slate placeholder-brand-slate focus:outline-none focus:border-brand-cyan focus:ring-2 focus:ring-brand-cyan/20 transition-all"
            placeholder="Search towers..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
          />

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

          {/* Recent Towers */}
          <div>
            <h3 className="text-xs font-semibold mb-3 uppercase tracking-wider text-brand-slate">Recent Towers</h3>
            <div className="flex flex-col gap-2">
              {filteredTowers.slice(0, 10).map((tower) => (
                <div
                  key={tower.id}
                  onClick={() => showTowerInfo(tower)}
                  className={`p-3 border rounded-md cursor-pointer transition-all text-xs ${
                    selectedTowerId === tower.id
                      ? 'bg-brand-cyan/10 border-brand-cyan text-brand-cyan'
                      : 'bg-brand-light-navy/30 border-brand-cyan/20 text-brand-lightest-slate hover:bg-brand-light-navy/50 hover:border-brand-cyan'
                  }`}
                >
                  <div className="font-semibold mb-1">{tower.id}</div>
                  <div className="text-brand-slate text-xs opacity-75">
                    {tower.region} • {tower.status.toUpperCase()}
                  </div>
                </div>
              ))}
            </div>
          </div>
        </div>

        {/* Map Container */}
        <div className="flex-1 relative">
          <div ref={mapContainerRef} className="w-full h-full" />

          {/* Map Legend */}
          <div className="absolute bottom-5 left-5 bg-brand-navy/90 backdrop-blur-xl border border-brand-cyan/40 rounded-lg p-4 text-xs z-[400] shadow-lg">
            <div className="flex items-center gap-2 mb-2">
              <div className="w-3 h-3 rounded-full bg-[#10b981]"></div>
              <span className="text-brand-lightest-slate">Active Tower</span>
            </div>
            <div className="flex items-center gap-2 mb-2">
              <div className="w-3 h-3 rounded-full bg-[#f97316]"></div>
              <span className="text-brand-lightest-slate">Under Maintenance</span>
            </div>
            <div className="flex items-center gap-2">
              <div className="w-3 h-3 rounded-full bg-brand-slate"></div>
              <span className="text-brand-lightest-slate">Inactive</span>
            </div>
          </div>

          {/* Info Panel */}
          {selectedTower && (
            <div className="absolute top-5 right-5 bg-brand-navy/90 backdrop-blur-xl border border-brand-cyan/40 rounded-lg p-4 text-xs z-[400] shadow-lg max-w-xs">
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


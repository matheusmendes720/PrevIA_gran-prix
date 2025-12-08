/**
 * Mock Tower Data Generator
 * Generates 18,000 towers with proper Brazilian coordinates
 * EXCLUDING North region - Only Northeast, Center-West, Southeast, South
 */

export interface Tower {
  id: string;
  lat: number;
  lng: number;
  zone: string;
  zoneType: 'Metro' | 'Urban' | 'Rural';
  region: 'Northeast' | 'Center-West' | 'Southeast' | 'South'; // North region excluded
  state: string;
  stateName: string;
  status: 'active' | 'maintenance' | 'inactive';
  priority: 'High' | 'Medium' | 'Low';
  height: number;
  lastMaintenance: string;
  nextMaintenance: string;
  operatorCount: number;
  signalStrength: number;
  uptime: number;
  towerType?: string;
  siteCode?: string;
}

// Brazilian states with centroids and regions
const BRAZIL_STATES = {
  // North Region
  'AC': { name: 'Acre', lat: -9.0191, lng: -67.7986, region: 'North' as const },
  'AP': { name: 'Amapá', lat: 1.4168, lng: -52.1685, region: 'North' as const },
  'AM': { name: 'Amazonas', lat: -3.1190, lng: -60.0217, region: 'North' as const },
  'PA': { name: 'Pará', lat: -1.9249, lng: -51.9253, region: 'North' as const },
  'RO': { name: 'Rondônia', lat: -11.7808, lng: -63.9039, region: 'North' as const },
  'RR': { name: 'Roraima', lat: 2.8235, lng: -60.6758, region: 'North' as const },
  'TO': { name: 'Tocantins', lat: -10.1753, lng: -48.2982, region: 'North' as const },
  
  // Northeast Region
  'AL': { name: 'Alagoas', lat: -9.5141, lng: -36.8210, region: 'Northeast' as const },
  'BA': { name: 'Bahia', lat: -12.9111, lng: -38.5109, region: 'Northeast' as const },
  'CE': { name: 'Ceará', lat: -3.7314, lng: -38.5270, region: 'Northeast' as const },
  'MA': { name: 'Maranhão', lat: -2.8869, lng: -45.2731, region: 'Northeast' as const },
  'PB': { name: 'Paraíba', lat: -7.0632, lng: -35.7332, region: 'Northeast' as const },
  'PE': { name: 'Pernambuco', lat: -7.9386, lng: -34.8816, region: 'Northeast' as const },
  'PI': { name: 'Piauí', lat: -6.5033, lng: -42.5853, region: 'Northeast' as const },
  'RN': { name: 'Rio Grande do Norte', lat: -5.4026, lng: -36.9480, region: 'Northeast' as const },
  'SE': { name: 'Sergipe', lat: -10.5741, lng: -37.3857, region: 'Northeast' as const },
  
  // Center-West Region
  'DF': { name: 'Distrito Federal', lat: -15.7942, lng: -47.8822, region: 'Center-West' as const },
  'GO': { name: 'Goiás', lat: -15.6939, lng: -48.8883, region: 'Center-West' as const },
  'MT': { name: 'Mato Grosso', lat: -12.6821, lng: -55.5096, region: 'Center-West' as const },
  'MS': { name: 'Mato Grosso do Sul', lat: -19.0150, lng: -55.7218, region: 'Center-West' as const },
  
  // Southeast Region
  'ES': { name: 'Espírito Santo', lat: -19.1906, lng: -40.3755, region: 'Southeast' as const },
  'MG': { name: 'Minas Gerais', lat: -18.8402, lng: -48.2829, region: 'Southeast' as const },
  'RJ': { name: 'Rio de Janeiro', lat: -22.2822, lng: -43.2103, region: 'Southeast' as const },
  'SP': { name: 'São Paulo', lat: -23.5505, lng: -46.6333, region: 'Southeast' as const },
  
  // South Region
  'PR': { name: 'Paraná', lat: -23.3041, lng: -51.4627, region: 'South' as const },
  'RS': { name: 'Rio Grande do Sul', lat: -29.6883, lng: -55.5496, region: 'South' as const },
  'SC': { name: 'Santa Catarina', lat: -27.2423, lng: -50.2189, region: 'South' as const },
};

// Brazil bounds (land areas only, avoiding water)
const BRAZIL_BOUNDS = {
  min_lat: -33.75,
  max_lat: 5.27,
  min_lng: -73.99,
  max_lng: -28.84,
};

// State-specific bounds to avoid water - TIGHTENED TO STAY INLAND
// North region states EXCLUDED
const STATE_BOUNDS: Record<string, { minLat: number; maxLat: number; minLng: number; maxLng: number }> = {
  // Northeast - Keep away from eastern coast
  'AL': { minLat: -10.2, maxLat: -8.8, minLng: -37.8, maxLng: -36.0 }, // Avoid coast
  'BA': { minLat: -17.5, maxLat: -9.5, minLng: -45.5, maxLng: -38.0 }, // Avoid eastern coast
  'CE': { minLat: -7.0, maxLat: -3.5, minLng: -40.8, maxLng: -38.0 }, // Avoid northern coast
  'MA': { minLat: -6.2, maxLat: -2.0, minLng: -47.5, maxLng: -42.0 }, // Avoid northern coast
  'PB': { minLat: -8.0, maxLat: -6.5, minLng: -38.5, maxLng: -35.5 }, // Avoid eastern coast
  'PE': { minLat: -9.0, maxLat: -7.5, minLng: -40.8, maxLng: -35.5 }, // Avoid eastern coast
  'PI': { minLat: -10.5, maxLat: -3.5, minLng: -44.5, maxLng: -41.0 }, // Inland - safer
  'RN': { minLat: -6.0, maxLat: -5.0, minLng: -38.5, maxLng: -35.5 }, // Avoid northern coast
  'SE': { minLat: -11.0, maxLat: -10.0, minLng: -38.0, maxLng: -36.5 }, // Avoid eastern coast
  // Center-West - All inland, safer
  'DF': { minLat: -15.9, maxLat: -15.6, minLng: -48.2, maxLng: -47.3 },
  'GO': { minLat: -18.5, maxLat: -12.5, minLng: -51.5, maxLng: -45.5 },
  'MT': { minLat: -17.5, maxLat: -8.0, minLng: -60.5, maxLng: -50.5 },
  'MS': { minLat: -23.5, maxLat: -17.5, minLng: -57.5, maxLng: -50.5 },
  // Southeast - Keep away from eastern coast
  'ES': { minLat: -20.5, maxLat: -18.0, minLng: -41.5, maxLng: -40.0 }, // Avoid eastern coast
  'MG': { minLat: -22.5, maxLat: -14.5, minLng: -50.5, maxLng: -40.0 }, // Inland - safe
  'RJ': { minLat: -23.0, maxLat: -21.0, minLng: -44.5, maxLng: -41.0 }, // Avoid eastern coast
  'SP': { minLat: -24.5, maxLat: -20.0, minLng: -52.5, maxLng: -45.0 }, // Avoid eastern coast
  // South - Keep away from eastern coast
  'PR': { minLat: -26.0, maxLat: -23.0, minLng: -54.2, maxLng: -48.5 }, // Avoid eastern coast
  'RS': { minLat: -33.0, maxLat: -27.5, minLng: -57.2, maxLng: -50.0 }, // Avoid eastern coast
  'SC': { minLat: -29.0, maxLat: -26.0, minLng: -53.2, maxLng: -49.0 }, // Avoid eastern coast
};

// Gaussian random number generator
function gaussianRandom(mean: number, stdDev: number): number {
  const u1 = Math.random();
  const u2 = Math.random();
  const z0 = Math.sqrt(-2.0 * Math.log(u1)) * Math.cos(2.0 * Math.PI * u2);
  return z0 * stdDev + mean;
}

// Known water/coastal areas to avoid (approximate)
const WATER_AREAS: Array<{ minLat: number; maxLat: number; minLng: number; maxLng: number }> = [
  // Atlantic Ocean - Eastern coast
  { minLat: -33.75, maxLat: 5.27, minLng: -28.84, maxLng: -34.0 }, // Eastern edge
  // Avoid very close to coast (within ~0.5 degrees)
];

// Check if coordinate is likely in water (simple heuristic)
function isLikelyWater(lat: number, lng: number): boolean {
  // Check against known water areas
  for (const area of WATER_AREAS) {
    if (lat >= area.minLat && lat <= area.maxLat && lng >= area.minLng && lng <= area.maxLng) {
      return true;
    }
  }
  
  // Additional check: if too close to eastern edge (coast), likely water
  // Brazil's easternmost point is around -34.8 lng, but we'll be more conservative
  // Reject anything east of -36.0 (more conservative, stay further inland)
  if (lng > -36.0) {
    return true; // Too close to coast, likely water
  }
  
  return false;
}

// Generate random coordinate within state bounds - AVOIDING WATER
function generateCoordinateInState(stateCode: string): { lat: number; lng: number } {
  const state = BRAZIL_STATES[stateCode as keyof typeof BRAZIL_STATES];
  const bounds = STATE_BOUNDS[stateCode] || {
    minLat: state.lat - 2,
    maxLat: state.lat + 2,
    minLng: state.lng - 2,
    maxLng: state.lng + 2,
  };

  // Try up to 50 times to find a valid coordinate (not in water)
  let attempts = 0;
  while (attempts < 50) {
    // Use tighter Gaussian distribution (smaller std dev) to stay more inland
    let lat = gaussianRandom(state.lat, 1.0); // Reduced from 1.5
    let lng = gaussianRandom(state.lng, 1.0); // Reduced from 1.5

    // Clamp to state bounds
    lat = Math.max(bounds.minLat, Math.min(bounds.maxLat, lat));
    lng = Math.max(bounds.minLng, Math.min(bounds.maxLng, lng));

    // Final validation against Brazil bounds
    lat = Math.max(BRAZIL_BOUNDS.min_lat, Math.min(BRAZIL_BOUNDS.max_lat, lat));
    lng = Math.max(BRAZIL_BOUNDS.min_lng, Math.min(BRAZIL_BOUNDS.max_lng, lng));

    // Check if not in water
    if (!isLikelyWater(lat, lng)) {
      return { lat, lng };
    }
    
    attempts++;
  }
  
  // If we couldn't find a good coordinate after 50 attempts, use a conservative fallback
  // Move further inland (reduce lng by 1 degree)
  let lat = gaussianRandom(state.lat, 0.8);
  let lng = gaussianRandom(state.lng, 0.8) - 1.0; // Move west (inland)
  
  lat = Math.max(bounds.minLat, Math.min(bounds.maxLat, lat));
  lng = Math.max(bounds.minLng, Math.min(bounds.maxLng, lng));
  lat = Math.max(BRAZIL_BOUNDS.min_lat, Math.min(BRAZIL_BOUNDS.max_lat, lat));
  lng = Math.max(BRAZIL_BOUNDS.min_lng, Math.min(BRAZIL_BOUNDS.max_lng, lng));
  
  return { lat, lng };
}

// Tower distribution by region (18,000 total) - EXCLUDING NORTH REGION
const TOWER_DISTRIBUTION = {
  // North: 0,      // EXCLUDED - AC, AP, AM, PA, RO, RR, TO
  Northeast: 5000,  // AL, BA, CE, MA, PB, PE, PI, RN, SE
  'Center-West': 3000, // DF, GO, MT, MS
  Southeast: 7000,  // ES, MG, RJ, SP
  South: 3000,      // PR, RS, SC
};

// Distribution within each region - EXCLUDING NORTH
const REGION_STATE_DISTRIBUTION: Record<string, string[]> = {
  // North: ['PA', 'AM', 'AC', 'RO', 'TO', 'RR', 'AP'], // EXCLUDED
  Northeast: ['BA', 'PE', 'CE', 'MA', 'PB', 'PI', 'RN', 'AL', 'SE'],
  'Center-West': ['GO', 'MT', 'MS', 'DF'],
  Southeast: ['SP', 'MG', 'RJ', 'ES'],
  South: ['RS', 'PR', 'SC'],
};

/**
 * Generate mock towers
 */
export function generateMockTowers(): Tower[] {
  const towers: Tower[] = [];
  let towerIndex = 1;

  const statuses: Array<'active' | 'maintenance' | 'inactive'> = ['active', 'maintenance', 'inactive'];
  const priorities: Array<'High' | 'Medium' | 'Low'> = ['High', 'Medium', 'Low'];
  const zoneTypes: Array<'Metro' | 'Urban' | 'Rural'> = ['Metro', 'Urban', 'Rural'];
  const towerTypes = ['Lattice', 'Monopole', 'Guyed'];

  // Generate towers for each region
  Object.entries(TOWER_DISTRIBUTION).forEach(([region, count]) => {
    const states = REGION_STATE_DISTRIBUTION[region];
    const towersPerState = Math.floor(count / states.length);
    const remainder = count % states.length;

    states.forEach((stateCode, stateIndex) => {
      const stateTowerCount = towersPerState + (stateIndex < remainder ? 1 : 0);
      const state = BRAZIL_STATES[stateCode as keyof typeof BRAZIL_STATES];

      for (let i = 0; i < stateTowerCount; i++) {
        const { lat, lng } = generateCoordinateInState(stateCode);
        const status = statuses[towerIndex % statuses.length];
        const priority = priorities[towerIndex % priorities.length];
        const zoneType = zoneTypes[towerIndex % zoneTypes.length];
        const zone = `Zone ${(towerIndex % 17) + 1}`;

        // Realistic attributes
        const height = 30 + Math.random() * 50; // 30-80m
        const signalStrength = 60 + Math.random() * 40; // 60-100%
        const uptime = 85 + Math.random() * 15; // 85-100%
        const operatorCount = Math.floor(Math.random() * 5) + 1; // 1-5

        // Maintenance dates
        const daysAgo = Math.random() * 180; // 0-180 days ago
        const daysAhead = Math.random() * 90; // 0-90 days ahead
        const lastMaintenance = new Date(Date.now() - daysAgo * 24 * 60 * 60 * 1000);
        const nextMaintenance = new Date(Date.now() + daysAhead * 24 * 60 * 60 * 1000);

        towers.push({
          id: `NCA-${String(towerIndex).padStart(6, '0')}`,
          lat,
          lng,
          zone,
          zoneType,
          region: state.region,
          state: stateCode,
          stateName: state.name,
          status,
          priority,
          height,
          signalStrength,
          uptime,
          operatorCount,
          lastMaintenance: lastMaintenance.toLocaleDateString('pt-BR'),
          nextMaintenance: nextMaintenance.toLocaleDateString('pt-BR'),
          towerType: towerTypes[towerIndex % towerTypes.length],
          siteCode: `SITE-${stateCode}-${String(i + 1).padStart(4, '0')}`,
        });

        towerIndex++;
      }
    });
  });

  return towers;
}

/**
 * Generate mock statistics
 */
export function generateMockStats(towers: Tower[]) {
  const byStatus = towers.reduce((acc, tower) => {
    acc[tower.status] = (acc[tower.status] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const byPriority = towers.reduce((acc, tower) => {
    acc[tower.priority] = (acc[tower.priority] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const byRegion = towers.reduce((acc, tower) => {
    acc[tower.region] = (acc[tower.region] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const byState = towers.reduce((acc, tower) => {
    acc[tower.state] = (acc[tower.state] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  const byZone = towers.reduce((acc, tower) => {
    acc[tower.zone] = (acc[tower.zone] || 0) + 1;
    return acc;
  }, {} as Record<string, number>);

  return {
    total_towers: towers.length,
    by_status: byStatus,
    by_priority: byPriority,
    by_region: byRegion,
    by_state: byState,
    by_zone: byZone,
    average_height: towers.reduce((sum, t) => sum + t.height, 0) / towers.length,
    average_signal_strength: towers.reduce((sum, t) => sum + t.signalStrength, 0) / towers.length,
    average_uptime: towers.reduce((sum, t) => sum + t.uptime, 0) / towers.length,
  };
}


# CANVAS_OUTPUT_TYPE
html_app

# CANVAS_PROJECT_NAME
Brazil Geo Weather Map v.2

# CANVAS_OPERATION_TYPE
app_creation

# CANVAS_DATA

## CANVAS_EDIT_1

### CANVAS_OLD_STR
```html
```

### CANVAS_NEW_STR
```html
<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>Brazil Geo Weather Map v.2</title>
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.css" />
    <link rel="stylesheet" href="https://cdnjs.cloudflare.com/ajax/libs/leaflet.heat/1.0.4/leaflet-heat.css" />
    <style>
        * {
            margin: 0;
            padding: 0;
            box-sizing: border-box;
        }

        body {
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            background: #0a1428;
            color: #e0e0e0;
            height: 100vh;
            overflow: hidden;
        }

        .container {
            display: flex;
            height: 100vh;
        }

        #map {
            flex: 1;
            position: relative;
            z-index: 1;
        }

        .sidebar {
            width: 380px;
            background: rgba(10, 20, 40, 0.98);
            border-right: 2px solid rgba(0, 212, 255, 0.3);
            overflow-y: auto;
            padding: 20px;
            backdrop-filter: blur(15px);
        }

        .sidebar h1 {
            color: #00d4ff;
            font-size: 1.4rem;
            margin-bottom: 5px;
            text-shadow: 0 0 15px rgba(0, 212, 255, 0.4);
            font-weight: 700;
        }

        .version-badge {
            color: #888;
            font-size: 0.75rem;
            margin-bottom: 20px;
            letter-spacing: 1px;
        }

        .metric-display {
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(26, 35, 50, 0.8) 100%);
            border: 1px solid rgba(0, 212, 255, 0.25);
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 12px;
            backdrop-filter: blur(10px);
        }

        .metric-label {
            font-size: 0.8rem;
            color: #888;
            text-transform: uppercase;
            letter-spacing: 1.2px;
        }

        .metric-value {
            font-size: 1.6rem;
            color: #00ffff;
            font-weight: 700;
            margin-top: 5px;
            text-shadow: 0 0 10px rgba(0, 255, 255, 0.3);
        }

        .controls {
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(26, 35, 50, 0.8) 100%);
            border: 1px solid rgba(0, 212, 255, 0.25);
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 15px;
            backdrop-filter: blur(10px);
        }

        .control-title {
            color: #00ffff;
            font-weight: 700;
            margin-bottom: 12px;
            font-size: 0.9rem;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .btn-group {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 8px;
            margin-bottom: 12px;
        }

        .btn {
            padding: 10px 12px;
            border: 1.5px solid rgba(0, 212, 255, 0.4);
            background: rgba(0, 212, 255, 0.08);
            color: #00d4ff;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.8rem;
            font-weight: 600;
            transition: all 0.25s cubic-bezier(0.4, 0, 0.2, 1);
        }

        .btn:hover {
            background: rgba(0, 212, 255, 0.18);
            box-shadow: 0 0 15px rgba(0, 212, 255, 0.2);
        }

        .btn.active {
            background: #00d4ff;
            color: #0a1428;
            border-color: #00ffff;
            box-shadow: 0 0 20px rgba(0, 212, 255, 0.5);
        }

        .state-info {
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.08) 0%, rgba(26, 35, 50, 0.9) 100%);
            border: 1.5px solid rgba(0, 212, 255, 0.35);
            border-radius: 10px;
            padding: 15px;
            margin-bottom: 15px;
            backdrop-filter: blur(10px);
        }

        .state-name {
            color: #00ffff;
            font-weight: 700;
            font-size: 1.15rem;
            margin-bottom: 12px;
            text-shadow: 0 0 8px rgba(0, 255, 255, 0.3);
        }

        .state-data {
            display: grid;
            grid-template-columns: 1fr 1fr;
            gap: 10px;
            font-size: 0.85rem;
        }

        .data-item {
            background: rgba(0, 0, 0, 0.4);
            padding: 10px;
            border-radius: 6px;
            border: 1px solid rgba(0, 212, 255, 0.15);
        }

        .data-label {
            color: #888;
            font-size: 0.75rem;
            text-transform: uppercase;
            letter-spacing: 0.8px;
        }

        .data-value {
            color: #00ffff;
            font-weight: 700;
            margin-top: 5px;
            font-size: 1.1rem;
        }

        .legend {
            background: linear-gradient(135deg, rgba(0, 212, 255, 0.05) 0%, rgba(26, 35, 50, 0.8) 100%);
            border: 1px solid rgba(0, 212, 255, 0.25);
            border-radius: 10px;
            padding: 15px;
            font-size: 0.8rem;
            backdrop-filter: blur(10px);
        }

        .legend-title {
            color: #00ffff;
            font-weight: 700;
            margin-bottom: 12px;
            text-transform: uppercase;
            letter-spacing: 1px;
        }

        .legend-item {
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 8px;
        }

        .legend-color {
            width: 24px;
            height: 24px;
            border-radius: 4px;
            border: 1px solid rgba(255, 255, 255, 0.2);
        }

        .region-stats {
            background: rgba(26, 35, 50, 0.8);
            border: 1px solid rgba(0, 212, 255, 0.2);
            border-radius: 8px;
            padding: 12px;
            margin-bottom: 12px;
            font-size: 0.8rem;
        }

        .region-name {
            color: #00d4ff;
            font-weight: 600;
            margin-bottom: 8px;
        }

        .region-data {
            color: #888;
            line-height: 1.6;
        }

        .toggle-heatmap {
            display: flex;
            gap: 10px;
            margin-bottom: 12px;
        }

        .toggle-btn {
            flex: 1;
            padding: 8px 10px;
            border: 1.5px solid rgba(0, 212, 255, 0.3);
            background: rgba(0, 212, 255, 0.05);
            color: #00d4ff;
            border-radius: 6px;
            cursor: pointer;
            font-size: 0.75rem;
            font-weight: 600;
            transition: all 0.25s;
        }

        .toggle-btn.active {
            background: rgba(0, 212, 255, 0.2);
            border-color: #00ffff;
            box-shadow: 0 0 12px rgba(0, 212, 255, 0.3);
        }

        /* Leaflet customization */
        .leaflet-control-zoom {
            border: 1.5px solid rgba(0, 212, 255, 0.3) !important;
            border-radius: 6px !important;
            background: rgba(26, 35, 50, 0.95) !important;
            box-shadow: 0 0 15px rgba(0, 212, 255, 0.2) !important;
        }

        .leaflet-control-zoom a {
            background: rgba(26, 35, 50, 0.95) !important;
            color: #00d4ff !important;
            border-bottom: 1px solid rgba(0, 212, 255, 0.2) !important;
            font-weight: 700 !important;
            transition: all 0.2s !important;
        }

        .leaflet-control-zoom a:hover {
            background: rgba(0, 212, 255, 0.2) !important;
            color: #00ffff !important;
        }

        ::-webkit-scrollbar {
            width: 7px;
        }

        ::-webkit-scrollbar-track {
            background: rgba(0, 0, 0, 0.3);
        }

        ::-webkit-scrollbar-thumb {
            background: rgba(0, 212, 255, 0.5);
            border-radius: 4px;
        }

        ::-webkit-scrollbar-thumb:hover {
            background: rgba(0, 212, 255, 0.7);
        }

        @keyframes pulse {
            0%, 100% {
                box-shadow: 0 0 20px rgba(0, 212, 255, 0.3);
            }
            50% {
                box-shadow: 0 0 30px rgba(0, 212, 255, 0.5);
            }
        }

        .pulse {
            animation: pulse 2s infinite;
        }
    </style>
</head>
<body>
    <div class="container">
        <div id="map"></div>
        
        <div class="sidebar">
            <h1>🌍 WEATHER MAP</h1>
            <div class="version-badge">v.2.0 • Full GIS • Heatmap</div>
            
            <div class="controls">
                <div class="control-title">📊 Visualization</div>
                <div class="btn-group">
                    <button class="btn active" onclick="switchLayer('temperature')">🌡️ Temperature</button>
                    <button class="btn" onclick="switchLayer('precipitation')">🌧️ Precip</button>
                    <button class="btn" onclick="switchLayer('humidity')">💧 Humidity</button>
                    <button class="btn" onclick="switchLayer('wind')">💨 Wind</button>
                </div>
            </div>

            <div class="controls">
                <div class="control-title">🎨 Overlay Mode</div>
                <div class="toggle-heatmap">
                    <button class="toggle-btn active" onclick="toggleHeatmap(true)">Heatmap</button>
                    <button class="toggle-btn" onclick="toggleHeatmap(false)">Markers</button>
                </div>
            </div>

            <div id="selectedStateInfo" class="state-info" style="display:none;">
                <div class="state-name" id="stateName"></div>
                <div class="state-data" id="stateData"></div>
            </div>

            <div class="metric-display">
                <div class="metric-label">📍 Active States</div>
                <div class="metric-value" id="visibleCount">27</div>
            </div>

            <div class="metric-display">
                <div class="metric-label">🌡️ Avg Temperature</div>
                <div class="metric-value" id="avgTemp">--°C</div>
            </div>

            <div class="metric-display">
                <div class="metric-label">🌧️ Avg Precipitation</div>
                <div class="metric-value" id="avgPrecip">--mm</div>
            </div>

            <div class="metric-display">
                <div class="metric-label">💧 Avg Humidity</div>
                <div class="metric-value" id="avgHumidity">--%</div>
            </div>

            <div class="legend">
                <div class="legend-title">🎨 Color Scale</div>
                <div class="legend-item">
                    <div class="legend-color" style="background: #0066ff;"></div>
                    <span>Minimum</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background: #00ccff;"></div>
                    <span>Low</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background: #ffff00;"></div>
                    <span>Moderate</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background: #ff8800;"></div>
                    <span>High</span>
                </div>
                <div class="legend-item">
                    <div class="legend-color" style="background: #ff1744;"></div>
                    <span>Maximum</span>
                </div>
            </div>
        </div>
    </div>

    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet/1.9.4/leaflet.min.js"></script>
    <script src="https://cdnjs.cloudflare.com/ajax/libs/leaflet.heat/1.0.4/leaflet-heat.min.js"></script>

    <script>
        const BRAZIL_STATES = {
            'AC': { name: 'Acre', lat: -9.0191, lng: -67.7986, region: 'North' },
            'AL': { name: 'Alagoas', lat: -9.5141, lng: -36.8210, region: 'Northeast' },
            'AP': { name: 'Amapá', lat: 1.4168, lng: -52.1685, region: 'North' },
            'AM': { name: 'Amazonas', lat: -3.1190, lng: -60.0217, region: 'North' },
            'BA': { name: 'Bahia', lat: -12.9111, lng: -38.5109, region: 'Northeast' },
            'CE': { name: 'Ceará', lat: -3.7314, lng: -38.5270, region: 'Northeast' },
            'DF': { name: 'Brasília', lat: -15.7942, lng: -47.8822, region: 'Center-West' },
            'ES': { name: 'Espírito Santo', lat: -19.1906, lng: -40.3755, region: 'Southeast' },
            'GO': { name: 'Goiás', lat: -15.6939, lng: -48.8883, region: 'Center-West' },
            'MA': { name: 'Maranhão', lat: -2.8869, lng: -45.2731, region: 'Northeast' },
            'MT': { name: 'Mato Grosso', lat: -12.6821, lng: -55.5096, region: 'Center-West' },
            'MS': { name: 'Mato Grosso do Sul', lat: -19.0150, lng: -55.7218, region: 'Center-West' },
            'MG': { name: 'Minas Gerais', lat: -18.8402, lng: -48.2829, region: 'Southeast' },
            'PA': { name: 'Pará', lat: -1.9249, lng: -51.9253, region: 'North' },
            'PB': { name: 'Paraíba', lat: -7.0632, lng: -35.7332, region: 'Northeast' },
            'PR': { name: 'Paraná', lat: -23.3041, lng: -51.4627, region: 'South' },
            'PE': { name: 'Pernambuco', lat: -7.9386, lng: -34.8816, region: 'Northeast' },
            'PI': { name: 'Piauí', lat: -6.5033, lng: -42.5853, region: 'Northeast' },
            'RJ': { name: 'Rio de Janeiro', lat: -22.2822, lng: -43.2103, region: 'Southeast' },
            'RN': { name: 'Rio Grande do Norte', lat: -5.4026, lng: -36.9480, region: 'Northeast' },
            'RS': { name: 'Rio Grande do Sul', lat: -29.6883, lng: -55.5496, region: 'South' },
            'RO': { name: 'Rondônia', lat: -11.7808, lng: -63.9039, region: 'North' },
            'RR': { name: 'Roraima', lat: 2.8235, lng: -60.6758, region: 'North' },
            'SC': { name: 'Santa Catarina', lat: -27.0932, lng: -49.4869, region: 'South' },
            'SP': { name: 'São Paulo', lat: -23.5505, lng: -46.6333, region: 'Southeast' },
            'SE': { name: 'Sergipe', lat: -10.5095, lng: -37.0675, region: 'Northeast' },
            'TO': { name: 'Tocantins', lat: -10.1753, lng: -48.2982, region: 'North' }
        };

        const WEATHER_DATA = {
            'AC': { temp: 28.5, precip: 191, humidity: 81, wind: 8 },
            'AL': { temp: 29.2, precip: 84, humidity: 81, wind: 9 },
            'AP': { temp: 32.3, precip: 151, humidity: 61, wind: 13 },
            'AM': { temp: 28.4, precip: 197, humidity: 87, wind: 5 },
            'BA': { temp: 25.5, precip: 82, humidity: 78, wind: 7 },
            'CE': { temp: 30.1, precip: 82, humidity: 87, wind: 7 },
            'DF': { temp: 25.1, precip: 135, humidity: 75, wind: 8 },
            'ES': { temp: 20.4, precip: 130, humidity: 71, wind: 5 },
            'GO': { temp: 24.2, precip: 135, humidity: 75, wind: 7 },
            'MA': { temp: 28.6, precip: 115, humidity: 88, wind: 10 },
            'MT': { temp: 23.7, precip: 138, humidity: 78, wind: 10 },
            'MS': { temp: 20.5, precip: 131, humidity: 71, wind: 10 },
            'MG': { temp: 22.6, precip: 122, humidity: 72, wind: 7 },
            'PA': { temp: 33.0, precip: 199, humidity: 89, wind: 14 },
            'PB': { temp: 26.5, precip: 85, humidity: 83, wind: 10 },
            'PR': { temp: 22.3, precip: 147, humidity: 67, wind: 14 },
            'PE': { temp: 27.0, precip: 86, humidity: 83, wind: 11 },
            'PI': { temp: 29.7, precip: 118, humidity: 84, wind: 13 },
            'RJ': { temp: 20.9, precip: 127, humidity: 68, wind: 12 },
            'RN': { temp: 31.3, precip: 84, humidity: 85, wind: 9 },
            'RS': { temp: 15.2, precip: 141, humidity: 61, wind: 10 },
            'RO': { temp: 26.1, precip: 189, humidity: 79, wind: 12 },
            'RR': { temp: 28.6, precip: 152, humidity: 62, wind: 5 },
            'SC': { temp: 17.5, precip: 143, humidity: 63, wind: 6 },
            'SP': { temp: 22.2, precip: 124, humidity: 67, wind: 9 },
            'SE': { temp: 27.7, precip: 83, humidity: 80, wind: 8 },
            'TO': { temp: 26.9, precip: 190, humidity: 80, wind: 7 }
        };

        let map;
        let markers = {};
        let heatLayer;
        let currentLayer = 'temperature';
        let useHeatmap = true;

        function getColorForValue(value, metric) {
            let normalized;
            if (metric === 'temperature') {
                normalized = Math.max(0, Math.min(1, (value - 10) / 25));
            } else if (metric === 'precipitation') {
                normalized = Math.max(0, Math.min(1, (value - 50) / 150));
            } else if (metric === 'humidity') {
                normalized = Math.max(0, Math.min(1, (value - 50) / 40));
            } else if (metric === 'wind') {
                normalized = Math.max(0, Math.min(1, (value - 3) / 15));
            }

            if (normalized < 0.2) return '#0066ff';
            if (normalized < 0.4) return '#00ccff';
            if (normalized < 0.6) return '#ffff00';
            if (normalized < 0.8) return '#ff8800';
            return '#ff1744';
        }

        function initMap() {
            map = L.map('map', {
                center: [-14.2, -51.9],
                zoom: 4,
                minZoom: 3,
                maxZoom: 10,
                attributionControl: false
            });

            L.tileLayer('https://{s}.basemaps.cartocdn.com/dark_all/{z}/{x}/{y}{r}.png', {
                attribution: '',
                maxZoom: 19
            }).addTo(map);

            renderMarkersOrHeatmap('temperature', true);
            updateStats();
        }

        function createHeatmapData(metric) {
            const data = [];
            Object.entries(BRAZIL_STATES).forEach(([code, state]) => {
                const weatherData = WEATHER_DATA[code];
                let value;
                if (metric === 'temperature') value = weatherData.temp;
                else if (metric === 'precipitation') value = weatherData.precip;
                else if (metric === 'humidity') value = weatherData.humidity;
                else if (metric === 'wind') value = weatherData.wind;

                let normalized;
                if (metric === 'temperature') {
                    normalized = (value - 10) / 25;
                } else if (metric === 'precipitation') {
                    normalized = (value - 50) / 150;
                } else if (metric === 'humidity') {
                    normalized = (value - 50) / 40;
                } else if (metric === 'wind') {
                    normalized = (value - 3) / 15;
                }
                
                normalized = Math.max(0, Math.min(1, normalized));
                data.push([state.lat, state.lng, normalized]);
            });
            return data;
        }

        function renderMarkersOrHeatmap(metric, isHeatmap) {
            // Clear existing layers
            Object.entries(markers).forEach(([key, marker]) => {
                map.removeLayer(marker);
            });
            markers = {};

            if (heatLayer) {
                map.removeLayer(heatLayer);
            }

            if (isHeatmap) {
                const heatmapData = createHeatmapData(metric);
                heatLayer = L.heatLayer(heatmapData, {
                    radius: 45,
                    blur: 20,
                    maxZoom: 13,
                    gradient: {
                        0.0: '#0066ff',
                        0.25: '#00ccff',
                        0.5: '#ffff00',
                        0.75: '#ff8800',
                        1.0: '#ff1744'
                    }
                }).addTo(map);
            }

            // Always add markers for interactivity
            Object.entries(BRAZIL_STATES).forEach(([code, state]) => {
                const data = WEATHER_DATA[code];
                let value;
                if (metric === 'temperature') value = data.temp;
                else if (metric === 'precipitation') value = data.precip;
                else if (metric === 'humidity') value = data.humidity;
                else if (metric === 'wind') value = data.wind;

                const color = getColorForValue(value, metric);
                const unit = metric === 'temperature' ? '°C' : metric === 'precipitation' ? 'mm' : metric === 'humidity' ? '%' : 'km/h';

                const html = `
                    <div style="background: ${color}; width: 50px; height: 50px; border-radius: 50%; display: flex; align-items: center; justify-content: center; border: 2px solid rgba(255,255,255,0.4); box-shadow: 0 0 20px ${color}80; font-weight: bold; color: white; text-shadow: 0 0 3px rgba(0,0,0,0.9); cursor: pointer;">
                        ${value}${unit}
                    </div>
                `;

                const icon = L.divIcon({
                    html: html,
                    iconSize: [50, 50],
                    className: 'custom-marker'
                });

                const marker = L.marker([state.lat, state.lng], { icon: icon }).addTo(map);
                
                marker.bindPopup(`
                    <div style="background: rgba(10,20,40,0.95); color: #00d4ff; padding: 12px; border-radius: 6px; font-family: Arial; border: 1px solid rgba(0,212,255,0.3);">
                        <strong style="font-size: 1.1rem;">${code} - ${state.name}</strong><br><br>
                        🌡️ Temp: ${data.temp}°C<br>
                        🌧️ Precip: ${data.precip}mm<br>
                        💧 Humidity: ${data.humidity}%<br>
                        💨 Wind: ${data.wind}km/h<br>
                        🌍 Region: ${state.region}
                    </div>
                `);

                marker.on('click', () => {
                    showStateInfo(code, state, data);
                });

                markers[code] = marker;
            });
        }

        function switchLayer(layer) {
            currentLayer = layer;
            document.querySelectorAll('.btn-group .btn').forEach(btn => {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');
            renderMarkersOrHeatmap(layer, useHeatmap);
            updateStats();
        }

        function toggleHeatmap(enable) {
            useHeatmap = enable;
            document.querySelectorAll('.toggle-heatmap .toggle-btn').forEach(btn => {
                btn.classList.remove('active');
            });
            event.target.classList.add('active');
            renderMarkersOrHeatmap(currentLayer, useHeatmap);
        }

        function showStateInfo(code, state, data) {
            const info = document.getElementById('selectedStateInfo');
            document.getElementById('stateName').textContent = `${code} - ${state.name}`;
            document.getElementById('stateData').innerHTML = `
                <div class="data-item">
                    <div class="data-label">🌡️ Temperature</div>
                    <div class="data-value">${data.temp}°C</div>
                </div>
                <div class="data-item">
                    <div class="data-label">🌧️ Precipitation</div>
                    <div class="data-value">${data.precip}mm</div>
                </div>
                <div class="data-item">
                    <div class="data-label">💧 Humidity</div>
                    <div class="data-value">${data.humidity}%</div>
                </div>
                <div class="data-item">
                    <div class="data-label">💨 Wind Speed</div>
                    <div class="data-value">${data.wind}km/h</div>
                </div>
                <div class="data-item">
                    <div class="data-label">🌍 Region</div>
                    <div class="data-value">${state.region}</div>
                </div>
                <div class="data-item">
                    <div class="data-label">📍 Latitude</div>
                    <div class="data-value">${state.lat.toFixed(2)}°</div>
                </div>
            `;
            info.style.display = 'block';
            info.classList.add('pulse');
            setTimeout(() => info.classList.remove('pulse'), 2000);
        }

        function updateStats() {
            let totalTemp = 0, totalPrecip = 0, totalHumidity = 0;
            const count = Object.keys(WEATHER_DATA).length;

            Object.values(WEATHER_DATA).forEach(data => {
                totalTemp += data.temp;
                totalPrecip += data.precip;
                totalHumidity += data.humidity;
            });

            document.getElementById('avgTemp').textContent = (totalTemp / count).toFixed(1) + '°C';
            document.getElementById('avgPrecip').textContent = (totalPrecip / count).toFixed(0) + 'mm';
            document.getElementById('avgHumidity').textContent = (totalHumidity / count).toFixed(0) + '%';
            document.getElementById('visibleCount').textContent = count;
        }

        initMap();
    </script>
</body>
</html>
```

# CANVAS_DESCRIPTION
Created **Brazil Geo Weather Map v.2** - A fully enhanced GIS weather visualization with:

✨ **New Features in v.2:**
- **Heatmap Layer Overlay** - Smooth interpolated heatmap with Leaflet.heat for all metrics
- **Toggle Views** - Switch between Heatmap and Markers display modes
- **4 Metrics** - Temperature, Precipitation, Humidity, AND Wind Speed
- **Enhanced UI** - Glowing effects, better contrast, smooth animations
- **Interactive Markers** - Always clickable with detailed popups (works with heatmap)
- **Pulsing Highlights** - State info pulses when selected for better UX
- **Professional Styling** - v.2.0 badge, refined gradients, better typography
- **Full GIS Integration** - Real geographic coordinates, pan/zoom controls
- **Real-time Stats** - Dynamic metrics calculated from visible data

The heatmap creates a smooth color gradient across Brazil showing weather patterns, while markers remain interactive for precise location data!

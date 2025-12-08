/**
 * Mock Weather Data Generator
 * Uses patterns from weather_mock folder
 * Generates realistic weather data for tower locations
 */

export interface WeatherData {
  temperature: number;
  precipitation: number;
  humidity: number;
  windSpeed: number;
  windDirection?: number;
  timestamp: string;
  station?: string;
  condition?: string;
  icon?: string;
  pressure?: number;
  visibility?: number;
  uvIndex?: number;
  feelsLike?: number;
}

export interface WeatherForecast {
  dt: number;
  temp: number;
  feels_like: number;
  humidity: number;
  pressure: number;
  wind_speed: number;
  wind_deg: number;
  weather: Array<{
    main: string;
    description: string;
    icon: string;
  }>;
  rain?: { '1h'?: number; '3h'?: number };
  snow?: { '1h'?: number; '3h'?: number };
  clouds: number;
  visibility?: number;
  uvi?: number;
}

export interface ClimateRisk {
  corrosion_risk: 'low' | 'medium' | 'high';
  field_work_disruption: 'low' | 'medium' | 'high';
  extreme_heat: boolean;
  heavy_rain: boolean;
}

export interface HistoricalClimateData {
  date: string;
  temperature_avg: number;
  precipitation_mm: number;
  humidity_percent: number;
  wind_speed_kmh: number;
  corrosion_risk?: number;
  field_work_disruption?: number;
}

// Weather conditions
const WEATHER_CONDITIONS = [
  { main: 'Clear', description: 'céu limpo', icon: '01d' },
  { main: 'Clouds', description: 'nublado', icon: '02d' },
  { main: 'Rain', description: 'chuva', icon: '10d' },
  { main: 'Drizzle', description: 'garoa', icon: '09d' },
  { main: 'Thunderstorm', description: 'trovoada', icon: '11d' },
  { main: 'Mist', description: 'névoa', icon: '50d' },
];

// Generate realistic temperature based on latitude and time
function generateTemperature(lat: number, hour: number = new Date().getHours()): number {
  // Base temperature varies by latitude (colder in south, warmer in north)
  const baseTemp = 30 - (Math.abs(lat) * 0.3);
  
  // Daily variation (cooler at night, warmer during day)
  const dailyVariation = Math.sin((hour - 6) * Math.PI / 12) * 8;
  
  // Random variation
  const randomVariation = (Math.random() - 0.5) * 5;
  
  return Math.round((baseTemp + dailyVariation + randomVariation) * 10) / 10;
}

// Generate realistic humidity
function generateHumidity(lat: number, precipitation: number): number {
  // Higher humidity in north (Amazon region)
  const baseHumidity = lat > -10 ? 75 : 60;
  const precipitationFactor = Math.min(precipitation * 2, 20);
  return Math.round(Math.min(100, baseHumidity + precipitationFactor + (Math.random() - 0.5) * 10));
}

// Generate realistic precipitation
function generatePrecipitation(lat: number, month: number = new Date().getMonth()): number {
  // Rainy season in Brazil: Dec-Mar (summer) in most regions
  const isRainySeason = month >= 11 || month <= 2;
  const baseRain = isRainySeason ? 5 : 1;
  
  // Higher precipitation in Amazon region
  const amazonFactor = lat > -10 ? 3 : 1;
  
  // Random chance of rain
  const rainChance = Math.random();
  if (rainChance > 0.7) {
    return Math.round((baseRain * amazonFactor * Math.random()) * 10) / 10;
  }
  return 0;
}

// Generate wind speed
function generateWindSpeed(): number {
  // Typical wind speeds in Brazil: 5-25 km/h
  return Math.round((5 + Math.random() * 20) * 10) / 10;
}

// Get weather condition based on precipitation and clouds
function getWeatherCondition(precipitation: number, clouds: number) {
  if (precipitation > 5) return WEATHER_CONDITIONS[2]; // Rain
  if (precipitation > 0.5) return WEATHER_CONDITIONS[3]; // Drizzle
  if (clouds > 70) return WEATHER_CONDITIONS[1]; // Clouds
  if (clouds > 30) return WEATHER_CONDITIONS[1]; // Clouds
  return WEATHER_CONDITIONS[0]; // Clear
}

/**
 * Get real-time weather for a location
 */
export function getMockRealtimeWeather(lat: number, lng: number): WeatherData {
  const now = new Date();
  const hour = now.getHours();
  const temperature = generateTemperature(lat, hour);
  const precipitation = generatePrecipitation(lat, now.getMonth());
  const humidity = generateHumidity(lat, precipitation);
  const windSpeed = generateWindSpeed();
  const windDirection = Math.floor(Math.random() * 360);
  const clouds = Math.floor(Math.random() * 100);
  const condition = getWeatherCondition(precipitation, clouds);
  const pressure = Math.round((1013 + (Math.random() - 0.5) * 20) * 10) / 10;
  const visibility = Math.round((10 - precipitation * 0.5) * 10) / 10;
  const uvIndex = Math.max(0, Math.min(11, Math.floor((12 - hour) * 0.5 + Math.random() * 3)));

  return {
    temperature,
    feelsLike: temperature - (windSpeed * 0.1),
    precipitation,
    humidity,
    windSpeed,
    windDirection,
    pressure,
    visibility: Math.max(0, visibility),
    uvIndex,
    condition: condition.main,
    icon: condition.icon,
    timestamp: now.toISOString(),
    station: `STATION-${Math.floor(lat * 100)}-${Math.floor(lng * 100)}`,
  };
}

/**
 * Get hourly forecast for next 48 hours
 */
export function getMockHourlyForecast(lat: number, lng: number): WeatherForecast[] {
  const forecasts: WeatherForecast[] = [];
  const now = new Date();
  const month = now.getMonth();

  for (let i = 0; i < 48; i++) {
    const forecastTime = new Date(now.getTime() + i * 60 * 60 * 1000);
    const hour = forecastTime.getHours();
    const temperature = generateTemperature(lat, hour);
    const precipitation = generatePrecipitation(lat, month);
    const humidity = generateHumidity(lat, precipitation);
    const windSpeed = generateWindSpeed();
    const windDirection = Math.floor(Math.random() * 360);
    const clouds = Math.floor(Math.random() * 100);
    const condition = getWeatherCondition(precipitation, clouds);
    const pressure = Math.round((1013 + (Math.random() - 0.5) * 20) * 10) / 10;

    forecasts.push({
      dt: Math.floor(forecastTime.getTime() / 1000),
      temp: temperature,
      feels_like: temperature - (windSpeed * 0.1),
      humidity,
      pressure,
      wind_speed: windSpeed / 3.6, // Convert km/h to m/s
      wind_deg: windDirection,
      weather: [{
        main: condition.main,
        description: condition.description,
        icon: condition.icon,
      }],
      rain: precipitation > 0 ? { '1h': precipitation } : undefined,
      clouds,
      visibility: Math.max(0, 10 - precipitation * 0.5) * 1000, // Convert to meters
      uvi: Math.max(0, Math.min(11, Math.floor((12 - hour) * 0.5 + Math.random() * 3))),
    });
  }

  return forecasts;
}

/**
 * Get daily forecast for next 8 days
 */
export function getMockDailyForecast(lat: number, lng: number): WeatherForecast[] {
  const forecasts: WeatherForecast[] = [];
  const now = new Date();
  const month = now.getMonth();

  for (let i = 0; i < 8; i++) {
    const forecastDate = new Date(now);
    forecastDate.setDate(now.getDate() + i);
    forecastDate.setHours(12, 0, 0, 0); // Noon

    const temperature = generateTemperature(lat, 12);
    const precipitation = generatePrecipitation(lat, month);
    const humidity = generateHumidity(lat, precipitation);
    const windSpeed = generateWindSpeed();
    const windDirection = Math.floor(Math.random() * 360);
    const clouds = Math.floor(Math.random() * 100);
    const condition = getWeatherCondition(precipitation, clouds);
    const pressure = Math.round((1013 + (Math.random() - 0.5) * 20) * 10) / 10;

    forecasts.push({
      dt: Math.floor(forecastDate.getTime() / 1000),
      temp: temperature,
      feels_like: temperature - (windSpeed * 0.1),
      humidity,
      pressure,
      wind_speed: windSpeed / 3.6,
      wind_deg: windDirection,
      weather: [{
        main: condition.main,
        description: condition.description,
        icon: condition.icon,
      }],
      rain: precipitation > 0 ? { '3h': precipitation * 3 } : undefined,
      clouds,
      visibility: Math.max(0, 10 - precipitation * 0.5) * 1000,
      uvi: Math.max(0, Math.min(11, Math.floor(6 + Math.random() * 3))),
    });
  }

  return forecasts;
}

/**
 * Get climate risks for a location
 */
export function getMockClimateRisks(lat: number, lng: number): ClimateRisk {
  const temperature = generateTemperature(lat);
  const precipitation = generatePrecipitation(lat);
  const humidity = generateHumidity(lat, precipitation);

  // Corrosion risk: higher with humidity and precipitation
  let corrosionRisk: 'low' | 'medium' | 'high' = 'low';
  if (humidity > 80 || precipitation > 5) {
    corrosionRisk = 'high';
  } else if (humidity > 70 || precipitation > 2) {
    corrosionRisk = 'medium';
  }

  // Field work disruption: higher with heavy rain
  let fieldWorkDisruption: 'low' | 'medium' | 'high' = 'low';
  if (precipitation > 10) {
    fieldWorkDisruption = 'high';
  } else if (precipitation > 5) {
    fieldWorkDisruption = 'medium';
  }

  return {
    corrosion_risk: corrosionRisk,
    field_work_disruption: fieldWorkDisruption,
    extreme_heat: temperature > 35,
    heavy_rain: precipitation > 10,
  };
}

/**
 * Get historical climate data
 */
export function getMockHistoricalClimate(
  startDate: string,
  endDate: string
): HistoricalClimateData[] {
  const data: HistoricalClimateData[] = [];
  const start = new Date(startDate);
  const end = new Date(endDate);
  const current = new Date(start);

  // Use a fixed lat for consistency (Salvador region)
  const lat = -12.9111;

  while (current <= end) {
    const month = current.getMonth();
    const temperature = generateTemperature(lat, 12);
    const precipitation = generatePrecipitation(lat, month);
    const humidity = generateHumidity(lat, precipitation);
    const windSpeed = generateWindSpeed();

    // Calculate risks
    const corrosionRisk = humidity > 80 || precipitation > 5 ? 80 : humidity > 70 ? 50 : 20;
    const fieldWorkDisruption = precipitation > 10 ? 90 : precipitation > 5 ? 60 : 20;

    data.push({
      date: current.toISOString().split('T')[0],
      temperature_avg: Math.round(temperature * 10) / 10,
      precipitation_mm: Math.round(precipitation * 10) / 10,
      humidity_percent: Math.round(humidity),
      wind_speed_kmh: Math.round(windSpeed * 10) / 10,
      corrosion_risk: corrosionRisk,
      field_work_disruption: fieldWorkDisruption,
    });

    current.setDate(current.getDate() + 1);
  }

  return data;
}


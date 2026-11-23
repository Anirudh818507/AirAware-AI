/**
 * AirAware AI - API and Environmental Types Specification
 */

export type HealthStatusType = 'healthy' | 'degraded' | 'unhealthy';

export interface ServiceStatus {
  status: HealthStatusType;
  details?: string | null;
  latency_ms?: number | null;
}

export interface HealthResponse {
  status: HealthStatusType;
  project: string;
  version: string;
  environment: string;
  timestamp: string;
  services: Record<string, ServiceStatus>;
}

export interface ApiError {
  code: string;
  message: string;
  details?: unknown;
}

export interface ApiResponse<T> {
  data?: T;
  error?: ApiError;
  status: number;
}

/**
 * Live Air Quality Telemetry Types (Open-Meteo / CAMS)
 */
export interface Coordinates {
  latitude: number;
  longitude: number;
}

export interface GridCoordinates {
  latitude?: number | null;
  longitude?: number | null;
  elevation?: number | null;
}

export interface PollutantReadings {
  pm2_5: number | null;
  pm10: number | null;
  carbon_monoxide: number | null;
  nitrogen_dioxide: number | null;
  sulphur_dioxide: number | null;
  ozone: number | null;
}

export interface AirQualityIndices {
  european_aqi: number | null;
  us_aqi: number | null;
}

export interface AirQualityUnits {
  pm2_5: string;
  pm10: string;
  carbon_monoxide: string;
  nitrogen_dioxide: string;
  sulphur_dioxide: string;
  ozone: string;
  european_aqi: string;
  us_aqi: string;
}

export interface AttributionInfo {
  provider: string;
  data_source: string;
  license: string;
  is_model_estimate: boolean;
  disclaimer: string;
}

export interface AirQualityResponse {
  coordinates: Coordinates;
  grid_coordinates?: GridCoordinates | null;
  timestamp: string;
  timezone?: string | null;
  timezone_abbreviation?: string | null;
  utc_offset_seconds?: number | null;
  pollutants: PollutantReadings;
  indices: AirQualityIndices;
  units: AirQualityUnits;
  attribution: AttributionInfo;
}

/**
 * Environmental Standards & Pollutant Metadata
 * Reference models for urban air pollution monitoring
 */
export interface AQICategory {
  name: string;
  min: number;
  max: number;
  color: string;
  textColor: string;
  bgLight: string;
  description: string;
  healthImplications: string;
}

export interface PollutantStandard {
  code: 'PM2.5' | 'PM10' | 'NO2' | 'O3' | 'CO' | 'SO2';
  name: string;
  unit: string;
  primarySources: string[];
  whoSafeThreshold: string;
  description: string;
}

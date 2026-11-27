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

/**
 * Milestone 4: AI Environmental Assistant Types
 */
export interface AIAssistantRequest {
  question: string;
  latitude: number;
  longitude: number;
  user_type?: string | null;
  activity?: string | null;
}

export interface AIAssistantResponse {
  answer: string;
  timestamp: string;
  ai_provider: string;
  is_fallback: boolean;
}

/**
 * Milestone 5: Personalized Daily Routine Generator Types
 */
export type RoutineSuitability = 'safe' | 'moderate' | 'avoid_outdoor';

export interface RoutineItem {
  activity: string;
  time_of_day: string;
  suitability: RoutineSuitability;
  recommendation: string;
  indoor_alternative?: string | null;
}

export interface AirQualityBaseline {
  aqi_scale: string;
  aqi_value?: number | null;
  pm2_5?: number | null;
  pm10?: number | null;
  timestamp: string;
  is_model_estimate: boolean;
}

export interface DailyRoutineRequest {
  latitude: number;
  longitude: number;
  planned_activities: string[];
  user_type?: string | null;
  health_sensitivities?: string | null;
}

export interface DailyRoutineResponse {
  summary: string;
  air_quality_baseline: AirQualityBaseline;
  routine_schedule: RoutineItem[];
  general_precautions: string[];
  disclaimer: string;
  ai_provider: string;
  is_fallback: boolean;
}

/**
 * Milestone 6: Indoor Air Quality Advisor Types
 */
export interface OutdoorAirContext {
  aqi_scale: string;
  aqi_value?: number | null;
  pm2_5?: number | null;
  pm10?: number | null;
  ozone?: number | null;
  nitrogen_dioxide?: number | null;
  carbon_monoxide?: number | null;
  sulphur_dioxide?: number | null;
  timestamp: string;
  is_model_estimate: boolean;
  is_data_complete?: boolean;
}

export type WindowPolicy =
  | 'keep_closed'
  | 'use_exhaust_fan_targeted'
  | 'open_for_fresh_air_optional'
  | 'keep_closed_and_filter';

export interface VentilationGuidance {
  window_policy: WindowPolicy;
  recommendation: string;
  priority_action: string;
}

export type PurifierMode =
  | 'run_high'
  | 'run_auto_normal'
  | 'run_low_optional'
  | 'strongly_recommended_to_acquire'
  | 'optional';

export interface PurifierGuidance {
  recommended_mode: PurifierMode;
  guidance: string;
}

export interface SourceMitigation {
  priority_controls: string[];
}

export type IndoorRiskLevel = 'low' | 'moderate' | 'high' | 'critical';

export interface IndoorAdvisorRequest {
  latitude: number;
  longitude: number;
  room_type?: string | null;
  ventilation_type?: string | null;
  has_air_purifier: boolean;
  active_indoor_sources?: string[];
  vulnerable_occupants?: string[] | null;
}

export interface IndoorAdvisorResponse {
  outdoor_context: OutdoorAirContext;
  estimated_indoor_risk: IndoorRiskLevel;
  summary: string;
  ventilation: VentilationGuidance;
  purifier: PurifierGuidance;
  source_mitigation: SourceMitigation;
  general_tips: string[];
  disclaimer: string;
  ai_provider: string;
  is_fallback: boolean;
}

/**
 * Milestone 7: Sustainable Activity & Travel Alternatives Types
 */
export type ModalCategory =
  | 'public_transit'
  | 'active_mobility'
  | 'carpool_shared'
  | 'micro_mobility_electric'
  | 'trip_consolidation'
  | 'digital_remote';

export type EmissionReductionTier = 'high_reduction' | 'moderate_reduction' | 'low_reduction';

export type ExposureConcernLevel =
  | 'lower_exposure_concern'
  | 'caution_advised'
  | 'avoid_outdoor_exertion';

export type RecommendedModeCategory =
  | 'enclosed_public_transit'
  | 'active_green_travel'
  | 'shared_clean_mobility'
  | 'remote_or_consolidate';

export interface AlternativeOption {
  title: string;
  category: ModalCategory;
  emission_reduction_tier: EmissionReductionTier;
  exposure_concern_level: ExposureConcernLevel;
  suitability_reason: string;
  environmental_benefit: string;
  practical_tradeoffs: string;
}

export interface SustainableAlternativesRequest {
  latitude: number;
  longitude: number;
  activity_type?: string | null;
  current_mode?: string | null;
  distance_km?: number;
  urgency?: string | null;
  user_context?: string | null;
  health_sensitivities?: string | null;
}

export interface SustainableAlternativesResponse {
  outdoor_context: OutdoorAirContext;
  trip_summary: string;
  overall_exposure_concern: ExposureConcernLevel;
  recommended_mode_category: RecommendedModeCategory;
  alternatives: AlternativeOption[];
  immediate_eco_action: string;
  disclaimer: string;
  ai_provider: string;
  is_fallback: boolean;
}

/**
 * Milestone 8: Personal Environmental Impact Tracker Types
 */
export type FactorProvenance = 'modeled_zero' | 'source_unverified' | 'assumed';

export type TravelMode =
  | 'solo_car'
  | 'motorcycle_scooter'
  | 'ride_hailing_cab'
  | 'walking'
  | 'bicycle'
  | 'e_bike'
  | 'city_bus'
  | 'metro_rail'
  | 'carpool_2'
  | 'carpool_3_plus';

export interface FactorMetadata {
  mode: TravelMode;
  co2_grams_per_pkm: number;
  provenance: FactorProvenance;
  occupancy_basis: number;
  unit: string;
  description: string;
}

export interface FactorCatalogResponse {
  factors: Record<string, FactorMetadata>;
  disclaimer: string;
}

export interface TrackerSessionResponse {
  token: string;
  created_at: string;
  message: string;
}

export interface TripLogRequest {
  activity_type?: string;
  baseline_mode: TravelMode;
  chosen_mode: TravelMode;
  distance_km: number;
  notes?: string | null;
}

export interface TripLogResponse {
  id: number;
  activity_type: string;
  baseline_mode: TravelMode;
  chosen_mode: TravelMode;
  distance_km: number;
  baseline_co2_grams: number;
  chosen_co2_grams: number;
  emissions_change_co2_grams: number;
  avoided_co2_grams: number;
  avoided_co2_kg: number;
  notes?: string | null;
  created_at: string;
  disclaimer: string;
}

export interface ModeImpactSummary {
  chosen_mode: TravelMode;
  trips_count: number;
  distance_km: number;
  avoided_co2_grams: number;
  avoided_co2_kg: number;
}

export interface ImpactEquivalencies {
  urban_car_km_avoided: number;
  calculation_basis: string;
}

export interface CumulativeImpactResponse {
  total_trips: number;
  total_distance_km: number;
  total_avoided_co2_grams: number;
  total_avoided_co2_kg: number;
  equivalencies: ImpactEquivalencies;
  mode_breakdown: ModeImpactSummary[];
  disclaimer: string;
}

export interface ResetResponse {
  message: string;
  deleted_trips_count: number;
}

export interface RevokeResponse {
  message: string;
  revoked_at: string;
  deleted_trips_count: number;
}

export interface TripDeleteResponse {
  message: string;
  trip_id: number;
}

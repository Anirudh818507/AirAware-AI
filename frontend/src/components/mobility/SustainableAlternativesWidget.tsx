import React, { useState } from 'react';
import {
  Leaf,
  ChevronDown,
  Loader2,
  XCircle,
  ShieldAlert,
  AlertTriangle,
  CheckCircle2,
  TrendingDown,
  Bus,
  Bike,
  Users,
  Zap,
  PackageX,
  Laptop,
  Info,
} from 'lucide-react';
import { sustainableAlternativesApi } from '../../services/api';
import {
  SustainableAlternativesResponse,
  AlternativeOption,
  ExposureConcernLevel,
  RecommendedModeCategory,
} from '../../types/api';
import { LocationCoordinates } from '../dashboard/LocationSelector';
import { AirQualityResponse } from '../../types/api';

// ─── Types ───────────────────────────────────────────────────────────────────

interface Props {
  currentLocation: LocationCoordinates;
  airQuality: AirQualityResponse | null;
}

// ─── Label Maps ──────────────────────────────────────────────────────────────

const ACTIVITY_OPTIONS = [
  { value: 'commute', label: 'Commute' },
  { value: 'errand', label: 'Errand' },
  { value: 'shopping', label: 'Shopping' },
  { value: 'leisure_trip', label: 'Leisure Trip' },
  { value: 'daily_travel', label: 'Daily Travel' },
];

const CURRENT_MODE_OPTIONS = [
  { value: 'solo_car', label: 'Solo Car' },
  { value: 'ride_hailing_cab', label: 'Ride-Hailing / Cab' },
  { value: 'motorcycle_scooter', label: 'Motorcycle / Scooter' },
  { value: 'delivery_service', label: 'Delivery Service' },
  { value: 'walking_biking', label: 'Walking / Biking' },
];

const URGENCY_OPTIONS = [
  { value: 'flexible', label: 'Flexible' },
  { value: 'normal', label: 'Normal' },
  { value: 'urgent', label: 'Urgent' },
];

const EXPOSURE_LABELS: Record<ExposureConcernLevel, { label: string; color: string; Icon: React.ElementType }> = {
  lower_exposure_concern: { label: 'Lower Exposure Concern', color: 'text-emerald-400', Icon: CheckCircle2 },
  caution_advised: { label: 'Caution Advised', color: 'text-amber-400', Icon: AlertTriangle },
  avoid_outdoor_exertion: { label: 'Avoid Outdoor Exertion', color: 'text-rose-400', Icon: ShieldAlert },
};

const RECOMMENDED_MODE_LABELS: Record<RecommendedModeCategory, string> = {
  enclosed_public_transit: 'Enclosed Public Transit',
  active_green_travel: 'Active Green Travel',
  shared_clean_mobility: 'Shared Clean Mobility',
  remote_or_consolidate: 'Remote / Consolidate Trips',
};

const MODAL_CATEGORY_ICONS: Record<string, React.ElementType> = {
  public_transit: Bus,
  active_mobility: Bike,
  carpool_shared: Users,
  micro_mobility_electric: Zap,
  trip_consolidation: PackageX,
  digital_remote: Laptop,
};

const EMISSION_TIER_STYLES: Record<string, { label: string; bg: string; text: string; border: string }> = {
  high_reduction: { label: 'High Reduction', bg: 'bg-emerald-500/10', text: 'text-emerald-400', border: 'border-emerald-500/30' },
  moderate_reduction: { label: 'Moderate Reduction', bg: 'bg-amber-500/10', text: 'text-amber-400', border: 'border-amber-500/30' },
  low_reduction: { label: 'Low Reduction', bg: 'bg-slate-700/40', text: 'text-slate-400', border: 'border-slate-600/50' },
};

// ─── Subcomponents ────────────────────────────────────────────────────────────

function ExposureBadge({ level }: { level: ExposureConcernLevel }) {
  const style = EXPOSURE_LABELS[level] ?? EXPOSURE_LABELS['caution_advised'];
  const { label, color, Icon } = style;
  return (
    <span className={`inline-flex items-center gap-1.5 text-sm font-semibold ${color}`}>
      <Icon className="w-4 h-4" />
      {label}
    </span>
  );
}

function AlternativeCard({ alt }: { alt: AlternativeOption }) {
  const [expanded, setExpanded] = useState(false);
  const CategoryIcon = MODAL_CATEGORY_ICONS[alt.category] ?? Leaf;
  const tierStyle = EMISSION_TIER_STYLES[alt.emission_reduction_tier] ?? EMISSION_TIER_STYLES['low_reduction'];
  const expStyle = EXPOSURE_LABELS[alt.exposure_concern_level as ExposureConcernLevel];

  return (
    <div className="rounded-xl bg-slate-800/50 border border-slate-700/60 overflow-hidden">
      <div className="p-4 space-y-3">
        {/* Header row */}
        <div className="flex items-start gap-3">
          <div className="w-9 h-9 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center flex-shrink-0">
            <CategoryIcon className="w-4 h-4" />
          </div>
          <div className="flex-1 min-w-0">
            <p className="text-sm font-semibold text-white leading-tight">{alt.title}</p>
            <p className="text-xs text-slate-500 mt-0.5 capitalize">
              {alt.category.replace(/_/g, ' ')}
            </p>
          </div>
        </div>

        {/* Badges */}
        <div className="flex flex-wrap gap-2">
          <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full border ${tierStyle.bg} ${tierStyle.text} ${tierStyle.border}`}>
            {tierStyle.label}
          </span>
          {expStyle && (
            <span className={`text-[10px] font-semibold px-2 py-0.5 rounded-full inline-flex items-center gap-1 ${expStyle.color} bg-slate-900/60 border border-slate-700`}>
              <expStyle.Icon className="w-2.5 h-2.5" />
              {expStyle.label}
            </span>
          )}
        </div>

        {/* Suitability Reason */}
        <p className="text-sm text-slate-300 leading-relaxed">{alt.suitability_reason}</p>

        {/* Expandable details */}
        <button
          type="button"
          onClick={() => setExpanded((v) => !v)}
          className="text-xs text-emerald-400 hover:text-emerald-300 font-medium transition-colors flex items-center gap-1"
        >
          {expanded ? 'Hide details' : 'Show details'}
          <ChevronDown className={`w-3 h-3 transition-transform ${expanded ? 'rotate-180' : ''}`} />
        </button>

        {expanded && (
          <div className="space-y-3 pt-1 border-t border-slate-700/40">
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wide text-emerald-500 mb-1">
                Environmental Benefit
              </p>
              <p className="text-xs text-slate-300">{alt.environmental_benefit}</p>
            </div>
            <div>
              <p className="text-[10px] font-semibold uppercase tracking-wide text-amber-500 mb-1">
                Practical Trade-offs
              </p>
              <p className="text-xs text-slate-300">{alt.practical_tradeoffs}</p>
            </div>
          </div>
        )}
      </div>
    </div>
  );
}

// ─── Main Component ───────────────────────────────────────────────────────────

export const SustainableAlternativesWidget: React.FC<Props> = ({
  currentLocation,
  airQuality,
}) => {
  // Form state
  const [activityType, setActivityType] = useState('commute');
  const [currentMode, setCurrentMode] = useState('solo_car');
  const [distanceKm, setDistanceKm] = useState<string>('5');
  const [urgency, setUrgency] = useState('normal');
  const [userContext, setUserContext] = useState('');
  const [healthSensitivities, setHealthSensitivities] = useState('');
  const [distanceError, setDistanceError] = useState<string | null>(null);

  // Result / UI state
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<SustainableAlternativesResponse | null>(null);

  const validateDistance = (val: string): boolean => {
    const n = parseFloat(val);
    if (isNaN(n) || n < 0.1 || n > 500) {
      setDistanceError('Distance must be between 0.1 km and 500 km');
      return false;
    }
    setDistanceError(null);
    return true;
  };

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!validateDistance(distanceKm)) return;

    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const payload = {
        latitude: currentLocation.latitude,
        longitude: currentLocation.longitude,
        activity_type: activityType,
        current_mode: currentMode,
        distance_km: parseFloat(distanceKm),
        urgency,
        user_context: userContext.trim() || undefined,
        health_sensitivities: healthSensitivities.trim() || undefined,
      };

      const data = await sustainableAlternativesApi.getRecommendations(payload);
      setResult(data);
    } catch (err: unknown) {
      setError(
        err instanceof Error
          ? err.message
          : 'Failed to get sustainable travel recommendations. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
  };

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl backdrop-blur-xl shadow-lg overflow-hidden">
      {/* Header */}
      <div className="px-6 pt-6 pb-4 border-b border-slate-800/60">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center flex-shrink-0">
            <Leaf className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h2 className="text-lg font-bold text-white leading-tight">
                Sustainable Travel Alternatives
              </h2>
              <span className="text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
                Milestone 7
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Modal shift recommendations evaluated against live US EPA AQI exposure
            </p>
          </div>
        </div>

        {/* Outdoor context strip */}
        {airQuality && (
          <div className="mt-4 p-3 rounded-xl bg-slate-950/50 border border-slate-800/80 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
            <span className="font-medium text-slate-300">{currentLocation.name}</span>
            <div className="flex items-center gap-4 font-mono">
              <span>
                US AQI:{' '}
                <span className="text-emerald-400 font-semibold">
                  {airQuality.indices.us_aqi ?? 'N/A'}
                </span>
              </span>
              <span>
                PM2.5:{' '}
                <span className="text-emerald-400 font-semibold">
                  {airQuality.pollutants.pm2_5 != null
                    ? `${airQuality.pollutants.pm2_5.toFixed(1)} µg/m³`
                    : 'N/A'}
                </span>
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Form */}
      {!result && (
        <form onSubmit={handleSubmit} className="p-6 space-y-5">
          {/* Activity Type + Current Mode */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="block text-sm font-semibold text-slate-200">Activity Type</label>
              <div className="relative">
                <select
                  value={activityType}
                  onChange={(e) => setActivityType(e.target.value)}
                  className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-4 py-2.5 pr-10 appearance-none focus:outline-none focus:ring-2 focus:ring-emerald-500/40 focus:border-emerald-500/60 cursor-pointer"
                >
                  {ACTIVITY_OPTIONS.map(({ value, label }) => (
                    <option key={value} value={value}>{label}</option>
                  ))}
                </select>
                <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500 pointer-events-none" />
              </div>
            </div>
            <div className="space-y-2">
              <label className="block text-sm font-semibold text-slate-200">Current Planned Mode</label>
              <div className="relative">
                <select
                  value={currentMode}
                  onChange={(e) => setCurrentMode(e.target.value)}
                  className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-4 py-2.5 pr-10 appearance-none focus:outline-none focus:ring-2 focus:ring-emerald-500/40 focus:border-emerald-500/60 cursor-pointer"
                >
                  {CURRENT_MODE_OPTIONS.map(({ value, label }) => (
                    <option key={value} value={value}>{label}</option>
                  ))}
                </select>
                <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500 pointer-events-none" />
              </div>
            </div>
          </div>

          {/* Distance + Urgency */}
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
            <div className="space-y-2">
              <label className="block text-sm font-semibold text-slate-200">
                Distance <span className="text-slate-500 font-normal">(km)</span>
              </label>
              <input
                type="number"
                value={distanceKm}
                min={0.1}
                max={500}
                step={0.1}
                onChange={(e) => {
                  setDistanceKm(e.target.value);
                  if (distanceError) validateDistance(e.target.value);
                }}
                className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500/40 focus:border-emerald-500/60"
                placeholder="e.g. 5.0"
              />
              {distanceError && (
                <p className="text-xs text-rose-400">{distanceError}</p>
              )}
            </div>
            <div className="space-y-2">
              <label className="block text-sm font-semibold text-slate-200">Urgency / Flexibility</label>
              <div className="relative">
                <select
                  value={urgency}
                  onChange={(e) => setUrgency(e.target.value)}
                  className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-4 py-2.5 pr-10 appearance-none focus:outline-none focus:ring-2 focus:ring-emerald-500/40 focus:border-emerald-500/60 cursor-pointer"
                >
                  {URGENCY_OPTIONS.map(({ value, label }) => (
                    <option key={value} value={value}>{label}</option>
                  ))}
                </select>
                <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500 pointer-events-none" />
              </div>
            </div>
          </div>

          {/* User Context */}
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-slate-200">
              Trip Context{' '}
              <span className="text-xs text-slate-500 font-normal">(optional, max 100 chars)</span>
            </label>
            <input
              type="text"
              value={userContext}
              maxLength={100}
              onChange={(e) => setUserContext(e.target.value)}
              placeholder="e.g. traveling with luggage, solo commuter, carrying groceries"
              className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500/40 focus:border-emerald-500/60 placeholder:text-slate-600"
            />
          </div>

          {/* Health Sensitivities */}
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-slate-200">
              Health Sensitivities{' '}
              <span className="text-xs text-slate-500 font-normal">(optional)</span>
            </label>
            <div className="flex items-center gap-1.5 text-xs text-slate-500 mb-1">
              <Info className="w-3.5 h-3.5 flex-shrink-0" />
              <span>Not logged or stored — used only for this response</span>
            </div>
            <input
              type="text"
              value={healthSensitivities}
              maxLength={100}
              onChange={(e) => setHealthSensitivities(e.target.value)}
              placeholder="e.g. asthma, senior, respiratory condition"
              className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-4 py-2.5 focus:outline-none focus:ring-2 focus:ring-emerald-500/40 focus:border-emerald-500/60 placeholder:text-slate-600"
            />
          </div>

          {/* Error */}
          {error && (
            <div className="p-4 rounded-xl bg-rose-950/40 border border-rose-700/50 text-rose-300 text-sm flex items-start gap-2">
              <XCircle className="w-4 h-4 mt-0.5 flex-shrink-0" />
              <span>{error}</span>
            </div>
          )}

          {/* Submit */}
          <button
            type="submit"
            disabled={loading || !!distanceError}
            className="w-full flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-emerald-600 hover:bg-emerald-500 disabled:opacity-60 disabled:cursor-not-allowed text-white font-semibold text-sm transition-colors shadow-lg shadow-emerald-900/40"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Analysing Travel Options…
              </>
            ) : (
              <>
                <TrendingDown className="w-4 h-4" />
                Get Sustainable Alternatives
              </>
            )}
          </button>
        </form>
      )}

      {/* Result Panel */}
      {result && (
        <div className="p-6 space-y-6">
          {/* Exposure + Mode Summary */}
          <div className="space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-3">
              <ExposureBadge level={result.overall_exposure_concern} />
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <span className="font-mono">
                  {result.is_fallback ? 'Deterministic Engine' : result.ai_provider}
                </span>
                {result.is_fallback && (
                  <span className="px-1.5 py-0.5 rounded-md bg-amber-500/10 border border-amber-500/20 text-amber-400 text-[10px] font-semibold uppercase">
                    Fallback
                  </span>
                )}
              </div>
            </div>

            <div className="p-3 rounded-xl bg-slate-800/50 border border-slate-700/60 flex items-center gap-2 text-sm">
              <span className="text-slate-400 text-xs uppercase tracking-wide font-semibold">Recommended Mode:</span>
              <span className="text-emerald-400 font-semibold">
                {RECOMMENDED_MODE_LABELS[result.recommended_mode_category] ?? result.recommended_mode_category}
              </span>
            </div>

            <p className="text-sm text-slate-300 leading-relaxed">{result.trip_summary}</p>

            {/* Telemetry strip */}
            <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800 grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div>
                <span className="text-slate-500 block">US EPA AQI</span>
                <span className="text-emerald-400 font-semibold font-mono">
                  {result.outdoor_context.aqi_value ?? 'N/A'}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block">PM2.5 µg/m³</span>
                <span className="text-emerald-400 font-semibold font-mono">
                  {result.outdoor_context.pm2_5?.toFixed(1) ?? 'N/A'}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block">PM10 µg/m³</span>
                <span className="text-emerald-400 font-semibold font-mono">
                  {result.outdoor_context.pm10?.toFixed(1) ?? 'N/A'}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block">NO₂ µg/m³</span>
                <span className="text-emerald-400 font-semibold font-mono">
                  {result.outdoor_context.nitrogen_dioxide?.toFixed(1) ?? 'N/A'}
                </span>
              </div>
            </div>
            {result.outdoor_context.is_model_estimate && (
              <p className="text-[10px] text-slate-600">
                ⚠ Outdoor telemetry from spatial atmospheric model estimates · Not Indian NAQI
              </p>
            )}
          </div>

          {/* Immediate Eco Action */}
          <div className="p-4 rounded-xl bg-emerald-500/5 border border-emerald-500/20">
            <p className="text-[10px] font-semibold uppercase tracking-wide text-emerald-400 mb-1">
              Immediate Eco Action
            </p>
            <p className="text-sm text-slate-200">{result.immediate_eco_action}</p>
          </div>

          {/* Alternatives */}
          <div className="space-y-3">
            <h3 className="text-sm font-semibold text-slate-200">
              Recommended Alternatives ({result.alternatives.length})
            </h3>
            {result.alternatives.map((alt, i) => (
              <AlternativeCard key={i} alt={alt} />
            ))}
          </div>

          {/* Mandatory Disclaimer */}
          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-700/40">
            <div className="flex items-start gap-2">
              <ShieldAlert className="w-4 h-4 text-slate-500 flex-shrink-0 mt-0.5" />
              <p className="text-[11px] text-slate-500 leading-relaxed">{result.disclaimer}</p>
            </div>
          </div>

          {/* New assessment */}
          <button
            type="button"
            onClick={handleReset}
            className="w-full flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl border border-slate-700 text-slate-300 hover:border-slate-600 hover:text-white text-sm font-medium transition-colors"
          >
            New Assessment
          </button>
        </div>
      )}
    </div>
  );
};

export default SustainableAlternativesWidget;

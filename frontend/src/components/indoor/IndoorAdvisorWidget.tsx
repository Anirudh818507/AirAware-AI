import React, { useState } from 'react';
import {
  Home,
  Wind,
  Zap,
  ShieldAlert,
  CheckCircle2,
  AlertTriangle,
  XCircle,
  ChevronDown,
  ChevronRight,
  Loader2,
  Info,
  Flame,
  Trash2,
} from 'lucide-react';
import { indoorAdvisorApi } from '../../services/api';
import { IndoorAdvisorResponse } from '../../types/api';
import { LocationCoordinates } from '../dashboard/LocationSelector';
import { AirQualityResponse } from '../../types/api';

// ─── Types ───────────────────────────────────────────────────────────────────

interface Props {
  currentLocation: LocationCoordinates;
  airQuality: AirQualityResponse | null;
}

type RoomType =
  | 'general_living_area'
  | 'bedroom'
  | 'kitchen'
  | 'living_room'
  | 'home_office';

type VentilationType =
  | 'natural_windows'
  | 'closed_ac'
  | 'mechanical_exhaust';

type IndoorSource =
  | 'cooking'
  | 'incense'
  | 'smoking'
  | 'cleaning_solvents'
  | 'candles';

type VulnerableOccupant = 'infant' | 'elderly' | 'asthma';

// ─── Label Maps ──────────────────────────────────────────────────────────────

const ROOM_LABELS: Record<RoomType, string> = {
  general_living_area: 'General Living Area',
  bedroom: 'Bedroom',
  kitchen: 'Kitchen',
  living_room: 'Living Room',
  home_office: 'Home Office',
};

const VENTILATION_LABELS: Record<VentilationType, string> = {
  natural_windows: 'Natural Windows',
  closed_ac: 'Closed A/C',
  mechanical_exhaust: 'Mechanical Exhaust',
};

const WINDOW_POLICY_LABELS: Record<string, string> = {
  keep_closed: 'Keep Windows Closed',
  use_exhaust_fan_targeted: 'Use Exhaust Fan (Targeted)',
  open_for_fresh_air_optional: 'Open for Fresh Air (Optional)',
  keep_closed_and_filter: 'Keep Closed & Filter Air',
};

const PURIFIER_MODE_LABELS: Record<string, string> = {
  run_high: 'Run on High',
  run_auto_normal: 'Run on Auto / Normal',
  run_low_optional: 'Run on Low (Optional)',
  strongly_recommended_to_acquire: 'Strongly Recommended — Acquire Purifier',
  optional: 'Optional',
};

const SOURCE_CHIPS: { id: IndoorSource; label: string }[] = [
  { id: 'cooking', label: 'Cooking' },
  { id: 'incense', label: 'Incense' },
  { id: 'smoking', label: 'Smoking' },
  { id: 'cleaning_solvents', label: 'Cleaning Solvents' },
  { id: 'candles', label: 'Candles' },
];

const OCCUPANT_CHIPS: { id: VulnerableOccupant; label: string }[] = [
  { id: 'infant', label: 'Infant' },
  { id: 'elderly', label: 'Elderly' },
  { id: 'asthma', label: 'Asthma / Respiratory' },
];

// ─── Risk Badge ───────────────────────────────────────────────────────────────

function RiskBadge({ risk }: { risk: string }) {
  const map: Record<
    string,
    { label: string; bg: string; text: string; border: string; Icon: React.ElementType }
  > = {
    low: {
      label: 'Low Risk',
      bg: 'bg-emerald-500/10',
      text: 'text-emerald-400',
      border: 'border-emerald-500/30',
      Icon: CheckCircle2,
    },
    moderate: {
      label: 'Moderate Risk',
      bg: 'bg-amber-500/10',
      text: 'text-amber-400',
      border: 'border-amber-500/30',
      Icon: AlertTriangle,
    },
    high: {
      label: 'High Risk',
      bg: 'bg-orange-500/10',
      text: 'text-orange-400',
      border: 'border-orange-500/30',
      Icon: ShieldAlert,
    },
    critical: {
      label: 'Critical Risk',
      bg: 'bg-rose-500/10',
      text: 'text-rose-400',
      border: 'border-rose-500/30',
      Icon: XCircle,
    },
  };

  const style = map[risk] ?? map['moderate'];
  const { label, bg, text, border, Icon } = style;

  return (
    <span
      className={`inline-flex items-center gap-1.5 px-3 py-1.5 rounded-full text-sm font-semibold ${bg} ${text} border ${border}`}
    >
      <Icon className="w-4 h-4" />
      {label}
    </span>
  );
}

// ─── Chip Toggle ──────────────────────────────────────────────────────────────

function ChipToggle({
  id,
  label,
  selected,
  onToggle,
  colorClass = 'bg-teal-500/10 border-teal-500/30 text-teal-300',
}: {
  id: string;
  label: string;
  selected: boolean;
  onToggle: (id: string) => void;
  colorClass?: string;
}) {
  return (
    <button
      type="button"
      onClick={() => onToggle(id)}
      className={`text-xs font-medium px-3 py-1.5 rounded-lg border transition-all ${
        selected
          ? colorClass
          : 'bg-slate-800/60 border-slate-700 text-slate-400 hover:border-slate-600'
      }`}
    >
      {label}
    </button>
  );
}

// ─── Main Component ───────────────────────────────────────────────────────────

export const IndoorAdvisorWidget: React.FC<Props> = ({
  currentLocation,
  airQuality,
}) => {
  // Form state
  const [roomType, setRoomType] = useState<RoomType>('general_living_area');
  const [ventilationType, setVentilationType] = useState<VentilationType>('natural_windows');
  const [hasAirPurifier, setHasAirPurifier] = useState(false);
  const [activeSources, setActiveSources] = useState<IndoorSource[]>([]);
  const [vulnerableOccupants, setVulnerableOccupants] = useState<VulnerableOccupant[]>([]);

  // Result / UI state
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState<string | null>(null);
  const [result, setResult] = useState<IndoorAdvisorResponse | null>(null);
  const [showTips, setShowTips] = useState(false);

  // Toggle helpers
  const toggleSource = (src: string) => {
    const s = src as IndoorSource;
    setActiveSources((prev) =>
      prev.includes(s) ? prev.filter((x) => x !== s) : [...prev, s]
    );
  };

  const toggleOccupant = (occ: string) => {
    const o = occ as VulnerableOccupant;
    setVulnerableOccupants((prev) =>
      prev.includes(o) ? prev.filter((x) => x !== o) : [...prev, o]
    );
  };

  // Submit
  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    setError(null);
    setResult(null);

    try {
      const payload = {
        latitude: currentLocation.latitude,
        longitude: currentLocation.longitude,
        room_type: roomType,
        ventilation_type: ventilationType,
        has_air_purifier: hasAirPurifier,
        active_indoor_sources: activeSources.length > 0 ? activeSources : [],
        vulnerable_occupants: vulnerableOccupants.length > 0 ? vulnerableOccupants : undefined,
      };

      const data = await indoorAdvisorApi.getAdvice(payload);
      setResult(data);
      setShowTips(false);
    } catch (err: unknown) {
      setError(
        err instanceof Error
          ? err.message
          : 'Failed to get indoor air quality assessment. Please try again.'
      );
    } finally {
      setLoading(false);
    }
  };

  const handleReset = () => {
    setResult(null);
    setError(null);
  };

  // ─── Render ────────────────────────────────────────────────────────────────

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl backdrop-blur-xl shadow-lg overflow-hidden">
      {/* Header */}
      <div className="px-6 pt-6 pb-4 border-b border-slate-800/60">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-teal-500/10 border border-teal-500/20 text-teal-400 flex items-center justify-center flex-shrink-0">
            <Home className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center gap-2 flex-wrap">
              <h2 className="text-lg font-bold text-white leading-tight">
                Indoor Air Quality Advisor
              </h2>
              <span className="text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full bg-teal-500/10 text-teal-400 border border-teal-500/20">
                Milestone 6
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Room-by-room risk evaluation · Ventilation directives · Purifier guidance
            </p>
          </div>
        </div>

        {/* Outdoor context strip */}
        {airQuality && (
          <div className="mt-4 p-3 rounded-xl bg-slate-950/50 border border-slate-800/80 flex flex-wrap items-center justify-between gap-2 text-xs text-slate-400">
            <span className="font-medium text-slate-300">{currentLocation.name}</span>
            <div className="flex items-center gap-4 font-mono">
              <span>
                PM2.5:{' '}
                <span className="text-teal-400 font-semibold">
                  {airQuality.pollutants.pm2_5 != null
                    ? `${airQuality.pollutants.pm2_5.toFixed(1)} µg/m³`
                    : 'N/A'}
                </span>
              </span>
              <span>
                US AQI:{' '}
                <span className="text-teal-400 font-semibold">
                  {airQuality.indices.us_aqi ?? 'N/A'}
                </span>
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Form */}
      {!result && (
        <form onSubmit={handleSubmit} className="p-6 space-y-6">
          {/* Room Type */}
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-slate-200">
              Room Type
            </label>
            <div className="relative">
              <select
                value={roomType}
                onChange={(e) => setRoomType(e.target.value as RoomType)}
                className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-4 py-2.5 pr-10 appearance-none focus:outline-none focus:ring-2 focus:ring-teal-500/40 focus:border-teal-500/60 cursor-pointer"
              >
                {(Object.keys(ROOM_LABELS) as RoomType[]).map((k) => (
                  <option key={k} value={k}>
                    {ROOM_LABELS[k]}
                  </option>
                ))}
              </select>
              <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500 pointer-events-none" />
            </div>
          </div>

          {/* Ventilation Type */}
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-slate-200">
              Ventilation Setup
            </label>
            <div className="relative">
              <select
                value={ventilationType}
                onChange={(e) => setVentilationType(e.target.value as VentilationType)}
                className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-4 py-2.5 pr-10 appearance-none focus:outline-none focus:ring-2 focus:ring-teal-500/40 focus:border-teal-500/60 cursor-pointer"
              >
                {(Object.keys(VENTILATION_LABELS) as VentilationType[]).map((k) => (
                  <option key={k} value={k}>
                    {VENTILATION_LABELS[k]}
                  </option>
                ))}
              </select>
              <ChevronDown className="absolute right-3 top-1/2 -translate-y-1/2 w-4 h-4 text-slate-500 pointer-events-none" />
            </div>
          </div>

          {/* Air Purifier Toggle */}
          <div className="flex items-center justify-between p-4 rounded-xl bg-slate-800/50 border border-slate-700/60">
            <div>
              <p className="text-sm font-semibold text-slate-200">Air Purifier Present</p>
              <p className="text-xs text-slate-500 mt-0.5">HEPA or equivalent, operational</p>
            </div>
            <button
              type="button"
              onClick={() => setHasAirPurifier((v) => !v)}
              className={`relative w-12 h-6 rounded-full transition-colors focus:outline-none focus:ring-2 focus:ring-teal-500/50 ${
                hasAirPurifier ? 'bg-teal-500' : 'bg-slate-700'
              }`}
            >
              <span
                className={`absolute top-0.5 left-0.5 w-5 h-5 rounded-full bg-white shadow transition-transform ${
                  hasAirPurifier ? 'translate-x-6' : 'translate-x-0'
                }`}
              />
            </button>
          </div>

          {/* Active Indoor Sources */}
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-slate-200">
              Active Indoor Pollution Sources
            </label>
            <p className="text-xs text-slate-500">Select all currently active sources</p>
            <div className="flex flex-wrap gap-2">
              {SOURCE_CHIPS.map(({ id, label }) => (
                <ChipToggle
                  key={id}
                  id={id}
                  label={label}
                  selected={activeSources.includes(id)}
                  onToggle={toggleSource}
                  colorClass="bg-orange-500/10 border-orange-500/30 text-orange-300"
                />
              ))}
            </div>
          </div>

          {/* Vulnerable Occupants */}
          <div className="space-y-2">
            <label className="block text-sm font-semibold text-slate-200">
              Vulnerable Occupants{' '}
              <span className="text-[10px] font-normal text-slate-500 ml-1">
                (optional)
              </span>
            </label>
            <div className="flex items-center gap-1.5 text-xs text-slate-500 mb-2">
              <Info className="w-3.5 h-3.5 flex-shrink-0" />
              <span>Not logged or stored — used only for this response</span>
            </div>
            <div className="flex flex-wrap gap-2">
              {OCCUPANT_CHIPS.map(({ id, label }) => (
                <ChipToggle
                  key={id}
                  id={id}
                  label={label}
                  selected={vulnerableOccupants.includes(id as VulnerableOccupant)}
                  onToggle={toggleOccupant}
                  colorClass="bg-purple-500/10 border-purple-500/30 text-purple-300"
                />
              ))}
            </div>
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
            disabled={loading}
            className="w-full flex items-center justify-center gap-2 px-5 py-3 rounded-xl bg-teal-600 hover:bg-teal-500 disabled:opacity-60 disabled:cursor-not-allowed text-white font-semibold text-sm transition-colors shadow-lg shadow-teal-900/40"
          >
            {loading ? (
              <>
                <Loader2 className="w-4 h-4 animate-spin" />
                Analysing Indoor Environment…
              </>
            ) : (
              <>
                <Zap className="w-4 h-4" />
                Assess Indoor Air Quality
              </>
            )}
          </button>
        </form>
      )}

      {/* Result Panel */}
      {result && (
        <div className="p-6 space-y-6">
          {/* Risk Badge + Summary */}
          <div className="space-y-4">
            <div className="flex items-start justify-between gap-4 flex-wrap">
              <RiskBadge risk={result.estimated_indoor_risk} />
              <div className="flex items-center gap-2 text-xs text-slate-500">
                <span className="font-mono">
                  {result.is_fallback ? 'Deterministic IAQ Engine' : result.ai_provider}
                </span>
                {result.is_fallback && (
                  <span className="px-1.5 py-0.5 rounded-md bg-amber-500/10 border border-amber-500/20 text-amber-400 text-[10px] font-semibold uppercase">
                    Fallback
                  </span>
                )}
              </div>
            </div>

            <p className="text-sm text-slate-300 leading-relaxed">{result.summary}</p>

            {/* Outdoor Context Telemetry Strip */}
            <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-800 grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
              <div>
                <span className="text-slate-500 block">US EPA AQI</span>
                <span className="text-teal-400 font-semibold font-mono">
                  {result.outdoor_context.aqi_value ?? 'N/A'}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block">PM2.5 µg/m³</span>
                <span className="text-teal-400 font-semibold font-mono">
                  {result.outdoor_context.pm2_5?.toFixed(1) ?? 'N/A'}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block">PM10 µg/m³</span>
                <span className="text-teal-400 font-semibold font-mono">
                  {result.outdoor_context.pm10?.toFixed(1) ?? 'N/A'}
                </span>
              </div>
              <div>
                <span className="text-slate-500 block">NO₂ µg/m³</span>
                <span className="text-teal-400 font-semibold font-mono">
                  {result.outdoor_context.nitrogen_dioxide?.toFixed(1) ?? 'N/A'}
                </span>
              </div>
            </div>
            {result.outdoor_context.is_model_estimate && (
              <p className="text-[10px] text-slate-600 mt-1">
                ⚠ Outdoor telemetry from spatial atmospheric model estimates · Not Indian NAQI
              </p>
            )}
          </div>

          {/* Ventilation Guidance */}
          <div className="rounded-xl bg-slate-800/50 border border-slate-700/60 overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-700/60 flex items-center gap-2">
              <Wind className="w-4 h-4 text-teal-400" />
              <h3 className="text-sm font-semibold text-slate-200">Ventilation Directive</h3>
            </div>
            <div className="p-4 space-y-3">
              <div className="flex items-center gap-2">
                <ChevronRight className="w-4 h-4 text-teal-400 flex-shrink-0" />
                <span className="text-sm font-semibold text-white">
                  {WINDOW_POLICY_LABELS[result.ventilation.window_policy] ??
                    result.ventilation.window_policy}
                </span>
              </div>
              <p className="text-sm text-slate-300 leading-relaxed">
                {result.ventilation.recommendation}
              </p>
              <div className="p-3 rounded-lg bg-teal-500/5 border border-teal-500/20">
                <p className="text-xs font-semibold text-teal-400 uppercase tracking-wide mb-1">
                  Priority Action
                </p>
                <p className="text-sm text-slate-300">{result.ventilation.priority_action}</p>
              </div>
            </div>
          </div>

          {/* Purifier Guidance */}
          <div className="rounded-xl bg-slate-800/50 border border-slate-700/60 overflow-hidden">
            <div className="px-4 py-3 border-b border-slate-700/60 flex items-center gap-2">
              <Zap className="w-4 h-4 text-teal-400" />
              <h3 className="text-sm font-semibold text-slate-200">Air Purifier Guidance</h3>
            </div>
            <div className="p-4 space-y-3">
              <div className="flex items-center gap-2">
                <span className="text-xs font-semibold uppercase tracking-wide text-slate-500">
                  Mode:
                </span>
                <span className="text-sm font-semibold text-white">
                  {PURIFIER_MODE_LABELS[result.purifier.recommended_mode] ??
                    result.purifier.recommended_mode}
                </span>
              </div>
              <p className="text-sm text-slate-300 leading-relaxed">{result.purifier.guidance}</p>
            </div>
          </div>

          {/* Source Mitigation */}
          {result.source_mitigation.priority_controls.length > 0 && (
            <div className="rounded-xl bg-slate-800/50 border border-slate-700/60 overflow-hidden">
              <div className="px-4 py-3 border-b border-slate-700/60 flex items-center gap-2">
                <Flame className="w-4 h-4 text-orange-400" />
                <h3 className="text-sm font-semibold text-slate-200">Source Mitigation</h3>
              </div>
              <ul className="p-4 space-y-2">
                {result.source_mitigation.priority_controls.map((ctrl, i) => (
                  <li key={i} className="flex items-start gap-2 text-sm text-slate-300">
                    <ChevronRight className="w-4 h-4 text-orange-400 flex-shrink-0 mt-0.5" />
                    {ctrl}
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* General Tips (collapsible) */}
          {result.general_tips.length > 0 && (
            <div className="rounded-xl bg-slate-800/50 border border-slate-700/60 overflow-hidden">
              <button
                type="button"
                onClick={() => setShowTips((v) => !v)}
                className="w-full px-4 py-3 flex items-center justify-between text-sm font-semibold text-slate-200 hover:text-white transition-colors"
              >
                <div className="flex items-center gap-2">
                  <Info className="w-4 h-4 text-slate-400" />
                  General Tips ({result.general_tips.length})
                </div>
                {showTips ? (
                  <ChevronDown className="w-4 h-4 text-slate-400" />
                ) : (
                  <ChevronRight className="w-4 h-4 text-slate-400" />
                )}
              </button>
              {showTips && (
                <ul className="border-t border-slate-700/60 p-4 space-y-2">
                  {result.general_tips.map((tip, i) => (
                    <li key={i} className="flex items-start gap-2 text-sm text-slate-300">
                      <CheckCircle2 className="w-4 h-4 text-teal-400 flex-shrink-0 mt-0.5" />
                      {tip}
                    </li>
                  ))}
                </ul>
              )}
            </div>
          )}

          {/* Mandatory Disclaimer */}
          <div className="p-4 rounded-xl bg-slate-950/60 border border-slate-700/40">
            <div className="flex items-start gap-2">
              <ShieldAlert className="w-4 h-4 text-slate-500 flex-shrink-0 mt-0.5" />
              <p className="text-[11px] text-slate-500 leading-relaxed">{result.disclaimer}</p>
            </div>
          </div>

          {/* Reassess Button */}
          <button
            type="button"
            onClick={handleReset}
            className="w-full flex items-center justify-center gap-2 px-5 py-2.5 rounded-xl border border-slate-700 text-slate-300 hover:border-slate-600 hover:text-white text-sm font-medium transition-colors"
          >
            <Trash2 className="w-4 h-4" />
            Reassess with New Parameters
          </button>
        </div>
      )}
    </div>
  );
};

export default IndoorAdvisorWidget;

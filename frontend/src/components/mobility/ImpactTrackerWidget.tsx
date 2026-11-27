import React, { useState, useEffect, useCallback } from 'react';
import {
  BarChart3,
  Loader2,
  XCircle,
  Plus,
  Trash2,
  RefreshCw,
  ShieldOff,
  ChevronDown,
  CheckCircle2,
  Info,
  AlertTriangle,
  Car,
  BookOpen,
} from 'lucide-react';
import { impactTrackerApi, ApiServiceError } from '../../services/api';
import {
  TripLogResponse,
  CumulativeImpactResponse,
  TravelMode,
  FactorCatalogResponse,
} from '../../types/api';

// ─── Constants ────────────────────────────────────────────────────────────────

const TOKEN_STORAGE_KEY = 'airaware_tracker_token';

const TRAVEL_MODE_OPTIONS: { value: TravelMode; label: string }[] = [
  { value: 'solo_car', label: 'Solo Car' },
  { value: 'motorcycle_scooter', label: 'Motorcycle / Scooter' },
  { value: 'ride_hailing_cab', label: 'Ride-Hailing / Cab' },
  { value: 'walking', label: 'Walking' },
  { value: 'bicycle', label: 'Bicycle' },
  { value: 'e_bike', label: 'E-Bike' },
  { value: 'city_bus', label: 'City Bus' },
  { value: 'metro_rail', label: 'Metro / Rail' },
  { value: 'carpool_2', label: 'Carpool (2 persons)' },
  { value: 'carpool_3_plus', label: 'Carpool (3+ persons)' },
];

const ACTIVITY_OPTIONS = [
  { value: 'commute', label: 'Commute' },
  { value: 'errand', label: 'Errand' },
  { value: 'shopping', label: 'Shopping' },
  { value: 'leisure_trip', label: 'Leisure Trip' },
  { value: 'daily_travel', label: 'Daily Travel' },
];

const PROVENANCE_LABELS: Record<string, string> = {
  modeled_zero: 'Modelled Zero',
  source_unverified: 'Source Unverified',
  assumed: 'Assumed',
};

// ─── Helpers ──────────────────────────────────────────────────────────────────

function modeLabel(mode: TravelMode): string {
  return TRAVEL_MODE_OPTIONS.find((o) => o.value === mode)?.label ?? mode.replace(/_/g, ' ');
}

function formatCO2(grams: number): string {
  if (Math.abs(grams) >= 1000) return `${(grams / 1000).toFixed(2)} kg`;
  return `${grams.toFixed(0)} g`;
}

function formatDate(isoString: string): string {
  try {
    return new Date(isoString).toLocaleString(undefined, {
      month: 'short',
      day: 'numeric',
      hour: '2-digit',
      minute: '2-digit',
    });
  } catch {
    return isoString;
  }
}

// ─── Sub-components ───────────────────────────────────────────────────────────

function SelectField({
  label,
  value,
  options,
  onChange,
}: {
  label: string;
  value: string;
  options: { value: string; label: string }[];
  onChange: (v: string) => void;
}) {
  return (
    <div className="space-y-1.5">
      <label className="block text-xs font-semibold text-slate-300">{label}</label>
      <div className="relative">
        <select
          value={value}
          onChange={(e) => onChange(e.target.value)}
          className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-3 py-2 pr-8 appearance-none focus:outline-none focus:ring-2 focus:ring-cyan-500/40 focus:border-cyan-500/60 cursor-pointer"
        >
          {options.map(({ value: v, label: l }) => (
            <option key={v} value={v}>{l}</option>
          ))}
        </select>
        <ChevronDown className="absolute right-2.5 top-1/2 -translate-y-1/2 w-3.5 h-3.5 text-slate-500 pointer-events-none" />
      </div>
    </div>
  );
}

// ─── Main Component ───────────────────────────────────────────────────────────

type WidgetState = 'initializing' | 'ready' | 'revoked' | 'error';

export const ImpactTrackerWidget: React.FC = () => {
  // Session state
  const [token, setToken] = useState<string | null>(null);
  const [widgetState, setWidgetState] = useState<WidgetState>('initializing');
  const [initError, setInitError] = useState<string | null>(null);

  // Data state
  const [summary, setSummary] = useState<CumulativeImpactResponse | null>(null);
  const [trips, setTrips] = useState<TripLogResponse[]>([]);
  const [catalog, setCatalog] = useState<FactorCatalogResponse | null>(null);
  const [showCatalog, setShowCatalog] = useState(false);
  const [dataLoading, setDataLoading] = useState(false);

  // Log trip form state
  const [showLogForm, setShowLogForm] = useState(false);
  const [logActivity, setLogActivity] = useState('commute');
  const [logBaseline, setLogBaseline] = useState<TravelMode>('solo_car');
  const [logChosen, setLogChosen] = useState<TravelMode>('metro_rail');
  const [logDistance, setLogDistance] = useState<string>('5');
  const [logNotes, setLogNotes] = useState('');
  const [logDistanceError, setLogDistanceError] = useState<string | null>(null);
  const [logLoading, setLogLoading] = useState(false);
  const [logError, setLogError] = useState<string | null>(null);
  const [logSuccess, setLogSuccess] = useState<TripLogResponse | null>(null);

  // Destructive action states
  const [resetLoading, setResetLoading] = useState(false);
  const [resetConfirm, setResetConfirm] = useState(false);
  const [revokeLoading, setRevokeLoading] = useState(false);
  const [revokeConfirm, setRevokeConfirm] = useState(false);
  const [actionMessage, setActionMessage] = useState<string | null>(null);

  // Per-trip delete
  const [deletingTripId, setDeletingTripId] = useState<number | null>(null);

  // ─── Token Lifecycle ────────────────────────────────────────────────────────

  const handle401 = useCallback((errorMessage: string) => {
    if (errorMessage.toLowerCase().includes('revoked')) {
      localStorage.removeItem(TOKEN_STORAGE_KEY);
      setToken(null);
      setWidgetState('revoked');
    } else {
      // Invalid / unrecognized → reinitialize
      localStorage.removeItem(TOKEN_STORAGE_KEY);
      setToken(null);
      initializeSession();
    }
  }, []); // eslint-disable-line react-hooks/exhaustive-deps

  const initializeSession = useCallback(async () => {
    setWidgetState('initializing');
    setInitError(null);
    try {
      const existing = localStorage.getItem(TOKEN_STORAGE_KEY);
      if (existing) {
        setToken(existing);
        setWidgetState('ready');
        return;
      }
      const session = await impactTrackerApi.createSession();
      localStorage.setItem(TOKEN_STORAGE_KEY, session.token);
      setToken(session.token);
      setWidgetState('ready');
    } catch (err: unknown) {
      const msg = err instanceof Error ? err.message : 'Failed to initialize tracker session.';
      setInitError(msg);
      setWidgetState('error');
    }
  }, []);

  // ─── Data Fetching ──────────────────────────────────────────────────────────

  const fetchData = useCallback(async (activeToken: string) => {
    setDataLoading(true);
    try {
      const [summaryData, tripsData] = await Promise.all([
        impactTrackerApi.getSummary(activeToken),
        impactTrackerApi.getTrips(activeToken),
      ]);
      setSummary(summaryData);
      setTrips(tripsData);
    } catch (err: unknown) {
      if (err instanceof ApiServiceError && err.statusCode === 401) {
        handle401(err.message);
      }
    } finally {
      setDataLoading(false);
    }
  }, [handle401]);

  useEffect(() => {
    initializeSession();
  }, [initializeSession]);

  useEffect(() => {
    if (token && widgetState === 'ready') {
      fetchData(token);
    }
  }, [token, widgetState, fetchData]);

  // ─── Log Trip ───────────────────────────────────────────────────────────────

  const validateLogDistance = (val: string): boolean => {
    const n = parseFloat(val);
    if (isNaN(n) || n <= 0 || n > 1000) {
      setLogDistanceError('Distance must be > 0 km and ≤ 1000 km');
      return false;
    }
    setLogDistanceError(null);
    return true;
  };

  const handleLogTrip = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!token) return;
    if (!validateLogDistance(logDistance)) return;

    setLogLoading(true);
    setLogError(null);
    setLogSuccess(null);

    try {
      const response = await impactTrackerApi.logTrip(
        {
          activity_type: logActivity,
          baseline_mode: logBaseline,
          chosen_mode: logChosen,
          distance_km: parseFloat(logDistance),
          notes: logNotes.trim() || undefined,
        },
        token
      );
      setLogSuccess(response);
      setLogNotes('');
      await fetchData(token);
    } catch (err: unknown) {
      if (err instanceof ApiServiceError && err.statusCode === 401) {
        handle401(err.message);
      } else {
        setLogError(err instanceof Error ? err.message : 'Failed to log trip.');
      }
    } finally {
      setLogLoading(false);
    }
  };

  // ─── Delete Trip ────────────────────────────────────────────────────────────

  const handleDeleteTrip = async (tripId: number) => {
    if (!token) return;
    setDeletingTripId(tripId);
    try {
      await impactTrackerApi.deleteTrip(tripId, token);
      await fetchData(token);
    } catch (err: unknown) {
      if (err instanceof ApiServiceError && err.statusCode === 401) {
        handle401(err.message);
      }
    } finally {
      setDeletingTripId(null);
    }
  };

  // ─── Reset History ──────────────────────────────────────────────────────────

  const handleReset = async () => {
    if (!token) return;
    setResetLoading(true);
    setResetConfirm(false);
    try {
      const res = await impactTrackerApi.resetHistory(token);
      setActionMessage(`Trip history cleared. ${res.deleted_trips_count} record(s) deleted. Token remains active.`);
      setSummary(null);
      setTrips([]);
    } catch (err: unknown) {
      if (err instanceof ApiServiceError && err.statusCode === 401) {
        handle401(err.message);
      }
    } finally {
      setResetLoading(false);
    }
  };

  // ─── Revoke Session ─────────────────────────────────────────────────────────

  const handleRevoke = async () => {
    if (!token) return;
    setRevokeLoading(true);
    setRevokeConfirm(false);
    try {
      await impactTrackerApi.revokeSession(token);
      localStorage.removeItem(TOKEN_STORAGE_KEY);
      setToken(null);
      setWidgetState('revoked');
    } catch (err: unknown) {
      if (err instanceof ApiServiceError && err.statusCode === 401) {
        handle401(err.message);
      }
    } finally {
      setRevokeLoading(false);
    }
  };

  // ─── Factor Catalog ─────────────────────────────────────────────────────────

  const handleToggleCatalog = async () => {
    if (!catalog) {
      try {
        const data = await impactTrackerApi.getFactors();
        setCatalog(data);
      } catch {
        // Silently fail — catalog is informational
      }
    }
    setShowCatalog((v) => !v);
  };

  // ─── Render: Initializing ───────────────────────────────────────────────────

  if (widgetState === 'initializing') {
    return (
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-8 flex items-center justify-center gap-3 text-slate-400">
        <Loader2 className="w-5 h-5 animate-spin" />
        <span className="text-sm">Initializing impact tracker session…</span>
      </div>
    );
  }

  // ─── Render: Error ──────────────────────────────────────────────────────────

  if (widgetState === 'error') {
    return (
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4">
        <div className="flex items-start gap-3">
          <XCircle className="w-5 h-5 text-rose-400 flex-shrink-0 mt-0.5" />
          <div>
            <p className="text-sm font-semibold text-white">Session Initialization Failed</p>
            {initError && <p className="text-xs text-slate-400 mt-1">{initError}</p>}
          </div>
        </div>
        <button
          type="button"
          onClick={initializeSession}
          className="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-slate-800 hover:bg-slate-700 text-slate-200 text-sm font-medium transition-colors"
        >
          <RefreshCw className="w-4 h-4" />
          Retry
        </button>
      </div>
    );
  }

  // ─── Render: Revoked ────────────────────────────────────────────────────────

  if (widgetState === 'revoked') {
    return (
      <div className="bg-slate-900/80 border border-slate-800 rounded-2xl p-6 space-y-4 text-center">
        <ShieldOff className="w-10 h-10 text-slate-500 mx-auto" />
        <div>
          <p className="text-sm font-semibold text-white">Session Permanently Revoked</p>
          <p className="text-xs text-slate-400 mt-1">
            This tracker token has been permanently revoked and all associated records deleted.
            You can start a fresh anonymous session below.
          </p>
        </div>
        <button
          type="button"
          onClick={initializeSession}
          className="inline-flex items-center gap-2 px-5 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 text-white text-sm font-semibold transition-colors"
        >
          <Plus className="w-4 h-4" />
          Start New Session
        </button>
      </div>
    );
  }

  // ─── Render: Ready ──────────────────────────────────────────────────────────

  const emissionsSign = (v: number) => (v > 0 ? '+' : '');
  const isPositiveSaving = (trip: TripLogResponse) => trip.emissions_change_co2_grams > 0;

  return (
    <div className="bg-slate-900/80 border border-slate-800 rounded-2xl backdrop-blur-xl shadow-lg overflow-hidden">
      {/* Header */}
      <div className="px-6 pt-6 pb-4 border-b border-slate-800/60">
        <div className="flex items-center space-x-3">
          <div className="w-10 h-10 rounded-xl bg-cyan-500/10 border border-cyan-500/20 text-cyan-400 flex items-center justify-center flex-shrink-0">
            <BarChart3 className="w-5 h-5" />
          </div>
          <div className="flex-1 min-w-0">
            <div className="flex items-center gap-2 flex-wrap">
              <h2 className="text-lg font-bold text-white leading-tight">
                Environmental Impact Tracker
              </h2>
              <span className="text-[10px] font-semibold uppercase px-2 py-0.5 rounded-full bg-cyan-500/10 text-cyan-400 border border-cyan-500/20">
                Milestone 8
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Track your cumulative estimated avoided emissions from greener travel choices
            </p>
          </div>
        </div>

        {/* Disclaimer: estimates */}
        <div className="mt-3 flex items-start gap-1.5 text-[10px] text-slate-500">
          <Info className="w-3.5 h-3.5 flex-shrink-0 mt-0.5" />
          <span>
            Impact figures are <strong className="text-slate-400">estimates</strong> based on
            standardized emission factors and assumed occupancy — not directly measured emissions.
          </span>
        </div>
      </div>

      <div className="p-6 space-y-6">
        {/* ── Cumulative Summary Hero ───────────────────────────────────────── */}
        {dataLoading && !summary && (
          <div className="flex items-center gap-2 text-slate-500 text-sm">
            <Loader2 className="w-4 h-4 animate-spin" />
            Loading summary…
          </div>
        )}

        {!dataLoading && summary && summary.total_trips === 0 && (
          <div className="p-5 rounded-xl bg-slate-800/40 border border-slate-700/60 text-center space-y-2">
            <Car className="w-8 h-8 text-slate-600 mx-auto" />
            <p className="text-sm font-medium text-slate-300">No trips logged yet</p>
            <p className="text-xs text-slate-500">
              Log your first green trip below to start tracking your estimated impact.
            </p>
          </div>
        )}

        {summary && summary.total_trips > 0 && (
          <div className="space-y-4">
            {/* Hero stats */}
            <div className="grid grid-cols-2 sm:grid-cols-3 gap-3">
              <div className="p-4 rounded-xl bg-slate-800/50 border border-slate-700/60 text-center space-y-1">
                <p className="text-2xl font-bold text-cyan-400">{summary.total_trips}</p>
                <p className="text-xs text-slate-500">Green Trips</p>
              </div>
              <div className="p-4 rounded-xl bg-slate-800/50 border border-slate-700/60 text-center space-y-1">
                <p className="text-2xl font-bold text-emerald-400">
                  {summary.total_avoided_co2_kg.toFixed(2)}
                </p>
                <p className="text-xs text-slate-500">kg CO₂ Avoided (est.)</p>
              </div>
              <div className="p-4 rounded-xl bg-slate-800/50 border border-slate-700/60 text-center space-y-1 col-span-2 sm:col-span-1">
                <p className="text-2xl font-bold text-teal-400">
                  {summary.equivalencies.urban_car_km_avoided.toFixed(1)}
                </p>
                <p className="text-xs text-slate-500">Urban Car-km Avoided (est.)</p>
              </div>
            </div>

            {/* Calculation basis */}
            <p className="text-[10px] text-slate-600 italic">
              {summary.equivalencies.calculation_basis}
            </p>

            {/* Mode breakdown */}
            {summary.mode_breakdown.length > 0 && (
              <div className="space-y-2">
                <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide">
                  Mode Breakdown
                </p>
                {summary.mode_breakdown.map((mb, i) => (
                  <div
                    key={i}
                    className="flex items-center justify-between gap-2 px-3 py-2 rounded-lg bg-slate-800/40 border border-slate-700/40 text-xs"
                  >
                    <span className="text-slate-300 font-medium">{modeLabel(mb.chosen_mode)}</span>
                    <div className="flex items-center gap-4 text-slate-400 font-mono">
                      <span>{mb.trips_count} trip{mb.trips_count !== 1 ? 's' : ''}</span>
                      <span className="text-emerald-400 font-semibold">
                        −{mb.avoided_co2_kg.toFixed(2)} kg CO₂
                      </span>
                    </div>
                  </div>
                ))}
              </div>
            )}

            {/* Summary disclaimer */}
            <div className="p-3 rounded-xl bg-slate-950/60 border border-slate-700/40">
              <div className="flex items-start gap-2">
                <AlertTriangle className="w-3.5 h-3.5 text-slate-500 flex-shrink-0 mt-0.5" />
                <p className="text-[10px] text-slate-500 leading-relaxed">{summary.disclaimer}</p>
              </div>
            </div>
          </div>
        )}

        {/* ── Action Message ────────────────────────────────────────────────── */}
        {actionMessage && (
          <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 flex items-start gap-2">
            <CheckCircle2 className="w-4 h-4 text-emerald-400 flex-shrink-0 mt-0.5" />
            <p className="text-xs text-emerald-300">{actionMessage}</p>
          </div>
        )}

        {/* ── Log Trip Form ─────────────────────────────────────────────────── */}
        <div className="border border-slate-700/60 rounded-xl overflow-hidden">
          <button
            type="button"
            onClick={() => {
              setShowLogForm((v) => !v);
              setLogSuccess(null);
              setLogError(null);
            }}
            className="w-full px-4 py-3 flex items-center justify-between text-sm font-semibold text-slate-200 hover:text-white bg-slate-800/40 hover:bg-slate-800/60 transition-colors"
          >
            <div className="flex items-center gap-2">
              <Plus className="w-4 h-4 text-cyan-400" />
              Log a Green Trip
            </div>
            <ChevronDown className={`w-4 h-4 text-slate-500 transition-transform ${showLogForm ? 'rotate-180' : ''}`} />
          </button>

          {showLogForm && (
            <form onSubmit={handleLogTrip} className="p-4 border-t border-slate-700/60 space-y-4 bg-slate-900/40">
              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <SelectField
                  label="Activity"
                  value={logActivity}
                  options={ACTIVITY_OPTIONS}
                  onChange={setLogActivity}
                />
                <div className="space-y-1.5">
                  <label className="block text-xs font-semibold text-slate-300">
                    Distance (km)
                  </label>
                  <input
                    type="number"
                    value={logDistance}
                    min={0.1}
                    max={1000}
                    step={0.1}
                    onChange={(e) => {
                      setLogDistance(e.target.value);
                      if (logDistanceError) validateLogDistance(e.target.value);
                    }}
                    className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-3 py-2 focus:outline-none focus:ring-2 focus:ring-cyan-500/40 focus:border-cyan-500/60"
                  />
                  {logDistanceError && (
                    <p className="text-xs text-rose-400">{logDistanceError}</p>
                  )}
                </div>
              </div>

              <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
                <SelectField
                  label="Baseline Mode (what you would have used)"
                  value={logBaseline}
                  options={TRAVEL_MODE_OPTIONS}
                  onChange={(v) => setLogBaseline(v as TravelMode)}
                />
                <SelectField
                  label="Chosen Mode (what you actually used)"
                  value={logChosen}
                  options={TRAVEL_MODE_OPTIONS}
                  onChange={(v) => setLogChosen(v as TravelMode)}
                />
              </div>

              <div className="space-y-1.5">
                <label className="block text-xs font-semibold text-slate-300">
                  Notes{' '}
                  <span className="font-normal text-slate-500">(optional, max 255 chars)</span>
                </label>
                <input
                  type="text"
                  value={logNotes}
                  maxLength={255}
                  onChange={(e) => setLogNotes(e.target.value)}
                  placeholder="Optional brief note about this trip"
                  className="w-full bg-slate-800/80 border border-slate-700 text-slate-100 text-sm rounded-xl px-3 py-2 focus:outline-none focus:ring-2 focus:ring-cyan-500/40 focus:border-cyan-500/60 placeholder:text-slate-600"
                />
              </div>

              {logError && (
                <div className="p-3 rounded-xl bg-rose-950/40 border border-rose-700/50 text-rose-300 text-xs flex items-start gap-2">
                  <XCircle className="w-3.5 h-3.5 mt-0.5 flex-shrink-0" />
                  {logError}
                </div>
              )}

              {logSuccess && (
                <div className="p-3 rounded-xl bg-emerald-500/10 border border-emerald-500/20 space-y-1 text-xs">
                  <div className="flex items-center gap-2 text-emerald-400 font-semibold">
                    <CheckCircle2 className="w-3.5 h-3.5" />
                    Trip logged successfully
                  </div>
                  <p className="text-slate-400">
                    Avoided: <span className="text-emerald-400 font-semibold">{logSuccess.avoided_co2_kg.toFixed(3)} kg CO₂</span>
                    {' '}·{' '}
                    Emissions change:{' '}
                    <span className={logSuccess.emissions_change_co2_grams >= 0 ? 'text-emerald-400 font-semibold' : 'text-rose-400 font-semibold'}>
                      {emissionsSign(logSuccess.emissions_change_co2_grams)}
                      {formatCO2(logSuccess.emissions_change_co2_grams)}
                    </span>
                    <span className="text-slate-500 ml-1">(estimate)</span>
                  </p>
                  <p className="text-slate-600 text-[10px]">{logSuccess.disclaimer}</p>
                </div>
              )}

              <button
                type="submit"
                disabled={logLoading || !!logDistanceError}
                className="w-full flex items-center justify-center gap-2 px-4 py-2.5 rounded-xl bg-cyan-600 hover:bg-cyan-500 disabled:opacity-60 disabled:cursor-not-allowed text-white font-semibold text-sm transition-colors"
              >
                {logLoading ? (
                  <>
                    <Loader2 className="w-4 h-4 animate-spin" />
                    Logging…
                  </>
                ) : (
                  <>
                    <Plus className="w-4 h-4" />
                    Log Trip
                  </>
                )}
              </button>
            </form>
          )}
        </div>

        {/* ── Trip History ──────────────────────────────────────────────────── */}
        {trips.length > 0 && (
          <div className="space-y-3">
            <div className="flex items-center justify-between">
              <p className="text-xs font-semibold text-slate-400 uppercase tracking-wide">
                Trip History ({trips.length})
              </p>
              <button
                type="button"
                onClick={() => fetchData(token!)}
                disabled={dataLoading}
                className="text-xs text-slate-500 hover:text-slate-300 transition-colors flex items-center gap-1"
              >
                <RefreshCw className={`w-3 h-3 ${dataLoading ? 'animate-spin' : ''}`} />
                Refresh
              </button>
            </div>

            <div className="space-y-2 max-h-80 overflow-y-auto pr-1">
              {trips.map((trip) => (
                <div
                  key={trip.id}
                  className="p-3 rounded-xl bg-slate-800/40 border border-slate-700/40 space-y-1.5"
                >
                  <div className="flex items-start justify-between gap-2">
                    <div className="flex-1 min-w-0">
                      <p className="text-xs font-semibold text-slate-200 capitalize">
                        {trip.activity_type.replace(/_/g, ' ')}
                      </p>
                      <p className="text-[10px] text-slate-500">
                        {modeLabel(trip.baseline_mode)} → {modeLabel(trip.chosen_mode)}
                        {' · '}
                        {trip.distance_km.toFixed(1)} km
                        {' · '}
                        {formatDate(trip.created_at)}
                      </p>
                    </div>
                    <button
                      type="button"
                      onClick={() => handleDeleteTrip(trip.id)}
                      disabled={deletingTripId === trip.id}
                      className="text-slate-600 hover:text-rose-400 transition-colors flex-shrink-0 p-1"
                      title="Delete this trip"
                    >
                      {deletingTripId === trip.id ? (
                        <Loader2 className="w-3.5 h-3.5 animate-spin" />
                      ) : (
                        <Trash2 className="w-3.5 h-3.5" />
                      )}
                    </button>
                  </div>

                  <div className="flex flex-wrap items-center gap-3 text-[10px] font-mono">
                    <span className={isPositiveSaving(trip) ? 'text-emerald-400' : 'text-rose-400'}>
                      {isPositiveSaving(trip) ? '−' : '+'}
                      {formatCO2(Math.abs(trip.emissions_change_co2_grams))} CO₂
                    </span>
                    <span className="text-slate-500">
                      Avoided: {trip.avoided_co2_kg.toFixed(3)} kg (est.)
                    </span>
                    {trip.notes && (
                      <span className="text-slate-500 italic">"{trip.notes}"</span>
                    )}
                  </div>
                </div>
              ))}
            </div>
          </div>
        )}

        {/* ── Factor Catalog ────────────────────────────────────────────────── */}
        <div className="border border-slate-700/40 rounded-xl overflow-hidden">
          <button
            type="button"
            onClick={handleToggleCatalog}
            className="w-full px-4 py-2.5 flex items-center justify-between text-xs font-medium text-slate-400 hover:text-slate-200 bg-slate-800/20 hover:bg-slate-800/40 transition-colors"
          >
            <div className="flex items-center gap-2">
              <BookOpen className="w-3.5 h-3.5" />
              Emission Factor Catalog
            </div>
            <ChevronDown className={`w-3.5 h-3.5 transition-transform ${showCatalog ? 'rotate-180' : ''}`} />
          </button>

          {showCatalog && catalog && (
            <div className="border-t border-slate-700/40 p-4 space-y-3 bg-slate-900/30">
              <p className="text-[10px] text-slate-500">{catalog.disclaimer}</p>
              <div className="space-y-1.5">
                {Object.entries(catalog.factors).map(([key, factor]) => (
                  <div
                    key={key}
                    className="flex items-center justify-between gap-2 px-2 py-1.5 rounded-lg bg-slate-800/30 text-[10px]"
                  >
                    <div>
                      <span className="text-slate-300 font-medium">{modeLabel(factor.mode)}</span>
                      <span className="text-slate-600 ml-2">
                        ({PROVENANCE_LABELS[factor.provenance] ?? factor.provenance})
                      </span>
                    </div>
                    <span className="text-slate-400 font-mono">
                      {factor.co2_grams_per_pkm} g CO₂/pkm
                    </span>
                  </div>
                ))}
              </div>
            </div>
          )}
        </div>

        {/* ── Destructive Actions ───────────────────────────────────────────── */}
        <div className="border border-slate-800 rounded-xl p-4 space-y-3">
          <p className="text-xs font-semibold text-slate-500 uppercase tracking-wide">
            Session Actions
          </p>

          {/* Reset History */}
          <div className="flex items-center justify-between gap-3 flex-wrap">
            <div>
              <p className="text-xs font-medium text-slate-300">Clear Trip History</p>
              <p className="text-[10px] text-slate-500">Deletes all trips; session token stays active.</p>
            </div>
            {resetConfirm ? (
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={handleReset}
                  disabled={resetLoading}
                  className="text-xs px-3 py-1.5 rounded-lg bg-rose-600 hover:bg-rose-500 text-white font-semibold transition-colors"
                >
                  {resetLoading ? <Loader2 className="w-3 h-3 animate-spin" /> : 'Confirm'}
                </button>
                <button
                  type="button"
                  onClick={() => setResetConfirm(false)}
                  className="text-xs px-3 py-1.5 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-300 transition-colors"
                >
                  Cancel
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => { setResetConfirm(true); setActionMessage(null); }}
                className="text-xs px-3 py-1.5 rounded-lg border border-slate-700 hover:border-slate-600 text-slate-400 hover:text-slate-200 transition-colors flex items-center gap-1.5"
              >
                <RefreshCw className="w-3 h-3" />
                Reset
              </button>
            )}
          </div>

          <div className="border-t border-slate-800" />

          {/* Revoke Session */}
          <div className="flex items-center justify-between gap-3 flex-wrap">
            <div>
              <p className="text-xs font-medium text-rose-400">Revoke Session</p>
              <p className="text-[10px] text-slate-500">
                Permanently invalidates token and purges all records. Cannot be undone.
              </p>
            </div>
            {revokeConfirm ? (
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={handleRevoke}
                  disabled={revokeLoading}
                  className="text-xs px-3 py-1.5 rounded-lg bg-rose-700 hover:bg-rose-600 text-white font-semibold transition-colors"
                >
                  {revokeLoading ? <Loader2 className="w-3 h-3 animate-spin" /> : 'Confirm Revoke'}
                </button>
                <button
                  type="button"
                  onClick={() => setRevokeConfirm(false)}
                  className="text-xs px-3 py-1.5 rounded-lg bg-slate-700 hover:bg-slate-600 text-slate-300 transition-colors"
                >
                  Cancel
                </button>
              </div>
            ) : (
              <button
                type="button"
                onClick={() => setRevokeConfirm(true)}
                className="text-xs px-3 py-1.5 rounded-lg border border-rose-800/60 hover:border-rose-700 text-rose-500 hover:text-rose-400 transition-colors flex items-center gap-1.5"
              >
                <ShieldOff className="w-3 h-3" />
                Revoke
              </button>
            )}
          </div>
        </div>
      </div>
    </div>
  );
};

export default ImpactTrackerWidget;

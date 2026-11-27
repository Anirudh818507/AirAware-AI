import React, { useState } from 'react';
import {
  Calendar,
  Clock,
  Plus,
  X,
  AlertTriangle,
  CheckCircle2,
  ShieldAlert,
  Home,
  Info,
  Sparkles,
  HeartPulse,
} from 'lucide-react';
import { dailyRoutineApi } from '../../services/api';
import {
  DailyRoutineRequest,
  DailyRoutineResponse,
  AirQualityResponse,
  RoutineSuitability,
} from '../../types/api';
import { LocationCoordinates } from '../dashboard/LocationSelector';

interface DailyRoutineWidgetProps {
  currentLocation: LocationCoordinates;
  airQuality: AirQualityResponse | null;
}

const PRESET_ACTIVITIES: string[] = [
  'Morning Jog / Run',
  'Commute to Office',
  'Outdoor Lunch Walk',
  'Evening Sports / Gym',
  'Children Park Play',
  'Cycling / Errands',
];

const USER_ROLES: Array<{ id: string; label: string }> = [
  { id: 'general', label: 'General Individual' },
  { id: 'student', label: 'Student' },
  { id: 'office_worker', label: 'Office Worker / Commuter' },
  { id: 'athlete', label: 'Athlete / Fitness Enthusiast' },
  { id: 'parent', label: 'Parent with Young Children' },
  { id: 'senior', label: 'Senior Citizen' },
];

export const DailyRoutineWidget: React.FC<DailyRoutineWidgetProps> = ({
  currentLocation,
  airQuality,
}) => {
  const [userType, setUserType] = useState<string>('general');
  const [healthSensitivities, setHealthSensitivities] = useState<string>('');
  const [activities, setActivities] = useState<string[]>([
    'Morning Jog / Run',
    'Commute to Office',
    'Evening Sports / Gym',
  ]);
  const [customActivity, setCustomActivity] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [routine, setRoutine] = useState<DailyRoutineResponse | null>(null);

  const handleAddActivity = (act: string) => {
    const trimmed = act.trim();
    if (!trimmed) return;
    if (activities.includes(trimmed)) return;
    if (activities.length >= 10) {
      setError('You can evaluate up to 10 activities per schedule.');
      return;
    }
    setActivities([...activities, trimmed]);
    setCustomActivity('');
    setError(null);
  };

  const handleRemoveActivity = (indexToRemove: number) => {
    if (activities.length <= 1) {
      setError('Please keep at least one activity to evaluate your routine.');
      return;
    }
    setActivities(activities.filter((_, idx) => idx !== indexToRemove));
    setError(null);
  };

  const handleGenerate = async (e: React.FormEvent) => {
    e.preventDefault();
    if (activities.length === 0) {
      setError('Please add at least one planned activity.');
      return;
    }

    setLoading(true);
    setError(null);

    const payload: DailyRoutineRequest = {
      latitude: currentLocation.latitude,
      longitude: currentLocation.longitude,
      planned_activities: activities,
      user_type: userType || 'general',
      health_sensitivities: healthSensitivities.trim() ? healthSensitivities.trim() : null,
    };

    try {
      const response = await dailyRoutineApi.generateRoutine(payload);
      setRoutine(response);
    } catch (err: unknown) {
      const msg =
        err instanceof Error ? err.message : 'Failed to generate personalized daily routine.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const getSuitabilityBadge = (suitability: RoutineSuitability) => {
    switch (suitability) {
      case 'safe':
        return {
          label: 'Safe',
          bg: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
          icon: <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />,
        };
      case 'moderate':
        return {
          label: 'Moderate Caution',
          bg: 'bg-amber-500/15 text-amber-300 border-amber-500/30',
          icon: <AlertTriangle className="w-3.5 h-3.5 text-amber-400" />,
        };
      case 'avoid_outdoor':
        return {
          label: 'Avoid Outdoor Exertion',
          bg: 'bg-rose-500/15 text-rose-300 border-rose-500/30',
          icon: <ShieldAlert className="w-3.5 h-3.5 text-rose-400" />,
        };
      default:
        return {
          label: suitability,
          bg: 'bg-slate-800 text-slate-300 border-slate-700',
          icon: <Info className="w-3.5 h-3.5" />,
        };
    }
  };

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-3xl p-6 sm:p-8 backdrop-blur-xl shadow-xl space-y-6">
      {/* Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-slate-800/80">
        <div className="flex items-center space-x-3.5">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-teal-400 to-emerald-600 flex items-center justify-center text-slate-950 shadow-md shadow-teal-500/20 flex-shrink-0">
            <Calendar className="w-6 h-6 stroke-[2.2]" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h2 className="text-xl font-extrabold text-white tracking-tight">
                Personalized Daily Routine Planner
              </h2>
              <span className="px-2 py-0.5 text-[10px] font-bold uppercase rounded-full bg-teal-500/15 text-teal-400 border border-teal-500/30">
                Milestone 5
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Align daily schedules with live outdoor exposure safety and practical indoor alternatives.
            </p>
          </div>
        </div>

        {/* Live Context */}
        <div className="flex items-center space-x-2 px-3 py-1.5 rounded-xl bg-slate-950/70 border border-slate-800 text-xs text-slate-300 self-start sm:self-auto font-mono">
          <span className="w-2 h-2 rounded-full bg-teal-400 animate-pulse" />
          <span>{currentLocation.name}</span>
          {airQuality?.indices.us_aqi !== null && airQuality?.indices.us_aqi !== undefined && (
            <span className="text-teal-400 font-semibold pl-1">
              (US AQI: {airQuality.indices.us_aqi})
            </span>
          )}
        </div>
      </div>

      {/* Routine Configuration Form */}
      <form onSubmit={handleGenerate} className="space-y-5">
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          {/* User Profile */}
          <div>
            <label className="block text-xs font-semibold text-slate-400 mb-1.5">
              User Profile
            </label>
            <select
              value={userType}
              onChange={(e) => setUserType(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl bg-slate-950/80 border border-slate-700/80 text-xs text-white focus:outline-none focus:border-teal-500 font-medium"
            >
              {USER_ROLES.map((r) => (
                <option key={r.id} value={r.id}>
                  {r.label}
                </option>
              ))}
            </select>
          </div>

          {/* Health Sensitivities (Transient, not persisted) */}
          <div>
            <label className="block text-xs font-semibold text-slate-400 mb-1.5 flex items-center justify-between">
              <span className="flex items-center space-x-1.5">
                <HeartPulse className="w-3.5 h-3.5 text-rose-400" />
                <span>Health Considerations (Optional)</span>
              </span>
              <span className="text-[10px] text-slate-500 font-normal">Not logged or stored</span>
            </label>
            <input
              type="text"
              value={healthSensitivities}
              onChange={(e) => setHealthSensitivities(e.target.value)}
              placeholder="e.g. asthma, allergic rhinitis, pregnant"
              maxLength={100}
              className="w-full px-3.5 py-2 rounded-xl bg-slate-950/80 border border-slate-700/80 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-teal-500"
            />
          </div>
        </div>

        {/* Planned Activities Checklist Builder */}
        <div className="space-y-3">
          <div className="flex items-center justify-between">
            <span className="text-xs font-semibold text-slate-400 uppercase tracking-wider">
              Planned Activities ({activities.length}/10)
            </span>
            <span className="text-[11px] text-slate-500">Add or click presets below</span>
          </div>

          {/* Quick Preset Buttons */}
          <div className="flex flex-wrap gap-1.5">
            {PRESET_ACTIVITIES.map((act) => {
              const isAdded = activities.includes(act);
              return (
                <button
                  key={act}
                  type="button"
                  onClick={() => handleAddActivity(act)}
                  disabled={isAdded || activities.length >= 10}
                  className={`text-xs px-2.5 py-1 rounded-lg border transition flex items-center space-x-1 ${
                    isAdded
                      ? 'bg-slate-950/40 text-slate-500 border-slate-800 cursor-default'
                      : 'bg-slate-950/80 text-slate-300 hover:text-white border-slate-800 hover:border-teal-600'
                  }`}
                >
                  <Plus className="w-3 h-3 text-teal-400" />
                  <span>{act}</span>
                </button>
              );
            })}
          </div>

          {/* Active Activities Chips */}
          <div className="flex flex-wrap gap-2 pt-1">
            {activities.map((act, index) => (
              <div
                key={`${act}-${index}`}
                className="flex items-center space-x-1.5 px-3 py-1.5 rounded-xl bg-teal-950/40 border border-teal-800/50 text-teal-200 text-xs font-medium shadow-sm"
              >
                <span>{act}</span>
                <button
                  type="button"
                  onClick={() => handleRemoveActivity(index)}
                  className="p-0.5 rounded-full hover:bg-teal-900/60 text-teal-300 hover:text-white transition"
                  title="Remove activity"
                >
                  <X className="w-3 h-3" />
                </button>
              </div>
            ))}
          </div>

          {/* Custom Activity Input */}
          <div className="flex items-center space-x-2 pt-1">
            <input
              type="text"
              value={customActivity}
              onChange={(e) => setCustomActivity(e.target.value)}
              placeholder="Or type custom activity (e.g. evening walk with dog)..."
              maxLength={100}
              className="flex-1 px-3.5 py-2 rounded-xl bg-slate-950/80 border border-slate-700/80 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-teal-500"
            />
            <button
              type="button"
              onClick={() => handleAddActivity(customActivity)}
              disabled={!customActivity.trim() || activities.length >= 10}
              className="px-3.5 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 text-white text-xs font-semibold border border-slate-700 transition disabled:opacity-40"
            >
              Add
            </button>
          </div>
        </div>

        {/* Error Feedback */}
        {error && (
          <div className="p-3.5 rounded-xl bg-rose-950/40 border border-rose-800/60 text-xs text-rose-300 flex items-start space-x-2">
            <AlertTriangle className="w-4 h-4 text-rose-400 flex-shrink-0 mt-0.5" />
            <span>{error}</span>
          </div>
        )}

        {/* Action Button */}
        <div className="flex justify-end pt-1">
          <button
            type="submit"
            disabled={loading || activities.length === 0}
            className="flex items-center space-x-2 px-5 py-2.5 rounded-xl bg-teal-600 hover:bg-teal-500 text-white text-xs font-bold shadow-md shadow-teal-950/50 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <div className="w-3.5 h-3.5 border-2 border-white/20 border-t-white rounded-full animate-spin" />
                <span>Evaluating Schedule...</span>
              </>
            ) : (
              <>
                <span>Generate Routine Guidance</span>
                <Sparkles className="w-3.5 h-3.5" />
              </>
            )}
          </button>
        </div>
      </form>

      {/* Generated Routine Results */}
      {routine && (
        <div className="space-y-5 pt-4 border-t border-slate-800 animate-fadeIn">
          {/* Summary & Baseline Card */}
          <div className="p-5 rounded-2xl bg-slate-950/90 border border-teal-900/40 space-y-3">
            <div className="flex flex-wrap items-center justify-between gap-2">
              <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-teal-500/10 text-teal-400 border border-teal-500/20">
                Evaluation Summary
              </span>
              <span className="text-xs text-slate-400 font-mono">
                Engine: {routine.ai_provider}
              </span>
            </div>
            <p className="text-sm text-slate-200 leading-relaxed font-medium">
              {routine.summary}
            </p>

            {/* Baseline Telemetry Strip */}
            <div className="pt-2 border-t border-slate-800/80 flex flex-wrap items-center gap-3 text-xs font-mono text-slate-400">
              <span className="text-teal-400">
                {routine.air_quality_baseline.aqi_scale}: {routine.air_quality_baseline.aqi_value ?? 'N/A'}
              </span>
              <span>•</span>
              <span>
                PM2.5: {routine.air_quality_baseline.pm2_5 ? `${routine.air_quality_baseline.pm2_5.toFixed(1)} μg/m³` : 'N/A'}
              </span>
              <span>•</span>
              <span>
                PM10: {routine.air_quality_baseline.pm10 ? `${routine.air_quality_baseline.pm10.toFixed(1)} μg/m³` : 'N/A'}
              </span>
              <span className="text-[10px] text-amber-400/90 ml-auto font-sans font-medium">
                Not Indian NAQI
              </span>
            </div>
          </div>

          {/* Schedule Item Cards */}
          <div className="space-y-3">
            <h3 className="text-sm font-bold text-white tracking-wide uppercase flex items-center space-x-1.5">
              <Clock className="w-4 h-4 text-teal-400" />
              <span>Activity Schedule & Exposure Guidance</span>
            </h3>

            <div className="grid grid-cols-1 gap-3">
              {routine.routine_schedule.map((item, idx) => {
                const badge = getSuitabilityBadge(item.suitability);
                return (
                  <div
                    key={idx}
                    className="p-4 rounded-2xl bg-slate-950/70 border border-slate-800/90 space-y-3 hover:border-slate-700 transition"
                  >
                    <div className="flex flex-wrap items-center justify-between gap-2">
                      <div className="flex items-center space-x-2">
                        <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-900 border border-slate-800 text-slate-300">
                          {item.time_of_day}
                        </span>
                        <h4 className="text-sm font-bold text-white">{item.activity}</h4>
                      </div>

                      <span
                        className={`flex items-center space-x-1 px-2.5 py-0.5 rounded-full text-xs font-bold border ${badge.bg}`}
                      >
                        {badge.icon}
                        <span>{badge.label}</span>
                      </span>
                    </div>

                    <p className="text-xs text-slate-300 leading-relaxed">
                      {item.recommendation}
                    </p>

                    {item.indoor_alternative && (
                      <div className="p-3 rounded-xl bg-slate-900/90 border border-slate-800 text-xs text-slate-300 flex items-start space-x-2.5">
                        <Home className="w-4 h-4 text-teal-400 flex-shrink-0 mt-0.5" />
                        <div>
                          <span className="font-semibold text-teal-300">Indoor Alternative: </span>
                          <span>{item.indoor_alternative}</span>
                        </div>
                      </div>
                    )}
                  </div>
                );
              })}
            </div>
          </div>

          {/* General Precautions */}
          {routine.general_precautions.length > 0 && (
            <div className="p-4 rounded-2xl bg-slate-950/60 border border-slate-800 space-y-2">
              <h4 className="text-xs font-bold text-slate-300 uppercase tracking-wider">
                General Protective Measures
              </h4>
              <ul className="space-y-1.5 text-xs text-slate-400">
                {routine.general_precautions.map((prec, i) => (
                  <li key={i} className="flex items-start space-x-2">
                    <span className="text-teal-400">•</span>
                    <span>{prec}</span>
                  </li>
                ))}
              </ul>
            </div>
          )}

          {/* Mandatory Disclaimer */}
          <div className="p-4 rounded-xl bg-slate-950/40 border border-slate-800/60 text-[11px] text-slate-500 leading-relaxed space-y-1">
            <span className="font-semibold text-slate-400">Important Disclaimer: </span>
            <span>{routine.disclaimer}</span>
          </div>
        </div>
      )}
    </div>
  );
};

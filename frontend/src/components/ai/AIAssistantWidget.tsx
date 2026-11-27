import React, { useState } from 'react';
import {
  Sparkles,
  Send,
  AlertCircle,
  Clock,
  User,
  Activity,
  CheckCircle2,
  Bot,
  HelpCircle,
} from 'lucide-react';
import { aiAssistantApi } from '../../services/api';
import {
  AIAssistantRequest,
  AIAssistantResponse,
  AirQualityResponse,
} from '../../types/api';
import { LocationCoordinates } from '../dashboard/LocationSelector';

interface AIAssistantWidgetProps {
  currentLocation: LocationCoordinates;
  airQuality: AirQualityResponse | null;
}

const PRESET_QUESTIONS: string[] = [
  'Is it safe for a 30-minute jog outside right now?',
  'Should children wear masks outdoors today?',
  'What are the primary health risks from current PM2.5 levels?',
  'How do current conditions affect someone with asthma?',
];

const USER_TYPES: Array<{ id: string; label: string }> = [
  { id: 'general', label: 'General Public' },
  { id: 'athlete', label: 'Athlete / Runner' },
  { id: 'parent', label: 'Parent / Child' },
  { id: 'senior', label: 'Senior Citizen' },
  { id: 'office_worker', label: 'Commuter' },
];

export const AIAssistantWidget: React.FC<AIAssistantWidgetProps> = ({
  currentLocation,
  airQuality,
}) => {
  const [question, setQuestion] = useState<string>('');
  const [userType, setUserType] = useState<string>('general');
  const [activity, setActivity] = useState<string>('');
  const [loading, setLoading] = useState<boolean>(false);
  const [error, setError] = useState<string | null>(null);
  const [response, setResponse] = useState<AIAssistantResponse | null>(null);

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    const trimmed = question.trim();
    if (trimmed.length < 3) {
      setError('Question must be at least 3 characters long.');
      return;
    }
    if (trimmed.length > 1000) {
      setError('Question must not exceed 1000 characters.');
      return;
    }

    setLoading(true);
    setError(null);

    const payload: AIAssistantRequest = {
      question: trimmed,
      latitude: currentLocation.latitude,
      longitude: currentLocation.longitude,
      user_type: userType || null,
      activity: activity.trim() ? activity.trim() : null,
    };

    try {
      const result = await aiAssistantApi.askQuestion(payload);
      setResponse(result);
    } catch (err: unknown) {
      const msg =
        err instanceof Error ? err.message : 'Failed to consult AirAware AI assistant.';
      setError(msg);
    } finally {
      setLoading(false);
    }
  };

  const handleSelectPreset = (q: string) => {
    setQuestion(q);
    setError(null);
  };

  const formatTimestamp = (iso: string) => {
    try {
      return new Date(iso).toLocaleTimeString([], {
        hour: '2-digit',
        minute: '2-digit',
        second: '2-digit',
      });
    } catch {
      return iso;
    }
  };

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-3xl p-6 sm:p-8 backdrop-blur-xl shadow-xl space-y-6">
      {/* Widget Header */}
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4 pb-5 border-b border-slate-800/80">
        <div className="flex items-center space-x-3.5">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center text-slate-950 shadow-md shadow-emerald-500/20 flex-shrink-0">
            <Bot className="w-6 h-6 stroke-[2.2]" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <h2 className="text-xl font-extrabold text-white tracking-tight">
                AI Environmental Assistant
              </h2>
              <span className="px-2 py-0.5 text-[10px] font-bold uppercase rounded-full bg-emerald-500/15 text-emerald-400 border border-emerald-500/30">
                Milestone 4
              </span>
            </div>
            <p className="text-xs text-slate-400 mt-0.5">
              Personalized air quality guidance grounded in live atmospheric telemetry and Google Gemini.
            </p>
          </div>
        </div>

        {/* Live Location Context Chip */}
        <div className="flex items-center space-x-2 px-3 py-1.5 rounded-xl bg-slate-950/70 border border-slate-800 text-xs text-slate-300 self-start sm:self-auto font-mono">
          <span className="w-2 h-2 rounded-full bg-emerald-400 animate-pulse" />
          <span>{currentLocation.name || 'Current Location'}</span>
          {airQuality?.indices.us_aqi !== null && airQuality?.indices.us_aqi !== undefined && (
            <span className="text-emerald-400 font-semibold pl-1">
              (US AQI: {airQuality.indices.us_aqi})
            </span>
          )}
        </div>
      </div>

      {/* Preset Starters */}
      <div>
        <div className="flex items-center space-x-1.5 text-xs font-semibold text-slate-400 uppercase tracking-wider mb-2.5">
          <HelpCircle className="w-3.5 h-3.5 text-emerald-400" />
          <span>Suggested Questions</span>
        </div>
        <div className="flex flex-wrap gap-2">
          {PRESET_QUESTIONS.map((q) => (
            <button
              key={q}
              type="button"
              onClick={() => handleSelectPreset(q)}
              className="text-left text-xs px-3 py-1.5 rounded-xl bg-slate-950/60 hover:bg-emerald-950/40 text-slate-300 hover:text-emerald-300 border border-slate-800 hover:border-emerald-700/50 transition"
            >
              {q}
            </button>
          ))}
        </div>
      </div>

      {/* Query Form */}
      <form onSubmit={handleSubmit} className="space-y-4">
        {/* User Persona & Activity Context */}
        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div>
            <label className="block text-xs font-semibold text-slate-400 mb-1.5 flex items-center space-x-1.5">
              <User className="w-3.5 h-3.5 text-slate-400" />
              <span>User Profile (Optional)</span>
            </label>
            <select
              value={userType}
              onChange={(e) => setUserType(e.target.value)}
              className="w-full px-3.5 py-2 rounded-xl bg-slate-950/80 border border-slate-700/80 text-xs text-white focus:outline-none focus:border-emerald-500 font-medium"
            >
              {USER_TYPES.map((t) => (
                <option key={t.id} value={t.id}>
                  {t.label}
                </option>
              ))}
            </select>
          </div>

          <div>
            <label className="block text-xs font-semibold text-slate-400 mb-1.5 flex items-center space-x-1.5">
              <Activity className="w-3.5 h-3.5 text-slate-400" />
              <span>Current / Planned Activity (Optional)</span>
            </label>
            <input
              type="text"
              value={activity}
              onChange={(e) => setActivity(e.target.value)}
              placeholder="e.g. morning jogging, school walk, commute"
              maxLength={100}
              className="w-full px-3.5 py-2 rounded-xl bg-slate-950/80 border border-slate-700/80 text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500"
            >
            </input>
          </div>
        </div>

        {/* Question Textarea */}
        <div>
          <label className="block text-xs font-semibold text-slate-400 mb-1.5 flex items-center justify-between">
            <span className="flex items-center space-x-1.5">
              <Sparkles className="w-3.5 h-3.5 text-emerald-400" />
              <span>Your Question</span>
            </span>
            <span
              className={`text-[11px] font-mono ${
                question.length > 900 ? 'text-amber-400' : 'text-slate-500'
              }`}
            >
              {question.length}/1000
            </span>
          </label>
          <textarea
            rows={3}
            value={question}
            onChange={(e) => setQuestion(e.target.value)}
            placeholder="Ask anything about air quality, outdoor exercise safety, masks, or health precautions..."
            minLength={3}
            maxLength={1000}
            required
            className="w-full px-4 py-3 rounded-2xl bg-slate-950/90 border border-slate-700/80 text-sm text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500 leading-relaxed resize-none shadow-inner"
          />
        </div>

        {/* Validation / Error Message */}
        {error && (
          <div className="p-3.5 rounded-xl bg-rose-950/40 border border-rose-800/60 text-xs text-rose-300 flex items-start space-x-2.5">
            <AlertCircle className="w-4 h-4 text-rose-400 flex-shrink-0 mt-0.5" />
            <div className="flex-1">
              <p>{error}</p>
            </div>
          </div>
        )}

        {/* Submit Controls */}
        <div className="flex items-center justify-end space-x-3">
          <button
            type="submit"
            disabled={loading || question.trim().length < 3}
            className="flex items-center space-x-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-bold shadow-md shadow-emerald-950/50 transition-all disabled:opacity-50 disabled:cursor-not-allowed"
          >
            {loading ? (
              <>
                <div className="w-3.5 h-3.5 border-2 border-white/20 border-t-white rounded-full animate-spin" />
                <span>Consulting Gemini...</span>
              </>
            ) : (
              <>
                <span>Ask AirAware AI</span>
                <Send className="w-3.5 h-3.5" />
              </>
            )}
          </button>
        </div>
      </form>

      {/* Answer Panel */}
      {response && (
        <div className="p-5 sm:p-6 rounded-2xl bg-slate-950/90 border border-emerald-900/40 space-y-4 shadow-lg animate-fadeIn">
          <div className="flex flex-wrap items-center justify-between gap-2 pb-3 border-b border-slate-800">
            <div className="flex items-center space-x-2">
              <span className="px-2.5 py-0.5 rounded-full text-[11px] font-bold bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 flex items-center space-x-1">
                <CheckCircle2 className="w-3 h-3 text-emerald-400" />
                <span>AI Guidance</span>
              </span>
              <span className="text-xs text-slate-400 font-mono">
                {response.ai_provider}
              </span>
              {response.is_fallback && (
                <span className="px-2 py-0.5 rounded text-[10px] font-semibold bg-amber-500/10 text-amber-300 border border-amber-500/20">
                  Deterministic Fallback
                </span>
              )}
            </div>

            <div className="text-[11px] text-slate-500 flex items-center space-x-1 font-mono">
              <Clock className="w-3 h-3" />
              <span>Data As of: {formatTimestamp(response.timestamp)}</span>
            </div>
          </div>

          <div className="text-sm text-slate-200 leading-relaxed whitespace-pre-line font-sans">
            {response.answer}
          </div>

          <div className="pt-2 text-[11px] text-slate-500 border-t border-slate-800/60 leading-relaxed">
            Guidance is generated using current Open-Meteo atmospheric model estimates. Not a substitute for clinical medical advice.
          </div>
        </div>
      )}
    </div>
  );
};

import React from 'react';
import { Server, Database, CheckCircle2, XCircle, Clock, Cpu } from 'lucide-react';
import { HealthResponse } from '../../types/api';

interface SystemHealthWidgetProps {
  health: HealthResponse | null;
  loading: boolean;
  error: string | null;
  onRetry: () => void;
}

export const SystemHealthWidget: React.FC<SystemHealthWidgetProps> = ({
  health,
  loading,
  error,
  onRetry,
}) => {
  if (loading && !health) {
    return (
      <div className="bg-slate-900/60 border border-slate-800 rounded-xl p-6 animate-pulse">
        <div className="h-4 bg-slate-800 rounded w-1/4 mb-4"></div>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <div className="h-16 bg-slate-800/60 rounded"></div>
          <div className="h-16 bg-slate-800/60 rounded"></div>
          <div className="h-16 bg-slate-800/60 rounded"></div>
        </div>
      </div>
    );
  }

  if (error || !health) {
    return (
      <div className="bg-rose-950/30 border border-rose-800/60 rounded-xl p-6">
        <div className="flex items-start space-x-3">
          <XCircle className="w-5 h-5 text-rose-400 mt-0.5 flex-shrink-0" />
          <div className="flex-1">
            <h3 className="text-sm font-semibold text-rose-200">Backend Communication Offline</h3>
            <p className="text-xs text-rose-300/80 mt-1">
              {error || 'Unable to establish HTTP handshake with the FastAPI service.'}
            </p>
            <div className="mt-3 flex items-center space-x-3">
              <button
                onClick={onRetry}
                className="px-3 py-1.5 bg-rose-600 hover:bg-rose-500 text-white rounded text-xs font-medium transition"
              >
                Retry Connection
              </button>
              <span className="text-[11px] text-slate-400">
                Ensure backend is running: <code className="text-emerald-400 bg-slate-900 px-1 py-0.5 rounded font-mono">uvicorn backend.app.main:app --reload</code>
              </span>
            </div>
          </div>
        </div>
      </div>
    );
  }

  const formatTimestamp = (iso: string) => {
    try {
      return new Date(iso).toLocaleTimeString([], { hour: '2-digit', minute: '2-digit', second: '2-digit' });
    } catch {
      return iso;
    }
  };

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-xl p-5 shadow-sm">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between pb-4 border-b border-slate-800/80 gap-2">
        <div className="flex items-center space-x-2.5">
          <div className="p-1.5 rounded-lg bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
            <Server className="w-4 h-4" />
          </div>
          <div>
            <h2 className="text-sm font-semibold text-white">System Diagnostics & Telemetry</h2>
            <p className="text-xs text-slate-400">Verified against live FastAPI health endpoint (/health)</p>
          </div>
        </div>

        <div className="flex items-center space-x-3 text-xs">
          <div className="flex items-center space-x-1.5 text-slate-400">
            <Clock className="w-3.5 h-3.5" />
            <span>Updated: {formatTimestamp(health.timestamp)} UTC</span>
          </div>
          <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-slate-800 text-slate-300 border border-slate-700">
            v{health.version}
          </span>
        </div>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-3 gap-4 mt-4">
        {/* Core API Service */}
        <div className="bg-slate-950/60 border border-slate-800/80 rounded-lg p-3.5 flex items-start justify-between">
          <div className="space-y-1">
            <div className="flex items-center space-x-1.5">
              <Cpu className="w-3.5 h-3.5 text-emerald-400" />
              <span className="text-xs font-medium text-slate-300">FastAPI Runtime</span>
            </div>
            <p className="text-[11px] text-slate-400">
              {health.services.api?.details || 'Router operational'}
            </p>
          </div>
          <span className="px-2 py-0.5 rounded text-[11px] font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            {health.services.api?.status || 'healthy'}
          </span>
        </div>

        {/* Storage Readiness */}
        <div className="bg-slate-950/60 border border-slate-800/80 rounded-lg p-3.5 flex items-start justify-between">
          <div className="space-y-1">
            <div className="flex items-center space-x-1.5">
              <Database className="w-3.5 h-3.5 text-emerald-400" />
              <span className="text-xs font-medium text-slate-300">Storage Architecture</span>
            </div>
            <p className="text-[11px] text-slate-400">
              {health.services.storage?.details || 'SQLite ready for schema migration'}
            </p>
          </div>
          <span className="px-2 py-0.5 rounded text-[11px] font-medium bg-emerald-500/10 text-emerald-400 border border-emerald-500/20">
            {health.services.storage?.status || 'ready'}
          </span>
        </div>

        {/* Environment State */}
        <div className="bg-slate-950/60 border border-slate-800/80 rounded-lg p-3.5 flex items-start justify-between">
          <div className="space-y-1">
            <div className="flex items-center space-x-1.5">
              <CheckCircle2 className="w-3.5 h-3.5 text-emerald-400" />
              <span className="text-xs font-medium text-slate-300">Environment Profile</span>
            </div>
            <p className="text-[11px] text-slate-400 capitalize">
              Mode: {health.environment}
            </p>
          </div>
          <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-slate-800 text-slate-300 border border-slate-700">
            {health.environment}
          </span>
        </div>
      </div>
    </div>
  );
};


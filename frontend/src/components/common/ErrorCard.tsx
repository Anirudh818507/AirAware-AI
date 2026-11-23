import React from 'react';
import { AlertTriangle, RefreshCw } from 'lucide-react';

interface ErrorCardProps {
  message: string;
  onRetry: () => void;
  isBackendOffline?: boolean;
}

export const ErrorCard: React.FC<ErrorCardProps> = ({
  message,
  onRetry,
  isBackendOffline = false,
}) => {
  return (
    <div className="bg-rose-950/30 border border-rose-800/60 rounded-2xl p-6 sm:p-8 text-center max-w-xl mx-auto shadow-lg space-y-4">
      <div className="w-12 h-12 rounded-2xl bg-rose-500/10 border border-rose-500/20 text-rose-400 flex items-center justify-center mx-auto">
        <AlertTriangle className="w-6 h-6" />
      </div>

      <div className="space-y-1.5">
        <h3 className="text-base sm:text-lg font-bold text-white">
          {isBackendOffline ? 'Backend Service Offline' : 'Failed to Fetch Air Quality Telemetry'}
        </h3>
        <p className="text-xs sm:text-sm text-rose-200/80 leading-relaxed">
          {message}
        </p>
      </div>

      {isBackendOffline && (
        <div className="p-3 bg-slate-900 border border-slate-800 rounded-xl text-left text-xs text-slate-300 space-y-1.5 font-mono">
          <div className="text-slate-400 font-sans font-semibold">Troubleshooting Tip:</div>
          <div className="text-emerald-400">
            .\backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload
          </div>
        </div>
      )}

      <div className="pt-2">
        <button
          onClick={onRetry}
          className="inline-flex items-center space-x-2 px-5 py-2.5 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold shadow-md transition"
        >
          <RefreshCw className="w-4 h-4" />
          <span>Retry Connection</span>
        </button>
      </div>
    </div>
  );
};

import React from 'react';
import {
  Wind,
  RefreshCw,
  ExternalLink,
  Info,
  BarChart3,
  LayoutDashboard,
  Sparkles,
  Home,
  Compass,
} from 'lucide-react';
import { HealthResponse } from '../../types/api';

export type NavTab =
  | 'dashboard'
  | 'routine'
  | 'indoor'
  | 'mobility'
  | 'air-quality'
  | 'about';

interface HeaderProps {
  activeTab: NavTab;
  onTabChange: (tab: NavTab) => void;
  health: HealthResponse | null;
  loading: boolean;
  onRefresh: () => void;
}

export const Header: React.FC<HeaderProps> = ({
  activeTab,
  onTabChange,
  health,
  loading,
  onRefresh,
}) => {
  const isHealthy = health?.status === 'healthy';

  const navItems: Array<{
    id: NavTab;
    label: string;
    icon: React.ComponentType<{ className?: string }>;
    badge?: string;
  }> = [
    { id: 'dashboard', label: 'Live Dashboard', icon: LayoutDashboard },
    { id: 'routine', label: 'Routine & AI', icon: Sparkles, badge: 'AI' },
    { id: 'indoor', label: 'Indoor IAQ', icon: Home },
    { id: 'mobility', label: 'Travel & Impact', icon: Compass },
    { id: 'air-quality', label: 'Standards', icon: BarChart3 },
    { id: 'about', label: 'About', icon: Info },
  ];

  return (
    <header className="border-b border-emerald-950/60 bg-slate-950/80 backdrop-blur-xl sticky top-0 z-40 transition-colors">
      <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8">
        <div className="flex items-center justify-between h-16 sm:h-20">
          {/* Brand & Tagline */}
          <div className="flex items-center space-x-3 sm:space-x-4 flex-shrink-0">
            <div className="w-10 h-10 sm:w-11 sm:h-11 rounded-xl bg-gradient-to-br from-emerald-400 via-teal-500 to-emerald-700 flex items-center justify-center shadow-lg shadow-emerald-500/20 flex-shrink-0">
              <Wind className="w-5 h-5 sm:w-6 sm:h-6 text-slate-950 stroke-[2.2]" />
            </div>
            <div>
              <div className="flex items-center space-x-2">
                <span className="text-xl sm:text-2xl font-extrabold tracking-tight text-white font-sans">
                  AirAware <span className="text-emerald-400">AI</span>
                </span>
                <span className="hidden sm:inline-block px-2 py-0.5 text-[10px] font-semibold tracking-wider uppercase bg-emerald-500/10 text-emerald-400 border border-emerald-500/20 rounded-full">
                  Live Telemetry
                </span>
              </div>
              <p className="text-xs text-emerald-300/80 font-medium tracking-wide hidden sm:block">
                Breathe Smarter. Live Greener.
              </p>
            </div>
          </div>

          {/* Navigation Tabs - Desktop & Tablet */}
          <nav className="hidden md:flex items-center space-x-1 bg-slate-900/90 p-1.5 rounded-2xl border border-slate-800 shadow-inner">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => onTabChange(item.id)}
                  className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold transition-all relative ${
                    isActive
                      ? 'bg-emerald-600 text-white shadow-sm shadow-emerald-900/40'
                      : 'text-slate-400 hover:text-slate-200 hover:bg-slate-800/60'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{item.label}</span>
                  {item.badge && (
                    <span
                      className={`text-[9px] px-1.5 py-0.2 rounded-full uppercase font-bold tracking-wider ${
                        isActive
                          ? 'bg-emerald-800/80 text-emerald-200'
                          : 'bg-emerald-500/15 text-emerald-400'
                      }`}
                    >
                      {item.badge}
                    </span>
                  )}
                </button>
              );
            })}
          </nav>

          {/* Right Controls: Health Pill, Refresh, API Docs */}
          <div className="flex items-center space-x-2 sm:space-x-3 flex-shrink-0">
            {/* Backend Connectivity Status (Preserving existing healthApi.getHealth() indicator) */}
            <div
              className={`flex items-center space-x-2 px-3 py-1.5 rounded-full text-xs font-medium border transition-colors ${
                health === null && loading
                  ? 'bg-slate-900 border-slate-800 text-slate-400'
                  : isHealthy
                  ? 'bg-emerald-950/60 border-emerald-800/80 text-emerald-300'
                  : 'bg-rose-950/60 border-rose-800/80 text-rose-300'
              }`}
              title={
                isHealthy
                  ? `Backend online (v${health?.version})`
                  : 'Backend service offline'
              }
            >
              <span className="relative flex h-2 w-2">
                {isHealthy && (
                  <span className="animate-ping absolute inline-flex h-full w-full rounded-full bg-emerald-400 opacity-75"></span>
                )}
                <span
                  className={`relative inline-flex rounded-full h-2 w-2 ${
                    isHealthy ? 'bg-emerald-500' : 'bg-rose-500'
                  }`}
                ></span>
              </span>
              <span className="hidden sm:inline">
                {isHealthy ? 'Backend Connected' : 'Offline'}
              </span>
            </div>

            {/* Refresh Action Button */}
            <button
              onClick={onRefresh}
              disabled={loading}
              title="Refresh Telemetry & Health"
              className="p-2 sm:px-3 sm:py-2 rounded-xl bg-slate-900 hover:bg-slate-800 border border-slate-800 hover:border-slate-700 text-slate-300 hover:text-white transition disabled:opacity-50 flex items-center space-x-1.5 text-xs font-medium"
            >
              <RefreshCw
                className={`w-3.5 h-3.5 ${
                  loading ? 'animate-spin text-emerald-400' : ''
                }`}
              />
              <span className="hidden lg:inline">Sync</span>
            </button>

            {/* API Docs Link */}
            <a
              href="http://127.0.0.1:8000/api/v1/docs"
              target="_blank"
              rel="noopener noreferrer"
              className="hidden xl:flex items-center space-x-1 px-3 py-2 rounded-xl bg-emerald-950/40 hover:bg-emerald-900/50 border border-emerald-800/40 text-xs font-medium text-emerald-300 transition"
              title="View Swagger API Documentation"
            >
              <span>Swagger</span>
              <ExternalLink className="w-3 h-3" />
            </a>
          </div>
        </div>

        {/* Mobile Sub-Navigation Bar */}
        <div className="md:hidden py-2.5 overflow-x-auto no-scrollbar border-t border-slate-900">
          <nav className="flex items-center space-x-1.5 min-w-max">
            {navItems.map((item) => {
              const Icon = item.icon;
              const isActive = activeTab === item.id;
              return (
                <button
                  key={item.id}
                  onClick={() => onTabChange(item.id)}
                  className={`flex items-center space-x-1.5 px-3 py-1.5 rounded-xl text-xs font-medium transition-all ${
                    isActive
                      ? 'bg-emerald-600 text-white font-semibold'
                      : 'text-slate-400 bg-slate-900/60 hover:text-slate-200'
                  }`}
                >
                  <Icon className="w-3.5 h-3.5" />
                  <span>{item.label}</span>
                </button>
              );
            })}
          </nav>
        </div>
      </div>
    </header>
  );
};

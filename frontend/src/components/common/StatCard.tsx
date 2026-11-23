import React from 'react';

export interface StatCardProps {
  title: string;
  value: string | number;
  unit?: string;
  subtitle?: string;
  icon: React.ReactNode;
  badge?: {
    text: string;
    variant: 'good' | 'moderate' | 'sensitive' | 'unhealthy' | 'neutral' | 'info';
  };
  trend?: {
    text: string;
    isPositive?: boolean;
  };
  footerNote?: string;
}

export const StatCard: React.FC<StatCardProps> = ({
  title,
  value,
  unit,
  subtitle,
  icon,
  badge,
  trend,
  footerNote,
}) => {
  const getBadgeStyle = (variant: string) => {
    switch (variant) {
      case 'good':
        return 'bg-emerald-500/10 text-emerald-400 border-emerald-500/20';
      case 'moderate':
        return 'bg-amber-500/10 text-amber-400 border-amber-500/20';
      case 'sensitive':
        return 'bg-orange-500/10 text-orange-400 border-orange-500/20';
      case 'unhealthy':
        return 'bg-rose-500/10 text-rose-400 border-rose-500/20';
      case 'info':
        return 'bg-blue-500/10 text-blue-400 border-blue-500/20';
      default:
        return 'bg-slate-700/40 text-slate-300 border-slate-600/30';
    }
  };

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-xl p-5 hover:border-slate-700 transition duration-150 flex flex-col justify-between shadow-sm">
      <div>
        <div className="flex items-center justify-between mb-3">
          <span className="text-xs font-medium tracking-wide text-slate-400 uppercase">
            {title}
          </span>
          <div className="w-8 h-8 rounded-lg bg-slate-800/80 border border-slate-700 flex items-center justify-center text-slate-300">
            {icon}
          </div>
        </div>

        <div className="flex items-baseline space-x-2">
          <span className="text-2xl font-bold tracking-tight text-white">{value}</span>
          {unit && <span className="text-sm font-medium text-slate-400">{unit}</span>}
        </div>

        {subtitle && <p className="text-xs text-slate-400 mt-1">{subtitle}</p>}
      </div>

      <div className="mt-4 pt-3 border-t border-slate-800/60 flex items-center justify-between text-xs">
        {badge ? (
          <span
            className={`px-2 py-0.5 rounded text-[11px] font-medium border ${getBadgeStyle(
              badge.variant
            )}`}
          >
            {badge.text}
          </span>
        ) : (
          <span className="text-slate-500 text-[11px]">System Ready</span>
        )}

        {trend && (
          <span
            className={`font-medium ${
              trend.isPositive ? 'text-emerald-400' : 'text-amber-400'
            }`}
          >
            {trend.text}
          </span>
        )}

        {footerNote && <span className="text-slate-500 text-[11px] truncate">{footerNote}</span>}
      </div>
    </div>
  );
};


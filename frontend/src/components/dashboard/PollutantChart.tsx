import React from 'react';
import { BarChart3, Info } from 'lucide-react';
import { AirQualityResponse } from '../../types/api';

interface PollutantChartProps {
  data: AirQualityResponse;
}

interface ChartBarItem {
  key: string;
  label: string;
  value: number | null;
  unit: string;
  whoThreshold: number;
  color: string;
  accentBg: string;
}

export const PollutantChart: React.FC<PollutantChartProps> = ({ data }) => {
  const p = data.pollutants;
  const u = data.units;

  // Real current readings mapped to WHO guideline reference points
  // Note: Only current readings are displayed; NO fake historical data is fabricated.
  const chartItems: ChartBarItem[] = [
    {
      key: 'pm2_5',
      label: 'PM2.5',
      value: p.pm2_5,
      unit: u.pm2_5,
      whoThreshold: 15,
      color: '#10b981',
      accentBg: 'from-emerald-500 to-teal-600',
    },
    {
      key: 'pm10',
      label: 'PM10',
      value: p.pm10,
      unit: u.pm10,
      whoThreshold: 45,
      color: '#14b8a6',
      accentBg: 'from-teal-500 to-cyan-600',
    },
    {
      key: 'no2',
      label: 'NO2',
      value: p.nitrogen_dioxide,
      unit: u.nitrogen_dioxide,
      whoThreshold: 25,
      color: '#f59e0b',
      accentBg: 'from-amber-500 to-orange-600',
    },
    {
      key: 'so2',
      label: 'SO2',
      value: p.sulphur_dioxide,
      unit: u.sulphur_dioxide,
      whoThreshold: 40,
      color: '#8b5cf6',
      accentBg: 'from-purple-500 to-indigo-600',
    },
    {
      key: 'o3',
      label: 'Ozone (O3)',
      value: p.ozone,
      unit: u.ozone,
      whoThreshold: 100,
      color: '#06b6d4',
      accentBg: 'from-cyan-500 to-blue-600',
    },
    {
      key: 'co',
      label: 'CO (÷10)', // Scale down for visual normalization
      value: p.carbon_monoxide !== null ? p.carbon_monoxide / 10 : null,
      unit: `×10 ${u.carbon_monoxide}`,
      whoThreshold: 400, // Normalized for visual graph
      color: '#f97316',
      accentBg: 'from-orange-500 to-rose-600',
    },
  ];

  return (
    <div className="bg-slate-900 border border-slate-800 rounded-2xl p-5 sm:p-6 shadow-sm space-y-5">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-2 border-b border-slate-800/80 pb-4">
        <div className="flex items-center space-x-2.5">
          <div className="p-2 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400">
            <BarChart3 className="w-5 h-5" />
          </div>
          <div>
            <h2 className="text-base font-bold text-white tracking-tight">
              Current Pollutant Concentration vs. WHO Safe Targets
            </h2>
            <p className="text-xs text-slate-400">
              Comparative visualization of current model estimates against WHO 24h air quality limits
            </p>
          </div>
        </div>

        <div className="flex items-center space-x-2 text-[11px] text-slate-400">
          <Info className="w-3.5 h-3.5 text-emerald-400" />
          <span>Real-time snapshot (No synthetic time-series)</span>
        </div>
      </div>

      {/* Responsive Bar Graphic */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
        {chartItems.map((item) => {
          const val = item.value;
          const ratio = val !== null ? val / item.whoThreshold : 0;
          const percentage = val !== null ? Math.min((val / (item.whoThreshold * 2.5)) * 100, 100) : 0;
          const isOver = val !== null && val > item.whoThreshold;

          return (
            <div
              key={item.key}
              className="bg-slate-950/60 border border-slate-800/80 rounded-xl p-4 flex flex-col justify-between space-y-3"
            >
              <div className="flex items-center justify-between">
                <div>
                  <span className="text-xs font-bold text-white block">{item.label}</span>
                  <span className="text-[11px] text-slate-400">
                    WHO Guideline: {item.whoThreshold} {item.unit}
                  </span>
                </div>
                <div className="text-right">
                  <span className="text-sm font-extrabold text-white">
                    {val !== null ? val.toFixed(1) : '—'}
                  </span>
                  <span className="text-[11px] text-slate-400 font-mono ml-1">{item.unit}</span>
                </div>
              </div>

              {/* Bar visualization */}
              <div className="space-y-1.5">
                <div className="w-full bg-slate-900 rounded-full h-2.5 overflow-hidden border border-slate-800">
                  <div
                    className={`h-full rounded-full bg-gradient-to-r ${item.accentBg} transition-all duration-700`}
                    style={{ width: `${percentage}%` }}
                  ></div>
                </div>

                <div className="flex items-center justify-between text-[10px]">
                  <span className="text-slate-500">0</span>
                  <span
                    className={`font-semibold ${
                      val === null
                        ? 'text-slate-500'
                        : isOver
                        ? 'text-amber-400'
                        : 'text-emerald-400'
                    }`}
                  >
                    {val === null
                      ? 'No data'
                      : isOver
                      ? `${ratio.toFixed(1)}× WHO Limit`
                      : '✓ Within Safe Target'}
                  </span>
                  <span className="text-slate-500">2.5× Target</span>
                </div>
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
};


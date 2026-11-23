import React from 'react';
import { Flame, CloudRain, Wind, Zap } from 'lucide-react';
import { AirQualityResponse } from '../../types/api';

interface PollutantBreakdownProps {
  data: AirQualityResponse;
}

interface PollutantInfo {
  code: string;
  name: string;
  value: number | null;
  unit: string;
  whoGuide: string;
  sources: string;
  description: string;
  icon: React.ReactNode;
  levelColor: string;
}

export const PollutantBreakdown: React.FC<PollutantBreakdownProps> = ({ data }) => {
  const p = data.pollutants;
  const u = data.units;

  const pollutants: PollutantInfo[] = [
    {
      code: 'CO',
      name: 'Carbon Monoxide',
      value: p.carbon_monoxide,
      unit: u.carbon_monoxide || 'μg/m³',
      whoGuide: '4,000 μg/m³ (24h mean)',
      sources: 'Incomplete combustion of vehicular fuels, biomass, heaters',
      description: 'Colorless, odorless gas that impedes the blood’s capacity to transport oxygen to vital organs.',
      icon: <Flame className="w-4 h-4 text-amber-400" />,
      levelColor: p.carbon_monoxide !== null && p.carbon_monoxide > 4000 ? 'text-rose-400' : 'text-emerald-400',
    },
    {
      code: 'NO2',
      name: 'Nitrogen Dioxide',
      value: p.nitrogen_dioxide,
      unit: u.nitrogen_dioxide || 'μg/m³',
      whoGuide: '25 μg/m³ (24h mean)',
      sources: 'High-temperature diesel combustion, power plants, industrial boilers',
      description: 'Reddish-brown corrosive gas causing airway inflammation, chronic bronchitis, and asthma exacerbation.',
      icon: <Zap className="w-4 h-4 text-orange-400" />,
      levelColor: p.nitrogen_dioxide !== null && p.nitrogen_dioxide > 25 ? 'text-amber-400' : 'text-emerald-400',
    },
    {
      code: 'SO2',
      name: 'Sulphur Dioxide',
      value: p.sulphur_dioxide,
      unit: u.sulphur_dioxide || 'μg/m³',
      whoGuide: '40 μg/m³ (24h mean)',
      sources: 'Coal combustion in power plants, oil refineries, metal smelting',
      description: 'Pungent precursor to acid rain that triggers severe bronchoconstriction and eye irritation.',
      icon: <CloudRain className="w-4 h-4 text-purple-400" />,
      levelColor: p.sulphur_dioxide !== null && p.sulphur_dioxide > 40 ? 'text-amber-400' : 'text-emerald-400',
    },
    {
      code: 'O3',
      name: 'Ground-Level Ozone',
      value: p.ozone,
      unit: u.ozone || 'μg/m³',
      whoGuide: '100 μg/m³ (8h peak mean)',
      sources: 'Photochemical smog reactions between NOx and VOCs under solar radiation',
      description: 'Highly reactive secondary oxidizing pollutant reducing lung capacity and damaging vegetation.',
      icon: <Wind className="w-4 h-4 text-teal-400" />,
      levelColor: p.ozone !== null && p.ozone > 100 ? 'text-amber-400' : 'text-emerald-400',
    },
  ];

  return (
    <div className="space-y-4">
      <div>
        <h2 className="text-lg font-bold text-white tracking-tight">Gaseous Pollutant Breakdown</h2>
        <p className="text-xs text-slate-400">
          Secondary criteria pollutants tracked by Copernicus Atmosphere Monitoring models
        </p>
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
        {pollutants.map((item) => (
          <div
            key={item.code}
            className="bg-slate-900 border border-slate-800 rounded-2xl p-5 hover:border-slate-700/80 transition flex flex-col justify-between shadow-sm"
          >
            <div>
              <div className="flex items-center justify-between mb-3">
                <div className="flex items-center space-x-2.5">
                  <div className="p-2 rounded-xl bg-slate-800 border border-slate-700">
                    {item.icon}
                  </div>
                  <div>
                    <h3 className="text-sm font-bold text-white flex items-center space-x-1.5">
                      <span>{item.name}</span>
                      <span className="text-xs font-mono font-semibold text-slate-400">({item.code})</span>
                    </h3>
                    <span className="text-[11px] text-slate-400">{item.description}</span>
                  </div>
                </div>
              </div>

              {/* Value display */}
              <div className="my-3 p-3 bg-slate-950/60 rounded-xl border border-slate-800/80 flex items-center justify-between">
                <div>
                  <span className="text-[11px] text-slate-500 uppercase tracking-wider block">
                    Current Reading
                  </span>
                  <div className="flex items-baseline space-x-1.5 mt-0.5">
                    <span className={`text-2xl font-extrabold tracking-tight ${item.levelColor}`}>
                      {item.value !== null ? item.value.toFixed(1) : '—'}
                    </span>
                    <span className="text-xs text-slate-400 font-mono">{item.unit}</span>
                  </div>
                </div>

                <div className="text-right">
                  <span className="text-[11px] text-slate-500 uppercase tracking-wider block">
                    WHO Guideline
                  </span>
                  <span className="text-xs text-slate-300 font-medium mt-0.5 block">
                    {item.whoGuide}
                  </span>
                </div>
              </div>
            </div>

            <div className="pt-3 border-t border-slate-800/60 text-[11px] text-slate-400 flex items-start space-x-1.5">
              <span className="font-semibold text-slate-500 flex-shrink-0">Major Sources:</span>
              <span className="text-slate-400 leading-tight">{item.sources}</span>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};


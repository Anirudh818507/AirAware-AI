import React from 'react';
import { Activity } from 'lucide-react';
import { AirQualityResponse } from '../../types/api';

interface AirQualityOverviewProps {
  data: AirQualityResponse;
}

// Helper to categorize US EPA AQI (0 - 500)
function getUsAqiCategory(val: number | null) {
  if (val === null || val === undefined) {
    return { label: 'Unavailable', color: 'text-slate-400', bg: 'bg-slate-800/40 border-slate-700/40', advice: 'No current AQI reading reported.' };
  }
  if (val <= 50) {
    return { label: 'Good', color: 'text-emerald-400', bg: 'bg-emerald-950/40 border-emerald-800/50', advice: 'Air quality is satisfactory. Enjoy outdoor activities.' };
  }
  if (val <= 100) {
    return { label: 'Moderate', color: 'text-amber-400', bg: 'bg-amber-950/40 border-amber-800/50', advice: 'Acceptable; unusually sensitive individuals should take caution.' };
  }
  if (val <= 150) {
    return { label: 'Sensitive Groups', color: 'text-orange-400', bg: 'bg-orange-950/40 border-orange-800/50', advice: 'Children & individuals with respiratory illness should reduce exertion.' };
  }
  if (val <= 200) {
    return { label: 'Unhealthy', color: 'text-rose-400', bg: 'bg-rose-950/40 border-rose-800/50', advice: 'Increased likelihood of adverse effects; limit prolonged outdoor exertion.' };
  }
  if (val <= 300) {
    return { label: 'Very Unhealthy', color: 'text-purple-400', bg: 'bg-purple-950/40 border-purple-800/50', advice: 'Health alert: avoid outdoor exertion; use indoor HEPA filtration.' };
  }
  return { label: 'Hazardous', color: 'text-rose-500', bg: 'bg-rose-950/60 border-rose-800/70', advice: 'Health warnings of emergency conditions: entire population affected.' };
}

// Helper to categorize European AQI
function getEuropeanAqiCategory(val: number | null) {
  if (val === null || val === undefined) {
    return { label: 'Unavailable', color: 'text-slate-400', bg: 'bg-slate-800/40 border-slate-700/40' };
  }
  // European AQI index bands (often reported as 1 to 6 or continuous 0-100+)
  if (val <= 20) return { label: 'Very Good', color: 'text-emerald-400', bg: 'bg-emerald-950/40 border-emerald-800/50' };
  if (val <= 40) return { label: 'Good', color: 'text-teal-400', bg: 'bg-teal-950/40 border-teal-800/50' };
  if (val <= 60) return { label: 'Medium', color: 'text-amber-400', bg: 'bg-amber-950/40 border-amber-800/50' };
  if (val <= 80) return { label: 'Poor', color: 'text-orange-400', bg: 'bg-orange-950/40 border-orange-800/50' };
  if (val <= 100) return { label: 'Very Poor', color: 'text-rose-400', bg: 'bg-rose-950/40 border-rose-800/50' };
  return { label: 'Extremely Poor', color: 'text-purple-400', bg: 'bg-purple-950/40 border-purple-800/50' };
}

// Helper for PM2.5 threshold (WHO 24h mean: 15 μg/m³)
function getPm25Status(val: number | null) {
  if (val === null) return { ratio: 0, text: 'N/A', alert: 'text-slate-400' };
  const ratio = (val / 15).toFixed(1);
  if (val <= 15) return { ratio: Math.min(val / 15 * 100, 100), text: 'Within WHO Guideline (≤15 μg/m³)', alert: 'text-emerald-400' };
  return { ratio: Math.min((val / 150) * 100, 100), text: `${ratio}× above WHO 24h limit`, alert: 'text-amber-400' };
}

// Helper for PM10 threshold (WHO 24h mean: 45 μg/m³)
function getPm10Status(val: number | null) {
  if (val === null) return { ratio: 0, text: 'N/A', alert: 'text-slate-400' };
  const ratio = (val / 45).toFixed(1);
  if (val <= 45) return { ratio: Math.min(val / 45 * 100, 100), text: 'Within WHO Guideline (≤45 μg/m³)', alert: 'text-emerald-400' };
  return { ratio: Math.min((val / 200) * 100, 100), text: `${ratio}× above WHO 24h limit`, alert: 'text-amber-400' };
}

export const AirQualityOverview: React.FC<AirQualityOverviewProps> = ({ data }) => {
  const usAqi = data.indices.us_aqi;
  const euAqi = data.indices.european_aqi;
  const pm25 = data.pollutants.pm2_5;
  const pm10 = data.pollutants.pm10;

  const usCat = getUsAqiCategory(usAqi);
  const euCat = getEuropeanAqiCategory(euAqi);
  const pm25Info = getPm25Status(pm25);
  const pm10Info = getPm10Status(pm10);

  return (
    <div className="space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-lg font-bold text-white tracking-tight">Air Quality Overview</h2>
          <p className="text-xs text-slate-400">
            Primary atmospheric indices and critical particulate concentrations
          </p>
        </div>
        <div className="flex items-center space-x-1.5 text-xs text-emerald-400 bg-emerald-500/10 border border-emerald-500/20 px-2.5 py-1 rounded-lg">
          <Activity className="w-3.5 h-3.5" />
          <span>Live Values</span>
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        {/* US EPA AQI Card */}
        <div className={`rounded-2xl p-5 border ${usCat.bg} transition shadow-sm flex flex-col justify-between`}>
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold tracking-wide uppercase text-slate-400">
                US EPA AQI
              </span>
              <span className={`px-2 py-0.5 rounded-full text-[11px] font-bold border ${usCat.bg} ${usCat.color}`}>
                {usCat.label}
              </span>
            </div>
            <div className="flex items-baseline space-x-2 my-2">
              <span className={`text-4xl font-extrabold tracking-tight ${usCat.color}`}>
                {usAqi !== null ? usAqi : '—'}
              </span>
              <span className="text-xs text-slate-400 font-mono">USAQI (0–500)</span>
            </div>
            <p className="text-xs text-slate-300 mt-2 leading-relaxed">{usCat.advice}</p>
          </div>

          <div className="pt-3 mt-4 border-t border-slate-800/60 text-[11px] text-slate-400 flex items-center justify-between">
            <span>Scale: US EPA</span>
            <span className="text-amber-400/90 font-medium">Not Indian NAQI</span>
          </div>
        </div>

        {/* European AQI Card */}
        <div className={`rounded-2xl p-5 border ${euCat.bg} transition shadow-sm flex flex-col justify-between`}>
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold tracking-wide uppercase text-slate-400">
                European AQI
              </span>
              <span className={`px-2 py-0.5 rounded-full text-[11px] font-bold border ${euCat.bg} ${euCat.color}`}>
                {euCat.label}
              </span>
            </div>
            <div className="flex items-baseline space-x-2 my-2">
              <span className={`text-4xl font-extrabold tracking-tight ${euCat.color}`}>
                {euAqi !== null ? euAqi : '—'}
              </span>
              <span className="text-xs text-slate-400 font-mono">EAQI Index</span>
            </div>
            <p className="text-xs text-slate-300 mt-2 leading-relaxed">
              Standardized European Environment Agency (EEA) multi-pollutant severity index.
            </p>
          </div>

          <div className="pt-3 mt-4 border-t border-slate-800/60 text-[11px] text-slate-400 flex items-center justify-between">
            <span>Provider: CAMS Model</span>
            <span className="text-emerald-400">Standardized</span>
          </div>
        </div>

        {/* Fine Particulate Matter PM2.5 Card */}
        <div className="rounded-2xl p-5 border border-slate-800 bg-slate-900/90 transition shadow-sm flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold tracking-wide uppercase text-slate-400">
                PM2.5 (Fine Particles)
              </span>
              <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-slate-800 text-slate-300 border border-slate-700">
                {data.units.pm2_5 || 'μg/m³'}
              </span>
            </div>
            <div className="flex items-baseline space-x-2 my-2">
              <span className="text-3xl font-extrabold tracking-tight text-white">
                {pm25 !== null ? pm25.toFixed(1) : '—'}
              </span>
              <span className="text-xs text-slate-400">μg/m³</span>
            </div>
            <p className={`text-xs font-medium mt-1 ${pm25Info.alert}`}>
              {pm25Info.text}
            </p>
          </div>

          {/* Progress gauge towards safe limits */}
          <div className="mt-4 pt-3 border-t border-slate-800/80">
            <div className="flex justify-between text-[11px] text-slate-500 mb-1">
              <span>WHO Target: 15 μg/m³</span>
              <span>{pm25 !== null ? `${pm25.toFixed(0)} μg/m³` : 'N/A'}</span>
            </div>
            <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div
                className={`h-1.5 rounded-full transition-all duration-500 ${
                  pm25 !== null && pm25 <= 15
                    ? 'bg-emerald-500'
                    : pm25 !== null && pm25 <= 35
                    ? 'bg-amber-500'
                    : 'bg-rose-500'
                }`}
                style={{ width: `${pm25 !== null ? Math.min((pm25 / 150) * 100, 100) : 0}%` }}
              ></div>
            </div>
          </div>
        </div>

        {/* Coarse Particulate Matter PM10 Card */}
        <div className="rounded-2xl p-5 border border-slate-800 bg-slate-900/90 transition shadow-sm flex flex-col justify-between">
          <div>
            <div className="flex items-center justify-between mb-2">
              <span className="text-xs font-semibold tracking-wide uppercase text-slate-400">
                PM10 (Coarse Dust)
              </span>
              <span className="px-2 py-0.5 rounded text-[11px] font-mono bg-slate-800 text-slate-300 border border-slate-700">
                {data.units.pm10 || 'μg/m³'}
              </span>
            </div>
            <div className="flex items-baseline space-x-2 my-2">
              <span className="text-3xl font-extrabold tracking-tight text-white">
                {pm10 !== null ? pm10.toFixed(1) : '—'}
              </span>
              <span className="text-xs text-slate-400">μg/m³</span>
            </div>
            <p className={`text-xs font-medium mt-1 ${pm10Info.alert}`}>
              {pm10Info.text}
            </p>
          </div>

          {/* Progress gauge towards safe limits */}
          <div className="mt-4 pt-3 border-t border-slate-800/80">
            <div className="flex justify-between text-[11px] text-slate-500 mb-1">
              <span>WHO Target: 45 μg/m³</span>
              <span>{pm10 !== null ? `${pm10.toFixed(0)} μg/m³` : 'N/A'}</span>
            </div>
            <div className="w-full bg-slate-800 rounded-full h-1.5 overflow-hidden">
              <div
                className={`h-1.5 rounded-full transition-all duration-500 ${
                  pm10 !== null && pm10 <= 45
                    ? 'bg-emerald-500'
                    : pm10 !== null && pm10 <= 100
                    ? 'bg-amber-500'
                    : 'bg-rose-500'
                }`}
                style={{ width: `${pm10 !== null ? Math.min((pm10 / 200) * 100, 100) : 0}%` }}
              ></div>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
};

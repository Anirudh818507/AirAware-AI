import React from 'react';
import { Wind, ShieldCheck, Layers, Sparkles, BookOpen } from 'lucide-react';

export const AboutSection: React.FC = () => {
  return (
    <div className="space-y-8 max-w-5xl mx-auto py-2">
      {/* Hero Banner */}
      <div className="bg-gradient-to-r from-emerald-950/60 via-slate-900 to-teal-950/40 border border-emerald-800/40 rounded-3xl p-6 sm:p-10 shadow-lg">
        <div className="flex items-center space-x-3 mb-4">
          <div className="w-12 h-12 rounded-2xl bg-gradient-to-br from-emerald-400 to-teal-600 flex items-center justify-center text-slate-950 shadow-md shadow-emerald-500/20">
            <Wind className="w-6 h-6 stroke-[2.2]" />
          </div>
          <div>
            <h1 className="text-2xl sm:text-3xl font-extrabold text-white tracking-tight">
              AirAware <span className="text-emerald-400">AI</span>
            </h1>
            <p className="text-xs sm:text-sm text-emerald-300 font-medium">
              Breathe Smarter. Live Greener.
            </p>
          </div>
        </div>

        <p className="text-sm sm:text-base text-slate-300 leading-relaxed max-w-3xl">
          AirAware AI is an environmental intelligence platform engineered for urban air pollution challenges. 
          By combining high-resolution atmospheric models, Copernicus CAMS spatial simulations, and modern full-stack 
          telemetry, AirAware AI provides transparent, actionable air quality insights to citizens and policymakers.
        </p>
      </div>

      {/* Core Principles */}
      <div className="grid grid-cols-1 md:grid-cols-3 gap-5">
        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center">
            <Sparkles className="w-5 h-5" />
          </div>
          <h3 className="text-base font-bold text-white">Zero Synthetic Data</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            We never fabricate or hallucinate readings. Every number is fetched live from Open-Meteo & Copernicus CAMS numerical atmospheric reanalysis. Missing values are explicitly flagged as null.
          </p>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-teal-500/10 border border-teal-500/20 text-teal-400 flex items-center justify-center">
            <ShieldCheck className="w-5 h-5" />
          </div>
          <h3 className="text-base font-bold text-white">Scientific Transparency</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            Atmospheric model estimates are clearly distinguished from physical in-situ sensors. We clearly demarcate US EPA AQI and European AQI from Indian CPCB National AQI (NAQI).
          </p>
        </div>

        <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 space-y-3">
          <div className="w-10 h-10 rounded-xl bg-blue-500/10 border border-blue-500/20 text-blue-400 flex items-center justify-center">
            <Layers className="w-5 h-5" />
          </div>
          <h3 className="text-base font-bold text-white">Modular Architecture</h3>
          <p className="text-xs text-slate-400 leading-relaxed">
            Built with React 18, TypeScript, Tailwind CSS, Python 3.12, FastAPI, and Pytest. Ready for upcoming IoT station stream ingestion and machine learning dispersion forecasting.
          </p>
        </div>
      </div>

      {/* Understanding AQI Standards Matrix */}
      <div className="bg-slate-900 border border-slate-800 rounded-2xl p-6 sm:p-8 space-y-4">
        <div className="flex items-center space-x-2 text-white">
          <BookOpen className="w-5 h-5 text-emerald-400" />
          <h2 className="text-lg font-bold">Understanding Air Quality Index (AQI) Standards</h2>
        </div>
        <p className="text-xs sm:text-sm text-slate-300 leading-relaxed">
          Air Quality Indices aggregate multi-pollutant concentrations into a single intuitive number. However, formulas differ across regions:
        </p>

        <div className="overflow-x-auto pt-2">
          <table className="w-full text-left text-xs border-collapse">
            <thead>
              <tr className="border-b border-slate-800 text-slate-400 font-semibold">
                <th className="py-2.5 px-3">Standard</th>
                <th className="py-2.5 px-3">Range</th>
                <th className="py-2.5 px-3">Key Focus Pollutants</th>
                <th className="py-2.5 px-3">Primary Region</th>
              </tr>
            </thead>
            <tbody className="divide-y divide-slate-800/60 text-slate-300">
              <tr>
                <td className="py-2.5 px-3 font-semibold text-emerald-400">US EPA AQI</td>
                <td className="py-2.5 px-3 font-mono">0 – 500</td>
                <td className="py-2.5 px-3">PM2.5, PM10, O3, NO2, CO, SO2</td>
                <td className="py-2.5 px-3">United States & Global Reference</td>
              </tr>
              <tr>
                <td className="py-2.5 px-3 font-semibold text-teal-400">European AQI (EAQI)</td>
                <td className="py-2.5 px-3 font-mono">1 – 6 (or 0–100)</td>
                <td className="py-2.5 px-3">PM2.5, PM10, NO2, O3, SO2</td>
                <td className="py-2.5 px-3">European Environment Agency (EEA)</td>
              </tr>
              <tr>
                <td className="py-2.5 px-3 font-semibold text-amber-400">Indian CPCB NAQI</td>
                <td className="py-2.5 px-3 font-mono">0 – 500</td>
                <td className="py-2.5 px-3">PM2.5, PM10, NO2, NH3, SO2, CO, O3, Pb</td>
                <td className="py-2.5 px-3">India (Central Pollution Control Board)</td>
              </tr>
            </tbody>
          </table>
        </div>
      </div>
    </div>
  );
};

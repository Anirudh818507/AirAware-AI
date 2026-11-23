import React from 'react';
import { ShieldAlert, Database, MapPin, Clock, FileText, CheckCircle2, AlertTriangle } from 'lucide-react';
import { AirQualityResponse } from '../../types/api';

interface TransparencyCardProps {
  data: AirQualityResponse;
}

export const TransparencyCard: React.FC<TransparencyCardProps> = ({ data }) => {
  const { attribution, timestamp, timezone, timezone_abbreviation, utc_offset_seconds, grid_coordinates } = data;

  const formatTimestamp = (iso: string) => {
    try {
      const date = new Date(iso);
      return date.toLocaleString('en-US', {
        weekday: 'short',
        year: 'numeric',
        month: 'short',
        day: 'numeric',
        hour: '2-digit',
        minute: '2-digit',
        timeZoneName: 'short',
      });
    } catch {
      return iso;
    }
  };

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-5 sm:p-6 shadow-sm space-y-5">
      <div className="flex items-center space-x-2.5 pb-4 border-b border-slate-800/80">
        <div className="p-2 rounded-xl bg-teal-500/10 border border-teal-500/20 text-teal-400">
          <Database className="w-5 h-5" />
        </div>
        <div>
          <h2 className="text-base font-bold text-white tracking-tight">
            Scientific Provenance & Transparency Notice
          </h2>
          <p className="text-xs text-slate-400">
            Methodology disclosure, atmospheric data sources, and regulatory distinctions
          </p>
        </div>
      </div>

      {/* Critical NAQI Disclaimer Callout */}
      <div className="bg-amber-950/30 border border-amber-800/60 rounded-xl p-4 flex items-start space-x-3 text-xs leading-relaxed text-amber-200/90">
        <AlertTriangle className="w-5 h-5 text-amber-400 flex-shrink-0 mt-0.5" />
        <div className="space-y-1">
          <h4 className="font-bold text-amber-300">
            Important Distinction from Indian CPCB National AQI (NAQI)
          </h4>
          <p>
            The AQI values displayed above follow the <strong>United States EPA AQI</strong> and <strong>European Environment Agency (EAQI)</strong> standards. 
            They must <strong>NOT</strong> be confused with the <strong>Indian Central Pollution Control Board (CPCB) NAQI</strong>. 
            Indian NAQI utilizes different concentration sub-index breakpoints, 24-hour weighted averaging formulations, and differing dominant pollutant logic.
          </p>
        </div>
      </div>

      {/* Model-Based Estimate Disclosure */}
      <div className="bg-emerald-950/20 border border-emerald-800/40 rounded-xl p-4 flex items-start space-x-3 text-xs leading-relaxed text-emerald-200/90">
        <ShieldAlert className="w-5 h-5 text-emerald-400 flex-shrink-0 mt-0.5" />
        <div className="space-y-1">
          <h4 className="font-bold text-emerald-300">
            Atmospheric Model Estimates (Spatial Simulation)
          </h4>
          <p>
            {attribution.disclaimer}
          </p>
        </div>
      </div>

      {/* Metadata Grid */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 text-xs pt-1">
        <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5 space-y-1">
          <div className="flex items-center space-x-1.5 text-slate-400">
            <Clock className="w-3.5 h-3.5 text-emerald-400" />
            <span className="font-medium">Model Valid Time</span>
          </div>
          <p className="text-white font-mono font-medium">{formatTimestamp(timestamp)}</p>
          <span className="text-[11px] text-slate-500 block">
            {timezone || 'UTC'} ({timezone_abbreviation || 'GMT'}, UTC{utc_offset_seconds ? (utc_offset_seconds >= 0 ? `+${utc_offset_seconds/3600}` : `${utc_offset_seconds/3600}`) : ''})
          </span>
        </div>

        <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5 space-y-1">
          <div className="flex items-center space-x-1.5 text-slate-400">
            <Database className="w-3.5 h-3.5 text-teal-400" />
            <span className="font-medium">Upstream Provider</span>
          </div>
          <p className="text-white font-semibold">{attribution.provider}</p>
          <span className="text-[11px] text-slate-500 block">{attribution.data_source}</span>
        </div>

        <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5 space-y-1">
          <div className="flex items-center space-x-1.5 text-slate-400">
            <MapPin className="w-3.5 h-3.5 text-amber-400" />
            <span className="font-medium">Model Grid Cell</span>
          </div>
          <p className="text-white font-mono">
            {grid_coordinates?.latitude ? `${grid_coordinates.latitude.toFixed(2)}°N, ${grid_coordinates.longitude?.toFixed(2)}°E` : 'Interpolated'}
          </p>
          <span className="text-[11px] text-slate-500 block">
            Elevation: {grid_coordinates?.elevation !== undefined && grid_coordinates?.elevation !== null ? `${grid_coordinates.elevation} m` : 'Sea level'}
          </span>
        </div>

        <div className="bg-slate-950/60 border border-slate-800 rounded-xl p-3.5 space-y-1">
          <div className="flex items-center space-x-1.5 text-slate-400">
            <FileText className="w-3.5 h-3.5 text-blue-400" />
            <span className="font-medium">Data Licensing</span>
          </div>
          <p className="text-white font-semibold">{attribution.license}</p>
          <span className="text-[11px] text-emerald-400 block flex items-center space-x-1">
            <CheckCircle2 className="w-3 h-3" />
            <span>Open Atmospheric Science</span>
          </span>
        </div>
      </div>
    </div>
  );
};


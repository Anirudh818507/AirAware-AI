import React from 'react';
import { 
  Gauge, 
  ShieldAlert, 
  Layers, 
  Radio, 
  Activity,
  Info,
  Wind,
  ShieldCheck,
  Cpu
} from 'lucide-react';
import { StatCard } from '../common/StatCard';
import { AQICategory, PollutantStandard } from '../../types/api';

const EPA_AQI_SCALE: AQICategory[] = [
  {
    name: 'Good',
    min: 0,
    max: 50,
    color: '#10b981',
    textColor: 'text-emerald-400',
    bgLight: 'bg-emerald-500/10 border-emerald-500/20',
    description: 'Air quality is satisfactory, and air pollution poses little or no risk.',
    healthImplications: 'Ideal conditions for all outdoor activities.',
  },
  {
    name: 'Moderate',
    min: 51,
    max: 100,
    color: '#f59e0b',
    textColor: 'text-amber-400',
    bgLight: 'bg-amber-500/10 border-amber-500/20',
    description: 'Air quality is acceptable; unusually sensitive individuals may experience mild effects.',
    healthImplications: 'Sensitive groups should consider limiting prolonged outdoor exertion.',
  },
  {
    name: 'Unhealthy for Sensitive Groups',
    min: 101,
    max: 150,
    color: '#f97316',
    textColor: 'text-orange-400',
    bgLight: 'bg-orange-500/10 border-orange-500/20',
    description: 'Members of sensitive groups may experience health effects.',
    healthImplications: 'Children, older adults, and individuals with respiratory issues should reduce exertion.',
  },
  {
    name: 'Unhealthy',
    min: 151,
    max: 200,
    color: '#ef4444',
    textColor: 'text-rose-400',
    bgLight: 'bg-rose-500/10 border-rose-500/20',
    description: 'Everyone may begin to experience health effects; sensitive groups more serious.',
    healthImplications: 'Active people and children should avoid prolonged outdoor exertion.',
  },
  {
    name: 'Very Unhealthy',
    min: 201,
    max: 300,
    color: '#8b5cf6',
    textColor: 'text-purple-400',
    bgLight: 'bg-purple-500/10 border-purple-500/20',
    description: 'Health alert: risk of health effects increased for everyone.',
    healthImplications: 'Avoid outdoor physical activities; use indoor HEPA filtration.',
  },
  {
    name: 'Hazardous',
    min: 301,
    max: 500,
    color: '#881337',
    textColor: 'text-rose-300',
    bgLight: 'bg-rose-950/40 border-rose-800/40',
    description: 'Health warning of emergency conditions: entire population likely affected.',
    healthImplications: 'Remain indoors with clean air measures; emergency level precautions.',
  },
];

const MONITORED_POLLUTANTS: PollutantStandard[] = [
  {
    code: 'PM2.5',
    name: 'Fine Particulate Matter (≤2.5 µm)',
    unit: 'µg/m³',
    primarySources: ['Vehicle exhaust', 'Industrial combustion', 'Biomass burning'],
    whoSafeThreshold: '15 µg/m³ 24h mean',
    description: 'Microscopic particles that penetrate deeply into lungs and enter the bloodstream.',
  },
  {
    code: 'PM10',
    name: 'Coarse Particulate Matter (≤10 µm)',
    unit: 'µg/m³',
    primarySources: ['Road dust', 'Construction', 'Agricultural operations'],
    whoSafeThreshold: '45 µg/m³ 24h mean',
    description: 'Inhalable particles causing upper respiratory irritation and aggravation of asthma.',
  },
  {
    code: 'NO2',
    name: 'Nitrogen Dioxide',
    unit: 'ppb',
    primarySources: ['Internal combustion engines', 'Power generation plants'],
    whoSafeThreshold: '25 µg/m³ 24h mean',
    description: 'Precursor to ground-level ozone and particulate matter; airway irritant.',
  },
  {
    code: 'O3',
    name: 'Ground-Level Ozone',
    unit: 'ppb',
    primarySources: ['Photochemical reactions between NOx and VOCs under sunlight'],
    whoSafeThreshold: '100 µg/m³ 8h mean',
    description: 'Potent oxidizing agent causing inflammation of respiratory tracts and reduced lung capacity.',
  },
  {
    code: 'CO',
    name: 'Carbon Monoxide',
    unit: 'ppm',
    primarySources: ['Incomplete combustion of fossil fuels', 'Motor vehicles'],
    whoSafeThreshold: '4 mg/m³ 24h mean',
    description: 'Reduces oxygen delivery to body organs and tissues by binding to hemoglobin.',
  },
  {
    code: 'SO2',
    name: 'Sulfur Dioxide',
    unit: 'ppb',
    primarySources: ['Fossil fuel combustion at power plants', 'Industrial processes'],
    whoSafeThreshold: '40 µg/m³ 24h mean',
    description: 'Contributes to acid rain formation and respiratory bronchoconstriction.',
  },
];

export const EnvironmentalDashboard: React.FC = () => {
  return (
    <div className="space-y-8">
      {/* Platform Overview Banner */}
      <div className="bg-gradient-to-r from-slate-900 via-slate-900 to-emerald-950/40 border border-slate-800 rounded-2xl p-6 sm:p-8">
        <div className="max-w-3xl">
          <div className="inline-flex items-center space-x-2 px-3 py-1 rounded-full bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 text-xs font-semibold uppercase tracking-wider mb-3">
            <Activity className="w-3.5 h-3.5" />
            <span>Phase 1 Architecture Baseline</span>
          </div>
          <h1 className="text-2xl sm:text-3xl font-bold tracking-tight text-white">
            Urban Air Quality Intelligence & Telemetry Platform
          </h1>
          <p className="mt-2 text-sm sm:text-base text-slate-300 leading-relaxed">
            Competition-grade architecture designed for real-time sensor ingestion, spatial interpolation, 
            multi-pollutant air quality forecasting, and actionable health guidance.
          </p>
        </div>

        {/* Architecture Pipeline Cards */}
        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4 mt-6 pt-6 border-t border-slate-800/80">
          <div className="bg-slate-950/50 border border-slate-800 rounded-lg p-3.5">
            <div className="flex items-center space-x-2 text-emerald-400 text-xs font-medium mb-1">
              <Radio className="w-4 h-4" />
              <span>1. Ingestion Pipeline</span>
            </div>
            <p className="text-[11px] text-slate-400">
              Station telemetry & IoT sensor streams ready for connector integration.
            </p>
          </div>

          <div className="bg-slate-950/50 border border-slate-800 rounded-lg p-3.5">
            <div className="flex items-center space-x-2 text-emerald-400 text-xs font-medium mb-1">
              <Layers className="w-4 h-4" />
              <span>2. API & Core Engine</span>
            </div>
            <p className="text-[11px] text-slate-400">
              Modular FastAPI layer with typed Pydantic models & validation rules.
            </p>
          </div>

          <div className="bg-slate-950/50 border border-slate-800 rounded-lg p-3.5">
            <div className="flex items-center space-x-2 text-emerald-400 text-xs font-medium mb-1">
              <Gauge className="w-4 h-4" />
              <span>3. Analytical Layer</span>
            </div>
            <p className="text-[11px] text-slate-400">
              EPA AQI calculation engine & pollutant index categorization models.
            </p>
          </div>

          <div className="bg-slate-950/50 border border-slate-800 rounded-lg p-3.5">
            <div className="flex items-center space-x-2 text-emerald-400 text-xs font-medium mb-1">
              <ShieldAlert className="w-4 h-4" />
              <span>4. Citizen Advisory</span>
            </div>
            <p className="text-[11px] text-slate-400">
              Automated vulnerable population health advisory and alert generation.
            </p>
          </div>
        </div>
      </div>

      {/* Quick Architectural Status Cards */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <StatCard
          title="Monitored Pollutants"
          value="6"
          unit="Criteria Parameters"
          subtitle="PM2.5, PM10, NO2, O3, CO, SO2"
          icon={<Wind className="w-4 h-4" />}
          badge={{ text: "EPA Standard", variant: "good" }}
          footerNote="Standardized Criteria Array"
        />
        <StatCard
          title="Classification Scale"
          value="0 - 500"
          unit="AQI Range"
          subtitle="6 Defined Health Severity Categories"
          icon={<Gauge className="w-4 h-4" />}
          badge={{ text: "EPA Index", variant: "info" }}
          footerNote="Real-time Index Mapping"
        />
        <StatCard
          title="Pipeline State"
          value="Stage 1"
          unit="Architecture"
          subtitle="Core API & Health Monitoring Active"
          icon={<Cpu className="w-4 h-4" />}
          badge={{ text: "Operational", variant: "good" }}
          footerNote="Awaiting Ingestion Stream"
        />
        <StatCard
          title="Advisory Engine"
          value="Ready"
          unit="Health Thresholds"
          subtitle="Automated Guidance Matrix Configured"
          icon={<ShieldCheck className="w-4 h-4" />}
          badge={{ text: "Compliant", variant: "good" }}
          footerNote="WHO & EPA Guidelines"
        />
      </div>

      {/* Monitored Pollutant Target Schemas */}
      <div>
        <div className="flex flex-col sm:flex-row sm:items-center justify-between mb-4 gap-2">
          <div>
            <h2 className="text-lg font-bold text-white tracking-tight">
              Criteria Air Pollutants Target Matrix
            </h2>
            <p className="text-xs text-slate-400">
              Standardized parameters tracked across municipal monitoring stations
            </p>
          </div>
          <div className="flex items-center space-x-2 text-xs text-amber-400 bg-amber-500/10 border border-amber-500/20 px-3 py-1.5 rounded-lg">
            <Info className="w-3.5 h-3.5 flex-shrink-0" />
            <span>Real telemetry: Sensor ingestion stream opens in upcoming phase</span>
          </div>
        </div>

        <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-4">
          {MONITORED_POLLUTANTS.map((pollutant) => (
            <div
              key={pollutant.code}
              className="bg-slate-900 border border-slate-800 rounded-xl p-5 hover:border-slate-700 transition flex flex-col justify-between"
            >
              <div>
                <div className="flex items-center justify-between mb-2">
                  <span className="text-base font-bold text-white">{pollutant.code}</span>
                  <span className="text-xs font-mono px-2 py-0.5 rounded bg-slate-800 text-slate-300 border border-slate-700">
                    {pollutant.unit}
                  </span>
                </div>
                <h3 className="text-xs font-semibold text-emerald-400 mb-1">{pollutant.name}</h3>
                <p className="text-xs text-slate-400 mb-3">{pollutant.description}</p>
              </div>

              <div className="space-y-2 pt-3 border-t border-slate-800/80 text-[11px]">
                <div>
                  <span className="text-slate-500 block">WHO Threshold:</span>
                  <span className="text-slate-300 font-medium">{pollutant.whoSafeThreshold}</span>
                </div>
                <div>
                  <span className="text-slate-500 block">Primary Urban Sources:</span>
                  <span className="text-slate-400">{pollutant.primarySources.join(', ')}</span>
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>

      {/* Official EPA AQI Reference Scale */}
      <div>
        <div className="mb-4">
          <h2 className="text-lg font-bold text-white tracking-tight">
            Air Quality Index (AQI) Reference Standards
          </h2>
          <p className="text-xs text-slate-400">
            Standard classification scale utilized for evaluating urban air pollution severity
          </p>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-4">
          {EPA_AQI_SCALE.map((category) => (
            <div
              key={category.name}
              className={`rounded-xl p-5 border ${category.bgLight} transition flex flex-col justify-between`}
            >
              <div>
                <div className="flex items-center justify-between mb-2">
                  <h3 className={`text-sm font-bold ${category.textColor}`}>{category.name}</h3>
                  <span className="text-xs font-mono font-semibold px-2 py-0.5 rounded bg-slate-950/60 border border-slate-800 text-slate-300">
                    AQI {category.min} - {category.max}
                  </span>
                </div>
                <p className="text-xs text-slate-300 mb-3">{category.description}</p>
              </div>

              <div className="pt-3 border-t border-slate-800/40 text-[11px]">
                <span className="text-slate-400 font-medium block mb-0.5">Health Guidance:</span>
                <span className="text-slate-300">{category.healthImplications}</span>
              </div>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
};


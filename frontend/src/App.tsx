import React, { useState, useEffect, useCallback } from 'react';
import { Header, NavTab } from './components/common/Header';
import { LocationSelector, LocationCoordinates } from './components/dashboard/LocationSelector';
import { AirQualityOverview } from './components/dashboard/AirQualityOverview';
import { PollutantBreakdown } from './components/dashboard/PollutantBreakdown';
import { PollutantChart } from './components/dashboard/PollutantChart';
import { TransparencyCard } from './components/dashboard/TransparencyCard';
import { AboutSection } from './components/dashboard/AboutSection';
import { LoadingSkeleton } from './components/common/LoadingSkeleton';
import { ErrorCard } from './components/common/ErrorCard';
import { EnvironmentalDashboard } from './components/dashboard/EnvironmentalDashboard';
import { AIAssistantWidget } from './components/ai/AIAssistantWidget';
import { DailyRoutineWidget } from './components/routine/DailyRoutineWidget';
import { IndoorAdvisorWidget } from './components/indoor/IndoorAdvisorWidget';
import { SustainableAlternativesWidget } from './components/mobility/SustainableAlternativesWidget';
import { ImpactTrackerWidget } from './components/mobility/ImpactTrackerWidget';
import { airQualityApi, healthApi } from './services/api';
import { AirQualityResponse, HealthResponse } from './types/api';

// Default fallback location: Chennai, Tamil Nadu, India
const DEFAULT_LOCATION: LocationCoordinates = {
  name: 'Chennai (Default)',
  latitude: 13.0827,
  longitude: 80.2707,
};

export const App: React.FC = () => {
  // Navigation State
  const [activeTab, setActiveTab] = useState<NavTab>('dashboard');

  // Location State
  const [location, setLocation] = useState<LocationCoordinates>(DEFAULT_LOCATION);

  // Live Air Quality State
  const [airQuality, setAirQuality] = useState<AirQualityResponse | null>(null);
  const [aqLoading, setAqLoading] = useState<boolean>(true);
  const [aqError, setAqError] = useState<string | null>(null);

  // Backend Health Telemetry State
  const [health, setHealth] = useState<HealthResponse | null>(null);
  const [healthLoading, setHealthLoading] = useState<boolean>(false);

  // Fetch Live Air Quality
  const fetchAirQuality = useCallback(async (lat: number, lon: number) => {
    setAqLoading(true);
    setAqError(null);
    try {
      const data = await airQualityApi.getAirQuality(lat, lon);
      setAirQuality(data);
    } catch (err: unknown) {
      const message =
        err instanceof Error
          ? err.message
          : 'Failed to retrieve live atmospheric telemetry from backend.';
      setAqError(message);
    } finally {
      setAqLoading(false);
    }
  }, []);

  // Fetch Backend Health Check
  const fetchHealth = useCallback(async () => {
    setHealthLoading(true);
    try {
      const data = await healthApi.getHealth();
      setHealth(data);
    } catch {
      setHealth(null);
    } finally {
      setHealthLoading(false);
    }
  }, []);

  // Synchronize All Telemetry
  const handleRefreshAll = useCallback(() => {
    fetchHealth();
    fetchAirQuality(location.latitude, location.longitude);
  }, [fetchHealth, fetchAirQuality, location.latitude, location.longitude]);

  // Handle location changes (preset click, GPS, or manual coords)
  const handleLocationChange = (newCoords: LocationCoordinates) => {
    setLocation(newCoords);
    fetchAirQuality(newCoords.latitude, newCoords.longitude);
  };

  // Initial load
  useEffect(() => {
    fetchHealth();
    fetchAirQuality(location.latitude, location.longitude);
  }, [fetchHealth, fetchAirQuality]);

  return (
    <div className="min-h-screen flex flex-col bg-slate-950 text-slate-100 selection:bg-emerald-500 selection:text-white font-sans relative overflow-x-hidden">
      {/* Ambient Atmospheric Backdrop Glow */}
      <div className="absolute top-0 left-1/2 -translate-x-1/2 w-full max-w-7xl h-96 bg-[radial-gradient(ellipse_80%_60%_at_50%_-10%,rgba(16,185,129,0.12),rgba(255,255,255,0))] pointer-events-none" />

      {/* Top Navigation & Status Bar */}
      <Header
        activeTab={activeTab}
        onTabChange={setActiveTab}
        health={health}
        loading={aqLoading || healthLoading}
        onRefresh={handleRefreshAll}
      />

      {/* Main Container */}
      <main className="flex-1 max-w-7xl w-full mx-auto px-4 sm:px-6 lg:px-8 py-6 sm:py-8 space-y-6 sm:space-y-8 relative z-10">
        {/* Tab 1: Primary Real-time Dashboard */}
        {activeTab === 'dashboard' && (
          <div className="space-y-6 sm:space-y-8">
            {/* Location Selector Bar */}
            <LocationSelector
              currentLocation={location}
              onLocationChange={handleLocationChange}
              loading={aqLoading}
            />

            {/* Error State */}
            {aqError && (
              <ErrorCard
                message={aqError}
                onRetry={() => fetchAirQuality(location.latitude, location.longitude)}
                isBackendOffline={aqError.includes('Cannot connect to AirAware AI backend')}
              />
            )}

            {/* Loading Skeleton */}
            {aqLoading && !airQuality && !aqError && <LoadingSkeleton />}

            {/* Live Data Sections */}
            {airQuality && (
              <>
                {/* 1. Overview Cards: US AQI, European AQI, PM2.5, PM10 */}
                <AirQualityOverview data={airQuality} />

                {/* 2. Comparative Pollutant Concentration Chart */}
                <PollutantChart data={airQuality} />

                {/* 3. Gaseous Pollutant Breakdown (CO, NO2, SO2, O3) */}
                <PollutantBreakdown data={airQuality} />

                {/* 4. Scientific Provenance & Regulatory Transparency */}
                <TransparencyCard data={airQuality} />
              </>
            )}
          </div>
        )}

        {/* Tab 2: Routine & AI Assistant Module */}
        {activeTab === 'routine' && (
          <div className="space-y-6 sm:space-y-8">
            <LocationSelector
              currentLocation={location}
              onLocationChange={handleLocationChange}
              loading={aqLoading}
            />

            {/* Personalized Daily Routine Planner (Milestone 5) */}
            <DailyRoutineWidget
              currentLocation={location}
              airQuality={airQuality}
            />

            {/* AI Environmental Assistant (Milestone 4) */}
            <AIAssistantWidget
              currentLocation={location}
              airQuality={airQuality}
            />
          </div>
        )}

        {/* Tab 3: Indoor IAQ Advisor */}
        {activeTab === 'indoor' && (
          <div className="space-y-6 sm:space-y-8">
            <LocationSelector
              currentLocation={location}
              onLocationChange={handleLocationChange}
              loading={aqLoading}
            />

            {/* Indoor IAQ Advisor (Milestone 6) */}
            <IndoorAdvisorWidget
              currentLocation={location}
              airQuality={airQuality}
            />
          </div>
        )}

        {/* Tab 4: Sustainable Mobility & Impact Tracker */}
        {activeTab === 'mobility' && (
          <div className="space-y-6 sm:space-y-8">
            <LocationSelector
              currentLocation={location}
              onLocationChange={handleLocationChange}
              loading={aqLoading}
            />

            <SustainableAlternativesWidget
              currentLocation={location}
              airQuality={airQuality}
            />

            <ImpactTrackerWidget />
          </div>
        )}

        {/* Tab 5: Standards & Reference Telemetry */}
        {activeTab === 'air-quality' && (
          <div className="space-y-6 sm:space-y-8">
            {/* Quick Location Bar */}
            <LocationSelector
              currentLocation={location}
              onLocationChange={handleLocationChange}
              loading={aqLoading}
            />

            {airQuality && (
              <div className="space-y-6">
                <AirQualityOverview data={airQuality} />
                <PollutantBreakdown data={airQuality} />
              </div>
            )}

            {/* Standards & Guidelines Matrix */}
            <EnvironmentalDashboard />
          </div>
        )}

        {/* Tab 6: About & Mission */}
        {activeTab === 'about' && <AboutSection />}
      </main>

      {/* Modern Footer */}
      <footer className="border-t border-slate-900 bg-slate-950/90 py-8 text-xs text-slate-500 relative z-10">
        <div className="max-w-7xl mx-auto px-4 sm:px-6 lg:px-8 flex flex-col md:flex-row items-center justify-between gap-4">
          <div className="space-y-1 text-center md:text-left">
            <div className="flex items-center justify-center md:justify-start space-x-2">
              <span className="font-bold text-white text-sm">AirAware AI</span>
              <span className="text-emerald-400 font-semibold">• Breathe Smarter. Live Greener.</span>
            </div>
            <p className="text-[11px] text-slate-500">
              Urban Environmental Intelligence Platform — Open-Meteo & Copernicus CAMS Atmospheric Simulation.
            </p>
          </div>

          <div className="flex flex-wrap items-center justify-center gap-4 text-[11px] text-slate-400 font-mono">
            <span>FastAPI + Python 3.12</span>
            <span>•</span>
            <span>React + TypeScript + Vite</span>
            <span>•</span>
            <a
              href="https://open-meteo.com"
              target="_blank"
              rel="noopener noreferrer"
              className="text-emerald-400 hover:underline"
            >
              Open-Meteo API
            </a>
          </div>
        </div>
      </footer>
    </div>
  );
};

export default App;

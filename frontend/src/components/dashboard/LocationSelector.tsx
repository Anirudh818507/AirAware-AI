import React, { useState } from 'react';
import { MapPin, Navigation, Compass, Check, ArrowRight } from 'lucide-react';

export interface LocationCoordinates {
  latitude: number;
  longitude: number;
  name?: string;
}

interface LocationSelectorProps {
  currentLocation: LocationCoordinates;
  onLocationChange: (coords: LocationCoordinates) => void;
  loading: boolean;
}

// Preset popular urban zones with coordinates
const PRESET_CITIES: LocationCoordinates[] = [
  { name: 'Chennai (Default)', latitude: 13.0827, longitude: 80.2707 },
  { name: 'Delhi NCR', latitude: 28.6139, longitude: 77.2090 },
  { name: 'Mumbai', latitude: 19.0760, longitude: 72.8777 },
  { name: 'Bengaluru', latitude: 12.9716, longitude: 77.5946 },
  { name: 'Hyderabad', latitude: 17.3850, longitude: 78.4867 },
  { name: 'Kolkata', latitude: 22.5726, longitude: 88.3639 },
  { name: 'London', latitude: 51.5074, longitude: -0.1278 },
  { name: 'New York', latitude: 40.7128, longitude: -74.0060 },
];

export const LocationSelector: React.FC<LocationSelectorProps> = ({
  currentLocation,
  onLocationChange,
  loading,
}) => {
  const [geoLoading, setGeoLoading] = useState<boolean>(false);
  const [geoError, setGeoError] = useState<string | null>(null);
  const [isCustomOpen, setIsCustomOpen] = useState<boolean>(false);
  const [customLat, setCustomLat] = useState<string>(currentLocation.latitude.toString());
  const [customLon, setCustomLon] = useState<string>(currentLocation.longitude.toString());

  const handleUseMyLocation = () => {
    if (!navigator.geolocation) {
      setGeoError('Geolocation is not supported by your browser.');
      return;
    }

    setGeoLoading(true);
    setGeoError(null);

    navigator.geolocation.getCurrentPosition(
      (position) => {
        setGeoLoading(false);
        const lat = parseFloat(position.coords.latitude.toFixed(4));
        const lon = parseFloat(position.coords.longitude.toFixed(4));
        onLocationChange({
          name: 'Your Current Location (GPS)',
          latitude: lat,
          longitude: lon,
        });
      },
      (error) => {
        setGeoLoading(false);
        let msg = 'Failed to retrieve your location.';
        if (error.code === error.PERMISSION_DENIED) {
          msg = 'Location permission denied. Please allow location access or select a preset.';
        } else if (error.code === error.POSITION_UNAVAILABLE) {
          msg = 'Location unavailable. Using Chennai fallback.';
        } else if (error.code === error.TIMEOUT) {
          msg = 'Location request timed out.';
        }
        setGeoError(msg);
      },
      { timeout: 10000, enableHighAccuracy: true }
    );
  };

  const handleApplyCustom = (e: React.FormEvent) => {
    e.preventDefault();
    const lat = parseFloat(customLat);
    const lon = parseFloat(customLon);

    if (isNaN(lat) || lat < -90 || lat > 90) {
      setGeoError('Latitude must be a valid number between -90 and 90.');
      return;
    }
    if (isNaN(lon) || lon < -180 || lon > 180) {
      setGeoError('Longitude must be a valid number between -180 and 180.');
      return;
    }

    setGeoError(null);
    setIsCustomOpen(false);
    onLocationChange({
      name: `Custom (${lat}, ${lon})`,
      latitude: lat,
      longitude: lon,
    });
  };

  return (
    <div className="bg-slate-900/90 border border-slate-800 rounded-2xl p-4 sm:p-5 shadow-sm space-y-4">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        {/* Current Location Badge */}
        <div className="flex items-center space-x-3">
          <div className="w-9 h-9 rounded-xl bg-emerald-500/10 border border-emerald-500/20 text-emerald-400 flex items-center justify-center flex-shrink-0">
            <MapPin className="w-5 h-5" />
          </div>
          <div>
            <div className="flex items-center space-x-2">
              <span className="text-sm font-semibold text-white">
                {currentLocation.name || 'Selected Coordinates'}
              </span>
              <span className="text-[11px] font-mono text-emerald-400 bg-emerald-950/60 border border-emerald-800/60 px-2 py-0.5 rounded-full">
                {currentLocation.latitude.toFixed(4)}°, {currentLocation.longitude.toFixed(4)}°
              </span>
            </div>
            <p className="text-xs text-slate-400">
              Live atmospheric model query point (Open-Meteo CAMS resolution: ~0.1°)
            </p>
          </div>
        </div>

        {/* Action Buttons: Geolocation & Custom */}
        <div className="flex items-center space-x-2">
          <button
            onClick={handleUseMyLocation}
            disabled={geoLoading || loading}
            className="flex items-center space-x-1.5 px-3 py-2 rounded-xl bg-emerald-600 hover:bg-emerald-500 text-white text-xs font-semibold shadow-sm transition disabled:opacity-50"
            title="Detect your device coordinates"
          >
            <Navigation className={`w-3.5 h-3.5 ${geoLoading ? 'animate-pulse' : ''}`} />
            <span>{geoLoading ? 'Detecting...' : 'Use My Location'}</span>
          </button>

          <button
            onClick={() => setIsCustomOpen(!isCustomOpen)}
            className="flex items-center space-x-1.5 px-3 py-2 rounded-xl bg-slate-800 hover:bg-slate-700 border border-slate-700 text-slate-300 hover:text-white text-xs font-medium transition"
          >
            <Compass className="w-3.5 h-3.5" />
            <span>Custom Coords</span>
          </button>
        </div>
      </div>

      {/* Geolocation Feedback Alert */}
      {geoError && (
        <div className="p-3 bg-amber-950/40 border border-amber-800/60 rounded-xl text-xs text-amber-300 flex items-center justify-between">
          <span>{geoError}</span>
          <button
            onClick={() => setGeoError(null)}
            className="text-amber-400 hover:text-amber-200 text-xs ml-3 font-semibold"
          >
            Dismiss
          </button>
        </div>
      )}

      {/* Custom Coordinates Collapsible Form */}
      {isCustomOpen && (
        <form
          onSubmit={handleApplyCustom}
          className="p-4 bg-slate-950/70 border border-slate-800 rounded-xl space-y-3"
        >
          <div className="text-xs font-semibold text-slate-300">Enter Coordinates Manually</div>
          <div className="grid grid-cols-1 sm:grid-cols-2 gap-3">
            <div>
              <label className="block text-[11px] text-slate-400 mb-1">
                Latitude (-90.0 to 90.0)
              </label>
              <input
                type="number"
                step="any"
                min="-90"
                max="90"
                value={customLat}
                onChange={(e) => setCustomLat(e.target.value)}
                placeholder="e.g. 13.0827"
                required
                className="w-full px-3 py-1.5 bg-slate-900 border border-slate-700 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500 font-mono"
              />
            </div>
            <div>
              <label className="block text-[11px] text-slate-400 mb-1">
                Longitude (-180.0 to 180.0)
              </label>
              <input
                type="number"
                step="any"
                min="-180"
                max="180"
                value={customLon}
                onChange={(e) => setCustomLon(e.target.value)}
                placeholder="e.g. 80.2707"
                required
                className="w-full px-3 py-1.5 bg-slate-900 border border-slate-700 rounded-lg text-xs text-white placeholder-slate-500 focus:outline-none focus:border-emerald-500 font-mono"
              />
            </div>
          </div>
          <div className="flex items-center justify-end space-x-2 pt-1">
            <button
              type="button"
              onClick={() => setIsCustomOpen(false)}
              className="px-3 py-1.5 rounded-lg text-xs text-slate-400 hover:text-white transition"
            >
              Cancel
            </button>
            <button
              type="submit"
              className="flex items-center space-x-1 px-3 py-1.5 bg-emerald-600 hover:bg-emerald-500 text-white rounded-lg text-xs font-semibold transition"
            >
              <span>Apply Coordinates</span>
              <ArrowRight className="w-3.5 h-3.5" />
            </button>
          </div>
        </form>
      )}

      {/* City Presets Chips */}
      <div>
        <div className="text-[11px] font-medium text-slate-400 mb-2 uppercase tracking-wider">
          Quick Preset Locations
        </div>
        <div className="flex flex-wrap gap-1.5 sm:gap-2">
          {PRESET_CITIES.map((city) => {
            const isSelected =
              Math.abs(city.latitude - currentLocation.latitude) < 0.001 &&
              Math.abs(city.longitude - currentLocation.longitude) < 0.001;

            return (
              <button
                key={city.name}
                onClick={() => onLocationChange(city)}
                disabled={loading}
                className={`px-3 py-1.5 rounded-lg text-xs font-medium border transition-all flex items-center space-x-1.5 ${
                  isSelected
                    ? 'bg-emerald-500/15 text-emerald-300 border-emerald-500/40 shadow-sm'
                    : 'bg-slate-950/60 text-slate-400 border-slate-800 hover:border-slate-700 hover:text-slate-200'
                }`}
              >
                {isSelected && <Check className="w-3 h-3 text-emerald-400" />}
                <span>{city.name}</span>
              </button>
            );
          })}
        </div>
      </div>
    </div>
  );
};


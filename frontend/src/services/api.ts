import {
  HealthResponse,
  AirQualityResponse,
  AIAssistantRequest,
  AIAssistantResponse,
  DailyRoutineRequest,
  DailyRoutineResponse,
  IndoorAdvisorRequest,
  IndoorAdvisorResponse,
  SustainableAlternativesRequest,
  SustainableAlternativesResponse,
  FactorCatalogResponse,
  TrackerSessionResponse,
  TripLogRequest,
  TripLogResponse,
  CumulativeImpactResponse,
  ResetResponse,
  RevokeResponse,
  TripDeleteResponse,
} from '../types/api';

/**
 * AirAware AI - API Service Layer
 * Modular HTTP client interfacing with the FastAPI backend.
 */

const API_BASE_URL: string =
  (import.meta.env.VITE_API_BASE_URL as string) || 'http://127.0.0.1:8000';

export class ApiServiceError extends Error {
  public statusCode?: number;
  public details?: unknown;

  constructor(message: string, statusCode?: number, details?: unknown) {
    super(message);
    this.name = 'ApiServiceError';
    this.statusCode = statusCode;
    this.details = details;
  }
}

const DEFAULT_TIMEOUT_MS = 12000;
const AI_TIMEOUT_MS = 30000;

/**
 * Performs a typed fetch request with timeout and standardized error handling.
 */
async function request<T>(
  endpoint: string,
  options: RequestInit = {},
  timeoutMs: number = DEFAULT_TIMEOUT_MS
): Promise<T> {
  const url = `${API_BASE_URL}${endpoint.startsWith('/') ? endpoint : `/${endpoint}`}`;
  
  const headers = new Headers(options.headers || {});
  if (!headers.has('Accept')) {
    headers.set('Accept', 'application/json');
  }
  if (options.body && !headers.has('Content-Type')) {
    headers.set('Content-Type', 'application/json');
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), timeoutMs);

  try {
    const response = await fetch(url, {
      ...options,
      headers,
      signal: controller.signal,
    });

    clearTimeout(timeoutId);

    if (!response.ok) {
      let errorMessage = `HTTP ${response.status}: ${response.statusText}`;
      let errorDetails: unknown = null;

      try {
        const body = await response.json();
        if (body?.error?.message) {
          errorMessage = body.error.message;
          errorDetails = body.error.details;
        } else if (body?.detail) {
          errorMessage = typeof body.detail === 'string' ? body.detail : JSON.stringify(body.detail);
        }
      } catch {
        // Body was not JSON; use statusText
      }

      throw new ApiServiceError(errorMessage, response.status, errorDetails);
    }

    return (await response.json()) as T;
  } catch (err: unknown) {
    clearTimeout(timeoutId);

    if (err instanceof ApiServiceError) {
      throw err;
    }

    if (err instanceof DOMException && err.name === 'AbortError') {
      throw new ApiServiceError('Request timed out. Please check backend availability.', 408);
    }

    const message = err instanceof Error ? err.message : 'Unknown network failure occurred.';
    throw new ApiServiceError(
      `Cannot connect to AirAware AI backend at ${API_BASE_URL}. (${message})`,
      0
    );
  }
}

/**
 * Health & Telemetry API service operations
 */
export const healthApi = {
  /**
   * Check root health endpoint (GET /health)
   */
  getHealth: async (): Promise<HealthResponse> => {
    return request<HealthResponse>('/health');
  },

  /**
   * Check versioned health endpoint (GET /api/v1/health)
   */
  getApiV1Health: async (): Promise<HealthResponse> => {
    return request<HealthResponse>('/api/v1/health');
  },
};

/**
 * Live Air Quality API service operations
 */
export const airQualityApi = {
  /**
   * Fetch live criteria air pollutants and atmospheric model estimates
   * GET /api/v1/air-quality?latitude={lat}&longitude={lon}
   */
  getAirQuality: async (latitude: number, longitude: number): Promise<AirQualityResponse> => {
    return request<AirQualityResponse>(
      `/api/v1/air-quality?latitude=${latitude}&longitude=${longitude}`
    );
  },
};

/**
 * Milestone 4: AI Environmental Assistant API service operations
 */
export const aiAssistantApi = {
  /**
   * Ask air quality question using live atmospheric data and Gemini
   * POST /api/v1/ai-assistant/ask
   */
  askQuestion: async (payload: AIAssistantRequest): Promise<AIAssistantResponse> => {
    return request<AIAssistantResponse>(
      '/api/v1/ai-assistant/ask',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
      AI_TIMEOUT_MS
    );
  },
};

/**
 * Milestone 5: Personalized Daily Routine Generator API service operations
 */
export const dailyRoutineApi = {
  /**
   * Generate personalized air quality routine recommendations
   * POST /api/v1/routine/generate
   */
  generateRoutine: async (payload: DailyRoutineRequest): Promise<DailyRoutineResponse> => {
    return request<DailyRoutineResponse>(
      '/api/v1/routine/generate',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
      AI_TIMEOUT_MS
    );
  },
};

/**
 * Milestone 6: Indoor Air Quality Advisor API service operations
 */
export const indoorAdvisorApi = {
  /**
   * Get qualitative indoor risk assessment, ventilation directives, and purifier guidance
   * POST /api/v1/indoor-advisor/advise
   */
  getAdvice: async (payload: IndoorAdvisorRequest): Promise<IndoorAdvisorResponse> => {
    return request<IndoorAdvisorResponse>(
      '/api/v1/indoor-advisor/advise',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
      AI_TIMEOUT_MS
    );
  },
};

/**
 * Milestone 7: Sustainable Activity & Travel Alternatives API service operations
 */
export const sustainableAlternativesApi = {
  /**
   * Recommend modal shift alternatives evaluated against live US EPA AQI exposure safety
   * POST /api/v1/sustainable-alternatives/recommend
   */
  getRecommendations: async (
    payload: SustainableAlternativesRequest
  ): Promise<SustainableAlternativesResponse> => {
    return request<SustainableAlternativesResponse>(
      '/api/v1/sustainable-alternatives/recommend',
      {
        method: 'POST',
        body: JSON.stringify(payload),
      },
      AI_TIMEOUT_MS
    );
  },
};

/**
 * Milestone 8: Personal Environmental Impact Tracker API service operations
 */
export const impactTrackerApi = {
  /**
   * Get emission factor catalog with metadata and provenance ratings
   * GET /api/v1/impact/factors
   */
  getFactors: async (): Promise<FactorCatalogResponse> => {
    return request<FactorCatalogResponse>('/api/v1/impact/factors');
  },

  /**
   * Initialize a new anonymous tracker session and bearer token
   * POST /api/v1/impact/session
   */
  createSession: async (): Promise<TrackerSessionResponse> => {
    return request<TrackerSessionResponse>('/api/v1/impact/session', {
      method: 'POST',
    });
  },

  /**
   * Log a sustainable trip under the active session
   * POST /api/v1/impact/log
   */
  logTrip: async (payload: TripLogRequest, token: string): Promise<TripLogResponse> => {
    return request<TripLogResponse>('/api/v1/impact/log', {
      method: 'POST',
      headers: {
        'X-Tracker-Token': token,
      },
      body: JSON.stringify(payload),
    });
  },

  /**
   * Get cumulative avoided emissions summary and mode breakdown
   * GET /api/v1/impact/summary
   */
  getSummary: async (token: string): Promise<CumulativeImpactResponse> => {
    return request<CumulativeImpactResponse>('/api/v1/impact/summary', {
      headers: {
        'X-Tracker-Token': token,
      },
    });
  },

  /**
   * List all logged trips for the active session (ordered newest first)
   * GET /api/v1/impact/trips
   */
  getTrips: async (token: string): Promise<TripLogResponse[]> => {
    return request<TripLogResponse[]>('/api/v1/impact/trips', {
      headers: {
        'X-Tracker-Token': token,
      },
    });
  },

  /**
   * Delete a single trip record by ID
   * DELETE /api/v1/impact/trips/{trip_id}
   */
  deleteTrip: async (tripId: number, token: string): Promise<TripDeleteResponse> => {
    return request<TripDeleteResponse>(`/api/v1/impact/trips/${tripId}`, {
      method: 'DELETE',
      headers: {
        'X-Tracker-Token': token,
      },
    });
  },

  /**
   * Clear trip history while keeping the session token active
   * DELETE /api/v1/impact/reset
   */
  resetHistory: async (token: string): Promise<ResetResponse> => {
    return request<ResetResponse>('/api/v1/impact/reset', {
      method: 'DELETE',
      headers: {
        'X-Tracker-Token': token,
      },
    });
  },

  /**
   * Permanently revoke the session token and purge all trip records
   * POST /api/v1/impact/revoke
   */
  revokeSession: async (token: string): Promise<RevokeResponse> => {
    return request<RevokeResponse>('/api/v1/impact/revoke', {
      method: 'POST',
      headers: {
        'X-Tracker-Token': token,
      },
    });
  },
};

export const apiConfig = {
  baseUrl: API_BASE_URL,
};

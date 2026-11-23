import { HealthResponse, AirQualityResponse } from '../types/api';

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

/**
 * Performs a typed fetch request with timeout and standardized error handling.
 */
async function request<T>(endpoint: string, options: RequestInit = {}): Promise<T> {
  const url = `${API_BASE_URL}${endpoint.startsWith('/') ? endpoint : `/${endpoint}`}`;
  
  const headers = new Headers(options.headers || {});
  if (!headers.has('Accept')) {
    headers.set('Accept', 'application/json');
  }

  const controller = new AbortController();
  const timeoutId = setTimeout(() => controller.abort(), 12000); // 12 second timeout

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

export const apiConfig = {
  baseUrl: API_BASE_URL,
};

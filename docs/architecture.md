# AirAware AI Architecture Specification

## 1. System Overview

**AirAware AI** is an urban air pollution monitoring and intelligence platform designed for environmental challenges. The system is architected around a decoupled client-server model: a reactive frontend dashboard delivering data visualisations and an asynchronous Python/FastAPI service layer responsible for telemetry, data ingestion, EPA AQI calculations, and analytical workflows.

```mermaid
flowchart TD
    subgraph Client ["Frontend Layer (React 18 + TS + Tailwind)"]
        UI[Environmental Dashboard]
        SHW[System Health Telemetry Widget]
        APISvc[API Service Layer / Typed Fetch]
    end

    subgraph Server ["Backend Core (Python 3.12 + FastAPI)"]
        Router[FastAPI Application / Router]
        HealthEP["GET /health & GET /api/v1/health"]
        CORS[CORS Middleware: Local Origins]
        ErrH[Standardized Exception Handlers]
        HealthSvc[Health Diagnostics Service]
    end

    subgraph Future ["Future Expansion Modules"]
        DB[(SQLite Persistence Layer)]
        Ingest[Sensor Stream Ingestion Service]
        ML[Air Quality Forecasting Engine]
    end

    UI --> APISvc
    SHW --> APISvc
    APISvc -->|HTTP / JSON| Router
    Router --> CORS
    CORS --> HealthEP
    HealthEP --> HealthSvc
    Router --> ErrH
    HealthSvc -.-> DB
    Ingest -.-> DB
    DB -.-> ML
```

---

## 2. Directory Layout & Boundaries

```
AirAware-AI/
├── .env.example             # Unified environment template
├── .gitignore               # Strict exclude rules (virtual environments, caches, node_modules)
├── pytest.ini               # Pytest configuration
├── README.md                # Comprehensive documentation & run instructions
│
├── frontend/                # React 18 + TypeScript + Vite + Tailwind CSS
│   ├── .env.example
│   ├── index.html           # HTML5 entry with metadata
│   ├── package.json         # UI dependencies & scripts
│   ├── postcss.config.js    # PostCSS Tailwind config
│   ├── tailwind.config.js   # Tailwind theme, environmental palette
│   ├── tsconfig.json        # TypeScript compiler options
│   ├── vite.config.ts       # Vite bundler & reverse proxy rules
│   └── src/
│       ├── App.tsx          # Root container integrating widgets
│       ├── main.tsx         # React DOM mount
│       ├── index.css        # Tailwind directives & base styles
│       ├── components/
│       │   ├── common/
│       │   │   ├── Header.tsx       # Brand & real-time connection status
│       │   │   └── StatCard.tsx     # Reusable pollutant metric card
│       │   └── dashboard/
│       │       ├── EnvironmentalDashboard.tsx  # Pollutant matrix & AQI scales
│       │       └── SystemHealthWidget.tsx      # Live backend diagnostics
│       ├── services/
│       │   └── api.ts       # Typed HTTP client & error handler
│       └── types/
│           └── api.ts       # System health & environmental types
│
├── backend/                 # Python 3.12 + FastAPI
│   ├── .env.example
│   ├── requirements.txt     # Python runtime & test dependencies
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # FastAPI application factory, CORS, exception handlers
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py        # Central API v1 router
│   │   │       └── endpoints/
│   │   │           ├── __init__.py
│   │   │           └── health.py    # GET /health & /api/v1/health endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py    # Pydantic BaseSettings & CORS validators
│   │   │   └── errors.py    # Custom AppException & global error handlers
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── health.py    # Pydantic schemas (HealthResponse, ServiceStatus)
│   │   └── services/
│   │       ├── __init__.py
│   │       └── health_service.py # Telemetry aggregation business logic
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py      # Pytest fixtures & TestClient initialization
│       └── test_health.py   # Unit & integration tests for health & CORS
│
└── docs/
    └── architecture.md      # This document
```

---

## 3. Communication Contract & Endpoints

### 3.1 Health Check (`GET /health` & `GET /api/v1/health`)

- **Response Status**: `200 OK`
- **Payload Schema**:
```json
{
  "status": "healthy",
  "project": "AirAware AI",
  "version": "0.1.0",
  "environment": "development",
  "timestamp": "2026-11-22T07:40:00.000000Z",
  "services": {
    "api": {
      "status": "healthy",
      "details": "FastAPI router online and accepting requests",
      "latency_ms": 0.12
    },
    "storage": {
      "status": "healthy",
      "details": "Local persistence layer ready (SQLite configured for upcoming phase)",
      "latency_ms": 0.0
    }
  }
}
```

### 3.2 Error Response Format

All application errors, validation faults, and HTTP exceptions conform to a unified contract:
```json
{
  "success": false,
  "error": {
    "code": "HTTP_404",
    "message": "Not Found",
    "details": {}
  }
}
```

---

## 4. Environmental Intelligence Standards

### 4.1 Monitored Criteria Pollutants

| Code | Pollutant Name | Unit | WHO Recommended 24h Mean | Primary Urban Sources |
|---|---|---|---|---|
| **PM2.5** | Fine Particulate Matter | µg/m³ | 15 µg/m³ | Vehicle combustion, industrial emissions |
| **PM10** | Coarse Particulate Matter | µg/m³ | 45 µg/m³ | Road dust, construction, mechanical abrasion |
| **NO2** | Nitrogen Dioxide | ppb | 25 µg/m³ | High-temperature fuel combustion |
| **O3** | Ground-Level Ozone | ppb | 100 µg/m³ (8h) | Photochemical reactions (NOx + VOCs + Sun) |
| **CO** | Carbon Monoxide | ppm | 4 mg/m³ | Incomplete fossil fuel combustion |
| **SO2** | Sulfur Dioxide | ppb | 40 µg/m³ | Power plants, industrial smelting |

### 4.2 EPA Air Quality Index (AQI) Categories

1. **Good (0 - 50)**: Little to no health risk.
2. **Moderate (51 - 100)**: Acceptable; unusually sensitive people may be affected.
3. **Unhealthy for Sensitive Groups (101 - 150)**: Children, older adults, respiratory conditions at risk.
4. **Unhealthy (151 - 200)**: General public begins to experience adverse health effects.
5. **Very Unhealthy (201 - 300)**: Serious health warning; entire population affected.
6. **Hazardous (301 - 500)**: Emergency health alert.


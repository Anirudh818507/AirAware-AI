# AirAware AI — Architecture & Technical Specification

> **Urban Environmental Intelligence Platform**  
> Competition-grade full-stack architecture engineered for reliability, modularity, real-time telemetry, and resilient AI decision support.

---

## 1. System Overview

**AirAware AI** is an urban air pollution monitoring, personal routine planning, and sustainable mobility intelligence platform. The system is architected around a decoupled client-server model:
- **Frontend Layer**: A reactive single-page application built with React 18, TypeScript, and Vite, styled using Tailwind CSS with glassmorphic cards and dynamic environmental color coding.
- **Backend Core**: An asynchronous Python 3.12 / FastAPI micro-service engine providing strict Pydantic payload validation, atmospheric telemetry aggregation, Gemini LLM decision support with deterministic fallback bounding, and SQLite session persistence.

```mermaid
flowchart TD
    subgraph Client ["Frontend Layer (React 18 + TS + Tailwind CSS)"]
        Nav[Header & 6-Tab Navigation]
        Dash[Real-time Telemetry Dashboard]
        Routine[Routine Planner & AI Assistant]
        Indoor[Indoor IAQ Advisor]
        Mobility[Sustainable Alternatives & Impact Tracker]
        APISvc[Typed API Client /services/api.ts]
    end

    subgraph Server ["Backend Core (Python 3.12 + FastAPI)"]
        Router[FastAPI Router /api/v1]
        Config[Pydantic Settings & CORS]
        ErrH[Standardized Exception Envelopes]
        
        subgraph Services ["Service Layer"]
            HealthSvc[Health Service]
            AQSvc[Air Quality Service]
            AISvc[AI Assistant Service]
            RoutineSvc[Daily Routine Service]
            IndoorSvc[Indoor Advisor Service]
            SustSvc[Sustainable Alternatives Service]
            TrackerSvc[Impact Tracker Service]
        end
    end

    subgraph External ["External Services & Storage"]
        OpenMeteo["Open-Meteo Air Quality API\n(CAMS Spatial Estimates)"]
        Gemini["Google Gemini 3.6 Flash\n(Bounded 10s Timeout)"]
        SQLite[("SQLite Persistence\nairaware_tracker.db")]
    end

    Nav --> APISvc
    Dash --> APISvc
    Routine --> APISvc
    Indoor --> APISvc
    Mobility --> APISvc

    APISvc -->|HTTP / JSON| Router
    Router --> Config
    Router --> ErrH

    Router --> HealthSvc
    Router --> AQSvc
    Router --> AISvc
    Router --> RoutineSvc
    Router --> IndoorSvc
    Router --> SustSvc
    Router --> TrackerSvc

    AQSvc -->|REST HTTPS| OpenMeteo
    AISvc -->|GenAI Async| Gemini
    RoutineSvc -->|GenAI Async| Gemini
    IndoorSvc -->|GenAI Async| Gemini
    SustSvc -->|GenAI Async| Gemini
    TrackerSvc -->|SQLite Driver| SQLite
```

---

## 2. Directory Layout & Module Boundaries

```
AirAware-AI/
├── .env.example             # Unified environment template
├── .gitignore               # Strict exclude rules (.venv, node_modules, caches, .db)
├── pytest.ini               # Pytest configuration
├── README.md                # Comprehensive documentation, setup & API catalog
│
├── frontend/                # React 18 + TypeScript 5.5 + Vite + Tailwind CSS
│   ├── .env.example         # Frontend environment template
│   ├── index.html           # SPA entry point
│   ├── package.json         # UI dependencies and build scripts
│   ├── vite.config.ts       # Vite bundler & reverse proxy (/api, /health -> 8000)
│   ├── tailwind.config.js   # Custom theme with environmental palette
│   └── src/
│       ├── App.tsx          # Master layout container & tab routing
│       ├── main.tsx         # React DOM mount point
│       ├── index.css        # Tailwind directives and scrollbar styles
│       ├── components/
│       │   ├── common/
│       │   │   ├── Header.tsx                 # 6-tab navigation, mobile drawer, health indicator
│       │   │   ├── StatCard.tsx               # Reusable telemetry metric card
│       │   │   ├── LoadingSkeleton.tsx        # Skeleton placeholders
│       │   │   └── ErrorCard.tsx              # Error display card
│       │   ├── dashboard/
│       │   │   ├── LocationSelector.tsx       # Preset city selector & coordinates input
│       │   │   ├── AirQualityOverview.tsx     # AQI gauge & criteria pollutant breakdown
│       │   │   ├── PollutantBreakdown.tsx     # Detailed criteria pollutant cards
│       │   │   ├── PollutantChart.tsx         # 24-hour temporal trend visualization
│       │   │   ├── EnvironmentalDashboard.tsx # WHO guidelines & AQI category matrix
│       │   │   ├── TransparencyCard.tsx       # Open-Meteo & model estimation disclaimer
│       │   │   ├── SystemHealthWidget.tsx     # Diagnostics and latency monitor
│       │   │   └── AboutSection.tsx           # Mission & architecture overview
│       │   ├── ai/
│       │   │   └── AIAssistantWidget.tsx      # Milestone 4: Gemini environmental Q&A
│       │   ├── routine/
│       │   │   └── DailyRoutineWidget.tsx     # Milestone 5: Daily routine planner
│       │   ├── indoor/
│       │   │   └── IndoorAdvisorWidget.tsx    # Milestone 6: Indoor IAQ & purifier advisor
│       │   └── mobility/
│       │       ├── SustainableAlternativesWidget.tsx # Milestone 7: Green modal shift
│       │       └── ImpactTrackerWidget.tsx           # Milestone 8: Personal CO₂ tracker
│       ├── services/
│       │   └── api.ts       # Typed HTTP client (12s default / 30s AI timeout)
│       └── types/
│           └── api.ts       # TypeScript models & response interfaces
│
├── backend/                 # Python 3.12 + FastAPI
│   ├── .env.example         # Backend environment template
│   ├── requirements.txt     # Production & test dependencies
│   ├── data/                # SQLite database directory (airaware_tracker.db)
│   ├── app/
│   │   ├── main.py          # FastAPI application factory, CORS, exception handlers
│   │   ├── api/v1/
│   │   │   ├── router.py    # Central API v1 router
│   │   │   └── endpoints/
│   │   │       ├── health.py                  # GET /health & GET /api/v1/health
│   │   │       ├── air_quality.py             # GET /api/v1/air-quality
│   │   │       ├── ai_assistant.py            # POST /api/v1/ai-assistant/ask
│   │   │       ├── daily_routine.py           # POST /api/v1/routine/generate
│   │   │       ├── indoor_advisor.py          # POST /api/v1/indoor-advisor/advise
│   │   │       ├── sustainable_alternatives.py# POST /api/v1/sustainable-alternatives/recommend
│   │   │       └── impact_tracker.py          # Session, factor, log, summary, trips, reset, revoke
│   │   ├── core/
│   │   │   ├── config.py    # BaseSettings: timeouts, Gemini key, CORS, DB path
│   │   │   └── errors.py    # Custom AppException & global JSON error handlers
│   │   ├── models/
│   │   │   ├── health.py                  # HealthResponse, ServiceStatus schemas
│   │   │   ├── air_quality.py             # Telemetry, pollutant, indices schemas
│   │   │   ├── ai_assistant.py            # AI assistant request & response models
│   │   │   ├── daily_routine.py           # Routine schedule and suitability models
│   │   │   ├── indoor_advisor.py          # Indoor risk, ventilation & purifier models
│   │   │   ├── sustainable_alternatives.py# Modal shift alternative options models
│   │   │   └── impact_tracker.py          # Trip log, emission factors, summary models
│   │   └── services/
│   │       ├── health_service.py          # Service health and latency aggregation
│   │       ├── air_quality_service.py     # Open-Meteo REST client & telemetry parsing
│   │       ├── ai_assistant_service.py    # Gemini Q&A with 10s bounded fallback
│   │       ├── daily_routine_service.py   # Routine schedule generator & fallback
│   │       ├── indoor_advisor_service.py  # IAQ risk & ventilation rules engine
│   │       ├── sustainable_alternatives_service.py # Modal alternatives rules & Gemini fusion
│   │       └── impact_tracker_service.py  # SQLite session CRUD & factor calculations
│   └── tests/
│       ├── conftest.py                    # Pytest fixtures & TestClient initialization
│       ├── test_health.py                 # Health and CORS tests (4 tests)
│       ├── test_air_quality.py            # Atmospheric telemetry tests (11 tests)
│       ├── test_ai_assistant.py           # AI assistant & timeout fallback tests (15 tests)
│       ├── test_daily_routine.py          # Daily routine planner tests (13 tests)
│       ├── test_indoor_advisor.py         # Indoor advisor tests (12 tests)
│       ├── test_sustainable_alternatives.py # Sustainable alternatives tests (18 tests)
│       └── test_impact_tracker.py         # Personal impact tracker tests (19 tests)
│
└── docs/
    ├── architecture.md      # Detailed system architecture (this document)
    └── demo_walkthrough.md  # Comprehensive demonstration script and talking points
```

---

## 3. Communication Contracts & Live Routes

The backend exposes **15 live REST endpoints** under `/health` and `/api/v1/*`.

| Method | Endpoint | Description | Auth / Headers | Status Code |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/health` | Root system health check | None | 200 OK |
| `GET` | `/api/v1/health` | Versioned detailed service diagnostics | None | 200 OK |
| `GET` | `/api/v1/air-quality` | Live Open-Meteo atmospheric telemetry | `latitude`, `longitude` params | 200 OK |
| `POST` | `/api/v1/ai-assistant/ask` | Context-aware environmental assistant | None | 200 OK |
| `POST` | `/api/v1/routine/generate` | Personalized daily routine planner | None | 200 OK |
| `POST` | `/api/v1/indoor-advisor/advise` | Indoor air risk & ventilation advice | None | 200 OK |
| `POST` | `/api/v1/sustainable-alternatives/recommend` | Sustainable modal shift alternatives | None | 200 OK |
| `GET` | `/api/v1/impact/factors` | Transport emission factors catalog | None | 200 OK |
| `POST` | `/api/v1/impact/session` | Create anonymous tracker session | None | 201 Created |
| `POST` | `/api/v1/impact/log` | Log a green travel trip | `X-Tracker-Token` | 201 Created |
| `GET` | `/api/v1/impact/summary` | Cumulative avoided CO₂ metrics | `X-Tracker-Token` | 200 OK |
| `GET` | `/api/v1/impact/trips` | List trip history (newest first) | `X-Tracker-Token` | 200 OK |
| `DELETE` | `/api/v1/impact/trips/{trip_id}` | Delete a single trip record | `X-Tracker-Token` | 200 OK |
| `DELETE` | `/api/v1/impact/reset` | Clear trip history (retains token) | `X-Tracker-Token` | 200 OK |
| `POST` | `/api/v1/impact/revoke` | Permanently revoke token & purge trips | `X-Tracker-Token` | 200 OK |

---

## 4. Key Architectural Patterns & Data Flows

### 4.1 Atmospheric Telemetry Ingestion Flow
```mermaid
sequenceDiagram
    participant Browser as Client Frontend
    participant FastAPI as Backend API (/api/v1/air-quality)
    participant AQSvc as AirQualityService
    participant OpenMeteo as Open-Meteo CAMS API

    Browser->>FastAPI: GET /api/v1/air-quality?latitude=13.08&longitude=80.27
    FastAPI->>AQSvc: get_current_air_quality(lat, lon)
    AQSvc->>OpenMeteo: HTTPS GET (PM2.5, PM10, NO2, SO2, CO, O3, European AQI, US AQI)
    OpenMeteo-->>AQSvc: JSON Telemetry (10s timeout bound)
    AQSvc->>AQSvc: Validate completeness & compute grid coordinates
    AQSvc-->>FastAPI: AirQualityResponse
    FastAPI-->>Browser: JSON payload + Attribution metadata
```

### 4.2 AI Assistant with Bounded Timeout & Deterministic Fallback
```mermaid
sequenceDiagram
    participant Browser as Client Frontend (30s Timeout)
    participant Backend as AIAssistantService
    participant OpenMeteo as AirQualityService
    participant Gemini as Google Gemini 3.6 Flash (10s Bound)
    participant Fallback as Deterministic Rule Engine

    Browser->>Backend: POST /api/v1/ai-assistant/ask
    Backend->>OpenMeteo: Fetch current atmospheric telemetry
    OpenMeteo-->>Backend: Return criteria pollutants & US EPA AQI
    
    alt Gemini Responds within 10s
        Backend->>Gemini: async_client.models.generate_content (timeout=10s)
        Gemini-->>Backend: AI Generated Contextual Advice
        Backend-->>Browser: AIAssistantResponse (is_fallback=False, ai_provider="Google Gemini")
    else Gemini 503 / Timeout (>10s) / Missing Key
        Backend->>Gemini: async_client.models.generate_content
        Gemini--xBackend: TimeoutError / 503 Service Unavailable
        Backend->>Fallback: Engage deterministic template with live telemetry
        Fallback-->>Backend: Rule-based advisory text
        Backend-->>Browser: AIAssistantResponse (is_fallback=True, ai_provider="Fallback")
    end
```

### 4.3 Anonymous Impact Tracker Session Lifecycle
```mermaid
sequenceDiagram
    participant User as Browser Client
    participant LocalStorage as Browser localStorage
    participant API as Impact Tracker API
    participant DB as SQLite (airaware_tracker.db)

    User->>LocalStorage: Check 'airaware_tracker_token'
    alt Token Missing
        User->>API: POST /api/v1/impact/session
        API->>DB: INSERT token_hash INTO tracker_sessions
        API-->>User: 201 Created { token: "..." }
        User->>LocalStorage: Store 'airaware_tracker_token'
    end

    User->>API: POST /api/v1/impact/log (Header: X-Tracker-Token)
    API->>DB: Verify token hash & active state
    API->>API: Calculate avoided CO₂ = (Baseline - Chosen) * km
    API->>DB: INSERT INTO trips
    API-->>User: 201 Created (TripLogResponse with id, created_at)

    alt User Clicks Clear History
        User->>API: DELETE /api/v1/impact/reset (Header: X-Tracker-Token)
        API->>DB: DELETE FROM trips WHERE token_hash = ?
        API-->>User: 200 OK (token remains valid)
    else User Clicks Revoke Session
        User->>API: POST /api/v1/impact/revoke (Header: X-Tracker-Token)
        API->>DB: UPDATE tracker_sessions SET is_revoked = 1
        API->>DB: DELETE FROM trips WHERE token_hash = ?
        API-->>User: 200 OK
        User->>LocalStorage: removeItem('airaware_tracker_token')
    end
```

---

## 5. Security & Privacy Architecture

1. **Zero Secret Exposure**:
   - Secrets (`GEMINI_API_KEY`, SQLite files, `.env`) are strictly excluded in `.gitignore`.
   - Logging logic in AI services explicitly sanitizes diagnostic messages to strip `key=`, `bearer`, `auth`, and `token` strings before writing to logs.
2. **Zero Route/Waypoint Tracking**:
   - The Sustainable Alternatives endpoint (`POST /api/v1/sustainable-alternatives/recommend`) collects **no** origin addresses, destination points, GPS breadcrumbs, or route waypoints. It accepts only distance (km), current mode, and urgency.
3. **Transient Health Sensitivity Handling**:
   - In both the Daily Routine Generator and Sustainable Alternatives features, optional health sensitivities (e.g. asthma, senior) are used solely to parameterize the immediate response and are **never logged or written to SQLite**.
4. **Anonymous Token Storage**:
   - Impact Tracker sessions use SHA-256 token hashing on the backend. The raw token resides only in client `localStorage` and is never rendered into DOM elements or server logs.
5. **CORS Governance**:
   - Locked strictly to authorized development origins (`http://localhost:5173`, `http://127.0.0.1:5173`, `http://localhost:3000`, `http://127.0.0.1:3000`).

---

## 6. Environmental Telemetry & Atmospheric Science Standards

1. **Spatial Numerical Models vs Physical Stations**:
   - Open-Meteo telemetry reflects spatial grid numerical atmospheric simulations (Copernicus CAMS European atmospheric reanalysis) rather than localized physical ground-monitoring stations.
2. **US EPA AQI vs Indian CPCB NAQI**:
   - Telemetry strictly uses the **US EPA AQI scale** (0–500 scale based on EPA breakpoints).
   - The UI and backend explicit disclaimers clarify that EPA AQI values differ significantly in calculation methodology, sub-index formulas, and breakpoints from India's Central Pollution Control Board (CPCB) National Air Quality Index (NAQI).
3. **Transport Emission Factor Provenance**:
   - All travel mode emission factors in the Personal Impact Tracker are normalized to grams of CO₂ per passenger-kilometer (g CO₂/pkm) with explicit provenance categories:
     - `modeled_zero`: Direct zero tailpipe combustion (walking, bicycle).
     - `source_unverified`: Well-documented operational averages with assumed occupancies (e.g. city bus: 82 g/pkm, metro rail: 33 g/pkm, solo car: 192 g/pkm).
     - `assumed`: Pragmatic operational estimations for emerging categories (e.g. e-bike: 15 g/pkm, carpool: 96 g/pkm).

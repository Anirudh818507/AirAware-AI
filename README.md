# AirAware AI 🌿

> **Urban Air Pollution Monitoring & Environmental Intelligence Platform**  
> *Competition-grade, decoupled full-stack architecture uniting real-time atmospheric telemetry, privacy-first AI decision support, and sustainable mobility intelligence.*

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18-61dafb.svg)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5-3178c6.svg)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Vite-5.4-646cff.svg)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38bdf8.svg)](https://tailwindcss.com/)
[![Tests](https://img.shields.io/badge/Tests-92%20Passing-success.svg)](backend/tests/)
[![Build](https://img.shields.io/badge/Build-Passing-brightgreen.svg)](frontend/)

---

## 📋 Table of Contents

- [Architectural Overview](#-architectural-overview)
- [Key Features & Capabilities](#-key-features--capabilities)
- [Project Directory Structure](#-project-directory-structure)
- [Prerequisites](#-prerequisites)
- [Quickstart Guide](#-quickstart-guide)
- [Complete API Route Catalog](#-complete-api-route-catalog)
- [Security & Privacy Architecture](#-security--privacy-architecture)
- [Atmospheric Science & Data Attribution](#-atmospheric-science--data-attribution)
- [Testing & Quality Assurance](#-testing--quality-assurance)
- [Documentation Index](#-documentation-index)

---

## 🏛️ Architectural Overview

AirAware AI is engineered as a decoupled, high-reliability full-stack system designed to bridge the gap between complex atmospheric science and everyday urban decisions:

- **Frontend Client (`frontend/`)**: Modern Single-Page Application (SPA) built with **React 18**, **TypeScript 5.5**, and **Vite**, styled using **Tailwind CSS**. Features a responsive 6-tab navigation layout with dark glassmorphic cards, dynamic air-quality color coding, and an ambient emerald gradient backdrop.
- **Backend Core (`backend/app/`)**: High-performance asynchronous REST microservice built with **Python 3.12** and **FastAPI**. Organized into clean architectural layers (`api/v1/`, `core/`, `models/`, `services/`), strict Pydantic payload models, centralized environment settings (`pydantic-settings`), and robust error handling.
- **Atmospheric Telemetry Integration**: Queries the Open-Meteo European CAMS air quality numerical models for real-time criteria pollutants, US EPA AQI, and European AQI with explicit model-estimate attribution.
- **Resilient AI Decision Layer**: Integrates **Google Gemini 3.6 Flash** for personal guidance, strictly bounded by a **10-second backend timeout** and paired with a built-in **deterministic rules engine** that guarantees instant, graceful fallback during LLM provider downtime or 503 errors.
- **Anonymous Persistence (`backend/data/`)**: SQLite database (`airaware_tracker.db`) tracking personal sustainable mobility trips with SHA-256 token hashing, client `localStorage` bearer token lifecycle, and complete user-controlled reset and revocation rights.

---

## 🌟 Key Features & Capabilities

### 1. Real-Time Atmospheric Telemetry Dashboard
- Displays live criteria pollutants: **PM2.5, PM10, Nitrogen Dioxide (NO₂), Sulphur Dioxide (SO₂), Carbon Monoxide (CO), and Ozone (O₃)**.
- Circular animated **US EPA AQI Gauge** with 6-tier classification (Good, Moderate, Unhealthy for Sensitive Groups, Unhealthy, Very Unhealthy, Hazardous).
- 24-hour temporal breakdown with hourly trends.
- Quick location switcher with preset Indian and global urban centers (Chennai, Delhi, Mumbai, Bengaluru, Kolkata, London, New York) and custom coordinate inputs.

### 2. Environmental Standards & Health Classification Matrix
- Comprehensive comparison matrix contrasting live readings against **WHO 2021 Global Air Quality Guidelines** and EPA safe exposure limits.
- Health implication breakdowns for general public, children, seniors, and individuals with respiratory conditions.

### 3. AI Environmental Assistant (Milestone 4)
- Context-aware Q&A powered by **Google Gemini 3.6 Flash**. Answers questions using live local atmospheric telemetry.
- **10-Second Bounded Execution**: Wrapped in `asyncio.wait_for`. If Gemini stalls or returns 503, the backend immediately transitions to a localized deterministic fallback answer.
- Mandatory advisory disclaimers and transparent AI provider badges (`Google Gemini` vs `Fallback Engine`).

### 4. Personalized Daily Routine Planner (Milestone 5)
- Generates an hourly schedule tailored to planned activities (exercise, commute, errands, outdoor recreation).
- Assigns suitability ratings (`Safe`, `Moderate`, `Avoid Outdoor Exertion`) with specific exposure-reduction guidance and indoor alternatives.
- **Privacy-First Health Sensitivities**: Optional conditions (e.g., asthma, allergies) parameterize the immediate recommendation and are **never logged or persisted**.

### 5. Indoor Air Quality (IAQ) Advisor (Milestone 6)
- Evaluates indoor exposure risk by balancing outdoor telemetry against active indoor emission sources (cooking, frying, incense, cleaning agents).
- Generates exact **Window Ventilation Directives** (e.g. `keep_closed_and_filter`, `use_exhaust_fan_targeted`) and **Air Purifier Operation Guidance** (`run_high`, `run_auto_normal`).

### 6. Sustainable Activity & Travel Alternatives (Milestone 7)
- Evaluates green modal shifts (transit, micro-mobility, carpooling, trip consolidation) against live outdoor air safety.
- Prioritizes enclosed transit during hazardous pollution spikes to protect respiratory health while cutting emissions.
- **Strict Privacy Guard**: Collects **no** GPS breadcrumbs, origin addresses, destination points, or route waypoints.

### 7. Personal Environmental Impact Tracker (Milestone 8)
- Anonymous session token lifecycle (`X-Tracker-Token`) with local storage scoping.
- **Emission Factor Catalog**: Displays 10 transport modes normalized to g CO₂ per passenger-kilometer (g CO₂/pkm) with factor provenance ratings (`modeled_zero`, `source_unverified`, `assumed`).
- Real-time avoided CO₂ calculations (grams and kg) and urban car-km equivalencies.
- Full CRUD session controls: log trips, list history, delete single records, clear history (reset), and permanently revoke session.

### 8. System Diagnostics & Real-Time Health Telemetry
- Header health badge monitoring real-time backend round-trip latency in milliseconds.
- Interactive Swagger documentation at `/api/v1/docs` and ReDoc at `/api/v1/redoc`.

---

## 🗂️ Project Directory Structure

```
AirAware-AI/
├── .env.example             # Shared environment template
├── .gitignore               # Strict exclude rules (.venv, node_modules, caches, .db)
├── pytest.ini               # Pytest root configuration
├── README.md                # System documentation, setup & API catalog (this file)
│
├── frontend/                # React 18 + TypeScript 5.5 + Vite + Tailwind CSS
│   ├── .env.example         # Frontend environment template
│   ├── index.html           # Single-page application entry point
│   ├── package.json         # Scripts and UI dependencies
│   ├── postcss.config.js    # PostCSS Tailwind plugin configuration
│   ├── tailwind.config.js   # Tailwind theme with custom environmental palette
│   ├── tsconfig.json        # TypeScript compiler options
│   ├── vite.config.ts       # Vite configuration with reverse proxy (/api, /health)
│   └── src/
│       ├── App.tsx          # Master layout container, tab router & backdrop
│       ├── main.tsx         # React application root
│       ├── index.css        # Tailwind directives & base styles
│       ├── components/
│       │   ├── common/
│       │   │   ├── Header.tsx                 # 6-tab navigation, mobile drawer, health indicator
│       │   │   ├── StatCard.tsx               # Reusable telemetry metric card
│       │   │   ├── LoadingSkeleton.tsx        # Skeleton loaders
│       │   │   └── ErrorCard.tsx              # Error message container
│       │   ├── dashboard/
│       │   │   ├── LocationSelector.tsx       # Preset city switcher & custom coordinates
│       │   │   ├── AirQualityOverview.tsx     # AQI gauge & criteria pollutant breakdown
│       │   │   ├── PollutantBreakdown.tsx     # Detailed criteria pollutant cards
│       │   │   ├── PollutantChart.tsx         # 24-hour temporal trend visualization
│       │   │   ├── EnvironmentalDashboard.tsx # WHO standards & EPA classification matrix
│       │   │   ├── TransparencyCard.tsx       # Open-Meteo & model estimation disclaimer
│       │   │   ├── SystemHealthWidget.tsx     # Backend latency & service status
│       │   │   └── AboutSection.tsx           # Mission & architecture overview
│       │   ├── ai/
│       │   │   └── AIAssistantWidget.tsx      # Milestone 4: Gemini environmental Q&A
│       │   ├── routine/
│       │   │   └── DailyRoutineWidget.tsx     # Milestone 5: Daily routine planner
│       │   ├── indoor/
│       │   │   └── IndoorAdvisorWidget.tsx    # Milestone 6: Indoor IAQ & purifier advisor
│       │   └── mobility/
│       │       ├── SustainableAlternativesWidget.tsx # Milestone 7: Modal shift alternatives
│       │       └── ImpactTrackerWidget.tsx           # Milestone 8: Personal CO₂ tracker
│       ├── services/
│       │   └── api.ts       # Typed HTTP client (12s default / 30s AI timeout)
│       └── types/
│           └── api.ts       # TypeScript models & response interfaces
│
├── backend/                 # Python 3.12 + FastAPI
│   ├── .env.example         # Backend environment template
│   ├── requirements.txt     # Python runtime & test dependencies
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
│   │   │       └── impact_tracker.py          # Session, factors, log, summary, trips, reset, revoke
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
│   │       ├── health_service.py          # Health telemetry aggregation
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
    ├── architecture.md      # Detailed system architecture & sequence diagrams
    └── demo_walkthrough.md  # Demonstration presentation script and talking points
```

---

## ⚡ Prerequisites

- **Python**: Version `3.12` *(Required. Do not use Python 3.14)*
- **Node.js**: Version `18.0.0` or higher (tested with Node `v24.x`)
- **Package Managers**: `pip` (Python) and `npm` (Node)

---

## 🚀 Quickstart Guide

### 1. Environment Setup

Clone or open the repository root:
```powershell
Set-Location "C:\Users\aniru\OneDrive\Documents\AirAware-AI"

# Create .env from template if not already present
Copy-Item .env.example .env
```

*(Optional) Configure your Google Gemini API Key in `.env`:*
```env
GEMINI_API_KEY="your-gemini-api-key-here"
```
> **Note:** If `GEMINI_API_KEY` is omitted or invalid, AirAware AI runs seamlessly using its built-in **deterministic fallback engine** without crashing.

---

### 2. Run the Backend Server (FastAPI)

Open a PowerShell terminal at the repository root:
```powershell
Set-Location "C:\Users\aniru\OneDrive\Documents\AirAware-AI"

# Start Uvicorn using the project's virtual environment
.\backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

The API will be available at:
- **Root Health Check**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- **Interactive Swagger UI**: [http://127.0.0.1:8000/api/v1/docs](http://127.0.0.1:8000/api/v1/docs)
- **ReDoc Documentation**: [http://127.0.0.1:8000/api/v1/redoc](http://127.0.0.1:8000/api/v1/redoc)

---

### 3. Run the Frontend Development Server (React + Vite)

Open a second PowerShell terminal:
```powershell
Set-Location "C:\Users\aniru\OneDrive\Documents\AirAware-AI\frontend"

# Start the Vite development server
npm run dev
```

Open your browser and navigate to:
- **Local Application URL**: [http://127.0.0.1:5173](http://127.0.0.1:5173) (or `http://localhost:5173`)

---

### 4. Run Automated Tests

Execute the complete 92-test backend test suite from the repository root:
```powershell
Set-Location "C:\Users\aniru\OneDrive\Documents\AirAware-AI"
.\backend\.venv\Scripts\python.exe -m pytest
```

Verify the frontend production build:
```powershell
Set-Location "C:\Users\aniru\OneDrive\Documents\AirAware-AI\frontend"
npm run build
```

---

## 📡 Complete API Route Catalog

The backend exposes **15 live REST endpoints** under `/health` and `/api/v1/*`. All endpoints return standardized JSON.

### 1. System Health
| Method | Endpoint | Description | Status Code |
| :--- | :--- | :--- | :--- |
| `GET` | `/health` | Root health check reporting service status, version, and latency | 200 OK |
| `GET` | `/api/v1/health` | Versioned detailed service diagnostics and subsystem metrics | 200 OK |

### 2. Live Atmospheric Telemetry
| Method | Endpoint | Description | Status Code |
| :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/air-quality` | Real-time Open-Meteo CAMS criteria pollutants & AQI scores (`latitude`, `longitude` params) | 200 OK |

### 3. AI Environmental Decision Support
| Method | Endpoint | Description | Status Code |
| :--- | :--- | :--- | :--- |
| `POST` | `/api/v1/ai-assistant/ask` | Contextual Q&A using live air quality and Gemini (bounded 10s fallback) | 200 OK |
| `POST` | `/api/v1/routine/generate` | Generates personalized hourly routine schedule and suitability guidance | 200 OK |
| `POST` | `/api/v1/indoor-advisor/advise` | Evaluates indoor risk, ventilation directives, and purifier operation modes | 200 OK |
| `POST` | `/api/v1/sustainable-alternatives/recommend` | Modal shift alternatives evaluated against outdoor AQI exposure safety | 200 OK |

### 4. Personal Environmental Impact Tracker
| Method | Endpoint | Description | Auth Header | Status Code |
| :--- | :--- | :--- | :--- | :--- |
| `GET` | `/api/v1/impact/factors` | Transport emission factors catalog with provenance transparency | None | 200 OK |
| `POST` | `/api/v1/impact/session` | Initializes an anonymous tracker session and issues a bearer token | None | 201 Created |
| `POST` | `/api/v1/impact/log` | Logs a sustainable trip and calculates avoided CO₂ in grams/kg | `X-Tracker-Token` | 201 Created |
| `GET` | `/api/v1/impact/summary` | Cumulative avoided CO₂, car-km equivalencies, and mode breakdown | `X-Tracker-Token` | 200 OK |
| `GET` | `/api/v1/impact/trips` | Lists trip history records ordered newest first (`id`, `created_at`) | `X-Tracker-Token` | 200 OK |
| `DELETE` | `/api/v1/impact/trips/{trip_id}` | Deletes a single trip record by ID | `X-Tracker-Token` | 200 OK |
| `DELETE` | `/api/v1/impact/reset` | Clears all trip history while retaining active session token | `X-Tracker-Token` | 200 OK |
| `POST` | `/api/v1/impact/revoke` | Permanently revokes the token and purges all associated records | `X-Tracker-Token` | 200 OK |

---

## 🛡️ Security & Privacy Architecture

- **Zero Route Tracking**: Sustainable Alternatives collects only distance, mode, and urgency. It never requests, logs, or transmits GPS coordinates, origin addresses, or destination waypoints.
- **Transient Health Data**: Optional health sensitivities provided for routine generation or travel alternatives are processed in-memory solely for that request and are **never logged or persisted**.
- **Anonymous Session Tokens**: The Impact Tracker generates random UUID bearer tokens. On the backend, tokens are stored as SHA-256 hashes (`token_hash`). Raw tokens are never logged or exposed in the UI.
- **AI Timeout Bounding**: All Gemini generation calls are wrapped in `asyncio.wait_for` bounded to `10.0 seconds`. The frontend client uses a `30-second` timeout for AI endpoints and `12 seconds` for standard endpoints, eliminating hanging requests.
- **Sanitized Logging**: Exception handlers strip API keys, bearer tokens, and secrets from log statements.
- **Zero Secrets in Git**: `.gitignore` strictly excludes `.env`, `.env.*`, and SQLite database files (`*.db`).

---

## 🔬 Atmospheric Science & Data Attribution

1. **Numerical Weather Models vs Ground Stations**:
   - Atmospheric telemetry is sourced from the **Open-Meteo Air Quality API**, powered by the European Copernicus Atmosphere Monitoring Service (CAMS) and spatial numerical reanalysis models.
   - Values represent spatial grid estimates, not physical station observations.
2. **US EPA AQI vs Indian CPCB NAQI**:
   - The platform strictly utilizes the **US EPA Air Quality Index (AQI)** formula and breakpoints (0–500 scale).
   - This index differs fundamentally in calculation methodology, sub-indices, and category boundaries from India's Central Pollution Control Board (CPCB) National Air Quality Index (NAQI).
3. **Transport Emission Factor Provenance**:
   - Emission factors in the Impact Tracker are normalized to grams of CO₂ per passenger-kilometer (g CO₂/pkm) with explicit provenance categories:
     - `modeled_zero`: Zero direct combustion (walking, bicycling).
     - `source_unverified`: Well-documented operational fleet averages (metro rail: 33 g/pkm, city bus: 82 g/pkm, solo car: 192 g/pkm).
     - `assumed`: Pragmatic estimations for emerging modes (e-bike: 15 g/pkm, carpooling: 96 g/pkm).

---

## 🧪 Testing & Quality Assurance

The backend test suite contains **92 automated unit and integration tests** built with `pytest` and `httpx.AsyncClient` / Starlette `TestClient`:

```powershell
.\backend\.venv\Scripts\python.exe -m pytest
```

```text
======================= 92 passed, 22 warnings in 3.89s =======================
```

- **Health & CORS Suite** (`test_health.py`): 4 tests
- **Atmospheric Telemetry Suite** (`test_air_quality.py`): 11 tests
- **AI Assistant & Fallback Suite** (`test_ai_assistant.py`): 15 tests
- **Daily Routine Planner Suite** (`test_daily_routine.py`): 13 tests
- **Indoor IAQ Advisor Suite** (`test_indoor_advisor.py`): 12 tests
- **Sustainable Alternatives Suite** (`test_sustainable_alternatives.py`): 18 tests
- **Impact Tracker & Session Lifecycle Suite** (`test_impact_tracker.py`): 19 tests

The frontend build validates 100% TypeScript type safety with zero compiler errors:
```powershell
cd frontend; npm run build
```

---

## 📚 Documentation Index

- [Architecture Specification (`docs/architecture.md`)](docs/architecture.md): Full component diagrams, data flows, and persistence schemas.
- [Demonstration Walkthrough Guide (`docs/demo_walkthrough.md`)](docs/demo_walkthrough.md): Provisional 5–7 minute presentation script, click paths, and speaking points.

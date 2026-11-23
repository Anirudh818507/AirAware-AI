# AirAware AI 🌿

> **Urban Air Pollution Monitoring & Environmental Intelligence Platform**  
> *Competition-grade architecture baseline engineered for reliability, modularity, and real-time telemetry.*

[![Python 3.12](https://img.shields.io/badge/Python-3.12-blue.svg)](https://www.python.org/downloads/release/python-3120/)
[![FastAPI](https://img.shields.io/badge/FastAPI-0.115+-009688.svg)](https://fastapi.tiangolo.com/)
[![React 18](https://img.shields.io/badge/React-18-61dafb.svg)](https://react.dev/)
[![TypeScript](https://img.shields.io/badge/TypeScript-5.5-3178c6.svg)](https://www.typescriptlang.org/)
[![Vite](https://img.shields.io/badge/Vite-5.4-646cff.svg)](https://vitejs.dev/)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind-3.4-38bdf8.svg)](https://tailwindcss.com/)
[![Tests](https://img.shields.io/badge/Tests-Pytest%20Passing-success.svg)](backend/tests/)

---

## 📋 Architectural Overview

AirAware AI is structured as a decoupled, competition-grade full-stack system:

- **Frontend (`frontend/`)**: React 18 with TypeScript and Vite, styled using Tailwind CSS. Features responsive environmental dashboard components, modular stat widgets, EPA AQI reference standard matrices, criteria pollutant target schemas, and an API service layer connecting to the backend.
- **Backend (`backend/app/`)**: High-performance asynchronous REST API built with Python 3.12 and FastAPI. Implements a modular layer architecture (`api/`, `core/`, `models/`, `services/`), strict Pydantic schemas, centralized configuration (`BaseSettings`), standardized error handling, and CORS middleware for local frontend origins.
- **Testing (`backend/tests/`)**: Automated test suite with Pytest and Starlette/HTTPX `TestClient` validating system health endpoints, CORS preflight policies, and exception responses.
- **Documentation (`docs/`)**: Architecture diagrams, data flow models, and endpoint contracts.

---

## 🗂️ Project Directory Structure

```
AirAware-AI/
├── .env.example             # Shared environment variable template
├── .gitignore               # Strict exclude rules (.venv, node_modules, build caches)
├── pytest.ini               # Pytest root configuration
├── README.md                # System documentation & setup guide
│
├── frontend/                # React 18 + TypeScript + Vite + Tailwind CSS
│   ├── .env.example         # Frontend environment template
│   ├── index.html           # Single-page application entry point
│   ├── package.json         # Scripts and UI dependencies
│   ├── postcss.config.js    # PostCSS plugins
│   ├── tailwind.config.js   # Tailwind theme with environmental palette
│   ├── tsconfig.json        # TypeScript configuration
│   ├── vite.config.ts       # Vite config with dev reverse proxy
│   └── src/
│       ├── App.tsx          # Master layout container
│       ├── main.tsx         # React application root
│       ├── index.css        # Tailwind directives and custom scrollbars
│       ├── components/
│       │   ├── common/
│       │   │   ├── Header.tsx       # Live status header & refresh trigger
│       │   │   └── StatCard.tsx     # Reusable pollutant metric cards
│       │   └── dashboard/
│       │       ├── EnvironmentalDashboard.tsx  # Pollutant target matrix & AQI scale
│       │       └── SystemHealthWidget.tsx      # Real-time backend diagnostics
│       ├── services/
│       │   └── api.ts       # Typed HTTP client & error handler
│       └── types/
│           └── api.ts       # TypeScript models & response interfaces
│
├── backend/                 # Python 3.12 + FastAPI
│   ├── .env.example         # Backend environment template
│   ├── requirements.txt     # Locked production & test dependencies
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py          # Application factory, lifespan, CORS, error handlers
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   └── v1/
│   │   │       ├── __init__.py
│   │   │       ├── router.py        # Centralized v1 router
│   │   │       └── endpoints/
│   │   │           ├── __init__.py
│   │   │           └── health.py    # GET /health & /api/v1/health endpoints
│   │   ├── core/
│   │   │   ├── __init__.py
│   │   │   ├── config.py    # Pydantic BaseSettings & CORS origin validator
│   │   │   └── errors.py    # Custom AppException & global JSON error handlers
│   │   ├── models/
│   │   │   ├── __init__.py
│   │   │   └── health.py    # Pydantic schemas (HealthResponse, ServiceStatus)
│   │   └── services/
│   │       ├── __init__.py
│   │       └── health_service.py # Telemetry aggregation business logic
│   └── tests/
│       ├── __init__.py
│       ├── conftest.py      # Pytest fixtures and TestClient initialization
│       └── test_health.py   # Health endpoint & error handling tests
│
└── docs/
    └── architecture.md      # Detailed system architecture & data contracts
```

---

## ⚡ Prerequisites

- **Python**: Version `3.12` *(Required. Do not use Python 3.14)*
- **Node.js**: Version `18.0.0` or higher (verified with Node `v24.14.0`)
- **Package Managers**: `pip` (Python) and `npm` (Node)

---

## 🚀 Quickstart Guide

### 1. Environment Configuration

Clone or navigate into the workspace directory:
```powershell
cd c:\Users\aniru\OneDrive\Documents\AirAware-AI
cp .env.example .env
```

---

### 2. Backend Setup & Run (Python 3.12 + FastAPI)

#### A. Create Python 3.12 Virtual Environment & Install Dependencies
```powershell
# Using Windows Python 3.12 launcher
py -3.12 -m venv backend/.venv

# Activate the virtual environment
.\backend\.venv\Scripts\Activate.ps1

# Upgrade pip and install dependencies
python -m pip install --upgrade pip
pip install -r backend/requirements.txt
```

#### B. Run the FastAPI Development Server
```powershell
# Run using uvicorn with hot reload
.\backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
```

The API will be accessible at:
- **Root Health Check**: [http://127.0.0.1:8000/health](http://127.0.0.1:8000/health)
- **API v1 Health Check**: [http://127.0.0.1:8000/api/v1/health](http://127.0.0.1:8000/api/v1/health)
- **Interactive Swagger UI**: [http://127.0.0.1:8000/api/v1/docs](http://127.0.0.1:8000/api/v1/docs)
- **ReDoc Documentation**: [http://127.0.0.1:8000/api/v1/redoc](http://127.0.0.1:8000/api/v1/redoc)

#### C. Run Backend Automated Tests (Pytest)
```powershell
.\backend\.venv\Scripts\python.exe -m pytest
```

---

### 3. Frontend Setup & Run (React + Vite + Tailwind CSS)

#### A. Install Frontend Dependencies
```powershell
cd frontend
npm install
```

#### B. Start Vite Development Server
```powershell
npm run dev
```

The frontend dashboard will be available at:
- **Local Application URL**: [http://localhost:5173](http://localhost:5173)

#### C. Verify Production Build
```powershell
npm run build
```

---

## 📡 API Contract Specification

### System Health (`GET /health` or `GET /api/v1/health`)

#### Response (HTTP 200 OK)
```json
{
  "status": "healthy",
  "project": "AirAware AI",
  "version": "0.1.0",
  "environment": "development",
  "timestamp": "2026-11-22T07:42:00.000000Z",
  "services": {
    "api": {
      "status": "healthy",
      "details": "FastAPI router online and accepting requests",
      "latency_ms": 0.15
    },
    "storage": {
      "status": "healthy",
      "details": "Local persistence layer ready (SQLite configured for upcoming phase)",
      "latency_ms": 0.0
    }
  }
}
```

### Standardized Error Payload (e.g., HTTP 404 / 422 / 500)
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

## 🛡️ Security & Best Practices

- **Zero Secret Commits**: `.gitignore` strictly blocks all `.env`, `.env.*`, and credentials from version control.
- **Strict Validation**: All incoming requests and internal state payloads are verified using Pydantic models.
- **Granular CORS**: Cross-Origin Resource Sharing is locked to authorized local frontend origins (`http://localhost:5173`, `http://127.0.0.1:5173`).
- **No Synthetic Mock APIs**: Data models and frontend telemetry reflect genuine service health, setting clean foundations for real sensor streaming.

---

## 🗺️ Roadmap & Upcoming Milestones

1. **Phase 1 (Completed)**: Architecture baseline, modular directory structure, FastAPI backend with health telemetry and CORS, React + TS + Tailwind dashboard, Pytest automation, and environment setup.
2. **Phase 2 (Upcoming)**: SQLite database models, SQLAlchemy / SQLModel ORM integration, station schemas, and automated Alembic migrations.
3. **Phase 3**: IoT sensor data ingestion pipeline (MQTT / REST ingest), spatial Kriging interpolation, and EPA AQI calculation engine.
4. **Phase 4**: ML pollution dispersion and 24-hour predictive forecasting engine.


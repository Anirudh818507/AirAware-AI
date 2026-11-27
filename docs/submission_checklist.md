# AirAware AI — Submission Checklist

> [!IMPORTANT]
> No official rubric or submission-requirements document is present in this repository.
> Items in the **Official Submission Requirements** section must be confirmed with the
> competition or course organizers before final submission. All items there are marked
> `PENDING` until official requirements are known.

---

## 1. Technical Implementation

### Backend (Milestones 1–8)
- [x] FastAPI application starts cleanly (`backend/app/main.py`)
- [x] Health endpoint returns `200 OK` (`GET /api/v1/health`)
- [x] Air quality data fetched from Open-Meteo (`GET /api/v1/air-quality`)
- [x] AI Assistant endpoint with deterministic fallback (`POST /api/v1/ai-assistant/ask`)
- [x] Daily Routine guidance endpoint (`POST /api/v1/daily-routine/plan`)
- [x] Indoor Advisor endpoint (`POST /api/v1/indoor-advisor/recommend`)
- [x] Sustainable Alternatives endpoint (`POST /api/v1/sustainable-alternatives/suggest`)
- [x] Impact Tracker — session creation, trip logging, history, summary, delete (`POST/GET/DELETE /api/v1/impact-tracker/…`)
- [x] SQLite persistence for Impact Tracker sessions
- [x] AI timeout bounded with `asyncio.wait_for` (10 s) in all four AI services
- [x] CORS configured for local frontend origins
- [x] Pydantic request/response validation on all endpoints
- [x] 92/92 automated backend tests passing (`pytest`)
- [x] No `.env` files or database files committed to version control

### Frontend (Stages 1–5)
- [x] React + TypeScript + Vite project scaffolded
- [x] Tailwind CSS styling applied throughout
- [x] Air Quality Dashboard with real-time AQI display and colour coding
- [x] AI Assistant chat tab with 30-second frontend timeout
- [x] Daily Routine tab with form submission and guidance display
- [x] Indoor Advisor tab with recommendation display
- [x] Sustainable Alternatives tab with alternatives display
- [x] Impact Tracker tab: session management, trip logging, trip history, summary, reset
- [x] Frontend production build passes (`npm run build`) — 2 160 modules, 0 TypeScript errors
- [x] Manual browser smoke test completed (all six tabs verified functional)

### Infrastructure & Code Quality
- [x] Virtual environment isolated to `backend/.venv` (not committed)
- [x] `requirements.txt` documents all Python dependencies
- [x] `frontend/package.json` documents all Node dependencies
- [x] `.gitignore` excludes `__pycache__`, `*.pyc`, `.venv`, `node_modules`, `dist`, `*.db`, `.env`
- [x] No real API keys, tokens, or credentials committed
- [x] `backend/.env.example` and `.env.example` provide safe placeholder templates

---

## 2. Documentation

- [x] `README.md` updated with full project overview, quickstart, API catalog, architecture summary, testing instructions, and documentation index
- [x] `docs/architecture.md` updated with system overview, Mermaid diagrams (system architecture, telemetry sequence, AI fallback sequence, Impact Tracker lifecycle), and technology stack details
- [x] `docs/demo_walkthrough.md` created with six-act demonstration script and pre-demo checklist
- [x] `docs/submission_checklist.md` created (this file)
- [x] No nonexistent screenshots, videos, or media assets are linked in any documentation file

---

## 3. Official Submission Requirements

> [!WARNING]
> The items below **cannot** be verified without official competition or course details.
> Do not mark any of these done until the requirements are confirmed.

| Requirement | Status |
|---|---|
| Submission portal URL / submission method | `[ ] PENDING — confirm with organizers` |
| Required filename or archive format (e.g., `.zip`, Git repo link) | `[ ] PENDING — confirm with organizers` |
| Required demo video duration and format | `[ ] PENDING — confirm with organizers` |
| Rubric criteria and weighting | `[ ] PENDING — confirm with organizers` |
| Presentation or live-demo format | `[ ] PENDING — confirm with organizers` |
| Submission deadline | `[ ] PENDING — confirm with organizers` |
| Permitted external APIs and third-party services | `[ ] PENDING — confirm with organizers` |
| Team size or individual submission requirement | `[ ] PENDING — confirm with organizers` |
| Required README sections or word limits | `[ ] PENDING — confirm with organizers` |
| License or open-source requirement | `[ ] PENDING — confirm with organizers` |

---

## 4. Pre-Submission Final Checks

Before submitting, verify each item below:

- [ ] `git status` shows a clean working tree on the intended branch
- [ ] All environment variables documented in `.env.example` are set in the deployment environment
- [ ] Backend starts without errors (`uvicorn backend.app.main:app`)
- [ ] Frontend production build is current (`npm run build`)
- [ ] All 92 backend tests pass (`pytest`)
- [ ] Manual smoke test of all six frontend tabs passes
- [ ] No real credentials, database files, or sensitive data in the repository
- [ ] Official submission form completed (if applicable)
- [ ] Demo video recorded and within the required duration (if applicable)

---

*Last updated: Milestone 10 Part C*

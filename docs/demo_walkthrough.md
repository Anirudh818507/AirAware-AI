# AirAware AI — Demonstration Walkthrough & Presentation Guide

> **Provisional Demonstration Guide**  
> *Note: This walkthrough is provisionally structured for a comprehensive approximately 7–8 minute video recording or live demonstration (act timings total approximately 7:15). In the absence of an official competition duration or rubric file, timings and scenario narratives are recommendations and can be adapted.*

---

## 📋 Pre-Demo Preparation Checklist

Before recording or delivering the live demonstration:

1. **Start the Backend Server (Terminal 1):**
   ```powershell
   Set-Location "C:\Users\aniru\OneDrive\Documents\AirAware-AI"
   .\backend\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --host 127.0.0.1 --port 8000 --reload
   ```
   *Verify:* Navigate to `http://127.0.0.1:8000/health` to confirm `status: "healthy"`.

2. **Start the Frontend Server (Terminal 2):**
   ```powershell
   Set-Location "C:\Users\aniru\OneDrive\Documents\AirAware-AI\frontend"
   npm run dev
   ```
   *Verify:* Navigate to `http://127.0.0.1:5173`.

3. **Browser Setup:**
   - Open Chrome or Edge in a 1920×1080 (1080p) window at 100% zoom.
   - Open Developer Tools (`F12`) to the **Console** tab in a separate window or side pane to demonstrate zero errors.
   - If a previous tracker session exists in `localStorage`, navigate to the **Sustainable Mobility** tab and click **Revoke Session** to start from a clean state.

---

## 🎬 Step-by-Step Demonstration Script

### Act 1: Platform Overview & Real-Time Telemetry (0:00 – 1:30)

* **Goal:** Introduce the platform's mission, responsive architecture, criteria pollutant breakdown, and atmospheric science standards.
* **Navigation:** Click on the **Real-time Telemetry** tab (`dashboard`).

#### Actions:
1. Point to the top status bar:
   - Highlight the **System Status: Healthy** badge displaying live backend latency in milliseconds.
   - Click the small refresh icon next to the health pill to demonstrate real-time ping.
2. Review the default location (**Chennai, India**):
   - Highlight the circular US EPA AQI gauge and category banner (`Moderate`, `Unhealthy for Sensitive Groups`, etc.).
   - Explain the 6 criteria pollutants displayed in real-time cards: PM2.5, PM10, Nitrogen Dioxide (NO₂), Sulphur Dioxide (SO₂), Carbon Monoxide (CO), and Ozone (O₃).
3. Demonstrate Location Switching:
   - Click the preset city dropdown in the location bar and select **Delhi, India**.
   - Observe the live metrics and gauge update instantaneously to reflect high northern urban particulate levels.
4. Highlight Transparency:
   - Scroll down to the **Atmospheric Telemetry Transparency** card.
   - Point out the Open-Meteo & Copernicus CAMS model attribution, emphasizing that data reflects spatial numerical atmospheric reanalysis rather than physical ground stations.

> **Spoken Talking Point:**  
> *"AirAware AI provides actionable environmental intelligence for urban citizens. Rather than showing a raw number, we track all six criteria pollutants in real time, with explicit attribution to Open-Meteo spatial models and clear differentiation between US EPA AQI and local standards."*

---

### Act 2: Personalized Routine Planner & AI Assistant (1:30 – 3:00)

* **Goal:** Showcase the dual-mode AI engine with bounded timeout and deterministic fallback resilience.
* **Navigation:** Click on the **Routine & Assistant** tab (`routine`).

#### Actions:
1. **Personalized Daily Routine Planner:**
   - In the Routine Generator widget, select User Profile: `General Public`.
   - Check planned activities: `Morning Exercise`, `Commute`, `Evening Walk`.
   - In Health Sensitivities (optional), enter: `Mild seasonal allergies`. Point out the subtext: *"Not logged or stored — used only for this response."*
   - Click **Generate Daily Routine**.
   - Show the resulting table: each activity displays a suitability badge (`Safe`, `Moderate`, or `Avoid Outdoor Exertion`), tailored advice, and an indoor alternative.
2. **AI Environmental Assistant:**
   - Scroll down to the AI Assistant widget.
   - Set User Profile: `Runner` and Activity: `Jogging / Outdoor Workout`.
   - Enter Question: *"Is it safe to go for an outdoor jog in this air quality?"*
   - Click **Ask AI Assistant**.
   - Show the response card: note how it references the live local PM2.5 reading, explains the health exposure concern, and provides actionable recommendations.
   - Highlight the engine badge (`Google Gemini` or `Fallback Engine` with the mandatory medical disclaimer).

> **Spoken Talking Point:**  
> *"Our AI layer is engineered for enterprise reliability. All Gemini calls are strictly bounded by a 10-second backend timeout. If the LLM provider experiences 503 downtime or high demand, our deterministic rules engine steps in immediately with localized advice so the user never faces a timeout or broken UI."*

---

### Act 3: Indoor Air Quality (IAQ) Advisor (3:00 – 4:00)

* **Goal:** Demonstrate indoor pollution assessment, window policies, and targeted source mitigation.
* **Navigation:** Click on the **Indoor IAQ** tab (`indoor`).

#### Actions:
1. Set the room parameters:
   - Room Type: `Living Room`.
   - Current Ventilation: `Closed Windows`.
   - Air Purifier Present: Select `Yes`.
   - Active Indoor Sources: Check `Cooking / Frying` and `Incense / Candle Burning`.
   - Vulnerable Occupants: Check `Elderly (65+)`.
2. Click **Get Indoor Air Advice**.
3. Review the generated assessment:
   - Point out the **Estimated Indoor Risk Badge** (e.g., `HIGH` or `CRITICAL`).
   - Review the **Ventilation Directive**: show how the system balances outdoor pollution vs indoor fumes (e.g. `use_exhaust_fan_targeted` rather than opening windows if outdoor AQI is poor).
   - Review the **Purifier Guidance**: recommended speed mode (`run_high` or `run_auto_normal`).
   - Review **Source Mitigation Controls**: targeted priority actions.

> **Spoken Talking Point:**  
> *"Outdoor air quality directly impacts indoor safety. When outdoor air is polluted, opening windows can worsen indoor air quality. Our Indoor Advisor balances outdoor telemetry against active indoor sources like cooking or incense to provide exact ventilation and purifier directives."*

---

### Act 4: Sustainable Travel & Modal Shift Recommender (4:00 – 5:00)

* **Goal:** Highlight greener transit alternatives evaluated against live exposure safety without user tracking.
* **Navigation:** Click on the **Sustainable Mobility** tab (`mobility`).

#### Actions:
1. Locate the **Sustainable Travel Alternatives** widget.
2. Configure a travel scenario:
   - Activity Type: `Commute`.
   - Current Mode: `Solo Car`.
   - Distance: `8.5` km.
   - Urgency: `Normal`.
   - Context: `"Solo commute with laptop backpack"`.
3. Click **Get Sustainable Alternatives**.
4. Examine the results:
   - Show the **Overall Exposure Concern Badge** (`Lower Exposure Concern`, `Caution Advised`, or `Avoid Outdoor Exertion`).
   - Show the **Recommended Mode Category** pill (`Enclosed Public Transit`).
   - Read the **Immediate Eco Action** banner.
   - Expand an alternative card (e.g., *Metro / Rail* or *Electric Bus*): highlight the emission reduction tier, environmental benefit, and practical trade-offs.
   - Point out the privacy statement: no GPS breadcrumbs, origin, or destination waypoints were collected.

> **Spoken Talking Point:**  
> *"Encouraging sustainable transit requires balancing carbon reduction with human health. On days with hazardous air quality, recommending walking or cycling would increase toxic lung exposure. AirAware AI intelligently prioritizes enclosed transit when air quality is poor, achieving emission cuts without compromising respiratory health."*

---

### Act 5: Personal Environmental Impact Tracker Lifecycle (5:00 – 6:30)

* **Goal:** Demonstrate anonymous session persistence, real-time CO₂ calculations, and full lifecycle controls.
* **Location:** Scroll down on the **Sustainable Mobility** tab to the **Impact Tracker** widget.

#### Actions:
1. **Show Initial State:**
   - Point out the empty hero state: *"No trips logged yet"*.
   - Mention the anonymous session token created automatically and stored securely in client `localStorage`.
2. **Inspect Factor Transparency Catalog:**
   - Click to expand the **Emission Factor Catalog** drawer.
   - Show the 10 supported modes with their g CO₂/passenger-km factors and explicit provenance tags (`Modelled Zero`, `Source Unverified`, `Assumed`).
3. **Log a Green Trip:**
   - Click **Log a Green Trip**.
   - Activity: `Commute`.
   - Distance: `12` km.
   - Baseline Mode: `Solo Car` (192 g CO₂/pkm).
   - Chosen Mode: `Metro / Rail` (33 g CO₂/pkm).
   - Note: `"Demonstration Metro Commute"`.
   - Click **Log Trip**.
4. **Review Cumulative Metrics:**
   - Show the updated hero cards: `1 Green Trip`, `~1.91 kg CO₂ Avoided (est.)`, and the urban car-km avoided equivalency.
   - Show the trip listed in **Trip History** with exact timestamp, mode transition, and avoided emissions.
5. **Demonstrate Deletion & Reset:**
   - Click the trash icon next to the trip to show single-trip deletion. Observe the summary revert to zero.
   - Log a second trip (e.g. 5 km walking).
   - Under Session Actions, click **Reset** -> **Confirm** to show history clearance while keeping the token active.
6. **Demonstrate Session Revocation:**
   - Click **Revoke** -> **Confirm Revoke**.
   - Show the UI transition to *"Session Permanently Revoked"*.
   - Click **Start New Session** to demonstrate fresh token issuance.

> **Spoken Talking Point:**  
> *"Our Impact Tracker empowers citizens with transparent carbon savings. Every factor has clear provenance, calculations are normalized per passenger-kilometer, and user sessions are fully anonymous with full user-controlled reset and revocation rights."*

---

### Act 6: Standards, System Health & Engineering Excellence (6:30 – 7:15)

* **Goal:** Conclude with engineering rigor, API compliance, and test suite execution.
* **Navigation:** Click on the **Standards & Indices** tab (`air-quality`) and then open Terminal.

#### Actions:
1. **Standards Matrix:**
   - Briefly show the Environmental Standards dashboard with WHO 2021 safe thresholds and the US EPA AQI 6-tier classification matrix.
2. **Developer Documentation:**
   - Open a browser tab to `http://127.0.0.1:8000/api/v1/docs` to show the interactive Swagger UI with all 15 endpoints.
3. **Automated Test Suite Proof:**
   - In terminal, run: `.\backend\.venv\Scripts\python.exe -m pytest`
   - Show all **92 tests passing** across all 8 feature modules.
4. **Production Build Proof:**
   - In terminal, run: `cd frontend; npm run build`
   - Show the clean bundle generation with zero compiler warnings.

> **Closing Spoken Statement:**  
> *"AirAware AI unites atmospheric science, privacy-first AI, and sustainable mobility intelligence into a competition-ready platform backed by 92 automated tests and zero-compromise engineering."*

---

## 📌 Summary of Features Shown

| Feature | Primary Route / Component | Demonstrated Capability |
| :--- | :--- | :--- |
| **Real-time Telemetry** | `GET /api/v1/air-quality` | 6 criteria pollutants, US EPA AQI gauge, temporal charts |
| **AI Environmental Assistant** | `POST /api/v1/ai-assistant/ask` | Contextual Q&A, 10s timeout bound, deterministic fallback |
| **Daily Routine Planner** | `POST /api/v1/routine/generate` | Activity schedule, exposure mitigation, zero-storage health privacy |
| **Indoor IAQ Advisor** | `POST /api/v1/indoor-advisor/advise` | Room risk assessment, window ventilation & purifier modes |
| **Sustainable Alternatives** | `POST /api/v1/sustainable-alternatives/recommend` | Exposure-aware modal shift, zero waypoint/route tracking |
| **Personal Impact Tracker** | `POST /api/v1/impact/*` | Anonymous token lifecycle, CO₂ calculations, reset & revoke |
| **System Diagnostics** | `GET /health` & `/api/v1/health` | Live latency ping, service health, Swagger UI |
| **Verification Suite** | `pytest` & `vite build` | 92 passed unit tests, TypeScript type safety |

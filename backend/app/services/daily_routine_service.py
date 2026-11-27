import asyncio
import json
import logging
import re
from typing import Any, List, Optional

from google import genai
from pydantic import ValidationError

from backend.app.core.config import settings
from backend.app.models.daily_routine import (
    AirQualityBaseline,
    DailyRoutineRequest,
    DailyRoutineResponse,
    RoutineItem,
)
from backend.app.services.air_quality_service import air_quality_service

logger = logging.getLogger(__name__)

# Standard diurnal time slots for mapping daily activities
DEFAULT_TIME_SLOTS = [
    "Morning (7:00 AM – 10:00 AM)",
    "Midday (11:00 AM – 2:00 PM)",
    "Afternoon (2:00 PM – 5:00 PM)",
    "Evening (5:30 PM – 8:30 PM)",
]

# Keywords identifying high-exertion outdoor activities
HIGH_EXERTION_KEYWORDS = (
    "run", "jog", "sprint", "cycling", "bike", "cycle", "football",
    "soccer", "cricket", "basketball", "tennis", "marathon", "cardio",
    "workout", "hike", "trek", "outdoor sports"
)


class DailyRoutineService:
    """Service orchestrating air-quality-aware daily routine recommendations using Gemini and deterministic rules."""

    def __init__(self, client: Optional[Any] = None) -> None:
        """
        Initialize service with an optional pre-configured Gemini client.
        Useful for dependency injection and automated testing.
        """
        self._client = client

    async def generate_routine(
        self, request: DailyRoutineRequest
    ) -> DailyRoutineResponse:
        """
        Generates personalized daily routine guidance evaluated against current air quality readings.
        """
        # Step 1: Retrieve live atmospheric readings from Open-Meteo
        air_data = await air_quality_service.get_current_air_quality(
            latitude=request.latitude,
            longitude=request.longitude,
        )

        pollutants = air_data.pollutants
        indices = air_data.indices

        # Step 2: Establish atmospheric baseline with explicit AQI scale identification
        baseline = AirQualityBaseline(
            aqi_scale="US EPA AQI",
            aqi_value=indices.us_aqi,
            pm2_5=pollutants.pm2_5,
            pm10=pollutants.pm10,
            timestamp=air_data.timestamp,
            is_model_estimate=True,
        )

        # Step 3: Attempt Gemini AI personalized routine generation
        try:
            client = self._client
            if client is None:
                if not settings.GEMINI_API_KEY:
                    raise ValueError("Gemini API key is not configured.")

                client = genai.Client(api_key=settings.GEMINI_API_KEY)

            prompt = self._build_gemini_prompt(request, air_data, baseline)

            async with client.aio as async_client:
                response = await asyncio.wait_for(
                    async_client.models.generate_content(
                        model=settings.GEMINI_MODEL,
                        contents=prompt,
                    ),
                    timeout=settings.GEMINI_TIMEOUT_SECONDS,
                )

            raw_text = response.text
            if not raw_text:
                raise ValueError("Gemini returned an empty response.")

            parsed_data = self._parse_and_validate_gemini_json(raw_text, baseline)
            return parsed_data

        except Exception as exc:
            # Step 4: Safely log failure without exposing sensitive inputs, keys, or health data
            self._log_safe_exception(exc)

            # Step 5: Fallback to deterministic rule-based routine generation
            return self._generate_deterministic_fallback(request, baseline, air_data)

    def _build_gemini_prompt(
        self,
        request: DailyRoutineRequest,
        air_data: Any,
        baseline: AirQualityBaseline,
    ) -> str:
        """Build structured instructions for Gemini requiring strict JSON response."""
        pollutants = air_data.pollutants
        user_category = request.user_type or "general population"

        # Note: Health sensitivities are considered by the model for guidance but never logged or echoed
        sensitivity_note = (
            f"Health considerations: {request.health_sensitivities}"
            if request.health_sensitivities
            else "None specified"
        )

        activities_list_str = "\n".join(
            f"- {act}" for act in request.planned_activities
        )

        return f"""
You are AirAware AI, an expert urban environmental health and daily routine planner.

Current Air Quality Baseline (Observed/Estimated at coordinates {request.latitude}, {request.longitude}):
- US EPA AQI: {baseline.aqi_value if baseline.aqi_value is not None else 'N/A'} (Note: This is US EPA scale, NOT Indian CPCB NAQI)
- PM2.5: {pollutants.pm2_5 if pollutants.pm2_5 is not None else 'N/A'} μg/m³
- PM10: {pollutants.pm10 if pollutants.pm10 is not None else 'N/A'} μg/m³
- Ozone: {pollutants.ozone if pollutants.ozone is not None else 'N/A'} μg/m³
- Nitrogen Dioxide: {pollutants.nitrogen_dioxide if pollutants.nitrogen_dioxide is not None else 'N/A'} μg/m³

User Profile:
- Category: {user_category}
- {sensitivity_note}

Planned Activities:
{activities_list_str}

MANDATORY GUIDELINES:
1. Provide guidance based on current air quality and general urban diurnal patterns (e.g. morning/evening traffic rush-hour particulate spikes, midday photochemical ozone). Do NOT claim future hours are forecast-confirmed; clarify that recommendations are based on current readings and typical diurnal trends.
2. Clearly recognize that US EPA AQI differs in calculation and breakpoints from Indian CPCB National AQI (NAQI). Do not confuse them.
3. For each planned activity, evaluate its suitability: 'safe', 'moderate', or 'avoid_outdoor'.
4. If an outdoor activity is rated 'moderate' or 'avoid_outdoor', provide a concrete, practical indoor alternative (e.g. treadmill, indoor gym, indoor sports court).
5. Output MUST be valid, raw JSON with NO surrounding commentary.

JSON Schema format required:
{{
  "summary": "Short 2-3 sentence overview assessing overall conditions for the routine",
  "routine_schedule": [
    {{
      "activity": "Activity name",
      "time_of_day": "e.g. Morning (7:00 AM – 10:00 AM)",
      "suitability": "safe | moderate | avoid_outdoor",
      "recommendation": "Personalized advice for this activity",
      "indoor_alternative": "Concrete indoor alternative or null if safe"
    }}
  ],
  "general_precautions": [
    "Precaution item 1",
    "Precaution item 2"
  ]
}}
"""

    def _parse_and_validate_gemini_json(
        self, raw_text: str, baseline: AirQualityBaseline
    ) -> DailyRoutineResponse:
        """Parse Gemini output, clean markdown code blocks, and validate against Pydantic schema."""
        cleaned = raw_text.strip()
        # Strip markdown fences if present (```json ... ``` or ``` ... ```)
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE)
        cleaned = cleaned.strip()

        data = json.loads(cleaned)

        raw_schedule = data.get("routine_schedule", [])
        schedule_items: List[RoutineItem] = []
        for item in raw_schedule:
            schedule_items.append(
                RoutineItem(
                    activity=str(item.get("activity", "Activity")),
                    time_of_day=str(item.get("time_of_day", "General")),
                    suitability=str(item.get("suitability", "moderate")).lower(),
                    recommendation=str(item.get("recommendation", "Exercise caution.")),
                    indoor_alternative=item.get("indoor_alternative"),
                )
            )

        precautions = [
            str(p) for p in data.get("general_precautions", []) if p
        ]
        if not precautions:
            precautions = [
                "Monitor local air quality updates before prolonged outdoor exposure.",
                "Keep living spaces well-ventilated during hours with better atmospheric dispersion.",
            ]

        response = DailyRoutineResponse(
            summary=str(data.get("summary", "Personalized daily routine assessment based on current readings.")),
            air_quality_baseline=baseline,
            routine_schedule=schedule_items,
            general_precautions=precautions,
            ai_provider="Google Gemini",
            is_fallback=False,
        )
        return response

    def _generate_deterministic_fallback(
        self,
        request: DailyRoutineRequest,
        baseline: AirQualityBaseline,
        air_data: Any,
    ) -> DailyRoutineResponse:
        """
        Rule-based deterministic routine scheduler matching EPA thresholds and diurnal trends.
        Operates without external AI dependencies when Gemini is offline or returns invalid output.
        """
        pm2_5 = baseline.pm2_5
        aqi = baseline.aqi_value

        # Determine baseline air quality severity category (using US EPA scale)
        if pm2_5 is not None:
            if pm2_5 <= 15.0:
                severity = "good"
            elif pm2_5 <= 35.4:
                severity = "moderate"
            elif pm2_5 <= 55.4:
                severity = "sensitive_unhealthy"
            else:
                severity = "unhealthy"
        elif aqi is not None:
            if aqi <= 50:
                severity = "good"
            elif aqi <= 100:
                severity = "moderate"
            elif aqi <= 150:
                severity = "sensitive_unhealthy"
            else:
                severity = "unhealthy"
        else:
            severity = "moderate"

        # Adjust for user sensitivity
        is_sensitive_user = (
            request.user_type in ("senior", "parent", "asthma_patient")
            or bool(request.health_sensitivities)
        )

        schedule: List[RoutineItem] = []
        for idx, act in enumerate(request.planned_activities):
            time_slot = DEFAULT_TIME_SLOTS[idx % len(DEFAULT_TIME_SLOTS)]
            act_lower = act.lower()
            is_high_exertion = any(k in act_lower for k in HIGH_EXERTION_KEYWORDS)

            if severity == "good":
                suitability = "safe"
                recommendation = f"Conditions are favorable for {act}. Enjoy your outdoor routine."
                indoor_alt = None
            elif severity == "moderate":
                if is_high_exertion and is_sensitive_user:
                    suitability = "moderate"
                    recommendation = (
                        f"Air quality is acceptable, but sensitive individuals planning strenuous {act} "
                        "should reduce intensity or take frequent breaks."
                    )
                    indoor_alt = self._get_indoor_substitute(act)
                else:
                    suitability = "safe"
                    recommendation = f"Acceptable air quality for {act}. Normal outdoor activity permitted."
                    indoor_alt = None
            elif severity == "sensitive_unhealthy":
                if is_high_exertion or is_sensitive_user:
                    suitability = "moderate"
                    recommendation = (
                        f"Elevated particulate levels. For {act}, consider shortening duration or scheduling "
                        "during times away from peak traffic."
                    )
                    indoor_alt = self._get_indoor_substitute(act)
                else:
                    suitability = "safe"
                    recommendation = f"{act} is acceptable for general population; monitor for any respiratory irritation."
                    indoor_alt = None
            else:  # unhealthy / severe
                if is_high_exertion:
                    suitability = "avoid_outdoor"
                    recommendation = (
                        f"High air pollution levels detected. Avoid strenuous outdoor {act} to prevent deep lung irritation."
                    )
                    indoor_alt = self._get_indoor_substitute(act)
                else:
                    suitability = "moderate"
                    recommendation = (
                        f"Wear an N95 respirator if outdoor exposure during {act} is necessary. Minimize time outside."
                    )
                    indoor_alt = "Relocate activity to a well-ventilated, indoor filtered space."

            schedule.append(
                RoutineItem(
                    activity=act,
                    time_of_day=time_slot,
                    suitability=suitability,
                    recommendation=recommendation,
                    indoor_alternative=indoor_alt,
                )
            )

        summary = (
            f"Routine evaluated against current readings (US EPA AQI: {aqi or 'N/A'}, PM2.5: {pm2_5 or 'N/A'} μg/m³). "
            f"Overall condition is classified as {severity.replace('_', ' ').title()}. "
            "Recommendations incorporate standard diurnal patterns; no future hourly forecast is implied."
        )

        precautions = [
            "AQI values represent the US EPA scale, which differs in breakpoints and methodology from Indian CPCB NAQI.",
            "Keep indoor air filtered and avoid outdoor cardio exercises if pollution levels spike.",
            "Schedule strenuous activities away from peak vehicular traffic rush hours.",
        ]
        if is_sensitive_user or severity in ("sensitive_unhealthy", "unhealthy"):
            precautions.append("Keep prescribed respiratory inhalers or medications easily accessible.")

        return DailyRoutineResponse(
            summary=summary,
            air_quality_baseline=baseline,
            routine_schedule=schedule,
            general_precautions=precautions,
            ai_provider="Deterministic Routine Engine",
            is_fallback=True,
        )

    def _get_indoor_substitute(self, activity: str) -> str:
        """Provide context-aware indoor substitutions for outdoor activities."""
        act_lower = activity.lower()
        if any(w in act_lower for w in ("run", "jog", "sprint")):
            return "Indoor treadmill run, stationary cycling, or elliptical cardio in an air-filtered space."
        if any(w in act_lower for w in ("bike", "cycling", "cycle")):
            return "Indoor spin bike workout or home resistance cardio session."
        if any(w in act_lower for w in ("walk", "stroll")):
            return "Indoor walking track, shopping mall walk, or indoor mobility and stretching circuit."
        if any(w in act_lower for w in ("sports", "football", "soccer", "tennis", "basketball")):
            return "Indoor sports arena, gym strength training, or agility drills."
        if any(w in act_lower for w in ("commute", "travel")):
            return "Travel with vehicle windows closed, set ventilation to internal recirculation mode, and wear an N95 mask in open transit."
        if any(w in act_lower for w in ("lunch", "dinner", "coffee")):
            return "Opt for indoor dining in an air-conditioned establishment with HEPA air filtration."
        return "Substitute with an indoor workout or relocate activity into a clean, air-filtered building."

    def _log_safe_exception(self, exc: Exception) -> None:
        """Log diagnostic error information safely without exposing credentials, tokens, or health data."""
        exc_class = exc.__class__.__name__
        status_code = getattr(exc, "code", None)
        google_status = getattr(exc, "status", None)
        raw_message = getattr(exc, "message", None)

        if not raw_message and isinstance(exc, (ValueError, RuntimeError, json.JSONDecodeError, ValidationError)):
            raw_message = str(exc)

        safe_message = None
        if raw_message and isinstance(raw_message, str):
            msg_lower = raw_message.lower()
            if not any(token in msg_lower for token in ("key=", "bearer ", "token", "auth", "secret")):
                safe_message = raw_message.strip()[:200]

        log_parts = [exc_class]
        if status_code is not None:
            log_parts.append(f"[Code: {status_code}]")
        if google_status is not None:
            log_parts.append(f"[Status: {google_status}]")
        if safe_message:
            log_parts.append(f"- {safe_message}")

        logger.warning(
            "Gemini routine generation failed, utilizing deterministic fallback: %s",
            " ".join(log_parts),
        )


daily_routine_service = DailyRoutineService()

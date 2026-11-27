import asyncio
import json
import logging
import re
from typing import Any, List, Optional, Tuple

from google import genai
from pydantic import ValidationError

from backend.app.core.config import settings
from backend.app.models.indoor_advisor import (
    IndoorAdvisorRequest,
    IndoorAdvisorResponse,
    OutdoorAirContext,
    PurifierGuidance,
    SourceMitigation,
    VentilationGuidance,
)
from backend.app.services.air_quality_service import air_quality_service

logger = logging.getLogger(__name__)

# Common combustion/smoke keywords
COMBUSTION_KEYWORDS = (
    "cook", "fry", "smoke", "tobacco", "incense", "dhoop",
    "candle", "wood", "stove", "grill", "chulha", "charcoal",
)

# Common chemical/volatile solvent keywords
CHEMICAL_KEYWORDS = (
    "clean", "solvent", "bleach", "paint", "pesticide",
    "aerosol", "varnish", "ammonia", "spray", "polish",
)


class IndoorAdvisorService:
    """Service providing qualitative indoor air quality guidance using deterministic safety rules and Gemini."""

    def __init__(self, client: Optional[Any] = None) -> None:
        """
        Initialize service with an optional Gemini client for dependency injection and testing.
        """
        self._client = client

    async def get_advice(
        self, request: IndoorAdvisorRequest
    ) -> IndoorAdvisorResponse:
        """
        Evaluates indoor air quality risk and generates actionable ventilation, purifier, and source mitigation advice.
        The deterministic engine is the SOLE authority for risk level, window policy, and purifier mode.
        """
        # Step 1: Retrieve live outdoor atmospheric data from Open-Meteo
        air_data = await air_quality_service.get_current_air_quality(
            latitude=request.latitude,
            longitude=request.longitude,
        )

        pollutants = air_data.pollutants
        indices = air_data.indices

        # Step 2: Form outdoor baseline context (clearly labeled US EPA AQI, not Indian CPCB NAQI)
        outdoor_context = OutdoorAirContext(
            aqi_scale="US EPA AQI",
            aqi_value=indices.us_aqi,
            pm2_5=pollutants.pm2_5,
            pm10=pollutants.pm10,
            ozone=pollutants.ozone,
            nitrogen_dioxide=pollutants.nitrogen_dioxide,
            timestamp=air_data.timestamp,
            is_model_estimate=True,
        )

        # Step 3: Compute AUTHORITATIVE deterministic safety parameters
        # Gemini must not generate or override these fields under any circumstance.
        (
            det_risk,
            det_window_policy,
            det_purifier_mode,
            det_vent_rec,
            det_vent_action,
            det_purifier_guidance,
            det_source_controls,
            det_summary,
            det_general_tips,
        ) = self._compute_deterministic_safety(request, outdoor_context)

        # Step 4: Attempt Gemini AI generation for tailored explanatory text and tips only
        try:
            client = self._client
            if client is None:
                if not settings.GEMINI_API_KEY:
                    raise ValueError("Gemini API key is not configured.")

                client = genai.Client(api_key=settings.GEMINI_API_KEY)

            prompt = self._build_gemini_prompt(
                request=request,
                outdoor_context=outdoor_context,
                det_risk=det_risk,
                det_window_policy=det_window_policy,
                det_purifier_mode=det_purifier_mode,
            )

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

            # Step 5: Parse, validate, and fuse Gemini text with the unchanged deterministic safety fields
            return self._fuse_gemini_explanations(
                raw_text=raw_text,
                outdoor_context=outdoor_context,
                det_risk=det_risk,
                det_window_policy=det_window_policy,
                det_purifier_mode=det_purifier_mode,
                det_vent_rec=det_vent_rec,
                det_vent_action=det_vent_action,
                det_purifier_guidance=det_purifier_guidance,
                det_source_controls=det_source_controls,
                det_summary=det_summary,
                det_general_tips=det_general_tips,
            )

        except Exception as exc:
            # Step 6: Log safely without exposing keys or occupant health sensitivities
            self._log_safe_exception(exc)

            # Step 7: Fallback to full deterministic guidance
            return self._build_deterministic_response(
                outdoor_context=outdoor_context,
                det_risk=det_risk,
                det_window_policy=det_window_policy,
                det_purifier_mode=det_purifier_mode,
                det_vent_rec=det_vent_rec,
                det_vent_action=det_vent_action,
                det_purifier_guidance=det_purifier_guidance,
                det_source_controls=det_source_controls,
                det_summary=det_summary,
                det_general_tips=det_general_tips,
            )

    def _compute_deterministic_safety(
        self,
        request: IndoorAdvisorRequest,
        outdoor: OutdoorAirContext,
    ) -> Tuple[str, str, str, str, str, str, List[str], str, List[str]]:
        """
        Authoritative deterministic engine establishing non-negotiable safety rules:
        - estimated_indoor_risk: 'low' | 'moderate' | 'high' | 'critical'
        - window_policy: 'keep_closed' | 'use_exhaust_fan_targeted' | 'open_for_fresh_air_optional' | 'keep_closed_and_filter'
        - purifier_recommended_mode: 'run_high' | 'run_auto_normal' | 'run_low_optional' | 'strongly_recommended_to_acquire' | 'optional'
        """
        # Classify outdoor atmospheric severity based on US EPA thresholds
        pm2_5 = outdoor.pm2_5
        aqi = outdoor.aqi_value

        if pm2_5 is not None:
            if pm2_5 <= 15.0:
                outdoor_cat = "good"
            elif pm2_5 <= 35.4:
                outdoor_cat = "moderate"
            elif pm2_5 <= 55.4:
                outdoor_cat = "unhealthy_for_sensitive"
            elif pm2_5 <= 150.0:
                outdoor_cat = "unhealthy"
            else:
                outdoor_cat = "hazardous"
        elif aqi is not None:
            if aqi <= 50:
                outdoor_cat = "good"
            elif aqi <= 100:
                outdoor_cat = "moderate"
            elif aqi <= 150:
                outdoor_cat = "unhealthy_for_sensitive"
            elif aqi <= 200:
                outdoor_cat = "unhealthy"
            else:
                outdoor_cat = "hazardous"
        else:
            outdoor_cat = "moderate"

        # Evaluate indoor sources
        sources = [s.lower().strip() for s in (request.active_indoor_sources or []) if s]
        has_sources = len(sources) > 0
        has_combustion = any(any(k in s for k in COMBUSTION_KEYWORDS) for s in sources)
        has_chemical = any(any(k in s for k in CHEMICAL_KEYWORDS) for s in sources)
        has_vulnerable = bool(request.vulnerable_occupants and len(request.vulnerable_occupants) > 0)

        # 1. Sole authority for estimated_indoor_risk
        if outdoor_cat == "hazardous":
            det_risk = "critical"
        elif outdoor_cat == "unhealthy":
            det_risk = "critical" if (has_combustion or has_chemical) else "high"
        elif outdoor_cat == "unhealthy_for_sensitive":
            det_risk = "high" if (has_sources or has_vulnerable) else "moderate"
        elif outdoor_cat == "moderate":
            if has_combustion or has_chemical:
                det_risk = "high"
            elif has_sources or has_vulnerable:
                det_risk = "moderate"
            else:
                det_risk = "low"
        else:  # good outdoor
            if has_combustion or has_chemical:
                det_risk = "high" if not request.has_air_purifier else "moderate"
            elif has_sources:
                det_risk = "moderate"
            else:
                det_risk = "low"

        # 2. Sole authority for window_policy
        # Rule: When outdoor pollution is elevated (unhealthy_for_sensitive, unhealthy, hazardous),
        # windows MUST remain closed. Never open windows solely because indoor sources exist.
        is_outdoor_severe = outdoor_cat in ("unhealthy_for_sensitive", "unhealthy", "hazardous")

        if is_outdoor_severe:
            det_window_policy = "keep_closed"
            if has_sources:
                det_vent_action = (
                    "Cease active indoor combustion or chemical use immediately. Keep windows closed. "
                    "If operating a localized kitchen exhaust hood, run it on lowest effective speed only while cooking; "
                    "be aware that continuous exhaust creates negative pressure that pulls replacement air with outdoor particulates "
                    "in through door cracks and structural gaps."
                )
                det_vent_rec = (
                    "Outdoor air pollution is elevated. Keep windows and external doors firmly closed. "
                    "Prioritize stopping indoor emission sources rather than running continuous exhaust fans that pull in polluted outdoor air."
                )
            else:
                det_vent_action = (
                    "Keep all windows and exterior doors securely closed to prevent outdoor particulate infiltration. "
                    "Rely on internal air filtration rather than bringing in outside air."
                )
                det_vent_rec = (
                    "Outdoor air quality is poor. Maintain a sealed indoor envelope and avoid natural or exhaust ventilation "
                    "that introduces unfiltered outdoor air."
                )
        elif outdoor_cat == "moderate":
            if has_sources:
                det_window_policy = "use_exhaust_fan_targeted"
                det_vent_action = (
                    "Operate kitchen or bathroom exhaust fans during pollutant-generating activities. "
                    "Limit open window duration to brief intervals to prevent outdoor particulate accumulation."
                )
                det_vent_rec = (
                    "Use targeted mechanical exhaust to clear indoor sources while keeping broad window ventilation limited."
                )
            elif has_vulnerable:
                det_window_policy = "keep_closed_and_filter"
                det_vent_action = (
                    "Keep windows closed and utilize indoor filtration to protect sensitive occupants from moderate outdoor particulates."
                )
                det_vent_rec = (
                    "Moderate outdoor air may still irritate sensitive respiratory tracts. Keep windows closed and filter indoor air."
                )
            else:
                det_window_policy = "open_for_fresh_air_optional"
                det_vent_action = (
                    "Windows may be opened for brief fresh air exchange, preferably away from peak traffic hours."
                )
                det_vent_rec = (
                    "Outdoor conditions are acceptable for brief natural ventilation."
                )
        else:  # good outdoor
            if has_sources:
                det_window_policy = "use_exhaust_fan_targeted" if request.ventilation_type == "mechanical_exhaust" else "open_for_fresh_air_optional"
                det_vent_action = (
                    "Open opposing windows for cross-ventilation and run exhaust fans to rapidly dilute indoor emissions."
                )
                det_vent_rec = (
                    "Outdoor air is clean. Active natural ventilation or exhaust will quickly disperse indoor pollutants."
                )
            else:
                det_window_policy = "open_for_fresh_air_optional"
                det_vent_action = (
                    "Open windows freely to exchange stale indoor air with clean outdoor air."
                )
                det_vent_rec = (
                    "Outdoor atmospheric conditions are clean. Natural window ventilation is recommended."
                )

        # 3. Sole authority for purifier recommended_mode
        if request.has_air_purifier:
            if det_risk in ("critical", "high"):
                det_purifier_mode = "run_high"
                det_purifier_guidance = (
                    "Operate HEPA air purifier on High or Turbo setting continuously until indoor sources clear "
                    "and outdoor air improves. Ensure purifier is placed centrally away from wall obstructions."
                )
            elif det_risk == "moderate":
                det_purifier_mode = "run_auto_normal"
                det_purifier_guidance = (
                    "Run air purifier in Auto or Medium mode to maintain continuous particulate filtration."
                )
            else:
                det_purifier_mode = "run_low_optional"
                det_purifier_guidance = (
                    "Run air purifier on Low / Sleep mode or as desired for background maintenance."
                )
        else:
            if det_risk in ("critical", "high") or is_outdoor_severe:
                det_purifier_mode = "strongly_recommended_to_acquire"
                det_purifier_guidance = (
                    "An air purifier with a genuine HEPA filter and activated carbon stage is strongly recommended "
                    "to safeguard indoor air when outdoor pollution is elevated or indoor sources are active."
                )
            else:
                det_purifier_mode = "optional"
                det_purifier_guidance = (
                    "An air purifier is optional given favorable ambient air quality, but beneficial if indoor sources arise."
                )

        # 4. Deterministic source mitigation controls
        det_source_controls: List[str] = []
        if has_combustion:
            det_source_controls.append(
                "Cover cookware with lids while cooking, switch to rear burners, and extinguish incense, candles, or tobacco products."
            )
        if has_chemical:
            det_source_controls.append(
                "Tightly seal containers of chemical cleaners and paints; avoid combining or spraying aerosol products."
            )
        if not det_source_controls:
            det_source_controls.append(
                "Minimize indoor particle generation by avoiding unvented combustion, candles, and aerosol fresheners."
            )
        det_source_controls.append(
            "Use damp microfiber cloths or wet mopping rather than dry sweeping to capture settled dust without resuspending it."
        )

        # 5. Deterministic summary
        det_summary = (
            f"Indoor air quality risk is qualitatively estimated as {det_risk.upper()} based on outdoor "
            f"atmospheric readings (US EPA AQI: {aqi or 'N/A'}, PM2.5: {pm2_5 or 'N/A'} μg/m³) "
            f"and user-reported room conditions ({request.room_type or 'general'}). "
            f"Window policy is authoritatively set to '{det_window_policy}'. "
            f"Purifier operation is set to '{det_purifier_mode}'."
        )

        # 6. Deterministic general tips
        det_general_tips = [
            "Maintain indoor relative humidity between 30% and 50% to prevent mold proliferation and dust mite growth.",
            "Regularly inspect and vacuum air purifier pre-filters to preserve HEPA filtration efficiency.",
            "Seal drafts around doors and windows with weatherstripping to restrict outdoor particulate entry during high-pollution events.",
            "AQI values represent the US EPA scale, which differs in breakpoints and methodology from Indian CPCB NAQI.",
        ]

        return (
            det_risk,
            det_window_policy,
            det_purifier_mode,
            det_vent_rec,
            det_vent_action,
            det_purifier_guidance,
            det_source_controls,
            det_summary,
            det_general_tips,
        )

    def _build_gemini_prompt(
        self,
        request: IndoorAdvisorRequest,
        outdoor_context: OutdoorAirContext,
        det_risk: str,
        det_window_policy: str,
        det_purifier_mode: str,
    ) -> str:
        """Construct Gemini prompt with mandatory deterministic safety constraints."""
        sources_str = ", ".join(request.active_indoor_sources) if request.active_indoor_sources else "None reported"

        return f"""
You are AirAware AI, an expert indoor environmental health and indoor air quality advisor.

Live Outdoor Atmospheric Telemetry (Coordinates: {request.latitude}, {request.longitude}):
- US EPA AQI: {outdoor_context.aqi_value if outdoor_context.aqi_value is not None else 'N/A'} (Note: This is US EPA scale, NOT Indian CPCB NAQI)
- PM2.5: {outdoor_context.pm2_5 if outdoor_context.pm2_5 is not None else 'N/A'} μg/m³
- PM10: {outdoor_context.pm10 if outdoor_context.pm10 is not None else 'N/A'} μg/m³
- Ozone: {outdoor_context.ozone if outdoor_context.ozone is not None else 'N/A'} μg/m³
- Nitrogen Dioxide: {outdoor_context.nitrogen_dioxide if outdoor_context.nitrogen_dioxide is not None else 'N/A'} μg/m³

User Room Context:
- Room Type: {request.room_type}
- Ventilation Setup: {request.ventilation_type}
- Air Purifier Present: {request.has_air_purifier}
- Active Indoor Sources: {sources_str}

NON-NEGOTIABLE SAFETY CONSTRAINTS:
The deterministic safety engine has already evaluated the inputs and locked the following mandatory decisions:
1. Estimated Indoor Risk: "{det_risk}" (low, moderate, high, or critical)
2. Window Policy: "{det_window_policy}" (keep_closed, use_exhaust_fan_targeted, open_for_fresh_air_optional, keep_closed_and_filter)
3. Air Purifier Mode: "{det_purifier_mode}" (run_high, run_auto_normal, run_low_optional, strongly_recommended_to_acquire, optional)

YOUR ROLE:
Provide clear, reassuring, and scientifically grounded explanatory text that strictly adheres to the locked decisions above.
You must NOT alter or contradict the window policy or purifier mode.

CAUTION ON MECHANICAL EXHAUST:
If outdoor air is elevated or unhealthy, do NOT recommend opening windows. If mechanical exhaust fans are used for active indoor sources (like cooking), warn that exhaust creates negative pressure that can draw outdoor particulates into the home through building cracks; prioritize stopping or reducing the indoor source directly.

OUTPUT FORMAT:
Output MUST be raw, valid JSON with NO Markdown fences or external commentary.
Required JSON schema:
{{
  "summary": "2-3 sentences explaining the qualitative indoor risk and key actions",
  "ventilation_recommendation": "Explanation matching the locked window policy: {det_window_policy}",
  "ventilation_priority_action": "Tactical immediate step matching the locked policy, incorporating negative pressure exhaust cautions if outdoor air is elevated",
  "purifier_guidance": "Operating instructions matching the locked mode: {det_purifier_mode}",
  "source_mitigation_controls": [
    "Actionable step 1 to control or eliminate active indoor sources",
    "Actionable step 2"
  ],
  "general_tips": [
    "General indoor health tip 1",
    "General indoor health tip 2"
  ]
}}
"""

    def _fuse_gemini_explanations(
        self,
        raw_text: str,
        outdoor_context: OutdoorAirContext,
        det_risk: str,
        det_window_policy: str,
        det_purifier_mode: str,
        det_vent_rec: str,
        det_vent_action: str,
        det_purifier_guidance: str,
        det_source_controls: List[str],
        det_summary: str,
        det_general_tips: List[str],
    ) -> IndoorAdvisorResponse:
        """Parse Gemini output and combine it with the UNCHANGED deterministic safety fields."""
        cleaned = raw_text.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE)
        cleaned = cleaned.strip()

        data = json.loads(cleaned)

        summary = str(data.get("summary") or det_summary)
        vent_rec = str(data.get("ventilation_recommendation") or det_vent_rec)
        vent_action = str(data.get("ventilation_priority_action") or det_vent_action)
        purifier_guidance = str(data.get("purifier_guidance") or det_purifier_guidance)

        raw_controls = data.get("source_mitigation_controls")
        if isinstance(raw_controls, list) and raw_controls:
            source_controls = [str(c) for c in raw_controls if c]
        else:
            source_controls = det_source_controls

        raw_tips = data.get("general_tips")
        if isinstance(raw_tips, list) and raw_tips:
            general_tips = [str(t) for t in raw_tips if t]
        else:
            general_tips = det_general_tips

        # Enforce deterministic engine as sole authority for risk, window_policy, and purifier mode
        return IndoorAdvisorResponse(
            outdoor_context=outdoor_context,
            estimated_indoor_risk=det_risk,  # DETERMINISTIC SOLE AUTHORITY
            summary=summary,
            ventilation=VentilationGuidance(
                window_policy=det_window_policy,  # DETERMINISTIC SOLE AUTHORITY
                recommendation=vent_rec,
                priority_action=vent_action,
            ),
            purifier=PurifierGuidance(
                recommended_mode=det_purifier_mode,  # DETERMINISTIC SOLE AUTHORITY
                guidance=purifier_guidance,
            ),
            source_mitigation=SourceMitigation(
                priority_controls=source_controls,
            ),
            general_tips=general_tips,
            ai_provider="Google Gemini",
            is_fallback=False,
        )

    def _build_deterministic_response(
        self,
        outdoor_context: OutdoorAirContext,
        det_risk: str,
        det_window_policy: str,
        det_purifier_mode: str,
        det_vent_rec: str,
        det_vent_action: str,
        det_purifier_guidance: str,
        det_source_controls: List[str],
        det_summary: str,
        det_general_tips: List[str],
    ) -> IndoorAdvisorResponse:
        """Construct full deterministic response when Gemini is offline or returns invalid output."""
        return IndoorAdvisorResponse(
            outdoor_context=outdoor_context,
            estimated_indoor_risk=det_risk,
            summary=det_summary,
            ventilation=VentilationGuidance(
                window_policy=det_window_policy,
                recommendation=det_vent_rec,
                priority_action=det_vent_action,
            ),
            purifier=PurifierGuidance(
                recommended_mode=det_purifier_mode,
                guidance=det_purifier_guidance,
            ),
            source_mitigation=SourceMitigation(
                priority_controls=det_source_controls,
            ),
            general_tips=det_general_tips,
            ai_provider="Deterministic IAQ Engine",
            is_fallback=True,
        )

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
            "Gemini indoor advisor generation failed, utilizing deterministic fallback: %s",
            " ".join(log_parts),
        )


indoor_advisor_service = IndoorAdvisorService()

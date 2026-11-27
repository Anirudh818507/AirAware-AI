
import asyncio
import json
import logging
import re
from typing import Any, List, Optional, Tuple

from google import genai
from pydantic import ValidationError

from backend.app.core.config import settings
from backend.app.models.sustainable_alternatives import (
    AlternativeOption,
    OutdoorAirContext,
    SustainableAlternativesRequest,
    SustainableAlternativesResponse,
)
from backend.app.services.air_quality_service import air_quality_service

logger = logging.getLogger(__name__)


class SustainableAlternativesService:
    """
    Service providing qualitative sustainable activity and travel alternatives.
    US EPA AQI serves as the sole authoritative exposure-classification metric.
    """

    _VALID_CATEGORIES = frozenset({
        "public_transit",
        "active_mobility",
        "carpool_shared",
        "micro_mobility_electric",
        "trip_consolidation",
        "digital_remote",
    })

    _VALID_EMISSION_TIERS = frozenset({
        "high_reduction",
        "moderate_reduction",
        "low_reduction",
    })

    def __init__(self, client: Optional[Any] = None) -> None:
        """
        Initialize service with an optional Gemini client for dependency injection.
        """
        self._client = client

    async def get_recommendations(
        self, request: SustainableAlternativesRequest
    ) -> SustainableAlternativesResponse:
        """
        Generates actionable, qualitative lower-emission alternatives tailored to
        travel distance and user context, constrained by outdoor US EPA AQI exposure safety.
        """
        # Step 1: Fetch live outdoor telemetry from Open-Meteo
        air_data = await air_quality_service.get_current_air_quality(
            latitude=request.latitude,
            longitude=request.longitude,
        )

        pollutants = air_data.pollutants
        indices = air_data.indices

        # Step 2: Establish data completeness rule
        # Required fields: us_aqi and pm2_5
        is_complete = bool(
            indices.us_aqi is not None
            and pollutants.pm2_5 is not None
        )

        outdoor_context = OutdoorAirContext(
            aqi_scale="US EPA AQI",
            aqi_value=indices.us_aqi,
            pm2_5=pollutants.pm2_5,
            pm10=pollutants.pm10,
            ozone=pollutants.ozone,
            nitrogen_dioxide=pollutants.nitrogen_dioxide,
            carbon_monoxide=pollutants.carbon_monoxide,
            sulphur_dioxide=pollutants.sulphur_dioxide,
            timestamp=air_data.timestamp,
            is_model_estimate=True,
            is_data_complete=is_complete,
        )

        # Step 3: Compute authoritative deterministic exposure parameters
        (
            det_overall_concern,
            det_rec_category,
            det_active_concern,
            det_enclosed_concern,
            det_alternatives,
            det_trip_summary,
            det_immediate_action,
        ) = self._compute_deterministic_safety(request, outdoor_context)

        # Step 4: Attempt Gemini generation for qualitative explanations
        try:
            client = self._client

            if client is None:
                if not settings.GEMINI_API_KEY:
                    raise ValueError("Gemini API key is not configured.")

                client = genai.Client(api_key=settings.GEMINI_API_KEY)

            prompt = self._build_gemini_prompt(
                request=request,
                outdoor_context=outdoor_context,
                det_overall_concern=det_overall_concern,
                det_rec_category=det_rec_category,
                det_active_concern=det_active_concern,
                det_enclosed_concern=det_enclosed_concern,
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

            # Step 5: Parse, validate, and bind deterministic safety fields
            return self._fuse_gemini_explanations(
                raw_text=raw_text,
                outdoor_context=outdoor_context,
                det_overall_concern=det_overall_concern,
                det_rec_category=det_rec_category,
                det_active_concern=det_active_concern,
                det_enclosed_concern=det_enclosed_concern,
                det_alternatives=det_alternatives,
                det_trip_summary=det_trip_summary,
                det_immediate_action=det_immediate_action,
            )

        except Exception as exc:
            # Step 6: Safely log failure without exposing credentials or sensitivities
            self._log_safe_exception(exc)

            # Step 7: Fall back to deterministic guidance
            return SustainableAlternativesResponse(
                outdoor_context=outdoor_context,
                trip_summary=det_trip_summary,
                overall_exposure_concern=det_overall_concern,
                recommended_mode_category=det_rec_category,
                alternatives=det_alternatives,
                immediate_eco_action=det_immediate_action,
                ai_provider="Deterministic Sustainability Engine",
                is_fallback=True,
            )

    def _compute_deterministic_safety(
        self,
        request: SustainableAlternativesRequest,
        outdoor: OutdoorAirContext,
    ) -> Tuple[str, str, str, str, List[AlternativeOption], str, str]:
        """
        Authoritative deterministic safety engine.
        Governed solely by US EPA AQI.
        Missing us_aqi or pm2_5 enforces incomplete data and caution_advised.
        """
        aqi = outdoor.aqi_value
        is_complete = outdoor.is_data_complete

        has_sensitivities = bool(
            request.health_sensitivities
            and request.health_sensitivities.strip()
        )

        distance = (
            request.distance_km
            if request.distance_km is not None
            else 5.0
        )

        current_mode = (request.current_mode or "solo_car").lower()

        # 1. Determine exposure concern and recommended category
        if not is_complete:
            det_overall_concern = "caution_advised"
            det_active_concern = "caution_advised"
            det_enclosed_concern = "caution_advised"
            det_rec_category = "shared_clean_mobility"

            data_note = (
                "Outdoor atmospheric telemetry is incomplete (missing key particulate or index readings). "
                "Active outdoor travel is evaluated with 'caution_advised' due to unverified ambient exposure risks."
            )

        else:
            data_note = (
                f"Ambient air quality is evaluated using Open-Meteo model estimates on the US EPA AQI scale "
                f"(current score: {aqi})."
            )

            if aqi <= 50:
                det_overall_concern = (
                    "caution_advised"
                    if has_sensitivities
                    else "lower_exposure_concern"
                )

                det_active_concern = (
                    "caution_advised"
                    if has_sensitivities
                    else "lower_exposure_concern"
                )

                det_enclosed_concern = "lower_exposure_concern"

                if distance <= 8.0:
                    det_rec_category = "active_green_travel"
                else:
                    det_rec_category = "enclosed_public_transit"

            elif 51 <= aqi <= 100:
                det_overall_concern = "caution_advised"
                det_active_concern = "caution_advised"
                det_enclosed_concern = "lower_exposure_concern"
                det_rec_category = "enclosed_public_transit"

            else:
                det_overall_concern = "avoid_outdoor_exertion"
                det_active_concern = "avoid_outdoor_exertion"
                det_enclosed_concern = "caution_advised"
                det_rec_category = "enclosed_public_transit"

        # 2. Build deterministic alternatives
        alternatives: List[AlternativeOption] = []

        if distance < 3.0:
            if det_active_concern == "lower_exposure_concern":
                alternatives.append(
                    AlternativeOption(
                        title="Active Walking or Micro-Mobility",
                        category="active_mobility",
                        emission_reduction_tier="high_reduction",
                        exposure_concern_level=det_active_concern,
                        suitability_reason=(
                            f"For short trips ({distance:.1f} km), walking or micro-mobility completely eliminates "
                            "tailpipe emissions under favorable ambient air quality."
                        ),
                        environmental_benefit=(
                            "Zero vehicle tailpipe emissions; reduces local neighborhood street congestion."
                        ),
                        practical_tradeoffs=(
                            "Requires physical exertion and weather-appropriate footwear; modest travel time increase."
                        ),
                    )
                )
            else:
                alternatives.append(
                    AlternativeOption(
                        title="Local Bus Transit or Neighborhood Shuttle",
                        category="public_transit",
                        emission_reduction_tier="high_reduction",
                        exposure_concern_level=det_enclosed_concern,
                        suitability_reason=(
                            "Provides an enclosed physical buffer against direct roadside exhaust and airborne particulates "
                            "during elevated pollution."
                        ),
                        environmental_benefit=(
                            "Combines passenger trips, lowering per-capita emissions compared to solo driving."
                        ),
                        practical_tradeoffs=(
                            "Subject to local transit stop proximity and scheduled arrival times."
                        ),
                    )
                )

            alternatives.append(
                AlternativeOption(
                    title="Consolidated Multi-Stop Errand Loop",
                    category="trip_consolidation",
                    emission_reduction_tier="moderate_reduction",
                    exposure_concern_level=det_enclosed_concern,
                    suitability_reason=(
                        "Combining multiple short errands into one linked trip avoids cold-engine vehicular emission spikes."
                    ),
                    environmental_benefit=(
                        "Reduces total vehicle cold-starts and overall kilometers traveled."
                    ),
                    practical_tradeoffs=(
                        "Requires pre-planning errands and combining shopping lists."
                    ),
                )
            )

            alternatives.append(
                AlternativeOption(
                    title="Carpooling or Shared Electric Ride",
                    category="carpool_shared",
                    emission_reduction_tier="moderate_reduction",
                    exposure_concern_level=det_enclosed_concern,
                    suitability_reason=(
                        "Sharing a vehicle ride splits trip emissions while keeping vehicle windows closed."
                    ),
                    environmental_benefit=(
                        "Removes solo personal vehicles from congested roadways."
                    ),
                    practical_tradeoffs=(
                        "Requires coordinating with fellow travelers; vehicle cabin filtration varies."
                    ),
                )
            )

        elif distance <= 12.0:
            alternatives.append(
                AlternativeOption(
                    title="Enclosed Electric Metro or City Bus Transit",
                    category="public_transit",
                    emission_reduction_tier="high_reduction",
                    exposure_concern_level=det_enclosed_concern,
                    suitability_reason=(
                        f"For a {distance:.1f} km trip, public transit provides a physical cabin barrier from roadside "
                        "tailpipes while substantially cutting urban emissions."
                    ),
                    environmental_benefit=(
                        "Substantially cuts per-passenger fossil fuel consumption and roadway idling emissions."
                    ),
                    practical_tradeoffs=(
                        "Walking to and from transit stops is required; vehicle cabin filtration varies and cannot be verified without sensors."
                    ),
                )
            )

            alternatives.append(
                AlternativeOption(
                    title="Carpooling with Internal Air Recirculation",
                    category="carpool_shared",
                    emission_reduction_tier="moderate_reduction",
                    exposure_concern_level=det_enclosed_concern,
                    suitability_reason=(
                        "Sharing a commute with colleagues or neighbors cuts vehicle trips; keeping windows closed reduces roadside particulate ingress."
                    ),
                    environmental_benefit=(
                        "Directly reduces peak traffic congestion and shared per-passenger emissions."
                    ),
                    practical_tradeoffs=(
                        "Requires alignment on departure schedules; set vehicle air conditioning to recirculation."
                    ),
                )
            )

            if det_active_concern == "lower_exposure_concern":
                alternatives.append(
                    AlternativeOption(
                        title="Commuter Cycling or E-Bike on Low-Traffic Corridors",
                        category="active_mobility",
                        emission_reduction_tier="high_reduction",
                        exposure_concern_level=det_active_concern,
                        suitability_reason=(
                            "E-bikes and cycling provide zero tailpipe emissions on medium trips during clean air periods."
                        ),
                        environmental_benefit=(
                            "Zero operational greenhouse gas or criteria air pollutant emissions."
                        ),
                        practical_tradeoffs=(
                            "Requires dedicated cycling infrastructure or greenway routing away from heavy truck corridors."
                        ),
                    )
                )
            else:
                alternatives.append(
                    AlternativeOption(
                        title="Off-Peak Travel Timing or Remote Substitution",
                        category="digital_remote",
                        emission_reduction_tier="high_reduction",
                        exposure_concern_level="lower_exposure_concern",
                        suitability_reason=(
                            "Shifting travel times outside peak traffic hours reduces idling exposure; remote options eliminate trip exposure entirely."
                        ),
                        environmental_benefit=(
                            "Avoids peak congestion gridlock and cold-idling emissions."
                        ),
                        practical_tradeoffs=(
                            "Depends on workplace flexibility or remote errand feasibility."
                        ),
                    )
                )

        else:
            alternatives.append(
                AlternativeOption(
                    title="Regional Commuter Rail or Express Bus Rapid Transit",
                    category="public_transit",
                    emission_reduction_tier="high_reduction",
                    exposure_concern_level=det_enclosed_concern,
                    suitability_reason=(
                        f"For long-distance travel ({distance:.1f} km), commuter rail offers the highest per-passenger emission reduction "
                        "and acts as an enclosed physical barrier from highway exhaust."
                    ),
                    environmental_benefit=(
                        "Eliminates extended solo highway driving emissions and regional greenhouse gas footprint."
                    ),
                    practical_tradeoffs=(
                        "Adheres to fixed timetables; station parking or first-and-last-mile transit required."
                    ),
                )
            )

            alternatives.append(
                AlternativeOption(
                    title="Organized Commuter Vanpool or High-Occupancy Carpool",
                    category="carpool_shared",
                    emission_reduction_tier="moderate_reduction",
                    exposure_concern_level=det_enclosed_concern,
                    suitability_reason=(
                        "Consolidating 3 to 5 commuters into one vehicle substantially reduces regional vehicle miles traveled."
                    ),
                    environmental_benefit=(
                        "Removes multiple solo fossil-fuel vehicles from arterial highways."
                    ),
                    practical_tradeoffs=(
                        "Fixed pickup points and departure times; depends on passenger cooperation."
                    ),
                )
            )

            alternatives.append(
                AlternativeOption(
                    title="Virtual Participation or Remote Substitution",
                    category="digital_remote",
                    emission_reduction_tier="high_reduction",
                    exposure_concern_level="lower_exposure_concern",
                    suitability_reason=(
                        "Substituting long physical trips with digital meetings or consolidated deliveries eliminates emissions and outdoor exposure completely."
                    ),
                    environmental_benefit=(
                        "Eliminates travel-related tailpipe emissions for this activity when physical presence is replaced digitally."
                    ),
                    practical_tradeoffs=(
                        "Applicable only when physical presence is not strictly required."
                    ),
                )
            )

        # 3. Deterministic summary and immediate eco action
        det_trip_summary = (
            f"Evaluation for planned {request.activity_type or 'commute'} "
            f"({distance:.1f} km via {current_mode}). "
            f"{data_note} Overall exposure concern is classified as "
            f"'{det_overall_concern}'. Primary recommended mode category is "
            f"'{det_rec_category}'."
        )

        if det_active_concern == "avoid_outdoor_exertion":
            det_immediate_action = (
                "Opt for enclosed public transit or carpooling with vehicle windows closed and ventilation set to recirculation. "
                "Avoid active cycling or walking along congested roads during high air pollution."
            )
        elif det_active_concern == "caution_advised":
            det_immediate_action = (
                "If walking or cycling, select secondary tree-lined roads away from heavy truck corridors; "
                "consider enclosed public transit if traveling during rush hour."
            )
        else:
            det_immediate_action = (
                "Take advantage of favorable ambient air quality by choosing active micro-mobility, walking, or electric transit "
                "to replace solo vehicular travel."
            )

        return (
            det_overall_concern,
            det_rec_category,
            det_active_concern,
            det_enclosed_concern,
            alternatives,
            det_trip_summary,
            det_immediate_action,
        )

    def _build_gemini_prompt(
        self,
        request: SustainableAlternativesRequest,
        outdoor_context: OutdoorAirContext,
        det_overall_concern: str,
        det_rec_category: str,
        det_active_concern: str,
        det_enclosed_concern: str,
    ) -> str:
        """Construct Gemini prompt with mandatory deterministic safety constraints."""

        aqi_str = (
            str(outdoor_context.aqi_value)
            if outdoor_context.aqi_value is not None
            else "Unavailable (Incomplete)"
        )

        dist_str = (
            f"{request.distance_km:.1f} km"
            if request.distance_km
            else "5.0 km"
        )

        context_str = request.user_context or "General commuter"

        return f"""
You are AirAware AI, an expert sustainable urban mobility and environmental health advisor.

Live Outdoor Atmospheric Telemetry (Open-Meteo spatial model estimate, US EPA AQI scale):
- US EPA AQI: {aqi_str} (Authoritative exposure classification metric; US EPA scale, NOT Indian CPCB NAQI)
- PM2.5: {outdoor_context.pm2_5 if outdoor_context.pm2_5 is not None else 'N/A'} μg/m³ (Informational)
- PM10: {outdoor_context.pm10 if outdoor_context.pm10 is not None else 'N/A'} μg/m³ (Informational)
- Ozone: {outdoor_context.ozone if outdoor_context.ozone is not None else 'N/A'} μg/m³ (Informational)
- Nitrogen Dioxide: {outdoor_context.nitrogen_dioxide if outdoor_context.nitrogen_dioxide is not None else 'N/A'} μg/m³ (Informational)
- Data Complete: {outdoor_context.is_data_complete}

User Trip Details:
- Activity Type: {request.activity_type or 'commute'}
- Current Planned Mode: {request.current_mode or 'solo_car'}
- Distance: {dist_str}
- Urgency: {request.urgency or 'normal'}
- User Context: {context_str}

NON-NEGOTIABLE SAFETY CONSTRAINTS:
The deterministic engine has already evaluated the inputs and locked the following authoritative parameters:
1. Overall Exposure Concern: "{det_overall_concern}"
2. Recommended Mode Category: "{det_rec_category}"
3. Active Outdoor Travel Concern: "{det_active_concern}"
4. Enclosed Transit Concern: "{det_enclosed_concern}"

MANDATORY GUIDELINES:
1. Environmental benefits must remain QUALITATIVE. Do NOT invent exact numbers, kg of CO2, dollar savings, or minutes.
2. Characterize enclosed transit as a physical barrier against roadside tailpipe exhaust; do NOT claim verified cabin air filtration.
3. Masks do not eliminate risk, do not filter gases like ozone or NO2, and never justify making an unsafe outdoor activity safe.
4. If data is incomplete, explain that active travel is assigned caution_advised due to unverified ambient exposure risks.

Output MUST be valid raw JSON with NO surrounding commentary.
JSON Schema:
{{
  "trip_summary": "2-3 sentences assessing the planned trip and ambient exposure",
  "immediate_eco_action": "Tactical lower-pollution advice for today's trip",
  "alternatives": [
    {{
      "title": "Name of alternative",
      "category": "public_transit | active_mobility | carpool_shared | micro_mobility_electric | trip_consolidation | digital_remote",
      "emission_reduction_tier": "high_reduction | moderate_reduction | low_reduction",
      "suitability_reason": "Realistic explanation matching user distance and context",
      "environmental_benefit": "Qualitative tailpipe/congestion reduction explanation",
      "practical_tradeoffs": "Realistic trade-offs"
    }}
  ]
}}
"""

    def _fuse_gemini_explanations(
        self,
        raw_text: str,
        outdoor_context: OutdoorAirContext,
        det_overall_concern: str,
        det_rec_category: str,
        det_active_concern: str,
        det_enclosed_concern: str,
        det_alternatives: List[AlternativeOption],
        det_trip_summary: str,
        det_immediate_action: str,
    ) -> SustainableAlternativesResponse:
        """
        Parse Gemini output and bind it with unchanged deterministic safety fields.
        Invalid categories or emission tiers trigger deterministic alternatives.
        """
        cleaned = raw_text.strip()
        cleaned = re.sub(r"^```(?:json)?\s*", "", cleaned, flags=re.MULTILINE)
        cleaned = re.sub(r"\s*```$", "", cleaned, flags=re.MULTILINE)
        cleaned = cleaned.strip()

        data = json.loads(cleaned)

        trip_summary = str(data.get("trip_summary") or det_trip_summary)
        immediate_action = str(
            data.get("immediate_eco_action") or det_immediate_action
        )

        raw_alts = data.get("alternatives")
        final_alternatives: List[AlternativeOption] = []

        if isinstance(raw_alts, list) and len(raw_alts) >= 2:
            for alt in raw_alts:
                raw_category = str(
                    alt.get("category", "")
                ).strip().lower()

                raw_tier = str(
                    alt.get("emission_reduction_tier", "")
                ).strip().lower()

                if raw_category not in self._VALID_CATEGORIES:
                    logger.warning(
                        "Gemini returned invalid alternative category %r; "
                        "reverting to deterministic alternatives.",
                        raw_category,
                    )
                    final_alternatives = det_alternatives
                    break

                if raw_tier not in self._VALID_EMISSION_TIERS:
                    logger.warning(
                        "Gemini returned invalid emission_reduction_tier %r; "
                        "reverting to deterministic alternatives.",
                        raw_tier,
                    )
                    final_alternatives = det_alternatives
                    break

                # Deterministic exposure classification remains authoritative
                if raw_category in (
                    "active_mobility",
                    "micro_mobility_electric",
                ):
                    exposure = det_active_concern
                elif raw_category in (
                    "digital_remote",
                    "trip_consolidation",
                ):
                    exposure = "lower_exposure_concern"
                else:
                    exposure = det_enclosed_concern

                final_alternatives.append(
                    AlternativeOption(
                        title=str(
                            alt.get("title", "Sustainable Alternative")
                        ),
                        category=raw_category,
                        emission_reduction_tier=raw_tier,
                        exposure_concern_level=exposure,
                        suitability_reason=str(
                            alt.get(
                                "suitability_reason",
                                "Realistic travel substitution.",
                            )
                        ),
                        environmental_benefit=str(
                            alt.get(
                                "environmental_benefit",
                                "Reduces urban tailpipe emissions.",
                            )
                        ),
                        practical_tradeoffs=str(
                            alt.get(
                                "practical_tradeoffs",
                                "Requires transit access and pre-planning.",
                            )
                        ),
                    )
                )

        # Deterministic alternatives if Gemini output is invalid or incomplete
        if not final_alternatives:
            final_alternatives = det_alternatives

        return SustainableAlternativesResponse(
            outdoor_context=outdoor_context,
            trip_summary=trip_summary,
            overall_exposure_concern=det_overall_concern,
            recommended_mode_category=det_rec_category,
            alternatives=final_alternatives,
            immediate_eco_action=immediate_action,
            ai_provider="Google Gemini",
            is_fallback=False,
        )

    def _log_safe_exception(self, exc: Exception) -> None:
        """
        Log diagnostic error information safely without exposing credentials,
        tokens, or health data.
        """
        exc_class = exc.__class__.__name__
        status_code = getattr(exc, "code", None)
        google_status = getattr(exc, "status", None)
        raw_message = getattr(exc, "message", None)

        if not raw_message and isinstance(
            exc,
            (ValueError, RuntimeError, json.JSONDecodeError, ValidationError),
        ):
            raw_message = str(exc)

        safe_message = None

        if raw_message and isinstance(raw_message, str):
            msg_lower = raw_message.lower()

            if not any(
                token in msg_lower
                for token in ("key=", "bearer ", "token", "auth", "secret")
            ):
                safe_message = raw_message.strip()[:200]

        log_parts = [exc_class]

        if status_code is not None:
            log_parts.append(f"[Code: {status_code}]")

        if google_status is not None:
            log_parts.append(f"[Status: {google_status}]")

        if safe_message:
            log_parts.append(f"- {safe_message}")

        logger.warning(
            "Gemini sustainable alternatives generation failed, "
            "utilizing deterministic fallback: %s",
            " ".join(log_parts),
        )


sustainable_alternatives_service = SustainableAlternativesService()

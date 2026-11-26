import hashlib
import os
import secrets
import sqlite3
from datetime import datetime, timezone
from typing import Dict, List, Optional

from fastapi import HTTPException, status

from backend.app.core.config import settings
from backend.app.models.impact_tracker import (
    CumulativeImpactResponse,
    FactorCatalogResponse,
    FactorMetadata,
    FactorProvenance,
    ImpactEquivalencies,
    ModeImpactSummary,
    ResetResponse,
    RevokeResponse,
    TrackerSessionResponse,
    TravelMode,
    TripDeleteResponse,
    TripLogRequest,
    TripLogResponse,
)

# Canonical factor catalog for all 10 modes.
# All values normalized to g CO2 / passenger-km (CO2-only operational boundary).
EMISSION_FACTORS: Dict[str, FactorMetadata] = {
    TravelMode.SOLO_CAR.value: FactorMetadata(
        mode=TravelMode.SOLO_CAR,
        co2_grams_per_pkm=136.0,
        provenance=FactorProvenance.ASSUMED,
        occupancy_basis=1.0,
        description=(
            "Solo passenger car in Indian urban driving conditions (derived from 126.0 g/km base + "
            "8% urban stop-and-go uplift; occupancy 1.0 implies g/vkm = g/pkm)."
        ),
    ),
    TravelMode.MOTORCYCLE_SCOOTER.value: FactorMetadata(
        mode=TravelMode.MOTORCYCLE_SCOOTER,
        co2_grams_per_pkm=39.6,
        provenance=FactorProvenance.SOURCE_UNVERIFIED,
        occupancy_basis=1.0,
        description=(
            "Two-wheeler motorcycle/scooter operational emissions based on India GHG Program (2015) "
            "Table 4 (4-stroke petrol 100-150cc)."
        ),
    ),
    TravelMode.RIDE_HAILING_CAB.value: FactorMetadata(
        mode=TravelMode.RIDE_HAILING_CAB,
        co2_grams_per_pkm=163.2,
        provenance=FactorProvenance.ASSUMED,
        occupancy_basis=1.0,
        description=(
            "Ride-hailing passenger car with estimated 20% deadheading multiplier applied to solo car "
            "baseline (136.0 * 1.20)."
        ),
    ),
    TravelMode.WALKING.value: FactorMetadata(
        mode=TravelMode.WALKING,
        co2_grams_per_pkm=0.0,
        provenance=FactorProvenance.MODELED_ZERO,
        occupancy_basis=1.0,
        description="Active travel with zero direct operational vehicle tailpipe emissions.",
    ),
    TravelMode.BICYCLE.value: FactorMetadata(
        mode=TravelMode.BICYCLE,
        co2_grams_per_pkm=0.0,
        provenance=FactorProvenance.MODELED_ZERO,
        occupancy_basis=1.0,
        description="Active travel with zero direct operational vehicle tailpipe emissions.",
    ),
    TravelMode.E_BIKE.value: FactorMetadata(
        mode=TravelMode.E_BIKE,
        co2_grams_per_pkm=12.1,
        provenance=FactorProvenance.ASSUMED,
        occupancy_basis=1.0,
        description=(
            "Electric two-wheeler/e-bike estimated at 17 Wh/km electricity consumption multiplied by "
            "CEA CO2 baseline database grid factor 714 g CO2/kWh."
        ),
    ),
    TravelMode.CITY_BUS.value: FactorMetadata(
        mode=TravelMode.CITY_BUS,
        co2_grams_per_pkm=15.2,
        provenance=FactorProvenance.SOURCE_UNVERIFIED,
        occupancy_basis=40.0,
        description=(
            "Urban transit bus based on India GHG Program (2015) Table 8 for standard diesel city bus "
            "under average load (~35-45 passengers)."
        ),
    ),
    TravelMode.METRO_RAIL.value: FactorMetadata(
        mode=TravelMode.METRO_RAIL,
        co2_grams_per_pkm=27.8,
        provenance=FactorProvenance.ASSUMED,
        occupancy_basis=1.0,
        description=(
            "Urban rapid transit metro rail based on 0.039 kWh/passenger-km traction electricity "
            "multiplied by CEA grid factor 714 g CO2/kWh."
        ),
    ),
    TravelMode.CARPOOL_2.value: FactorMetadata(
        mode=TravelMode.CARPOOL_2,
        co2_grams_per_pkm=68.0,
        provenance=FactorProvenance.ASSUMED,
        occupancy_basis=2.0,
        description="Carpool with 2 occupants sharing solo car emissions (136.0 / 2).",
    ),
    TravelMode.CARPOOL_3_PLUS.value: FactorMetadata(
        mode=TravelMode.CARPOOL_3_PLUS,
        co2_grams_per_pkm=38.9,
        provenance=FactorProvenance.ASSUMED,
        occupancy_basis=3.5,
        description=(
            "Carpool with 3 or more occupants sharing solo car emissions (136.0 / 3.5 assumed average occupancy)."
        ),
    ),
}


class ImpactTrackerService:
    """
    Manages anonymous tracker sessions, trip calculations, cumulative aggregation,
    and SQLite persistence.
    """

    def __init__(self, db_path: Optional[str] = None) -> None:
        self.db_path = db_path or settings.SQLITE_DB_PATH
        self._ensure_db()

    def _ensure_db(self) -> None:
        """
        Ensures the database directory exists and creates required schema tables.
        """
        if self.db_path != ":memory:":
            db_dir = os.path.dirname(os.path.abspath(self.db_path))
            if db_dir:
                os.makedirs(db_dir, exist_ok=True)

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS tracker_sessions (
                    token_hash TEXT PRIMARY KEY,
                    created_at TEXT NOT NULL,
                    is_revoked INTEGER NOT NULL DEFAULT 0,
                    revoked_at TEXT
                );
                """
            )
            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS impact_trips (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    token_hash TEXT NOT NULL,
                    activity_type TEXT NOT NULL,
                    baseline_mode TEXT NOT NULL,
                    chosen_mode TEXT NOT NULL,
                    distance_km REAL NOT NULL,
                    baseline_co2_grams REAL NOT NULL,
                    chosen_co2_grams REAL NOT NULL,
                    emissions_change_co2_grams REAL NOT NULL,
                    avoided_co2_grams REAL NOT NULL,
                    notes TEXT,
                    created_at TEXT NOT NULL,
                    FOREIGN KEY (token_hash) REFERENCES tracker_sessions(token_hash)
                );
                """
            )
            conn.commit()

    def get_connection(self) -> sqlite3.Connection:
        """
        Provides a SQLite connection configured with Row factory.
        """
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        return conn

    @staticmethod
    def hash_token(token: str) -> str:
        """
        Hashes a client bearer token using SHA-256 for secure server storage.
        """
        return hashlib.sha256(token.encode("utf-8")).hexdigest()

    def create_session(self) -> TrackerSessionResponse:
        """
        Generates a new cryptographically secure anonymous tracker token and records session.
        """
        raw_token = secrets.token_urlsafe(32)
        token_hash = self.hash_token(raw_token)
        now_iso = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO tracker_sessions (token_hash, created_at, is_revoked, revoked_at)
                VALUES (?, ?, 0, NULL);
                """,
                (token_hash, now_iso),
            )
            conn.commit()

        return TrackerSessionResponse(token=raw_token, created_at=now_iso)

    def validate_token(self, token: Optional[str]) -> str:
        """
        Validates token format and active status in the database.
        Returns the SHA-256 token hash if valid, otherwise raises 401 HTTPException.
        """
        if not token or not token.strip():
            raise HTTPException(
                status_code=status.HTTP_401_UNAUTHORIZED,
                detail="Tracker token is required. Initialize a session first via POST /api/v1/impact/session.",
            )

        token_hash = self.hash_token(token.strip())

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT is_revoked FROM tracker_sessions WHERE token_hash = ?;",
                (token_hash,),
            )
            row = cursor.fetchone()

            if not row:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Invalid or unrecognized tracker token.",
                )

            if row["is_revoked"] == 1:
                raise HTTPException(
                    status_code=status.HTTP_401_UNAUTHORIZED,
                    detail="Tracker token has been revoked.",
                )

        return token_hash

    def get_factor_catalog(self) -> FactorCatalogResponse:
        """
        Returns full factor catalog with metadata and provenance annotations.
        """
        return FactorCatalogResponse(factors=EMISSION_FACTORS)

    def log_trip(self, token_hash: str, request: TripLogRequest) -> TripLogResponse:
        """
        Calculates baseline, chosen emissions, signed emissions change, and non-negative avoided CO2.
        Saves the trip record associated with the token hash.
        """
        baseline_meta = EMISSION_FACTORS.get(request.baseline_mode.value)
        chosen_meta = EMISSION_FACTORS.get(request.chosen_mode.value)

        if not baseline_meta or not chosen_meta:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail="Unsupported travel mode requested.",
            )

        baseline_co2 = round(request.distance_km * baseline_meta.co2_grams_per_pkm, 2)
        chosen_co2 = round(request.distance_km * chosen_meta.co2_grams_per_pkm, 2)
        # Signed emissions convention: baseline - chosen (positive = saved, negative = increased)
        emissions_change = round(baseline_co2 - chosen_co2, 2)
        avoided_co2 = max(0.0, emissions_change)
        avoided_kg = round(avoided_co2 / 1000.0, 3)
        now_iso = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                INSERT INTO impact_trips (
                    token_hash, activity_type, baseline_mode, chosen_mode,
                    distance_km, baseline_co2_grams, chosen_co2_grams,
                    emissions_change_co2_grams, avoided_co2_grams, notes, created_at
                ) VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?);
                """,
                (
                    token_hash,
                    request.activity_type,
                    request.baseline_mode.value,
                    request.chosen_mode.value,
                    request.distance_km,
                    baseline_co2,
                    chosen_co2,
                    emissions_change,
                    avoided_co2,
                    request.notes,
                    now_iso,
                ),
            )
            trip_id = cursor.lastrowid
            conn.commit()

        return TripLogResponse(
            id=trip_id,
            activity_type=request.activity_type,
            baseline_mode=request.baseline_mode,
            chosen_mode=request.chosen_mode,
            distance_km=request.distance_km,
            baseline_co2_grams=baseline_co2,
            chosen_co2_grams=chosen_co2,
            emissions_change_co2_grams=emissions_change,
            avoided_co2_grams=avoided_co2,
            avoided_co2_kg=avoided_kg,
            notes=request.notes,
            created_at=now_iso,
        )

    def get_cumulative_impact(self, token_hash: str) -> CumulativeImpactResponse:
        """
        Computes cumulative totals, mode breakdowns, and urban car-km equivalencies.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT chosen_mode, distance_km, avoided_co2_grams
                FROM impact_trips
                WHERE token_hash = ?;
                """,
                (token_hash,),
            )
            rows = cursor.fetchall()

        if not rows:
            return CumulativeImpactResponse(
                total_trips=0,
                total_distance_km=0.0,
                total_avoided_co2_grams=0.0,
                total_avoided_co2_kg=0.0,
                equivalencies=ImpactEquivalencies(urban_car_km_avoided=0.0),
                mode_breakdown=[],
            )

        total_trips = len(rows)
        total_distance = round(sum(row["distance_km"] for row in rows), 2)
        total_avoided_grams = round(sum(row["avoided_co2_grams"] for row in rows), 2)
        total_avoided_kg = round(total_avoided_grams / 1000.0, 3)
        urban_car_km = round(total_avoided_grams / 136.0, 2)

        # Mode breakdown
        breakdown_dict: Dict[str, Dict[str, float]] = {}
        for row in rows:
            mode = row["chosen_mode"]
            if mode not in breakdown_dict:
                breakdown_dict[mode] = {"count": 0, "distance": 0.0, "avoided": 0.0}
            breakdown_dict[mode]["count"] += 1
            breakdown_dict[mode]["distance"] += row["distance_km"]
            breakdown_dict[mode]["avoided"] += row["avoided_co2_grams"]

        mode_breakdown = [
            ModeImpactSummary(
                chosen_mode=TravelMode(mode),
                trips_count=data["count"],
                distance_km=round(data["distance"], 2),
                avoided_co2_grams=round(data["avoided"], 2),
                avoided_co2_kg=round(data["avoided"] / 1000.0, 3),
            )
            for mode, data in sorted(breakdown_dict.items())
        ]

        return CumulativeImpactResponse(
            total_trips=total_trips,
            total_distance_km=total_distance,
            total_avoided_co2_grams=total_avoided_grams,
            total_avoided_co2_kg=total_avoided_kg,
            equivalencies=ImpactEquivalencies(urban_car_km_avoided=urban_car_km),
            mode_breakdown=mode_breakdown,
        )

    def get_trips(self, token_hash: str) -> List[TripLogResponse]:
        """
        Retrieves all logged trips for the session ordered chronologically descending.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                """
                SELECT id, activity_type, baseline_mode, chosen_mode,
                       distance_km, baseline_co2_grams, chosen_co2_grams,
                       emissions_change_co2_grams, avoided_co2_grams, notes, created_at
                FROM impact_trips
                WHERE token_hash = ?
                ORDER BY id DESC;
                """,
                (token_hash,),
            )
            rows = cursor.fetchall()

        return [
            TripLogResponse(
                id=row["id"],
                activity_type=row["activity_type"],
                baseline_mode=TravelMode(row["baseline_mode"]),
                chosen_mode=TravelMode(row["chosen_mode"]),
                distance_km=row["distance_km"],
                baseline_co2_grams=row["baseline_co2_grams"],
                chosen_co2_grams=row["chosen_co2_grams"],
                emissions_change_co2_grams=row["emissions_change_co2_grams"],
                avoided_co2_grams=row["avoided_co2_grams"],
                avoided_co2_kg=round(row["avoided_co2_grams"] / 1000.0, 3),
                notes=row["notes"],
                created_at=row["created_at"],
            )
            for row in rows
        ]

    def delete_trip(self, token_hash: str, trip_id: int) -> TripDeleteResponse:
        """
        Deletes a specific trip record if it belongs to the authenticated session.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT id FROM impact_trips WHERE id = ? AND token_hash = ?;",
                (trip_id, token_hash),
            )
            row = cursor.fetchone()

            if not row:
                raise HTTPException(
                    status_code=status.HTTP_404_NOT_FOUND,
                    detail="Trip record not found.",
                )

            cursor.execute(
                "DELETE FROM impact_trips WHERE id = ? AND token_hash = ?;",
                (trip_id, token_hash),
            )
            conn.commit()

        return TripDeleteResponse(trip_id=trip_id)

    def reset_history(self, token_hash: str) -> ResetResponse:
        """
        Deletes all trip records for the session while keeping the token active.
        """
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) as count FROM impact_trips WHERE token_hash = ?;",
                (token_hash,),
            )
            count = cursor.fetchone()["count"]

            cursor.execute(
                "DELETE FROM impact_trips WHERE token_hash = ?;",
                (token_hash,),
            )
            conn.commit()

        return ResetResponse(deleted_trips_count=count)

    def revoke_session(self, token_hash: str) -> RevokeResponse:
        """
        Permanently revokes the token and removes all associated trip records.
        """
        now_iso = datetime.now(timezone.utc).isoformat()

        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute(
                "SELECT COUNT(*) as count FROM impact_trips WHERE token_hash = ?;",
                (token_hash,),
            )
            count = cursor.fetchone()["count"]

            cursor.execute(
                "DELETE FROM impact_trips WHERE token_hash = ?;",
                (token_hash,),
            )
            cursor.execute(
                """
                UPDATE tracker_sessions
                SET is_revoked = 1, revoked_at = ?
                WHERE token_hash = ?;
                """,
                (now_iso, token_hash),
            )
            conn.commit()

        return RevokeResponse(revoked_at=now_iso, deleted_trips_count=count)


# Global singleton instance for application use
impact_tracker_service = ImpactTrackerService()

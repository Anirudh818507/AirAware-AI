import pytest
from fastapi.testclient import TestClient

from backend.app.models.impact_tracker import FactorProvenance, TravelMode
from backend.app.services.impact_tracker_service import impact_tracker_service


@pytest.fixture(autouse=True)
def setup_isolated_test_db(tmp_path, monkeypatch):
    """
    Ensures every test runs against a clean, isolated SQLite database file.
    """
    test_db = str(tmp_path / "test_airaware_tracker.db")
    monkeypatch.setattr(impact_tracker_service, "db_path", test_db)
    impact_tracker_service._ensure_db()
    yield


def test_factor_catalog_contains_all_10_modes(client: TestClient):
    """
    Verify GET /api/v1/impact/factors returns all 10 approved travel modes,
    accurate factors, correct provenance labels, and transparency disclaimers.
    """
    response = client.get("/api/v1/impact/factors")
    assert response.status_code == 200

    data = response.json()
    assert "factors" in data
    assert "disclaimer" in data
    assert "estimates" in data["disclaimer"].lower() or "operational" in data["disclaimer"].lower()

    factors = data["factors"]
    assert len(factors) == 10

    # 1. solo_car
    assert factors["solo_car"]["co2_grams_per_pkm"] == 136.0
    assert factors["solo_car"]["provenance"] == FactorProvenance.ASSUMED.value
    assert factors["solo_car"]["occupancy_basis"] == 1.0

    # 2. motorcycle_scooter
    assert factors["motorcycle_scooter"]["co2_grams_per_pkm"] == 39.6
    assert factors["motorcycle_scooter"]["provenance"] == FactorProvenance.SOURCE_UNVERIFIED.value
    assert factors["motorcycle_scooter"]["occupancy_basis"] == 1.0

    # 3. ride_hailing_cab
    assert factors["ride_hailing_cab"]["co2_grams_per_pkm"] == 163.2
    assert factors["ride_hailing_cab"]["provenance"] == FactorProvenance.ASSUMED.value
    assert factors["ride_hailing_cab"]["occupancy_basis"] == 1.0

    # 4. walking
    assert factors["walking"]["co2_grams_per_pkm"] == 0.0
    assert factors["walking"]["provenance"] == FactorProvenance.MODELED_ZERO.value
    assert factors["walking"]["occupancy_basis"] == 1.0

    # 5. bicycle
    assert factors["bicycle"]["co2_grams_per_pkm"] == 0.0
    assert factors["bicycle"]["provenance"] == FactorProvenance.MODELED_ZERO.value
    assert factors["bicycle"]["occupancy_basis"] == 1.0

    # 6. e_bike
    assert factors["e_bike"]["co2_grams_per_pkm"] == 12.1
    assert factors["e_bike"]["provenance"] == FactorProvenance.ASSUMED.value
    assert factors["e_bike"]["occupancy_basis"] == 1.0

    # 7. city_bus
    assert factors["city_bus"]["co2_grams_per_pkm"] == 15.2
    assert factors["city_bus"]["provenance"] == FactorProvenance.SOURCE_UNVERIFIED.value
    assert factors["city_bus"]["occupancy_basis"] == 40.0

    # 8. metro_rail
    assert factors["metro_rail"]["co2_grams_per_pkm"] == 27.8
    assert factors["metro_rail"]["provenance"] == FactorProvenance.ASSUMED.value
    assert factors["metro_rail"]["occupancy_basis"] == 1.0

    # 9. carpool_2
    assert factors["carpool_2"]["co2_grams_per_pkm"] == 68.0
    assert factors["carpool_2"]["provenance"] == FactorProvenance.ASSUMED.value
    assert factors["carpool_2"]["occupancy_basis"] == 2.0

    # 10. carpool_3_plus
    assert factors["carpool_3_plus"]["co2_grams_per_pkm"] == 38.9
    assert factors["carpool_3_plus"]["provenance"] == FactorProvenance.ASSUMED.value
    assert factors["carpool_3_plus"]["occupancy_basis"] == 3.5

    for mode_key, meta in factors.items():
        assert meta["unit"] == "g CO2/passenger-km"
        assert len(meta["description"]) > 10


def test_create_session(client: TestClient):
    """
    Verify POST /api/v1/impact/session generates a random token and returns creation metadata.
    """
    response = client.post("/api/v1/impact/session")
    assert response.status_code == 201

    data = response.json()
    assert "token" in data
    assert len(data["token"]) >= 32
    assert "created_at" in data
    assert "message" in data


def test_log_trip_solo_car_to_walking(client: TestClient):
    """
    Verify logging a trip from solo_car (136.0 g/pkm) to walking (0.0 g/pkm) for 10 km.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    payload = {
        "activity_type": "commute",
        "baseline_mode": TravelMode.SOLO_CAR.value,
        "chosen_mode": TravelMode.WALKING.value,
        "distance_km": 10.0,
        "notes": "Walked to work today",
    }
    response = client.post(
        "/api/v1/impact/log",
        json=payload,
        headers={"X-Tracker-Token": token},
    )
    assert response.status_code == 201

    trip = response.json()
    assert trip["id"] == 1
    assert trip["baseline_mode"] == TravelMode.SOLO_CAR.value
    assert trip["chosen_mode"] == TravelMode.WALKING.value
    assert trip["distance_km"] == 10.0
    assert trip["baseline_co2_grams"] == 1360.0
    assert trip["chosen_co2_grams"] == 0.0
    assert trip["emissions_change_co2_grams"] == 1360.0
    assert trip["avoided_co2_grams"] == 1360.0
    assert trip["avoided_co2_kg"] == 1.36
    assert trip["notes"] == "Walked to work today"
    assert "disclaimer" in trip


def test_log_trip_solo_car_to_metro(client: TestClient):
    """
    Verify logging a trip from solo_car (136.0 g/pkm) to metro_rail (27.8 g/pkm) for 15 km.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    payload = {
        "activity_type": "commute",
        "baseline_mode": TravelMode.SOLO_CAR.value,
        "chosen_mode": TravelMode.METRO_RAIL.value,
        "distance_km": 15.0,
    }
    response = client.post(
        "/api/v1/impact/log",
        json=payload,
        headers={"X-Tracker-Token": token},
    )
    assert response.status_code == 201

    trip = response.json()
    assert trip["baseline_co2_grams"] == 2040.0  # 15 * 136.0
    assert trip["chosen_co2_grams"] == 417.0  # 15 * 27.8
    assert trip["emissions_change_co2_grams"] == 1623.0  # 2040.0 - 417.0
    assert trip["avoided_co2_grams"] == 1623.0
    assert trip["avoided_co2_kg"] == 1.623


def test_log_trip_bus_to_solo_car_negative_emissions_change(client: TestClient):
    """
    Verify signed-emissions convention:
    emissions_change_co2_grams = baseline_co2_grams - chosen_co2_grams
    When choosing a higher-emitting mode (e.g. city_bus baseline -> solo_car chosen),
    emissions_change_co2_grams must be negative (-1208.0 g), and avoided_co2_grams must be 0.0.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    payload = {
        "activity_type": "errand",
        "baseline_mode": TravelMode.CITY_BUS.value,
        "chosen_mode": TravelMode.SOLO_CAR.value,
        "distance_km": 10.0,
    }
    response = client.post(
        "/api/v1/impact/log",
        json=payload,
        headers={"X-Tracker-Token": token},
    )
    assert response.status_code == 201

    trip = response.json()
    assert trip["baseline_co2_grams"] == 152.0  # 10 * 15.2
    assert trip["chosen_co2_grams"] == 1360.0  # 10 * 136.0
    assert trip["emissions_change_co2_grams"] == -1208.0  # 152.0 - 1360.0
    assert trip["avoided_co2_grams"] == 0.0  # max(0, -1208.0)
    assert trip["avoided_co2_kg"] == 0.0


def test_cumulative_summary_empty(client: TestClient):
    """
    Verify GET /api/v1/impact/summary on a fresh session returns zeroed metrics.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    response = client.get("/api/v1/impact/summary", headers={"X-Tracker-Token": token})
    assert response.status_code == 200

    summary = response.json()
    assert summary["total_trips"] == 0
    assert summary["total_distance_km"] == 0.0
    assert summary["total_avoided_co2_grams"] == 0.0
    assert summary["total_avoided_co2_kg"] == 0.0
    assert summary["equivalencies"]["urban_car_km_avoided"] == 0.0
    assert summary["mode_breakdown"] == []
    assert "disclaimer" in summary


def test_cumulative_summary_multiple_trips_and_equivalency(client: TestClient):
    """
    Verify aggregation across multiple trips, mode breakdowns, and car-km equivalency.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    # Trip 1: 10 km solo_car -> walking (avoided: 1360.0 g)
    client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.WALKING.value,
            "distance_km": 10.0,
        },
        headers={"X-Tracker-Token": token},
    )

    # Trip 2: 20 km solo_car -> city_bus (baseline: 2720.0, chosen: 304.0, avoided: 2416.0 g)
    client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.CITY_BUS.value,
            "distance_km": 20.0,
        },
        headers={"X-Tracker-Token": token},
    )

    response = client.get("/api/v1/impact/summary", headers={"X-Tracker-Token": token})
    assert response.status_code == 200

    summary = response.json()
    assert summary["total_trips"] == 2
    assert summary["total_distance_km"] == 30.0
    assert summary["total_avoided_co2_grams"] == 3776.0  # 1360.0 + 2416.0
    assert summary["total_avoided_co2_kg"] == 3.776
    # 3776.0 / 136.0 = 27.76
    assert summary["equivalencies"]["urban_car_km_avoided"] == 27.76
    assert "solo car" in summary["equivalencies"]["calculation_basis"].lower()

    breakdown = {item["chosen_mode"]: item for item in summary["mode_breakdown"]}
    assert TravelMode.WALKING.value in breakdown
    assert breakdown[TravelMode.WALKING.value]["trips_count"] == 1
    assert breakdown[TravelMode.WALKING.value]["distance_km"] == 10.0
    assert breakdown[TravelMode.WALKING.value]["avoided_co2_grams"] == 1360.0

    assert TravelMode.CITY_BUS.value in breakdown
    assert breakdown[TravelMode.CITY_BUS.value]["trips_count"] == 1
    assert breakdown[TravelMode.CITY_BUS.value]["distance_km"] == 20.0
    assert breakdown[TravelMode.CITY_BUS.value]["avoided_co2_grams"] == 2416.0


def test_list_trips(client: TestClient):
    """
    Verify GET /api/v1/impact/trips retrieves all logged trips for the session.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    for i in range(2):
        client.post(
            "/api/v1/impact/log",
            json={
                "activity_type": "commute",
                "baseline_mode": TravelMode.SOLO_CAR.value,
                "chosen_mode": TravelMode.BICYCLE.value,
                "distance_km": 5.0,
            },
            headers={"X-Tracker-Token": token},
        )

    response = client.get("/api/v1/impact/trips", headers={"X-Tracker-Token": token})
    assert response.status_code == 200
    trips = response.json()
    assert len(trips) == 2
    assert all(t["chosen_mode"] == TravelMode.BICYCLE.value for t in trips)


def test_delete_single_trip(client: TestClient):
    """
    Verify DELETE /api/v1/impact/trips/{trip_id} removes only the specified trip.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    trip = client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.WALKING.value,
            "distance_km": 4.0,
        },
        headers={"X-Tracker-Token": token},
    ).json()

    trip_id = trip["id"]

    del_res = client.delete(
        f"/api/v1/impact/trips/{trip_id}",
        headers={"X-Tracker-Token": token},
    )
    assert del_res.status_code == 200
    assert del_res.json()["trip_id"] == trip_id

    # Verify trips list is now empty
    trips_res = client.get("/api/v1/impact/trips", headers={"X-Tracker-Token": token})
    assert trips_res.json() == []


def test_delete_nonexistent_or_other_user_trip(client: TestClient):
    """
    Verify user data isolation: cannot delete another user's trip or a non-existent trip.
    """
    user_a = client.post("/api/v1/impact/session").json()["token"]
    user_b = client.post("/api/v1/impact/session").json()["token"]

    trip_a = client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.WALKING.value,
            "distance_km": 4.0,
        },
        headers={"X-Tracker-Token": user_a},
    ).json()

    # User B attempts to delete User A's trip -> 404
    cross_delete = client.delete(
        f"/api/v1/impact/trips/{trip_a['id']}",
        headers={"X-Tracker-Token": user_b},
    )
    assert cross_delete.status_code == 404

    # Non-existent trip -> 404
    not_found_del = client.delete(
        "/api/v1/impact/trips/99999",
        headers={"X-Tracker-Token": user_a},
    )
    assert not_found_del.status_code == 404


def test_user_data_isolation_summary_and_trips(client: TestClient):
    """
    Verify user data isolation: User B cannot see User A's trips or summary.
    """
    user_a = client.post("/api/v1/impact/session").json()["token"]
    user_b = client.post("/api/v1/impact/session").json()["token"]

    client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.WALKING.value,
            "distance_km": 10.0,
        },
        headers={"X-Tracker-Token": user_a},
    )

    # User B checks summary -> 0 trips
    summary_b = client.get(
        "/api/v1/impact/summary",
        headers={"X-Tracker-Token": user_b},
    ).json()
    assert summary_b["total_trips"] == 0
    assert summary_b["total_avoided_co2_grams"] == 0.0

    # User B checks trips -> empty list
    trips_b = client.get(
        "/api/v1/impact/trips",
        headers={"X-Tracker-Token": user_b},
    ).json()
    assert trips_b == []


def test_missing_or_invalid_token_returns_401(client: TestClient):
    """
    Verify 401 Unauthorized when token is missing or invalid.
    """
    # Missing token
    res_missing = client.get("/api/v1/impact/summary")
    assert res_missing.status_code == 401
    err_missing = res_missing.json()["error"]["message"].lower()
    assert "token is required" in err_missing

    # Invalid token
    res_invalid = client.get(
        "/api/v1/impact/summary",
        headers={"X-Tracker-Token": "invalid_fake_token_xyz"},
    )
    assert res_invalid.status_code == 401
    err_invalid = res_invalid.json()["error"]["message"].lower()
    assert "invalid" in err_invalid


def test_reset_history_keeps_token_active(client: TestClient):
    """
    Verify DELETE /api/v1/impact/reset clears trips but keeps token active for future use.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    # Log 2 trips
    for _ in range(2):
        client.post(
            "/api/v1/impact/log",
            json={
                "activity_type": "commute",
                "baseline_mode": TravelMode.SOLO_CAR.value,
                "chosen_mode": TravelMode.WALKING.value,
                "distance_km": 5.0,
            },
            headers={"X-Tracker-Token": token},
        )

    # Reset
    reset_res = client.delete("/api/v1/impact/reset", headers={"X-Tracker-Token": token})
    assert reset_res.status_code == 200
    assert reset_res.json()["deleted_trips_count"] == 2
    assert "active" in reset_res.json()["message"].lower()

    # Verify summary is now empty
    summary = client.get("/api/v1/impact/summary", headers={"X-Tracker-Token": token}).json()
    assert summary["total_trips"] == 0

    # Log another trip with the same token -> must succeed
    new_trip = client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.WALKING.value,
            "distance_km": 3.0,
        },
        headers={"X-Tracker-Token": token},
    )
    assert new_trip.status_code == 201


def test_revoke_token_invalidates_future_use(client: TestClient):
    """
    Verify POST /api/v1/impact/revoke revokes token and rejects subsequent calls with 401.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.WALKING.value,
            "distance_km": 5.0,
        },
        headers={"X-Tracker-Token": token},
    )

    # Revoke
    revoke_res = client.post("/api/v1/impact/revoke", headers={"X-Tracker-Token": token})
    assert revoke_res.status_code == 200
    assert revoke_res.json()["deleted_trips_count"] == 1
    assert "revoked" in revoke_res.json()["message"].lower()

    # Subsequent call with the revoked token must return 401
    future_call = client.get("/api/v1/impact/summary", headers={"X-Tracker-Token": token})
    assert future_call.status_code == 401
    err_revoked = future_call.json()["error"]["message"].lower()
    assert "revoked" in err_revoked


def test_validation_invalid_travel_mode(client: TestClient):
    """
    Verify 422 Unprocessable Entity when passing an unsupported travel mode.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    payload = {
        "activity_type": "commute",
        "baseline_mode": "rocket_ship",
        "chosen_mode": TravelMode.WALKING.value,
        "distance_km": 10.0,
    }
    response = client.post(
        "/api/v1/impact/log",
        json=payload,
        headers={"X-Tracker-Token": token},
    )
    assert response.status_code == 422


def test_validation_invalid_distance(client: TestClient):
    """
    Verify 422 Unprocessable Entity for negative, zero, or excessive distances.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    for invalid_dist in [0.0, -5.0, 1500.0]:
        response = client.post(
            "/api/v1/impact/log",
            json={
                "activity_type": "commute",
                "baseline_mode": TravelMode.SOLO_CAR.value,
                "chosen_mode": TravelMode.WALKING.value,
                "distance_km": invalid_dist,
            },
            headers={"X-Tracker-Token": token},
        )
        assert response.status_code == 422


def test_carpool_modes_calculations(client: TestClient):
    """
    Verify carpool_2 (68.0 g/pkm) and carpool_3_plus (38.9 g/pkm) emission calculations.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    # Carpool 2: 10 km
    res2 = client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.CARPOOL_2.value,
            "distance_km": 10.0,
        },
        headers={"X-Tracker-Token": token},
    ).json()
    assert res2["baseline_co2_grams"] == 1360.0
    assert res2["chosen_co2_grams"] == 680.0  # 10 * 68.0
    assert res2["avoided_co2_grams"] == 680.0

    # Carpool 3+: 10 km
    res3 = client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.SOLO_CAR.value,
            "chosen_mode": TravelMode.CARPOOL_3_PLUS.value,
            "distance_km": 10.0,
        },
        headers={"X-Tracker-Token": token},
    ).json()
    assert res3["baseline_co2_grams"] == 1360.0
    assert res3["chosen_co2_grams"] == 389.0  # 10 * 38.9
    assert res3["avoided_co2_grams"] == 971.0  # 1360.0 - 389.0


def test_ride_hailing_and_e_bike_calculations(client: TestClient):
    """
    Verify ride_hailing_cab (163.2 g/pkm) and e_bike (12.1 g/pkm) calculations.
    """
    session = client.post("/api/v1/impact/session").json()
    token = session["token"]

    # Ride hailing baseline (163.2) to e-bike (12.1) for 10 km
    res = client.post(
        "/api/v1/impact/log",
        json={
            "activity_type": "commute",
            "baseline_mode": TravelMode.RIDE_HAILING_CAB.value,
            "chosen_mode": TravelMode.E_BIKE.value,
            "distance_km": 10.0,
        },
        headers={"X-Tracker-Token": token},
    ).json()
    assert res["baseline_co2_grams"] == 1632.0  # 10 * 163.2
    assert res["chosen_co2_grams"] == 121.0  # 10 * 12.1
    assert res["emissions_change_co2_grams"] == 1511.0  # 1632.0 - 121.0
    assert res["avoided_co2_grams"] == 1511.0

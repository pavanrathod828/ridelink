"""API smoke tests with FastAPI's TestClient (one or more per endpoint)."""

import pytest
from fastapi.testclient import TestClient

from app.main import app


@pytest.fixture(scope="module")
def client():
    with TestClient(app) as c:
        yield c


def test_list_scenarios(client):
    r = client.get("/scenarios")
    assert r.status_code == 200
    assert {"tiny", "normal", "scarce", "clustered", "spread", "greedy_trap"} <= set(r.json())


def test_get_scenario_and_404(client):
    r = client.get("/scenarios/tiny")
    assert r.status_code == 200
    sc = r.json()
    assert len(sc["drivers"]) == 3 and len(sc["riders"]) == 5
    assert client.get("/scenarios/does_not_exist").status_code == 404


def test_generate_scenario_is_deterministic(client):
    body = {"nDrivers": 4, "nRiders": 6, "seed": 9, "layout": "clustered"}
    a, b = client.post("/scenarios", json=body).json(), client.post("/scenarios", json=body).json()
    assert a == b and len(a["drivers"]) == 4 and len(a["riders"]) == 6


def test_post_full_scenario_is_validated(client):
    sc = client.get("/scenarios/tiny").json()
    assert client.post("/scenarios", json=sc).status_code == 200
    sc["drivers"][0]["seats"] = 9  # more than 4 seats is not allowed
    assert client.post("/scenarios", json=sc).status_code == 422


@pytest.mark.parametrize("alg", ["greedy", "flow", "stable"])
def test_match_by_name(client, alg):
    r = client.post("/match", json={"scenarioName": "tiny", "algorithm": alg})
    assert r.status_code == 200
    res = r.json()
    assert res["algorithm"] == alg
    assert {"assignments", "routes", "unmatched", "metrics", "costSharing", "blockingPairs"} <= res.keys()
    for u in res["unmatched"]:
        assert u["reason"] in {"no_compatible_driver", "seats_taken", "dropped_by_route_check"}
    for route in res["routes"]:
        assert len(route["polyline"]) >= 2


def test_match_with_inline_scenario_rush_hour_and_closures(client):
    sc = client.get("/scenarios/tiny").json()
    closure = client.get("/closures").json()[0]["edges"]
    r = client.post("/match", json={"scenario": sc, "algorithm": "flow", "rushHour": True,
                                    "closedRoads": closure, "maxDetourOverride": 15})
    assert r.status_code == 200
    assert len(r.json()["closedRoadCoords"]) == len(closure)


def test_match_needs_a_scenario(client):
    assert client.post("/match", json={"algorithm": "flow"}).status_code == 422
    assert client.post("/match", json={"scenarioName": "nope"}).status_code == 404
    assert client.post("/match", json={"scenarioName": "tiny", "algorithm": "magic"}).status_code == 422


def test_compare(client):
    r = client.post("/compare", json={"scenarioName": "greedy_trap"})
    assert r.status_code == 200
    res = r.json()
    assert set(res) == {"greedy", "flow", "stable"}
    assert res["flow"]["metrics"]["ridersMatched"] > res["greedy"]["metrics"]["ridersMatched"]


def test_graph_stats(client):
    r = client.get("/graph/stats", params={"scenario": "scarce"})
    assert r.status_code == 200
    g = r.json()
    assert g["stats"]["pairs"] == len(g["edges"])
    assert len(g["nodes"]) == 10 + 60
    assert g["constricted"]["found"]
    assert g["constricted"]["seats"] < g["constricted"]["size"]
    sc = client.get("/scenarios/tiny").json()
    assert client.post("/graph/stats", json={"scenario": sc}).status_code == 200


def test_closures(client):
    presets = client.get("/closures").json()
    assert len(presets) == 3
    for p in presets:
        assert p["name"] and p["edges"] and len(p["coords"]) == len(p["edges"])


def test_nearest_edge(client):
    r = client.get("/edge/nearest", params={"lat": 33.7800, "lon": -118.1235})  # on Bellflower Blvd
    assert r.status_code == 200
    e = r.json()
    assert {"u", "v", "name", "coords", "hasReverse"} <= e.keys()
    assert e["distanceM"] < 100


def test_health(client):
    assert client.get("/health").json()["ok"] is True

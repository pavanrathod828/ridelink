"""Stage 2 (B), stage 4 (routing repair), constricted sets, cost sharing, data and road graph."""

import json

import pytest

from app.compatibility import build_compatibility_graph
from app.constricted import find_constricted_set
from app.cost_sharing import share_costs
from app.graph_loader import apply_conditions, get_road_graph
from app.models import hhmm_to_s
from app.pipeline import compare, load_scenario, prepare
from app.routing import plan_routes
from app.scenario_gen import generate
from app.shortest_path import TravelTimes
from tests.helpers import bipartite, driver, rider, road


# ------------------------------------------------------------- B respects both rules
def test_every_b_edge_satisfies_detour_and_arrival_rules():
    prep = prepare(load_scenario("normal"))
    sc, tt = prep.scenario, prep.tt
    drivers = {d.id: d for d in sc.drivers}
    riders = {r.id: r for r in sc.riders}
    for d_id in drivers:
        d = drivers[d_id]
        for r_id in riders:
            r = riders[r_id]
            dh, rp = prep.node_of[d_id], prep.node_of[r_id]
            detour = tt.t(dh, rp) + tt.to_campus(rp) - tt.to_campus(dh)
            arrival = hhmm_to_s(d.departAfter) + tt.t(dh, rp) + tt.to_campus(rp)
            ok = detour <= d.maxDetourMin * 60 + 1e-6 and arrival <= min(hhmm_to_s(d.arriveBy), hhmm_to_s(r.arriveBy)) + 1e-6
            assert prep.B.has_edge(d_id, r_id) == ok


# ------------------------------------------------------------- route repair
def test_route_repair_drops_a_rider_when_the_full_trip_is_too_long():
    # H = driver home, C = campus, A and B = rider pickups (seconds):
    #   H->C 600 (solo)
    #   H->A 300, A->C 600  -> detour(A) = 300 + 600 - 600 = 300 s = 5 min   OK alone
    #   H->B 300, B->C 600  -> detour(B) = 5 min                              OK alone
    #   A<->B 400           -> H-A-B-C = 300 + 400 + 600 = 1300 s, detour 700 s = 11.7 min > 10
    G = road({("H", "C"): 600, ("H", "A"): 300, ("A", "C"): 600, ("H", "B"): 300,
              ("B", "C"): 600, ("A", "B"): 400, ("B", "A"): 400})
    node_of = {"D1": "H", "RA": "A", "RB": "B"}
    tt = TravelTimes(G, node_of.values(), "C")
    d = driver("D1", seats=2, max_detour=10)
    ra, rb = rider("RA"), rider("RB")
    assert tt.detour("H", "A") == pytest.approx(300) and tt.detour("H", "B") == pytest.approx(300)

    final, plans, dropped = plan_routes({"D1": ["RA", "RB"]}, [d], [ra, rb], node_of, tt, "C")
    assert len(dropped) == 1
    assert len(final["D1"]) == 1
    order, time_s = plans["D1"]
    assert time_s - 600 <= 600  # the repaired route is within 10 minutes of detour


def test_route_check_also_enforces_arrival_deadline():
    G = road({("H", "C"): 600, ("H", "A"): 300, ("A", "C"): 600})
    node_of = {"D1": "H", "RA": "A"}
    tt = TravelTimes(G, node_of.values(), "C")
    d = driver("D1", seats=1, depart="08:00", arrive="09:00", max_detour=10)
    late = rider("RA", arrive="08:10")  # route takes 15 min -> arrives 08:15, too late
    final, _, dropped = plan_routes({"D1": ["RA"]}, [d], [late], node_of, tt, "C")
    assert final["D1"] == [] and dropped == ["RA"]


def test_best_pickup_order_is_fastest():
    G = road({("H", "A"): 100, ("A", "B"): 100, ("B", "C"): 100,
              ("H", "B"): 100, ("B", "A"): 500, ("A", "C"): 500, ("H", "C"): 250})
    node_of = {"D1": "H", "RA": "A", "RB": "B"}
    tt = TravelTimes(G, node_of.values(), "C")
    _, plans, _ = plan_routes({"D1": ["RA", "RB"]}, [driver("D1", seats=2, max_detour=60)],
                              [rider("RA"), rider("RB")], node_of, tt, "C")
    assert plans["D1"][0] == ["RA", "RB"]  # H-A-B-C = 300 beats H-B-A-C = 1100


# ------------------------------------------------------------- constricted sets
def test_constricted_set_on_hand_graph():
    # R1, R2, R3 all only compatible with D1 (2 seats): S = {R1,R2,R3}, seats(N(S)) = 2 < 3
    ds = [driver("D1", seats=2), driver("D2", seats=4)]
    rs = [rider("R1"), rider("R2"), rider("R3"), rider("R4")]
    B = bipartite(ds, rs, {("D1", "R1"): (1, "08:00"), ("D1", "R2"): (1, "08:00"),
                           ("D1", "R3"): (1, "08:00"), ("D2", "R4"): (1, "08:00")})
    cs = find_constricted_set(B, ds)
    assert cs["found"]
    assert cs["riders"] == ["R1", "R2", "R3"] and cs["drivers"] == ["D1"]
    assert cs["seats"] < cs["size"]


@pytest.mark.parametrize("name", ["tiny", "normal", "scarce", "clustered", "spread", "greedy_trap"])
def test_constricted_set_satisfies_halls_violation_whenever_returned(name):
    prep = prepare(load_scenario(name))
    cs = find_constricted_set(prep.B, prep.scenario.drivers)
    if cs["found"]:
        seats = {d.id: d.seats for d in prep.scenario.drivers}
        N_S = {d for r in cs["riders"] for d in prep.B.neighbors(r)}
        assert set(cs["drivers"]) == N_S
        assert sum(seats[d] for d in N_S) < len(cs["riders"])
    else:
        assert cs["maxFlow"] == cs["activeRiders"]


def test_scarce_has_a_constricted_set():
    prep = prepare(load_scenario("scarce"))
    assert find_constricted_set(prep.B, prep.scenario.drivers)["found"]


# ------------------------------------------------------------- cost sharing
def test_cost_sharing_adds_up_and_riders_save():
    rows = share_costs("D1", ["R1", "R2"], route_miles=10, solo_miles={"D1": 6, "R1": 5, "R2": 4}, rate=0.18)
    assert sum(r["paysUsd"] for r in rows) == pytest.approx(1.80, abs=0.011)
    r1 = next(r for r in rows if r["personId"] == "R1")
    assert r1["paysUsd"] == pytest.approx(1.80 * 5 / 15, abs=0.006)
    assert all(r["savesMoney"] for r in rows)


def test_pipeline_cost_rows_cover_every_matched_person():
    res = compare(load_scenario("normal"))["flow"]
    riders_in_rows = {r.personId for r in res.costSharing if r.role == "rider"}
    matched = {r for rs in res.assignments.values() for r in rs}
    assert riders_in_rows == matched


# ------------------------------------------------------------- data + road graph
def test_road_graph_is_strongly_connected_and_directed():
    import networkx as nx

    G = get_road_graph()
    assert G.is_directed()
    assert nx.is_strongly_connected(G)
    assert any(not G.has_edge(v, u) for u, v in G.edges)  # there are one-way streets


def test_conditions_never_modify_the_shared_graph():
    G = get_road_graph()
    u, v = next(iter(G.edges))
    before = G[u][v]["travel_time"]
    H = apply_conditions(G, rush_hour=True, closed_roads=[[u, v]])
    assert not H.has_edge(u, v)
    assert G.has_edge(u, v) and G[u][v]["travel_time"] == before
    w, x = next(e for e in H.edges)
    assert H[w][x]["travel_time"] == pytest.approx(G[w][x]["travel_time"] * 1.5)


def test_rush_hour_never_adds_compatible_pairs():
    sc = load_scenario("normal")
    normal, rush = prepare(sc), prepare(sc, rush_hour=True)
    assert set(rush.B.edges) <= set(normal.B.edges)


def test_generator_is_deterministic_and_seed_matters():
    G = get_road_graph()
    a = generate(G, 10, 20, seed=5, layout="spread")
    b = generate(G, 10, 20, seed=5, layout="spread")
    c = generate(G, 10, 20, seed=6, layout="spread")
    assert json.dumps(a) == json.dumps(b)
    assert json.dumps(a) != json.dumps(c)


def test_committed_scenarios_match_the_generator():
    """data/scenarios/normal.json really is (30, 60, seed 427, spread)."""
    G = get_road_graph()
    assert generate(G, 30, 60, 427, "spread", "normal") == json.loads(
        (load_scenario.__globals__["SCENARIO_DIR"] / "normal.json").read_text()
    )


def test_closing_one_road_at_campus_never_cuts_campus_off():
    """Campus snaps to a two-way intersection, so no single closed segment isolates it."""
    import networkx as nx

    from app.graph_loader import campus_node
    from app.models import CAMPUS_LATLON

    G = get_road_graph()
    campus = campus_node(G, CAMPUS_LATLON)
    assert G.in_degree(campus) >= 2 and G.out_degree(campus) >= 2
    for u, v in list(G.in_edges(campus)) + list(G.out_edges(campus)):
        H = apply_conditions(G, closed_roads=[[u, v]])
        assert len(nx.ancestors(H, campus)) > 0.9 * G.number_of_nodes()

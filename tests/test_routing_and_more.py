"""Stage 2 (B), stage 4 (routing repair), constricted sets, cost sharing, data and road graph."""

import json

import pytest

from app.compatibility import build_compatibility_graph
from app.constricted import find_constricted_set
from app.cost_sharing import share_costs
from app.graph_loader import apply_conditions, get_road_graph
from app.models import hhmm_to_s
from app.pipeline import compare, load_scenario, prepare
from app.matchers import greedy, min_cost_flow, stable
from app.routing import best_order, match_with_repair, plan_routes
from app.scenario_gen import generate
from app.shortest_path import TravelTimes
from tests.helpers import bipartite, driver, rider, road

ALL_MATCHERS = {"greedy": greedy.match, "flow": min_cost_flow.match, "stable": stable.match}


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
# Hand-made road graph (seconds). H = D1's home, K = D2's home, C = campus, A and B = pickups.
#   H->C 600 (D1 solo)   H->A 300, A->C 600 -> detour(D1, A) = 300 s = 5 min   OK alone
#                        H->B 300, B->C 600 -> detour(D1, B) = 5 min            OK alone
#   A<->B 400            H-A-B-C = 1300 s  -> detour 700 s = 11.7 min > 10: D1 cannot take both
#   K->C 600, K->A 300   detour(D2, A) = 5 min; D2 can only reach B through A (11.7 min): no edge
REPAIR_ROADS = {("H", "C"): 600, ("H", "A"): 300, ("A", "C"): 600, ("H", "B"): 300, ("B", "C"): 600,
                ("A", "B"): 400, ("B", "A"): 400, ("K", "C"): 600, ("K", "A"): 300}


def repair_setup(with_d2=True):
    G = road(REPAIR_ROADS)
    node_of = {"D1": "H", "D2": "K", "RA": "A", "RB": "B"}
    tt = TravelTimes(G, node_of.values(), "C")
    drivers = [driver("D1", seats=2, depart="07:00")] + ([driver("D2", seats=1, depart="07:10")] if with_d2 else [])
    riders = [rider("RA"), rider("RB")]
    B = build_compatibility_graph(drivers, riders, node_of, tt)
    return B, drivers, riders, node_of, tt


def test_repair_setup_is_pairwise_feasible_but_jointly_not():
    B, *_ = repair_setup()
    assert set(map(frozenset, B.edges)) == {frozenset(e) for e in [("D1", "RA"), ("D1", "RB"), ("D2", "RA")]}


def test_greedy_repair_removes_one_edge_and_rematches():
    B, drivers, riders, node_of, tt = repair_setup()
    rep = match_with_repair(greedy.match, B, drivers, riders, node_of, tt, "C")
    # Round 1: greedy gives D1 both riders (all detours tie at 5 min; ids break ties) -> D1's trip is too long.
    assert rep.first_matching == {"D1": ["RA", "RB"], "D2": []}
    # Removing either rider saves 400 s; the tie goes to RA, so edge (D1, RA) is deleted from B.
    assert rep.removed_edges == [["D1", "RA"]] and rep.iterations == 1
    # Round 2 on the reduced B: RA rides with D2 instead. Nobody loses a ride.
    assert rep.matching == {"D1": ["RB"], "D2": ["RA"]}
    assert not rep.B.has_edge("D1", "RA") and B.has_edge("D1", "RA")  # the caller's B is untouched


@pytest.mark.parametrize("alg", ["greedy", "flow", "stable"])
def test_every_matcher_ends_with_feasible_routes(alg):
    B, drivers, riders, node_of, tt = repair_setup()
    rep = match_with_repair(ALL_MATCHERS[alg], B, drivers, riders, node_of, tt, "C")
    assert sum(len(v) for v in rep.matching.values()) == 2
    _, broken = plan_routes(rep.matching, drivers, {r.id: r for r in riders}, node_of, tt, "C")
    assert broken == []


def test_repair_leaves_a_rider_with_no_feasible_route():
    # Only D1: after (D1, RA) is removed, RA has no edge left and ends unmatched.
    B, drivers, riders, node_of, tt = repair_setup(with_d2=False)
    rep = match_with_repair(greedy.match, B, drivers, riders, node_of, tt, "C")
    assert rep.matching == {"D1": ["RB"]} and rep.removed_edges == [["D1", "RA"]]
    assert rep.B.degree("RA") == 0


def test_repair_enforces_arrival_deadline_of_the_whole_trip():
    # The detour limit is generous (60 min), so only the deadline can fail. D1 leaves at 08:00 and
    # RB must arrive by 08:20: RB alone takes 900 s -> 08:15 (OK), but picking up both riders
    # takes 1300 s -> 08:21:40 (too late for RB).
    G = road(REPAIR_ROADS)
    node_of = {"D1": "H", "RA": "A", "RB": "B"}
    tt = TravelTimes(G, node_of.values(), "C")
    drivers = [driver("D1", seats=2, depart="08:00", arrive="09:00", max_detour=60)]
    riders = [rider("RA"), rider("RB", arrive="08:20")]
    B = build_compatibility_graph(drivers, riders, node_of, tt)
    assert B.number_of_edges() == 2  # both pairs fine on their own
    rep = match_with_repair(greedy.match, B, drivers, riders, node_of, tt, "C")
    assert len(rep.removed_edges) == 1 and len(rep.matching["D1"]) == 1


def test_best_pickup_order_is_fastest():
    G = road({("H", "A"): 100, ("A", "B"): 100, ("B", "C"): 100,
              ("H", "B"): 100, ("B", "A"): 500, ("A", "C"): 500, ("H", "C"): 250})
    node_of = {"D1": "H", "RA": "A", "RB": "B"}
    tt = TravelTimes(G, node_of.values(), "C")
    assert best_order(tt, "H", ["RB", "RA"], node_of, "C") == (["RA", "RB"], 300)  # H-A-B-C beats H-B-A-C


@pytest.mark.parametrize("name", ["tiny", "normal", "scarce", "clustered", "spread", "greedy_trap"])
def test_final_routes_all_feasible_and_reasons_consistent(name):
    sc = load_scenario(name)
    prep = prepare(sc)
    riders_by_id = {r.id: r for r in sc.riders}
    for alg, res in compare(sc).items():
        _, broken = plan_routes(res.assignments, sc.drivers, riders_by_id, prep.node_of, prep.tt, prep.campus)
        assert broken == [], (name, alg)
        lost = {r for _, r in res.removedEdges}
        for u in res.unmatched:
            if u.reason == "no_compatible_driver":
                assert prep.B.degree(u.riderId) == 0
            elif u.reason == "no_feasible_route":
                assert u.riderId in lost
            else:
                assert u.riderId not in lost and prep.B.degree(u.riderId) > 0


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


# ------------------------------------------------------------- whole-trip blocking pairs
def test_whole_trip_blocking_pair_counts_a_removed_pair_that_now_fits():
    from app.stability_check import whole_trip_blocking_pairs

    B, drivers, riders, node_of, tt = repair_setup(with_d2=False)
    # Suppose repair removed (D1, RA) and D1 ended up EMPTY: RA alone fits (5 min detour),
    # RA is unmatched and D1 has a free seat, so the removed pair is a real blocking pair.
    assert whole_trip_blocking_pairs(B, [["D1", "RA"]], {"D1": []}, drivers, riders, node_of, tt, "C") == (
        1, [["D1", "RA"]])
    # D1 kept RA and repair removed (D1, RB): adding RB makes the car too long (11.7 min detour),
    # and D1 would not swap RA for RB (equal detours, the id tie-break prefers RA). Not blocking.
    assert whole_trip_blocking_pairs(B, [["D1", "RB"]], {"D1": ["RA"]}, drivers, riders, node_of, tt, "C") == (0, [])
    # D1 kept RB and repair removed (D1, RA): RA + RB is too long, but D1 prefers RA to RB
    # (id tie-break) and RA alone fits, so D1 would swap RB for RA. Blocking.
    assert whole_trip_blocking_pairs(B, [["D1", "RA"]], {"D1": ["RB"]}, drivers, riders, node_of, tt, "C") == (
        1, [["D1", "RA"]])


def test_whole_trip_check_on_real_repairs_returns_only_removed_pairs():
    from app.stability_check import whole_trip_blocking_pairs

    prep = prepare(load_scenario("normal"))
    sc = prep.scenario
    res = compare(sc)["stable"]
    n, pairs = whole_trip_blocking_pairs(prep.B, res.removedEdges, res.assignments, sc.drivers, sc.riders,
                                         prep.node_of, prep.tt, prep.campus)
    assert n == len(pairs)
    assert all(p in res.removedEdges for p in pairs)

"""Stage 3: greedy, min-cost flow, Gale-Shapley, blocking pairs, capacity."""

import pytest

from app.matchers import greedy, min_cost_flow, stable
from app.pipeline import compare, list_scenarios, load_scenario, prepare
from app.stability_check import blocking_pairs
from tests.helpers import bipartite, driver, rider

ALL = {"greedy": greedy.match, "flow": min_cost_flow.match, "stable": stable.match}


# ------------------------------------------------------------- hand-worked 2 drivers / 3 riders
#   D1 (1 seat):  R1 detour 5 min,  R2 detour 2 min
#   D2 (2 seats): R2 detour 3 min,  R3 detour 4 min
# Seats = 3 = riders, so serving everyone is possible only as
#   D1 <- R1, D2 <- R2, R3      total detour 5 + 3 + 4 = 12 min.
# (D1 <- R2 would leave R1 with nobody: R1 is only compatible with D1.)
def two_by_three():
    ds = [driver("D1", seats=1), driver("D2", seats=2)]
    rs = [rider("R1"), rider("R2"), rider("R3")]
    B = bipartite(ds, rs, {
        ("D1", "R1"): (5, "08:10"), ("D1", "R2"): (2, "08:05"),
        ("D2", "R2"): (3, "08:20"), ("D2", "R3"): (4, "08:25"),
    })
    return B, ds, rs


def test_flow_hand_worked_optimum():
    B, ds, rs = two_by_three()
    m = min_cost_flow.match(B, ds, rs)
    assert m == {"D1": ["R1"], "D2": ["R2", "R3"]}
    total = sum(B[d][r]["detour_s"] for d, rs_ in m.items() for r in rs_)
    assert total == 12 * 60


def test_flow_prefers_lower_detour_when_both_assignments_serve_everyone():
    drivers = [driver("D1", seats=2), driver("D2", seats=1)]
    riders = [rider("R1"), rider("R2"), rider("R3")]
    graph = bipartite(drivers, riders, {
        ("D1", "R1"): (1, "08:10"),
        ("D1", "R2"): (4, "08:10"),
        ("D1", "R3"): (2, "08:10"),
        ("D2", "R1"): (2, "08:10"),
        ("D2", "R2"): (8, "08:10"),
    })

    # D1 must take R3. If D2 takes R1, the total is 4 + 2 + 2 = 8 minutes.
    # If D2 takes R2, the total is 1 + 2 + 8 = 11 minutes.
    matches = min_cost_flow.match(graph, drivers, riders)

    assert set(matches["D1"]) == {"R2", "R3"}
    assert matches["D2"] == ["R1"]
    total_detour = sum(
        graph[driver_id][rider_id]["detour_s"]
        for driver_id, rider_ids in matches.items()
        for rider_id in rider_ids
    )
    assert total_detour == 8 * 60


def test_greedy_falls_into_the_hand_worked_trap():
    B, ds, rs = two_by_three()
    m = greedy.match(B, ds, rs)
    # Cheapest edge D1-R2 (2 min) is taken first, so D1 is full when R1 comes up.
    assert m == {"D1": ["R2"], "D2": ["R3"]}


def test_greedy_trap_scenario_on_real_roads():
    """data/scenarios/greedy_trap.json: greedy serves fewer riders than flow."""
    res = compare(load_scenario("greedy_trap"))
    assert res["greedy"].metrics["ridersMatched"] == 1
    assert res["flow"].metrics["ridersMatched"] == 2
    assert res["greedy"].metrics["ridersMatched"] < res["flow"].metrics["ridersMatched"]


# ------------------------------------------------------------- stability
@pytest.mark.parametrize("name", ["tiny", "normal"])
def test_gale_shapley_has_no_blocking_pairs(name):
    prep = prepare(load_scenario(name))
    sc = prep.scenario
    m = stable.match(prep.B, sc.drivers, sc.riders)
    count, pairs = blocking_pairs(prep.B, m, {d.id: d.seats for d in sc.drivers})
    assert count == 0 and pairs == []


def test_checker_finds_blocking_pair_in_hand_made_unstable_matching():
    # D1 (1 seat) and D2 (1 seat); R1 and R2 are both compatible with both.
    #   R1 arrives earlier with D1 (08:00) than with D2 (08:30)  -> R1 prefers D1
    #   D1's detour for R1 (1 min) is smaller than for R2 (6 min) -> D1 prefers R1
    # Matching D1-R2, D2-R1 is unstable: (D1, R1) both prefer each other.
    ds = [driver("D1"), driver("D2")]
    rs = [rider("R1"), rider("R2")]
    B = bipartite(ds, rs, {
        ("D1", "R1"): (1, "08:00"), ("D1", "R2"): (6, "08:10"),
        ("D2", "R1"): (2, "08:30"), ("D2", "R2"): (3, "08:40"),
    })
    count, pairs = blocking_pairs(B, {"D1": ["R2"], "D2": ["R1"]}, {"D1": 1, "D2": 1})
    assert count == 1 and pairs == [["D1", "R1"]]
    # ...and Gale-Shapley fixes it.
    m = stable.match(B, ds, rs)
    assert m == {"D1": ["R1"], "D2": ["R2"]}
    assert blocking_pairs(B, m, {"D1": 1, "D2": 1})[0] == 0


def test_unmatched_rider_and_free_seat_is_blocking():
    ds = [driver("D1", seats=2)]
    rs = [rider("R1"), rider("R2")]
    B = bipartite(ds, rs, {("D1", "R1"): (1, "08:00"), ("D1", "R2"): (2, "08:00")})
    assert blocking_pairs(B, {"D1": ["R1"]}, {"D1": 2}) == (1, [["D1", "R2"]])


# ------------------------------------------------------------- capacity
@pytest.mark.parametrize("name", list_scenarios())
def test_no_driver_exceeds_seats_and_riders_ride_once(name):
    sc = load_scenario(name)
    seats = {d.id: d.seats for d in sc.drivers}
    prep = prepare(sc)
    for alg, fn in ALL.items():
        raw = fn(prep.B, sc.drivers, sc.riders)
        riders_seen = [r for rs in raw.values() for r in rs]
        assert len(riders_seen) == len(set(riders_seen)), alg
        for d, rs in raw.items():
            assert len(rs) <= seats[d], (alg, d)
            for r in rs:
                assert prep.B.has_edge(d, r), (alg, d, r)  # only compatible pairs
    for alg, res in compare(sc).items():
        for d, rs in res.assignments.items():
            assert len(rs) <= seats[d], (alg, d)


def test_capacity_holds_under_rush_hour_and_detour_sweep():
    sc = load_scenario("normal")
    seats = {d.id: d.seats for d in sc.drivers}
    for overrides in ({"rushHour": True}, {"maxDetourOverride": 0}, {"maxDetourOverride": 20}):
        for res in compare(sc, overrides).values():
            assert all(len(rs) <= seats[d] for d, rs in res.assignments.items())


def test_flow_serves_at_least_as_many_as_others_before_repair():
    for name in ["tiny", "normal", "scarce", "clustered", "spread", "greedy_trap"]:
        prep = prepare(load_scenario(name))
        sc = prep.scenario
        sizes = {alg: sum(len(v) for v in fn(prep.B, sc.drivers, sc.riders).values()) for alg, fn in ALL.items()}
        assert sizes["flow"] >= sizes["greedy"] and sizes["flow"] >= sizes["stable"], (name, sizes)


# ------------------------------------------------------------- after iterative route repair
@pytest.mark.parametrize("name", ["tiny", "normal", "scarce", "clustered", "spread"])
def test_stable_has_no_blocking_pairs_after_repair(name):
    """Blocking pairs are counted on the FINAL matching, judged on the reduced B."""
    res = compare(load_scenario(name))["stable"]
    assert res.metrics["blockingPairs"] == 0 and res.blockingPairs == []


@pytest.mark.parametrize("name", list_scenarios())
def test_flow_serves_at_least_as_many_riders_after_repair(name):
    res = compare(load_scenario(name))
    flow = res["flow"].metrics["ridersMatched"]
    assert flow >= res["greedy"].metrics["ridersMatched"], name
    assert flow >= res["stable"].metrics["ridersMatched"], name


# ------------------------------------------------------------- second hand-solved Gale-Shapley (Role 5)
# 3 drivers, 4 riders. D1 has 1 seat, D2 has 2 seats, D3 has 1 seat.
# Edges of B as (detour in min, arrival at campus):
#   D1-R1 (6, 08:00)  D1-R2 (3, 08:05)  D1-R3 (5, 08:02)
#   D2-R1 (4, 08:10)  D2-R3 (2, 08:15)  D2-R4 (7, 08:05)
#   D3-R2 (5, 08:20)  D3-R4 (1, 08:10)
#
# Preferences (riders: earliest arrival first; drivers: smallest detour first):
#   R1: D1 (08:00), D2 (08:10)          D1: R2 (3), R3 (5), R1 (6)
#   R2: D1 (08:05), D3 (08:20)          D2: R3 (2), R1 (4), R4 (7)
#   R3: D1 (08:02), D2 (08:15)          D3: R4 (1), R2 (5)
#   R4: D2 (08:05), D3 (08:10)
#
# Rounds (free riders wait in a queue, R1 R2 R3 R4 to start):
#   R1 -> D1: D1 holds [R1]
#   R2 -> D1: D1 has 1 seat, prefers R2 (3) to R1 (6): holds [R2], rejects R1
#   R3 -> D1: D1 prefers R2 (3) to R3 (5): keeps [R2], rejects R3
#   R4 -> D2: D2 holds [R4]
#   R1 -> D2 (R1's 2nd choice): D2 has 2 seats: holds [R1, R4]
#   R3 -> D2 (R3's 2nd choice): D2 prefers R3 (2), R1 (4) to R4 (7): holds [R1, R3], rejects R4
#   R4 -> D3 (R4's 2nd choice): D3 holds [R4]
# Nobody is free: D1 [R2], D2 [R1, R3], D3 [R4]. Every rider is served.
#
# Stable: R2 got their 1st choice. R1 and R3 prefer D1, but D1 prefers its R2 to both.
# R4 prefers D2, but D2 prefers both of its riders (2, 4) to R4 (7). No blocking pair.
def test_second_hand_solved_gale_shapley():
    ds = [driver("D1", seats=1), driver("D2", seats=2), driver("D3", seats=1)]
    rs = [rider("R1"), rider("R2"), rider("R3"), rider("R4")]
    B = bipartite(ds, rs, {
        ("D1", "R1"): (6, "08:00"), ("D1", "R2"): (3, "08:05"), ("D1", "R3"): (5, "08:02"),
        ("D2", "R1"): (4, "08:10"), ("D2", "R3"): (2, "08:15"), ("D2", "R4"): (7, "08:05"),
        ("D3", "R2"): (5, "08:20"), ("D3", "R4"): (1, "08:10"),
    })
    m = stable.match(B, ds, rs)
    assert m == {"D1": ["R2"], "D2": ["R1", "R3"], "D3": ["R4"]}
    assert blocking_pairs(B, m, {"D1": 1, "D2": 2, "D3": 1}) == (0, [])
    # Giving D2 R1 and R4 instead (R3 left out) is NOT stable: R3 has no ride and D2 prefers
    # R3 (2) to R4 (7), so (D2, R3) is a blocking pair.
    unstable = {"D1": ["R2"], "D2": ["R1", "R4"], "D3": []}
    assert blocking_pairs(B, unstable, {"D1": 1, "D2": 2, "D3": 1})[0] >= 1

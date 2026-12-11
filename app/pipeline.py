"""The 4-stage pipeline that runs every time you press "Run match".

    1. Shortest paths  : our Dijkstra from every driver home and rider pickup,
                         plus once from campus on the reversed graph  (shortest_path.py)
    2. Build B         : compatible driver-rider pairs                (compatibility.py)
    3. Match           : greedy | flow | stable                       (matchers/)
    4. Routes + check  : best pickup order, full-route repair          (routing.py)
       then cost sharing, blocking pairs and metrics.

Stages 1-2 do not depend on the algorithm, so `prepare` runs them once and
`run_algorithm` can be called for each algorithm (used by /compare and the scripts).

Everything is stateless: the input scenario + settings fully decide the output.
The shared road graph is never modified (closures/rush hour work on a copy).
"""

from __future__ import annotations

import json
import time
from dataclasses import dataclass, field

import networkx as nx

from . import cost_sharing
from .compatibility import b_stats, build_compatibility_graph
from .graph_loader import DATA_DIR, apply_conditions, campus_node, get_road_graph, node_latlon, snap
from .matchers import greedy, min_cost_flow, stable
from .metrics import compute_metrics
from .models import MatchResult, Scenario, s_to_hhmm, hhmm_to_s
from .routing import match_with_repair
from .shortest_path import INF, TravelTimes
from .stability_check import blocking_pairs

SCENARIO_DIR = DATA_DIR / "scenarios"
MATCHERS = {"greedy": greedy.match, "flow": min_cost_flow.match, "stable": stable.match}


# ---------------------------------------------------------------- scenarios
def list_scenarios() -> list[str]:
    return sorted(p.stem for p in SCENARIO_DIR.glob("*.json"))


def load_scenario(name: str) -> Scenario:
    path = SCENARIO_DIR / f"{name}.json"
    if not path.is_file() or path.parent != SCENARIO_DIR:
        raise FileNotFoundError(name)
    return Scenario.model_validate(json.loads(path.read_text()))


# ---------------------------------------------------------------- stages 1-2
@dataclass
class Prepared:
    scenario: Scenario
    G: nx.DiGraph  # road graph with this request's closures / rush hour
    campus: int
    node_of: dict  # person id -> road node
    tt: TravelTimes
    B: nx.Graph
    bstats: dict
    max_detour_override: float | None
    prep_ms: float
    settings: dict = field(default_factory=dict)


def prepare(scenario: Scenario, rush_hour: bool = False, closed_roads=None,
            max_detour_override: float | None = None) -> Prepared:
    t0 = time.perf_counter()
    ids = [d.id for d in scenario.drivers] + [r.id for r in scenario.riders]
    if len(ids) != len(set(ids)):
        raise ValueError("driver and rider ids must all be different")

    base = get_road_graph()
    closed = [list(e) for e in (scenario.closedRoads or [])] + [list(e) for e in (closed_roads or [])]
    G = apply_conditions(base, rush_hour=rush_hour, closed_roads=closed)

    # Snap everyone (and campus) to their nearest intersection.
    campus = campus_node(base, scenario.destination)
    node_of = {d.id: snap(base, *d.home) for d in scenario.drivers}
    node_of.update({r.id: snap(base, *r.pickup) for r in scenario.riders})

    # Stage 1: shortest paths (one Dijkstra per distinct person node + one reversed from campus).
    tt = TravelTimes(G, node_of.values(), campus)

    # Stage 2: compatibility graph B.
    B = build_compatibility_graph(scenario.drivers, scenario.riders, node_of, tt, max_detour_override)

    return Prepared(
        scenario=scenario, G=G, campus=campus, node_of=node_of, tt=tt, B=B, bstats=b_stats(B),
        max_detour_override=max_detour_override, prep_ms=(time.perf_counter() - t0) * 1000,
        settings={"rushHour": rush_hour, "closedRoads": closed, "maxDetourOverride": max_detour_override},
    )


# ---------------------------------------------------------------- stages 3-4
def _polyline(prep: Prepared, home, order_nodes: list) -> list[list[float]]:
    """Concatenate the shortest paths home -> stop1 -> ... -> campus into one lat/lon line."""
    nodes, here = [home], home
    for target in order_nodes + [prep.campus]:
        leg = prep.tt.path(here, target)
        nodes.extend(leg[1:])  # skip the first node: it repeats the end of the previous leg
        here = target
    return [node_latlon(prep.G, n) for n in nodes], nodes


def run_algorithm(prep: Prepared, algorithm: str) -> MatchResult:
    sc, tt, B = prep.scenario, prep.tt, prep.B
    t0 = time.perf_counter()

    # Stages 3-4: match, check every full route, and if one fails remove that edge from B
    # and rerun the same matcher, until every route passes (routing.match_with_repair).
    rep = match_with_repair(MATCHERS[algorithm], B, sc.drivers, sc.riders, prep.node_of, tt, prep.campus,
                            prep.max_detour_override)
    final, plans = rep.matching, rep.plans
    match_ms = (time.perf_counter() - t0) * 1000

    # Blocking pairs of the FINAL matching, judged on the reduced B (pairs whose shared
    # trip was proven infeasible are no longer edges, so they cannot block).
    seats = {d.id: d.seats for d in sc.drivers}
    n_blocking, blocking = blocking_pairs(rep.B, final, seats)

    # Solo miles for everyone (fastest path to campus), for cost sharing and miles saved.
    solo_miles = {}
    for pid, node in prep.node_of.items():
        path = tt.path(node, prep.campus)
        solo_miles[pid] = tt.path_length_m(path) / cost_sharing.METERS_PER_MILE if path else 0.0

    routes, route_rows, cost_rows = [], [], []
    for d in sc.drivers:
        order, time_s = plans[d.id]
        solo_s = tt.to_campus(prep.node_of[d.id])
        if time_s == INF or solo_s == INF:
            continue  # this driver cannot reach campus (closed roads)
        line, nodes = _polyline(prep, prep.node_of[d.id], [prep.node_of[r] for r in order])
        detour_s = max(0.0, time_s - solo_s)  # never below 0 (float rounding on a 0-detour route)
        miles = tt.path_length_m(nodes) / cost_sharing.METERS_PER_MILE
        depart = hhmm_to_s(d.departAfter)
        routes.append({
            "driverId": d.id,
            "riderOrder": order,
            "polyline": line,
            "travelTimeMin": round(time_s / 60, 2),
            "soloTimeMin": round(solo_s / 60, 2),
            "detourMin": round(detour_s / 60, 2),
            "miles": round(miles, 2),
            "departAt": s_to_hhmm(depart),
            "arriveAt": s_to_hhmm(depart + time_s),
        })
        route_rows.append({
            "riders": order,
            "detourMin": detour_s / 60,
            "miles": miles,
            "soloMilesAll": solo_miles[d.id] + sum(solo_miles[r] for r in order),
        })
        if order:
            cost_rows.extend(cost_sharing.share_costs(d.id, order, miles, solo_miles))

    # Why is each unmatched rider unmatched?
    matched = {r for rs in final.values() for r in rs}
    lost_an_edge = {r for _, r in rep.removed_edges}
    unmatched = []
    for r in sc.riders:
        if r.id in matched:
            continue
        if B.degree(r.id) == 0:
            reason = "no_compatible_driver"  # nobody was compatible even before repair
        elif r.id in lost_an_edge:
            reason = "no_feasible_route"  # repair removed at least one of r's pairs, and r ended unmatched
        else:
            reason = "seats_taken"
        unmatched.append({"riderId": r.id, "reason": reason})

    metrics = compute_metrics(
        n_riders=len(sc.riders), seats_total=sum(seats.values()), final=final, route_rows=route_rows,
        blocking_count=n_blocking, repair=rep,
        bstats=prep.bstats, runtime_ms=prep.prep_ms + (time.perf_counter() - t0) * 1000,
        match_ms=match_ms, dijkstra_runs=tt.runs,
    )
    metrics["ridersSavingMoney"] = sum(1 for row in cost_rows if row["role"] == "rider" and row["savesMoney"])

    return MatchResult(
        scenario=sc.name, algorithm=algorithm, assignments=final, routes=routes, unmatched=unmatched,
        metrics=metrics, costSharing=cost_rows, blockingPairs=blocking, removedEdges=rep.removed_edges,
    )


def run_pipeline(scenario: Scenario, algorithm: str, overrides: dict | None = None) -> MatchResult:
    """Run all four stages for one algorithm.
    overrides: {"rushHour": bool, "closedRoads": [[u, v], ...], "maxDetourOverride": minutes}"""
    o = overrides or {}
    prep = prepare(scenario, o.get("rushHour", False), o.get("closedRoads"), o.get("maxDetourOverride"))
    return run_algorithm(prep, algorithm)


def compare(scenario: Scenario, overrides: dict | None = None) -> dict[str, MatchResult]:
    """All three algorithms on the same B (stages 1-2 computed once)."""
    o = overrides or {}
    prep = prepare(scenario, o.get("rushHour", False), o.get("closedRoads"), o.get("maxDetourOverride"))
    return {alg: run_algorithm(prep, alg) for alg in MATCHERS}

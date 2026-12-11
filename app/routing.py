"""Build each driver's route, and repair the matching until every WHOLE trip works.

Why this step exists
--------------------
B checks pairs one at a time: "can d pick up r alone?" But a driver with 3 riders
makes ONE trip that picks up all three, and that trip can be too long even though
each pair was fine on its own. So after matching we check the full route.

1. Best pickup order: with k riders (k <= 4 seats), try all k! orders (at most 24)
   and keep the fastest:
       home -> r1 -> r2 -> ... -> rk -> campus
2. Full-route check, using the fastest order:
     * total detour = route time - t(home, campus) <= driver's max detour
     * arrival at campus = departAfter + route time <= driver's arriveBy and
       every rider's arriveBy (everyone in the car arrives together)
3. Iterative repair (same for greedy, flow and stable):
     a. run the matcher on B;
     b. for every driver whose full route fails a check, find the ONE rider whose
        removal saves the most time and delete that (driver, rider) EDGE from B;
     c. rerun the same matcher on the reduced B, and repeat until every route passes.
   Each round deletes at least one edge, so the loop always ends. The final matching
   is a genuine output of the matcher on the reduced B, so its guarantees (flow: most
   riders on that B; stable: no blocking pair in that B) still hold.

Complexity: one matcher run per repair round, plus O(k! * k) per driver to plan routes (k <= 4).
"""

from __future__ import annotations

from dataclasses import dataclass, field
from itertools import permutations

import networkx as nx

from .models import hhmm_to_s
from .shortest_path import INF, TravelTimes


def route_time(tt: TravelTimes, home, stops: list, campus) -> float:
    """Seconds for home -> stops[0] -> ... -> stops[-1] -> campus."""
    total, here = 0.0, home
    for s in stops:
        total += tt.t(here, s)
        here = s
    return total + tt.t(here, campus)


def best_order(tt: TravelTimes, home, rider_ids: list[str], node_of: dict, campus) -> tuple[list[str], float]:
    """Try every pickup order and return (fastest order, its travel time in seconds)."""
    if not rider_ids:
        return [], tt.to_campus(home)
    best, best_time = None, INF
    for order in permutations(sorted(rider_ids)):  # sorted: deterministic tie-breaks
        time = route_time(tt, home, [node_of[r] for r in order], campus)
        if time < best_time:
            best, best_time = list(order), time
    return best, best_time


def route_is_feasible(driver, riders_by_id: dict, order: list[str], time_s: float, solo_s: float,
                      max_detour_s: float) -> bool:
    """The two full-route checks: total detour and everyone's arrival deadline."""
    if not order:
        return True  # a driver alone is never "repaired": nobody to remove
    if time_s == INF:
        return False
    if time_s - solo_s > max_detour_s + 1e-6:
        return False
    arrival = hhmm_to_s(driver.departAfter) + time_s
    deadline = min([hhmm_to_s(driver.arriveBy)] + [hhmm_to_s(riders_by_id[r].arriveBy) for r in order])
    return arrival <= deadline + 1e-6


@dataclass
class RepairResult:
    matching: dict  # final {driverId: [riderIds]}, every route feasible
    plans: dict  # {driverId: (pickup order, route time in seconds)}
    B: nx.Graph  # B after the removed edges are gone
    removed_edges: list = field(default_factory=list)  # [[driverId, riderId], ...] in removal order
    iterations: int = 0  # repair rounds (matcher reruns)
    first_matching: dict = field(default_factory=dict)  # the matcher's output on the original B


def plan_routes(matching: dict, drivers, riders_by_id: dict, node_of: dict, tt: TravelTimes, campus,
                max_detour_override: float | None = None) -> tuple[dict, list]:
    """Fastest pickup order for every driver; also list the drivers whose route fails a check.
    Returns ({driverId: (order, time_s)}, [(driver, order, time_s, max_detour_s), ...broken])."""
    plans, broken = {}, []
    for d in drivers:
        home = node_of[d.id]
        order, time_s = best_order(tt, home, matching.get(d.id, []), node_of, campus)
        plans[d.id] = (order, time_s)
        max_detour_s = 60 * (d.maxDetourMin if max_detour_override is None else max_detour_override)
        if not route_is_feasible(d, riders_by_id, order, time_s, tt.to_campus(home), max_detour_s):
            broken.append((d, order, time_s))
    return plans, broken


def edge_to_remove(d, order: list[str], time_s: float, node_of: dict, tt: TravelTimes, campus) -> str:
    """The rider of d whose removal saves the most time (ties: smallest rider id)."""
    best_r, best_saving = None, -INF
    for r in sorted(order):
        rest = [x for x in order if x != r]
        _, rest_time = best_order(tt, node_of[d.id], rest, node_of, campus)
        saving = time_s - rest_time
        if saving > best_saving:
            best_r, best_saving = r, saving
    return best_r


def match_with_repair(match_fn, B: nx.Graph, drivers, riders, node_of: dict, tt: TravelTimes, campus,
                      max_detour_override: float | None = None) -> RepairResult:
    """Run `match_fn` and repair B until every driver's full route passes both checks."""
    riders_by_id = {r.id: r for r in riders}
    B_work = B.copy()  # never modify the caller's B
    removed: list[list[str]] = []
    iterations = 0
    first = None

    while True:
        matching = match_fn(B_work, drivers, riders)
        if first is None:
            first = matching
        plans, broken = plan_routes(matching, drivers, riders_by_id, node_of, tt, campus, max_detour_override)
        if not broken:
            return RepairResult(matching, plans, B_work, removed, iterations, first)

        # One edge per broken driver: the rider whose removal saves that driver the most time.
        for d, order, time_s in broken:
            r = edge_to_remove(d, order, time_s, node_of, tt, campus)
            B_work.remove_edge(d.id, r)
            removed.append([d.id, r])
        iterations += 1

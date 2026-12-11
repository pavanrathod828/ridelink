"""Build each driver's route and check that the WHOLE trip still works.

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
3. Repair: if a check fails, remove the rider whose removal saves the most time,
   mark them "dropped_by_route_check", and check again.
This applies to every algorithm.

Complexity: O(k! * k) per driver, tiny because k <= 4.
"""

from __future__ import annotations

from itertools import permutations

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
    if time_s == INF:
        return False
    if time_s - solo_s > max_detour_s + 1e-6:
        return False
    arrival = hhmm_to_s(driver.departAfter) + time_s
    deadline = min([hhmm_to_s(driver.arriveBy)] + [hhmm_to_s(riders_by_id[r].arriveBy) for r in order])
    return arrival <= deadline + 1e-6


def plan_routes(matching: dict, drivers, riders, node_of: dict, tt: TravelTimes, campus,
                max_detour_override: float | None = None) -> tuple[dict, dict, list[str]]:
    """Order pickups for every driver and repair infeasible routes.

    Returns (final matching, {driverId: (order, time_s)}, dropped rider ids).
    """
    riders_by_id = {r.id: r for r in riders}
    final, plans, dropped = {}, {}, []

    for d in drivers:
        home = node_of[d.id]
        solo = tt.to_campus(home)
        max_detour_s = 60 * (d.maxDetourMin if max_detour_override is None else max_detour_override)
        current = list(matching.get(d.id, []))

        order, time_s = best_order(tt, home, current, node_of, campus)
        while current and not route_is_feasible(d, riders_by_id, order, time_s, solo, max_detour_s):
            # Remove the rider whose removal gives the fastest remaining route.
            options = []
            for r in sorted(current):
                rest = [x for x in current if x != r]
                rest_order, rest_time = best_order(tt, home, rest, node_of, campus)
                options.append((rest_time, r, rest_order))
            rest_time, r_drop, rest_order = min(options)
            current.remove(r_drop)
            dropped.append(r_drop)
            order, time_s = rest_order, rest_time

        final[d.id] = sorted(current)
        plans[d.id] = (order, time_s)
    return final, plans, sorted(dropped)

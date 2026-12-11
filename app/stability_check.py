"""Count blocking pairs in any matching (is it stable?).

A pair (d, r) BLOCKS a matching if all three hold:
  1. (d, r) is an edge of B (they are compatible) and r is not already riding with d;
  2. r prefers d to r's current driver, or r is unmatched;
  3. d has a free seat, or d prefers r to the worst rider d currently has.
Both would rather break their current deal and ride together, so the matching is
not stable. Gale-Shapley output always has zero blocking pairs.

Preferences are the same as in matchers/base.py: riders want the earliest
arrival, drivers want the smallest detour (ties by id).

Inputs : B, matching {driverId: [riderIds]}, seats {driverId: seats}
Output : (count, sorted list of [driverId, riderId] blocking pairs)
Complexity: O(E x seats).
"""

from __future__ import annotations

import networkx as nx

from .matchers.base import Matching, driver_key, rider_key


def blocking_pairs(B: nx.Graph, matching: Matching, seats: dict[str, int]) -> tuple[int, list[list[str]]]:
    driver_of = {r: d for d, rs in matching.items() for r in rs}  # rider -> current driver
    pairs = []

    for u, v in B.edges():
        d, r = (u, v) if B.nodes[u]["kind"] == "driver" else (v, u)
        current = driver_of.get(r)
        if current == d:
            continue  # already together

        # 2. does r prefer d?
        r_prefers_d = current is None or rider_key(B, r, d) < rider_key(B, r, current)
        if not r_prefers_d:
            continue

        # 3. does d want r?
        riders_of_d = matching.get(d, [])
        if len(riders_of_d) < seats[d]:
            d_wants_r = True  # free seat
        else:
            worst = max(riders_of_d, key=lambda x: driver_key(B, d, x))
            d_wants_r = driver_key(B, d, r) < driver_key(B, d, worst)

        if d_wants_r:
            pairs.append([d, r])

    pairs.sort()
    return len(pairs), pairs


def whole_trip_blocking_pairs(B: nx.Graph, removed_edges: list, matching: Matching, drivers, riders,
                              node_of: dict, tt, campus, max_detour_override: float | None = None
                              ) -> tuple[int, list[list[str]]]:
    """Blocking pairs that route repair hid: removed pairs that would block under the WHOLE-TRIP rule.

    Route repair deletes a pair (d, r) from B when d's car at that moment could not make the
    trip. Later rounds can change d's car, so the pair might work after all. `blocking_pairs`
    on the reduced B never looks at it again. This function does.

    A removed pair (d, r) counts if r is not riding with d, r prefers d to r's current driver
    (or r is unmatched), and d can take r into a car that passes BOTH full-route checks
    (routing.route_is_feasible) while being better off. d is better off if
      * d has a free seat and simply adds r, or
      * d swaps out some rider w that d likes LESS than r (any such w, not only the worst:
        trading a less-preferred rider for a more-preferred one makes d better off).
    Preferences come from the ORIGINAL B (removed edges keep their detour and arrival there).

    Inputs : original B, the removed [driverId, riderId] pairs, the final matching, and the
             same drivers/riders/node_of/tt/campus the pipeline used
    Output : (count, sorted list of [driverId, riderId])
    Complexity: O(removed pairs x 4! x 4) route evaluations.
    """
    from .routing import best_order, route_is_feasible  # local import: routing is a later stage

    drivers_by_id = {d.id: d for d in drivers}
    riders_by_id = {r.id: r for r in riders}
    driver_of = {r: d for d, rs in matching.items() for r in rs}
    pairs = []

    for d_id, r in removed_edges:
        if driver_of.get(r) == d_id:
            continue  # already together
        d = drivers_by_id[d_id]
        current = driver_of.get(r)
        if current is not None and not rider_key(B, r, d_id) < rider_key(B, r, current):
            continue  # 1. r would not switch

        car = list(matching.get(d_id, []))
        # Cars that make d better off: add r to a free seat, or swap r for a less-preferred rider.
        options = [car + [r]] if len(car) < d.seats else []
        options += [[x for x in car if x != w] + [r] for w in car
                    if driver_key(B, d_id, r) < driver_key(B, d_id, w)]

        home = node_of[d_id]
        max_detour_s = 60 * (d.maxDetourMin if max_detour_override is None else max_detour_override)
        for new_car in options:
            order, time_s = best_order(tt, home, new_car, node_of, campus)
            if route_is_feasible(d, riders_by_id, order, time_s, tt.to_campus(home), max_detour_s):
                pairs.append([d_id, r])  # the new car really works: a genuine blocking pair
                break

    pairs.sort()
    return len(pairs), pairs

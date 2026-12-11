"""Greedy matching: take the cheapest compatible pairs first.

Idea
----
Sort every edge (d, r) of B by detour, smallest first. Walk down the list and
assign r to d if d still has a free seat and r is not matched yet.

It is fast and simple ("first come, first served" on detour), but NOT optimal:
if rider A can ride with D1 or D2 and rider B can ONLY ride with D1 (one seat),
greedy may give D1 to A because A's detour is smaller, and then B gets nothing,
even though A -> D2, B -> D1 would serve both.
(See data/scenarios/greedy_trap.json and tests/test_matchers.py.)

Inputs : B, drivers, riders (see matchers/base.py)
Output : {driverId: [riderIds]}
Complexity: O(E log E) for the sort, then O(E) for the scan (E = edges of B).
"""

from __future__ import annotations

import networkx as nx

from .base import Matching, empty_matching


def match(B: nx.Graph, drivers, riders) -> Matching:
    seats_left = {d.id: d.seats for d in drivers}
    result = empty_matching(drivers)
    matched_riders: set[str] = set()

    # Each edge as (detour, driver, rider); ids break ties so the result is deterministic.
    edges = []
    for u, v, data in B.edges(data=True):
        d, r = (u, v) if B.nodes[u]["kind"] == "driver" else (v, u)
        edges.append((data["detour_s"], d, r))
    edges.sort()

    for _detour, d, r in edges:
        if seats_left[d] > 0 and r not in matched_riders:
            result[d].append(r)
            seats_left[d] -= 1
            matched_riders.add(r)
    return result

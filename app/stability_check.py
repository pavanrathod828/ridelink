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

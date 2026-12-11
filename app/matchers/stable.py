"""Stable matching: many-to-one Gale-Shapley (deferred acceptance), riders propose.

Idea (Gale & Shapley 1962; Easley & Kleinberg Ch. 10)
-----------------------------------------------------
* Each rider ranks the drivers they are compatible with (their neighbors in B),
  earliest arrival at campus first.
* Each driver ranks riders by detour, smallest first, and has `seats` places.
* Repeat until no free rider has anyone left to propose to:
    a free rider proposes to the next driver on their list;
    the driver tentatively HOLDS the best `seats` proposals so far and rejects the rest;
    a rejected rider moves on to the next driver on their list.

Result: a STABLE matching. There is no blocking pair, i.e. no driver d and rider r
who both prefer each other over what they got. Because riders propose, it is the
best stable matching for riders ("rider-optimal").

Stable does NOT mean "most riders": a stable matching can serve fewer riders than
min-cost flow (different goals, different answers).

Inputs : B, drivers, riders (see matchers/base.py; preferences in base.py)
Output : {driverId: [riderIds]}
Complexity: each rider proposes to each driver at most once -> O(E) proposals,
            each costing O(seats log seats) to keep the held list sorted.
"""

from __future__ import annotations

from collections import deque

import networkx as nx

from .base import Matching, driver_key, empty_matching, rider_key


def match(B: nx.Graph, drivers, riders) -> Matching:
    seats = {d.id: d.seats for d in drivers}

    # Each rider's preference list: compatible drivers, most preferred first.
    prefs = {
        r.id: sorted(B.neighbors(r.id), key=lambda d, r_id=r.id: rider_key(B, r_id, d))
        for r in riders
        if r.id in B
    }
    next_choice = {r_id: 0 for r_id in prefs}  # index of the next driver to propose to
    held: dict[str, list[str]] = {d.id: [] for d in drivers}  # tentative acceptances

    free = deque(sorted(prefs))  # riders without a ride who may still propose
    while free:
        r = free.popleft()
        if next_choice[r] >= len(prefs[r]):
            continue  # r has been rejected by every compatible driver: stays unmatched
        d = prefs[r][next_choice[r]]
        next_choice[r] += 1

        # d considers r together with the riders it already holds...
        held[d].append(r)
        held[d].sort(key=lambda x, d=d: driver_key(B, d, x))
        # ...and keeps only its best `seats` riders.
        if len(held[d]) > seats[d]:
            rejected = held[d].pop()  # the least preferred one
            free.append(rejected)  # proposes to their next choice later

    result = empty_matching(drivers)
    for d, rs in held.items():
        result[d] = sorted(rs)
    return result

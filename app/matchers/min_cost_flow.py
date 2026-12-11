"""Min-cost max-flow matching: serve the MOST riders, then use the LEAST total detour.

Idea
----
Turn B into a flow network where one unit of flow = one rider getting a ride:

    source --(capacity = seats, cost 0)--> driver d
    driver d --(capacity 1, cost = detour(d, r) in whole seconds)--> rider r   (only edges of B)
    rider r --(capacity 1, cost 0)--> sink

* Capacities enforce the rules: a driver carries at most `seats` riders, and each
  rider rides at most once (the rider -> sink edge has capacity 1).
* MAXIMUM flow = the largest number of riders that can be served at once.
* Among all maximum flows, MINIMUM cost = the least total detour.

networkx.max_flow_min_cost solves this exactly. Its network simplex algorithm is
only exact with INTEGER costs, so detours are rounded to whole seconds.

Inputs : B, drivers, riders (see matchers/base.py)
Output : {driverId: [riderIds]} for every edge driver -> rider that carries flow
Complexity: polynomial (network simplex); well under a second for 30 x 60.
"""

from __future__ import annotations

import networkx as nx

from .base import Matching, empty_matching

SOURCE, SINK = "__source__", "__sink__"


def build_flow_network(B: nx.Graph, drivers, riders) -> nx.DiGraph:
    F = nx.DiGraph()
    F.add_node(SOURCE)
    F.add_node(SINK)
    for d in drivers:
        F.add_edge(SOURCE, ("D", d.id), capacity=d.seats, weight=0)
    for r in riders:
        F.add_edge(("R", r.id), SINK, capacity=1, weight=0)
    for d in drivers:
        if d.id not in B:
            continue
        for r_id, data in B[d.id].items():
            F.add_edge(("D", d.id), ("R", r_id), capacity=1, weight=int(round(data["detour_s"])))
    return F


def match(B: nx.Graph, drivers, riders) -> Matching:
    F = build_flow_network(B, drivers, riders)
    flow = nx.max_flow_min_cost(F, SOURCE, SINK, capacity="capacity", weight="weight")

    result = empty_matching(drivers)
    for d in drivers:
        for node, units in flow.get(("D", d.id), {}).items():
            if units > 0:  # one unit of flow on driver -> rider = this pair is matched
                result[d.id].append(node[1])
        result[d.id].sort()
    return result

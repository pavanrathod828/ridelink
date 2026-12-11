"""Find a constricted set: a group of riders who CANNOT all be served, whatever we do.

Idea (Hall's theorem / Easley & Kleinberg Ch. 10)
-------------------------------------------------
For a set S of riders, let N(S) be every driver compatible with at least one of them.
If the drivers in N(S) have fewer seats in total than there are riders in S,
    seats(N(S)) < |S|,
then some rider in S must go unserved no matter which algorithm we use.
S is a "constricted set" (Hall's condition fails), and it explains why riders are left out.

How we find one: a max-flow / min-cut computation.
    source --(cap 1)--> rider r --(cap infinity)--> driver d --(cap seats)--> sink
If max flow < number of riders, take the riders on the SOURCE side of the minimum cut.
Because rider -> driver edges have infinite capacity, every neighbor of a source-side
rider is also on the source side, so the cut value is
    |riders NOT in S| + seats(drivers on the source side) < |riders|
which gives seats(N(S)) < |S|.

We only look at riders with degree >= 1 in B. Degree-0 riders (no compatible driver
at all) are reported separately: each of them alone is trivially constricted.

Inputs : B, drivers (we use .id, .seats)
Output : dict with S, N(S), |S|, seats(N(S)), degree-0 riders and the max flow
Complexity: one max-flow computation on a graph with |D| + |R| + 2 nodes.
"""

from __future__ import annotations

import networkx as nx

SOURCE, SINK = "__s__", "__t__"


def find_constricted_set(B: nx.Graph, drivers) -> dict:
    seats = {d.id: d.seats for d in drivers}
    riders = sorted(n for n, k in B.nodes(data="kind") if k == "rider")
    degree0 = [r for r in riders if B.degree(r) == 0]
    active = [r for r in riders if B.degree(r) > 0]

    F = nx.DiGraph()
    F.add_node(SOURCE)
    F.add_node(SINK)
    for r in active:
        F.add_edge(SOURCE, ("R", r), capacity=1)
        for d in B.neighbors(r):
            F.add_edge(("R", r), ("D", d))  # no capacity attribute = infinite in networkx
    for d_id, s in seats.items():
        F.add_edge(("D", d_id), SINK, capacity=s)

    cut_value, (source_side, _sink_side) = nx.minimum_cut(F, SOURCE, SINK)
    max_flow = cut_value  # max-flow = min-cut

    result = {
        "found": False,
        "riders": [],
        "drivers": [],
        "size": 0,
        "seats": 0,
        "maxFlow": int(max_flow),
        "activeRiders": len(active),
        "degree0Riders": degree0,
    }
    if max_flow >= len(active):
        return result  # every rider with a compatible driver can be served at once

    S = sorted(n[1] for n in source_side if isinstance(n, tuple) and n[0] == "R")
    N_S = sorted({d for r in S for d in B.neighbors(r)})
    result.update(
        found=True,
        riders=S,
        drivers=N_S,
        size=len(S),
        seats=sum(seats[d] for d in N_S),
    )
    return result

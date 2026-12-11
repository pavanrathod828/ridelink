"""Compatibility graph B: which driver can pick up which rider.

B is BIPARTITE: drivers on one side, riders on the other. Edge (d, r) exists only if
  1. detour(d, r) = t(d, r) + t(r, C) - t(d, C)  <=  d's max detour, and
  2. departAfter(d) + t(d, r) + t(r, C)  <=  min(arriveBy(d), arriveBy(r))
     (both of them still reach campus on time).
Edge attributes:
  detour_s  : the detour in seconds (the edge weight)
  arrival_s : when r reaches campus riding with d (seconds after midnight),
              used by riders to rank drivers in stable matching.

Building B takes |D| x |R| constant-time checks once the travel times are known.

We also report statistics about B: number of compatible pairs, density, each
rider's degree, riders with degree 0 (nobody can serve them) and connected
components (separate neighborhood "sub-markets"), with seats vs riders in each.
"""

from __future__ import annotations

import networkx as nx

from .models import hhmm_to_s
from .shortest_path import INF, TravelTimes


def build_compatibility_graph(
    drivers, riders, node_of: dict, tt: TravelTimes, max_detour_override: float | None = None
) -> nx.Graph:
    """drivers/riders: lists of models.Driver / models.Rider.
    node_of: person id -> road-graph node they are snapped to."""
    B = nx.Graph()
    for d in drivers:
        B.add_node(d.id, bipartite=0, kind="driver", seats=d.seats)
    for r in riders:
        B.add_node(r.id, bipartite=1, kind="rider")

    for d in drivers:
        dh = node_of[d.id]
        solo = tt.to_campus(dh)
        if solo == INF:
            continue  # the driver cannot reach campus at all (e.g. roads closed)
        max_detour_s = 60 * (d.maxDetourMin if max_detour_override is None else max_detour_override)
        depart = hhmm_to_s(d.departAfter)
        driver_deadline = hhmm_to_s(d.arriveBy)

        for r in riders:
            rp = node_of[r.id]
            to_rider = tt.t(dh, rp)
            rider_to_campus = tt.to_campus(rp)
            if to_rider == INF or rider_to_campus == INF:
                continue
            detour = to_rider + rider_to_campus - solo  # the detour formula
            arrival = depart + to_rider + rider_to_campus
            deadline = min(driver_deadline, hhmm_to_s(r.arriveBy))

            # small tolerance: floating-point sums can be off by a hair
            if detour <= max_detour_s + 1e-6 and arrival <= deadline + 1e-6:
                B.add_edge(d.id, r.id, detour_s=max(0.0, detour), arrival_s=arrival)
    return B


def b_stats(B: nx.Graph) -> dict:
    """Summary numbers about B for the UI, the slides and the report."""
    drivers = [n for n, k in B.nodes(data="kind") if k == "driver"]
    riders = [n for n, k in B.nodes(data="kind") if k == "rider"]
    pairs = B.number_of_edges()
    possible = len(drivers) * len(riders)
    rider_degree = {r: B.degree(r) for r in riders}
    degree0 = sorted(r for r, deg in rider_degree.items() if deg == 0)

    # Components that contain at least one edge (isolated people are listed separately).
    components = []
    for comp in nx.connected_components(B):
        if len(comp) == 1:
            continue
        ds = [n for n in comp if B.nodes[n]["kind"] == "driver"]
        rs = [n for n in comp if B.nodes[n]["kind"] == "rider"]
        components.append(
            {
                "drivers": len(ds),
                "riders": len(rs),
                "seats": sum(B.nodes[d]["seats"] for d in ds),
            }
        )
    components.sort(key=lambda c: (-(c["drivers"] + c["riders"])))

    return {
        "drivers": len(drivers),
        "riders": len(riders),
        "seats": sum(B.nodes[d]["seats"] for d in drivers),
        "pairs": pairs,
        "density": round(pairs / possible, 4) if possible else 0.0,
        "avgRiderDegree": round(sum(rider_degree.values()) / len(riders), 2) if riders else 0.0,
        "riderDegree": rider_degree,
        "degree0Riders": degree0,
        "components": len(components),
        "componentDetail": components,
    }

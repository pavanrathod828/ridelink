"""Small builders shared by the tests (hand-made graphs, drivers and riders)."""

from __future__ import annotations

import networkx as nx

from app.models import Driver, Rider


def driver(id, seats=1, depart="07:00", arrive="10:00", max_detour=10):
    return Driver(id=id, name=id, home=[0.0, 0.0], seats=seats, departAfter=depart,
                  arriveBy=arrive, maxDetourMin=max_detour)


def rider(id, arrive="10:00"):
    return Rider(id=id, name=id, pickup=[0.0, 0.0], arriveBy=arrive)


def bipartite(drivers, riders, edges):
    """B built by hand. edges: {(driverId, riderId): (detour_min, arrival 'HH:MM')}"""
    B = nx.Graph()
    for d in drivers:
        B.add_node(d.id, kind="driver", bipartite=0, seats=d.seats)
    for r in riders:
        B.add_node(r.id, kind="rider", bipartite=1)
    for (d, r), (detour_min, arrival) in edges.items():
        h, m = arrival.split(":")
        B.add_edge(d, r, detour_s=detour_min * 60.0, arrival_s=int(h) * 3600 + int(m) * 60)
    return B


def road(edges):
    """A tiny road graph from {(u, v): seconds}; lengths = seconds x 10 m."""
    G = nx.DiGraph()
    for (u, v), t in edges.items():
        G.add_edge(u, v, travel_time=float(t), length=float(t) * 10, name=f"{u}-{v}")
    for n in G.nodes:
        G.nodes[n]["lat"], G.nodes[n]["lon"] = 0.0, 0.0
    return G

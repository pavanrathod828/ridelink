"""Road graph G: load it, snap points to it, and apply rush hour and road closures.

G is a weighted DIRECTED graph (networkx.DiGraph):
  * node  = a street intersection from OpenStreetMap, with attributes lat, lon
  * edge  = a road segment u -> v (one-way streets only have one direction)
  * edge attributes: travel_time (seconds), length (meters), name

The graph is loaded ONCE from data/roads.json when the server starts and is never
modified afterwards. Each request that needs rush hour or closures gets its own copy
(`apply_conditions`), so one user's closure can never leak into another request.
"""

from __future__ import annotations

import json
import math
from functools import lru_cache
from pathlib import Path

import networkx as nx

DATA_DIR = Path(__file__).resolve().parent.parent / "data"
ROADS_FILE = DATA_DIR / "roads.json"

RUSH_HOUR_FACTOR = 1.5  # every edge takes 1.5x longer at rush hour


# ---------------------------------------------------------------- loading
def load_road_graph(path: Path = ROADS_FILE) -> nx.DiGraph:
    """Read the compact JSON written by scripts/build_map.py into a DiGraph."""
    raw = json.loads(Path(path).read_text())
    G = nx.DiGraph()
    for n in raw["nodes"]:
        G.add_node(n["id"], lat=n["lat"], lon=n["lon"])
    for e in raw["edges"]:
        G.add_edge(
            e["u"],
            e["v"],
            travel_time=e["travel_time_s"],
            length=e["length_m"],
            name=e.get("name", ""),
        )
    return G


@lru_cache(maxsize=1)
def get_road_graph() -> nx.DiGraph:
    """The shared road graph, loaded once per process."""
    return load_road_graph()


# ---------------------------------------------------------------- geometry
def haversine_m(lat1: float, lon1: float, lat2: float, lon2: float) -> float:
    """Great-circle distance in meters."""
    r = 6_371_000
    p1, p2 = math.radians(lat1), math.radians(lat2)
    dp = p2 - p1
    dl = math.radians(lon2 - lon1)
    a = math.sin(dp / 2) ** 2 + math.cos(p1) * math.cos(p2) * math.sin(dl / 2) ** 2
    return 2 * r * math.asin(math.sqrt(a))


def snap(G: nx.DiGraph, lat: float, lon: float, min_degree: int = 0) -> int:
    """Return the node of G nearest to (lat, lon).

    Homes and pickups are not intersections, so each one is attached ("snapped")
    to its nearest intersection. A linear scan over ~4,300 nodes is fast enough
    and easy to read. With min_degree=2, only nodes with at least 2 roads in and
    2 roads out are allowed (a real two-way intersection, not a dead end).
    """
    best, best_d = None, float("inf")
    for n, d in G.nodes(data=True):
        if min_degree and (G.in_degree(n) < min_degree or G.out_degree(n) < min_degree):
            continue
        dist = haversine_m(lat, lon, d["lat"], d["lon"])
        if dist < best_d:
            best, best_d = n, dist
    return best


def node_latlon(G: nx.DiGraph, n: int) -> list[float]:
    return [G.nodes[n]["lat"], G.nodes[n]["lon"]]


def _point_segment_m(lat, lon, a_lat, a_lon, b_lat, b_lon) -> float:
    """Approximate distance (m) from a point to the segment a-b (flat-earth, fine at city scale)."""
    ky = 111_320.0
    kx = 111_320.0 * math.cos(math.radians(lat))
    px, py = (lon - a_lon) * kx, (lat - a_lat) * ky
    bx, by = (b_lon - a_lon) * kx, (b_lat - a_lat) * ky
    seg2 = bx * bx + by * by
    t = 0.0 if seg2 == 0 else max(0.0, min(1.0, (px * bx + py * by) / seg2))
    dx, dy = px - t * bx, py - t * by
    return math.hypot(dx, dy)


def nearest_edge(G: nx.DiGraph, lat: float, lon: float) -> dict:
    """The road segment closest to a clicked point (used for click-to-close on the map)."""
    best, best_d = None, float("inf")
    for u, v, data in G.edges(data=True):
        a, b = G.nodes[u], G.nodes[v]
        dist = _point_segment_m(lat, lon, a["lat"], a["lon"], b["lat"], b["lon"])
        if dist < best_d:
            best, best_d = (u, v, data), dist
    u, v, data = best
    return {
        "u": u,
        "v": v,
        "name": data.get("name", ""),
        "distanceM": round(best_d, 1),
        "hasReverse": G.has_edge(v, u),  # two-way street: the UI closes both directions
        "coords": [node_latlon(G, u), node_latlon(G, v)],
    }


# ---------------------------------------------------------------- conditions
def apply_conditions(
    G: nx.DiGraph,
    rush_hour: bool = False,
    closed_roads: list[list[int]] | None = None,
    rush_factor: float = RUSH_HOUR_FACTOR,
) -> nx.DiGraph:
    """Return a NEW graph with closures removed and rush-hour travel times.

    The shared graph G is never touched: G.copy() gives fresh edge-attribute dicts,
    so changing travel_time on the copy leaves G unchanged.
    """
    closed_roads = closed_roads or []
    if not rush_hour and not closed_roads:
        return G  # nothing to change: reuse the shared graph read-only

    H = G.copy()
    for u, v in closed_roads:
        if H.has_edge(u, v):
            H.remove_edge(u, v)
    if rush_hour:
        for _, _, data in H.edges(data=True):
            data["travel_time"] = data["travel_time"] * rush_factor
    return H


def campus_node(G: nx.DiGraph, destination: list[float]) -> int:
    """Campus = the nearest two-way intersection to the destination point.

    The exact CSULB point is on an internal driveway with a single way in, so
    closing that one segment would cut campus off from everyone. Requiring
    2 roads in and 2 out picks a node on the campus loop road (Beach Drive)."""
    return snap(G, destination[0], destination[1], min_degree=2)

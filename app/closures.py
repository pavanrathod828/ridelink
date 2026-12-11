"""Three preset road closures near campus (network resilience: which riders lose their ride?).

Each preset is a rule: "every road-graph edge with one of these OSM names whose BOTH
ends lie inside this lat/lon box", in both directions. The edge list is computed
from the road graph, so the presets still work if the map is rebuilt.

Their measured effect on the `normal` scenario is written by scripts/run_scenarios.py
to results/metrics.csv and summarized in the README.
"""

from __future__ import annotations

from functools import lru_cache

from .graph_loader import get_road_graph, node_latlon

PRESETS = [
    {
        "id": "bellflower",
        "name": "Bellflower Blvd closed (Atherton St to 7th St)",
        "roads": {"Bellflower Boulevard"},
        "lat": (33.7745, 33.7905),
        "lon": (-180, 180),
    },
    {
        "id": "7th_ca22",
        "name": "7th St / CA-22 closed east of campus",
        "roads": {"East 7th Street", "CA 22", "Garden Grove Freeway"},
        "lat": (-90, 90),
        "lon": (-118.125, -118.0),
    },
    {
        "id": "i405",
        "name": "I-405 closed near campus (Bellflower Blvd to Studebaker Rd, both directions)",
        "roads": {"San Diego Freeway"},
        "lat": (-90, 90),
        "lon": (-118.13, -118.09),
    },
]


@lru_cache(maxsize=1)
def preset_closures() -> list[dict]:
    """[{id, name, edges: [[u, v], ...], coords: [[[lat,lon],[lat,lon]], ...]}]"""
    G = get_road_graph()
    out = []
    for p in PRESETS:
        edges = []
        for u, v, data in G.edges(data=True):
            if data.get("name") not in p["roads"]:
                continue
            a, b = G.nodes[u], G.nodes[v]
            inside = all(
                p["lat"][0] <= n["lat"] <= p["lat"][1] and p["lon"][0] <= n["lon"] <= p["lon"][1] for n in (a, b)
            )
            if inside:
                edges.append([u, v])
        edges.sort()
        out.append({
            "id": p["id"],
            "name": p["name"],
            "edges": edges,
            "coords": [[node_latlon(G, u), node_latlon(G, v)] for u, v in edges],
        })
    return out


def preset_by_id(pid: str) -> dict | None:
    return next((p for p in preset_closures() if p["id"] == pid), None)

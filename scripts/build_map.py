"""Download the real road network around CSULB once and save it as data/roads.json.

Run once (needs internet and the dev requirements):
    pip install -r requirements-dev.txt
    python scripts/build_map.py

What it does
------------
1. OSMnx downloads every drivable OpenStreetMap street within 5 km of CSULB.
2. OSMnx fills in a speed for each edge (from its speed limit, or a typical speed
   for that road type) and a travel time = length / speed, in seconds.
3. We keep only the largest STRONGLY connected component, so every node can reach
   every other node (in particular, every home can reach campus).
4. OSMnx returns a MultiDiGraph (two nodes can be joined by parallel edges). We keep
   the fastest edge for each (u, v) pair, which gives a simple weighted DiGraph.
5. We write a compact JSON file: nodes (id, lat, lon) and edges
   (u, v, travel_time_s, length_m, name).

OSMnx is used ONLY here. The app itself reads data/roads.json and never needs OSMnx.
"""

from __future__ import annotations

import json
from pathlib import Path

import osmnx as ox

CAMPUS = (33.7838, -118.1141)  # CSULB (lat, lon)
RADIUS_M = 5000
OUT = Path(__file__).resolve().parent.parent / "data" / "roads.json"


def edge_name(data: dict) -> str:
    """OSM names can be missing, a string, or a list of strings (merged segments)."""
    name = data.get("name") or data.get("ref") or ""
    if isinstance(name, list):
        name = " / ".join(sorted(set(map(str, name))))
    return str(name)


# Public Overpass servers are often busy; try each with exponential backoff.
OVERPASS_URLS = [
    "https://overpass-api.de/api",
    "https://overpass.kumi.systems/api",
    "https://overpass.private.coffee/api",
]


def download_with_retry(rounds: int = 4):
    import time

    wait = 10
    last_error: Exception | None = None
    for attempt in range(rounds):
        for url in OVERPASS_URLS:
            ox.settings.overpass_url = url
            try:
                print(f"  trying {url} (round {attempt + 1}) ...")
                return ox.graph_from_point(CAMPUS, dist=RADIUS_M, network_type="drive")
            except Exception as exc:  # network / server-busy errors
                print(f"    failed: {str(exc).splitlines()[0][:120]}")
                last_error = exc
        print(f"  all servers busy; waiting {wait} s")
        time.sleep(wait)
        wait *= 2
    raise RuntimeError("Could not download the map from any Overpass server") from last_error


def main() -> None:
    ox.settings.use_cache = True
    ox.settings.cache_folder = str(OUT.parent.parent / "cache")

    print(f"Downloading drive network within {RADIUS_M} m of {CAMPUS} ...")
    G = download_with_retry()
    G = ox.routing.add_edge_speeds(G)
    G = ox.routing.add_edge_travel_times(G)
    print(f"  raw: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # Keep the largest strongly connected component.
    G = ox.truncate.largest_component(G, strongly=True)
    print(f"  largest SCC: {G.number_of_nodes()} nodes, {G.number_of_edges()} edges")

    # Collapse parallel edges: keep the fastest one for each (u, v).
    best: dict[tuple[int, int], dict] = {}
    for u, v, data in G.edges(data=True):
        if u == v:
            continue  # self-loops never help a shortest path
        tt = float(data["travel_time"])
        if (u, v) not in best or tt < best[(u, v)]["travel_time_s"]:
            best[(u, v)] = {
                "u": int(u),
                "v": int(v),
                "travel_time_s": round(tt, 2),
                "length_m": round(float(data["length"]), 1),
                "name": edge_name(data),
            }

    nodes = [
        {"id": int(n), "lat": round(d["y"], 6), "lon": round(d["x"], 6)}
        for n, d in G.nodes(data=True)
    ]
    edges = sorted(best.values(), key=lambda e: (e["u"], e["v"]))

    out = {
        "source": "OpenStreetMap contributors (ODbL), downloaded with OSMnx",
        "center": list(CAMPUS),
        "radius_m": RADIUS_M,
        "nodes": nodes,
        "edges": edges,
    }
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps(out, separators=(",", ":")))

    print(f"Wrote {OUT}")
    print(f"  nodes: {len(nodes)}")
    print(f"  edges: {len(edges)}")
    print(f"  size:  {OUT.stat().st_size / 1e6:.1f} MB")


if __name__ == "__main__":
    main()

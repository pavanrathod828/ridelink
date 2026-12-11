"""Simulated people: place drivers and riders on the road graph with a fixed random seed.

The people are simulated (the roads are real). Each person is put on a random
intersection inside a residential neighborhood of Long Beach, Lakewood Village or
Seal Beach, at least 1.5 km from campus (nobody carpools to a campus they can walk to).

Layouts
  spread    : anywhere inside any of the neighborhoods below
  clustered : everyone lives near 3-4 neighborhood centers (picked with the seed)

Same seed + same parameters -> identical scenario (we only use random.Random(seed)).
Used by scripts/generate_scenario.py (command line) and POST /scenarios (API).
"""

from __future__ import annotations

import random

import networkx as nx

from .graph_loader import haversine_m
from .models import CAMPUS_LATLON

# Residential neighborhood centers inside the 5 km map (lat, lon).
NEIGHBORHOODS = {
    "Los Altos": (33.7990, -118.1290),
    "Park Estates": (33.7860, -118.1420),
    "Belmont Heights": (33.7680, -118.1500),
    "Belmont Shore": (33.7590, -118.1370),
    "Lakewood Village": (33.8170, -118.1300),
    "El Dorado Park Estates": (33.8030, -118.0880),
    "College Park East": (33.7790, -118.0780),
    "Seal Beach": (33.7470, -118.1000),
}

MIN_DIST_FROM_CAMPUS_M = 1500
SPREAD_RADIUS_M = 1200  # "inside a neighborhood" for the spread layout
CLUSTER_RADIUS_M = 600  # tighter circle for the clustered layout

FIRST_NAMES = [
    "Ava", "Ben", "Carla", "Dev", "Elena", "Faisal", "Grace", "Hiro", "Isabel", "Jamal",
    "Kim", "Luis", "Maya", "Nate", "Olivia", "Priya", "Quinn", "Rosa", "Sam", "Tara",
    "Uma", "Victor", "Wen", "Ximena", "Yusuf", "Zoe", "Andre", "Bianca", "Chen", "Dana",
    "Emil", "Fatima", "Gabe", "Hana", "Ivan", "Jade", "Kai", "Leah", "Marco", "Nina",
]


def _hhmm(minutes: int) -> str:
    return f"{minutes // 60:02d}:{minutes % 60:02d}"


def _rand_time(rng: random.Random, lo_min: int, hi_min: int, step: int = 5) -> int:
    """Random time of day in minutes, on a 5-minute grid, lo <= t <= hi."""
    return rng.randrange(lo_min, hi_min + 1, step)


def candidate_nodes(G: nx.DiGraph, centers: dict, radius_m: float) -> dict[str, list[int]]:
    """For each neighborhood, the intersections within radius_m of its center
    that are also at least 1.5 km from campus. Sorted, so the result is deterministic."""
    clat, clon = CAMPUS_LATLON
    out: dict[str, list[int]] = {name: [] for name in centers}
    for n, d in G.nodes(data=True):
        if haversine_m(d["lat"], d["lon"], clat, clon) < MIN_DIST_FROM_CAMPUS_M:
            continue
        for name, (lat, lon) in centers.items():
            if haversine_m(d["lat"], d["lon"], lat, lon) <= radius_m:
                out[name].append(n)
    return {k: sorted(v) for k, v in out.items() if v}


def generate(
    G: nx.DiGraph,
    n_drivers: int,
    n_riders: int,
    seed: int,
    layout: str = "spread",
    name: str | None = None,
) -> dict:
    """Return a scenario dict (same shape as models.Scenario)."""
    rng = random.Random(seed)

    if layout == "clustered":
        k = rng.choice([3, 4])
        chosen = rng.sample(sorted(NEIGHBORHOODS), k)
        pools = candidate_nodes(G, {c: NEIGHBORHOODS[c] for c in chosen}, CLUSTER_RADIUS_M)
    elif layout == "spread":
        pools = candidate_nodes(G, NEIGHBORHOODS, SPREAD_RADIUS_M)
    else:
        raise ValueError("layout must be 'spread' or 'clustered'")
    areas = sorted(pools)
    used: set[int] = set()

    def place() -> tuple[str, list[float]]:
        """Pick an area, then an unused intersection in it (reuse only if the area is full)."""
        area = rng.choice(areas)
        pool = pools[area]
        free = [n for n in pool if n not in used] or pool
        n = rng.choice(free)
        used.add(n)
        return area, [G.nodes[n]["lat"], G.nodes[n]["lon"]]

    width = max(2, len(str(max(n_drivers, n_riders))))
    drivers = []
    for i in range(n_drivers):
        area, home = place()
        depart = _rand_time(rng, 7 * 60, 8 * 60 + 30)  # 07:00-08:30
        # arrive-by between 08:00 and 10:00, and at least 45 min after leaving
        arrive = _rand_time(rng, max(8 * 60, depart + 45), 10 * 60)
        drivers.append(
            {
                "id": f"D{i + 1:0{width}d}",
                "name": f"{rng.choice(FIRST_NAMES)} ({area})",
                "home": home,
                "seats": rng.randint(1, 4),
                "departAfter": _hhmm(depart),
                "arriveBy": _hhmm(arrive),
                "maxDetourMin": 10,
            }
        )

    riders = []
    for i in range(n_riders):
        area, pickup = place()
        riders.append(
            {
                "id": f"R{i + 1:0{width}d}",
                "name": f"{rng.choice(FIRST_NAMES)} ({area})",
                "pickup": pickup,
                "arriveBy": _hhmm(_rand_time(rng, 8 * 60, 10 * 60)),  # 08:00-10:00
            }
        )

    return {
        "name": name or f"{layout}_{n_drivers}d_{n_riders}r_seed{seed}",
        "destination": list(CAMPUS_LATLON),
        "drivers": drivers,
        "riders": riders,
        "closedRoads": [],
    }

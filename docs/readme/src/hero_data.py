"""Write the hero's geometry: the real road network and the `tiny` scenario's real routes.

    python docs/readme/src/hero_data.py OUT.js

Needs only the app's own requirements. Called by scripts/render_readme_media.sh.
"""

from __future__ import annotations

import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from app.models import Scenario            # noqa: E402
from app.pipeline import run_pipeline      # noqa: E402

SEGMENTS = 400                             # how many road segments to draw
LAT0, LON0 = 33.7765, -118.1135            # the middle of the scenario, not of the map
TURN, TILT, SCALE = math.radians(-24), 0.60, 90.0      # a tilted plane, 90 px per km
CENTER = (1176, 270)


def proj(lat: float, lon: float) -> tuple[float, float]:
    x = (lon - LON0) * 111.2 * math.cos(math.radians(LAT0))
    y = -(lat - LAT0) * 111.2
    return (CENTER[0] + SCALE * (x * math.cos(TURN) - y * math.sin(TURN)),
            CENTER[1] + SCALE * TILT * (x * math.sin(TURN) + y * math.cos(TURN)))


def join(edges: set) -> list[list]:
    """Join edges that share endpoints into the longest runs we can walk."""
    near: dict = {}
    for u, v in edges:
        near.setdefault(u, set()).add(v)
        near.setdefault(v, set()).add(u)
    runs = []
    while any(near.values()):
        cur = min([k for k, v in near.items() if len(v) % 2] or [k for k, v in near.items() if v])
        run = [cur]
        while near[cur]:
            nxt = min(near[cur])
            near[cur].discard(nxt)
            near[nxt].discard(cur)
            run.append(nxt)
            cur = nxt
        runs.append(run)
    return runs


def simplify(pts: list, tol: float) -> list:
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    span = math.dist(pts[0], pts[-1])

    def off(p):
        if span < 1e-9:
            return math.dist(p, pts[0])
        return abs((x2 - x1) * (y1 - p[1]) - (x1 - p[0]) * (y2 - y1)) / span

    i = max(range(1, len(pts) - 1), key=lambda k: off(pts[k]))
    if off(pts[i]) <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:i + 1], tol)[:-1] + simplify(pts[i:], tol)


def extent(pts: list) -> float:
    """Size on screen. Not the distance between the ends: a divided road runs out and back."""
    xs, ys = zip(*pts)
    return math.hypot(max(xs) - min(xs), max(ys) - min(ys))


def path(pts: list) -> str:
    return "M" + "L".join(f"{x:.1f} {y:.1f}" for x, y in pts)


def streets(used: set[str]) -> tuple[list[str], int]:
    """Whole streets, the ones the routes drive on first, then the longest. Scattered fragments
    would read as noise at this size."""
    roads = json.loads((ROOT / "data" / "roads.json").read_text())
    at = {n["id"]: proj(n["lat"], n["lon"]) for n in roads["nodes"]}
    by_name: dict[str, set] = {}
    length: dict[str, float] = {}
    for e in roads["edges"]:
        by_name.setdefault(e["name"], set()).add(tuple(sorted((e["u"], e["v"]))))
        length[e["name"]] = length.get(e["name"], 0) + e["length_m"]
    length[""] = math.inf                  # unnamed edges are the freeways and ramps: keep them
    out, drawn = [], 0
    for name in sorted(by_name, key=lambda s: (s not in used, -length[s])):
        runs = [simplify([at[i] for i in run], 1.8) for run in join(by_name[name])]
        runs = [r for r in runs if extent(r) > (40 if name == "" else 24) and max(x for x, _ in r) < 1530]
        out += [path(r) for r in runs]
        drawn += sum(len(r) - 1 for r in runs)
        if drawn >= SEGMENTS:
            break
    return out, drawn


def route_streets(result) -> set[str]:
    roads = json.loads((ROOT / "data" / "roads.json").read_text())
    at = {n["id"]: (round(n["lat"], 6), round(n["lon"], 6)) for n in roads["nodes"]}
    name = {(at[e["u"]], at[e["v"]]): e["name"] for e in roads["edges"]}
    out = {""}
    for r in result.routes:
        pts = [(round(a, 6), round(b, 6)) for a, b in r.polyline]
        out |= {name[hop] for hop in zip(pts, pts[1:]) if hop in name}
    return out


def main() -> None:
    scenario = Scenario(**json.loads((ROOT / "data" / "scenarios" / "tiny.json").read_text()))
    result = run_pipeline(scenario, "flow")
    pickup = {r.id: r.pickup for r in scenario.riders}
    routes = []
    for r in result.routes:
        pts = [proj(*p) for p in r.polyline]
        cum = [0.0]
        for a, b in zip(pts, pts[1:]):
            cum.append(cum[-1] + math.dist(a, b))
        stops = []
        for rid in r.riderOrder:
            xy = proj(*pickup[rid])
            i = min(range(len(pts)), key=lambda k: math.dist(pts[k], xy))
            stops.append(dict(x=round(pts[i][0], 1), y=round(pts[i][1], 1), at=round(cum[i] / cum[-1], 4)))
        routes.append(dict(d=path(pts), length=round(cum[-1]), start=pts[0], stops=stops))
    routes.sort(key=lambda r: -r["length"])
    roads, drawn = streets(route_streets(result))
    end = [proj(*p) for p in result.routes[0].polyline][-1]
    data = dict(roads="".join(roads), routes=routes, campus=end,
                waiting=[proj(*pickup[u.riderId]) for u in result.unmatched])
    Path(sys.argv[1]).write_text(f"window.HERO = {json.dumps(data)};\n")
    print(f"hero data: {drawn} road segments, {len(routes)} routes, "
          f"{sum(len(r['stops']) for r in routes)} riders picked up")


if __name__ == "__main__":
    main()

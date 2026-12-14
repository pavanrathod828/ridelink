"""Write the pipeline film's data: what the app's four stages really compute on the `normal` scenario.

    python docs/readme/src/pipeline_data.py OUT.js

Needs only the app's own requirements. Called by scripts/render_readme_media.sh.
"""

from __future__ import annotations

import csv
import json
import math
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT))

from app.graph_loader import node_latlon                              # noqa: E402
from app.pipeline import load_scenario, prepare, run_algorithm       # noqa: E402

HALF = 4.6                                 # the map fills a plate of 10 x 10 units, with a margin


def main() -> None:
    prep = prepare(load_scenario("normal"))
    result = run_algorithm(prep, "flow")
    G, tt, B = prep.G, prep.tt, prep.B

    at = {n: node_latlon(G, n) for n in G.nodes}
    lats, lons = zip(*at.values())
    lat0, lon0 = (min(lats) + max(lats)) / 2, (min(lons) + max(lons)) / 2
    k = math.cos(math.radians(lat0))
    span = max((max(lats) - min(lats)) / 2, (max(lons) - min(lons)) / 2 * k)

    def xy(lat: float, lon: float) -> list[float]:       # east is +x, north is -y: up and to the right on screen
        return [round((lon - lon0) * k / span * HALF, 3), round(-(lat - lat0) / span * HALF, 3)]

    # Stage 1: every street segment, with the moment the search from campus reaches it.
    reach = {n: tt.to_campus(n) for n in G.nodes}
    last = max(v for v in reach.values() if math.isfinite(v))
    roads = [[*xy(*at[u]), *xy(*at[v]), round(min(1, max(reach[u], reach[v]) / last), 4)]
             for u, v in {tuple(sorted(e)) for e in G.edges}]
    nodes = sorted(round(min(1, v / last), 4) for v in reach.values())

    # Stages 2 and 3: the compatible pairs, then the ones min-cost flow keeps.
    drivers, riders = [d.id for d in prep.scenario.drivers], [r.id for r in prep.scenario.riders]
    pairs = [[drivers.index(d), riders.index(r)] for d in drivers for r in B.neighbors(d)]
    matched = [[drivers.index(d), riders.index(r)] for d, rs in result.assignments.items() for r in rs]

    # Stage 4: the final routes.
    routes = [[xy(*p) for p in r.polyline] for r in result.routes if r.riderOrder]

    row = next(r for r in csv.DictReader((ROOT / "results" / "metrics.csv").open())
               if r["run"] == "normal" and r["algorithm"] == "flow")
    assert (len(pairs), len(matched), int(row["repair_iterations"])) == (int(row["b_pairs"]), int(row["riders_matched"]), 0), \
        "the film's numbers no longer match results/metrics.csv"
    data = dict(roads=roads, nodes=nodes, drivers=len(drivers), riders=len(riders), pairs=pairs, matched=matched,
                routes=routes, campus=xy(*at[prep.campus]))
    Path(sys.argv[1]).write_text(f"window.PIPELINE = {json.dumps(data, separators=(',', ':'))};\n")
    print(f"pipeline data: {len(nodes)} intersections, {len(pairs)} pairs, {len(matched)} of {len(riders)} riders, "
          f"{len(routes)} routes, {row['repair_iterations']} repairs")


if __name__ == "__main__":
    main()

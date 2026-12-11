"""Build data/scenarios/greedy_trap.json: a tiny real-map case where greedy serves fewer riders.

The trap (2 drivers with 1 seat each, 2 riders):
  * Rider A lives ON driver D1's fastest route to campus  -> detour(D1, A) = 0,
    the cheapest edge in B, so greedy takes it first.
  * Rider B can ONLY ride with D1: B must arrive by 08:15, and D2 leaves at 08:40.
  * Rider A could also ride with D2.
Greedy: D1 <- A (detour 0), then B has nobody left        -> 1 rider served.
Flow:   D1 <- B, D2 <- A                                  -> 2 riders served.

Run:  python scripts/make_greedy_trap.py
"""

from __future__ import annotations

import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.graph_loader import campus_node, get_road_graph, node_latlon, snap  # noqa: E402
from app.models import CAMPUS_LATLON  # noqa: E402
from app.shortest_path import TravelTimes  # noqa: E402

# Hand-picked spots (snapped to the nearest intersection).
D1_HOME = (33.8030, -118.1320)  # Los Altos, north-west of campus
D2_HOME = (33.7700, -118.1460)  # Belmont Heights, south-west of campus
B_PICKUP = (33.7900, -118.1440)  # Park Estates


def main() -> None:
    G = get_road_graph()
    campus = campus_node(G, CAMPUS_LATLON)
    d1, d2, b = snap(G, *D1_HOME), snap(G, *D2_HOME), snap(G, *B_PICKUP)

    # Rider A: a node in the middle of D1's fastest path to campus (so detour(D1, A) = 0).
    tt0 = TravelTimes(G, [d1], campus)
    path = tt0.path(d1, campus)
    a = path[len(path) // 2]

    scenario = {
        "name": "greedy_trap",
        "destination": list(CAMPUS_LATLON),
        "drivers": [
            {"id": "D1", "name": "Dana (Los Altos)", "home": node_latlon(G, d1), "seats": 1,
             "departAfter": "07:30", "arriveBy": "09:00", "maxDetourMin": 10},
            {"id": "D2", "name": "Marco (Belmont Heights)", "home": node_latlon(G, d2), "seats": 1,
             "departAfter": "08:40", "arriveBy": "09:30", "maxDetourMin": 10},
        ],
        "riders": [
            {"id": "RA", "name": "Rider A (on D1's way)", "pickup": node_latlon(G, a), "arriveBy": "09:30"},
            {"id": "RB", "name": "Rider B (needs to be early)", "pickup": node_latlon(G, b), "arriveBy": "08:15"},
        ],
        "closedRoads": [],
    }

    tt = TravelTimes(G, [d1, d2, a, b], campus)
    for dn, dnode in (("D1", d1), ("D2", d2)):
        for rn, rnode in (("A", a), ("B", b)):
            print(f"detour({dn},{rn}) = {max(0.0, tt.detour(dnode, rnode)) / 60:.2f} min")

    out = ROOT / "data" / "scenarios" / "greedy_trap.json"
    out.write_text(json.dumps(scenario, indent=2) + "\n")
    print(f"wrote {out}")


if __name__ == "__main__":
    main()

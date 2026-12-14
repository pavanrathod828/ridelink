"""Write the results chart's data, straight from results/metrics.csv.

    python docs/readme/src/results_data.py OUT.js

Standard library only. Called by scripts/render_readme_media.sh.
"""

from __future__ import annotations

import csv
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]


def main() -> None:
    with (ROOT / "results" / "metrics.csv").open() as f:
        rows = list(csv.DictReader(f))
    data = {}
    for name in ("greedy", "flow", "stable"):
        mine = [r for r in rows if r["algorithm"] == name]
        base = next(r for r in mine if r["run"] == "normal")
        sweep = sorted((int(r["max_detour_min"]), int(r["riders_matched"])) for r in mine if r["run"].startswith("sweep_"))
        everyone = next(limit for limit, n in sweep if n == int(base["riders_total"]))
        assert all(n == int(base["riders_total"]) for limit, n in sweep if limit >= everyone), name
        data[name] = dict(detour=float(base["total_detour_min"]), matched=int(base["riders_matched"]),
                          riders=int(base["riders_total"]), limit=int(base["max_detour_min"]), sweep=sweep, everyone=everyone)
    Path(sys.argv[1]).write_text(f"window.RESULTS = {json.dumps(data)};\n")
    print("results data:", {k: (v["detour"], v["matched"], v["everyone"]) for k, v in data.items()})


if __name__ == "__main__":
    main()

"""Generate a simulated scenario (drivers + riders) and save it to data/scenarios/<name>.json.

Examples
    python scripts/generate_scenario.py --drivers 30 --riders 60 --seed 427 --name normal
    python scripts/generate_scenario.py --drivers 30 --riders 60 --seed 7 --layout clustered --name clustered
    python scripts/generate_scenario.py --all     # rebuild every committed scenario

The same --seed always gives the same file (try it twice and compare).
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.graph_loader import get_road_graph  # noqa: E402
from app.scenario_gen import generate  # noqa: E402

OUT_DIR = ROOT / "data" / "scenarios"

# The committed scenarios: name -> (drivers, riders, seed, layout)
STANDARD = {
    "tiny": (3, 5, 11, "spread"),
    "normal": (30, 60, 427, "spread"),
    "scarce": (10, 60, 427, "spread"),
    "clustered": (30, 60, 427, "clustered"),
    "spread": (30, 60, 2024, "spread"),
}


def save(scenario: dict, out_dir: Path = OUT_DIR) -> Path:
    out_dir.mkdir(parents=True, exist_ok=True)
    path = out_dir / f"{scenario['name']}.json"
    path.write_text(json.dumps(scenario, indent=2) + "\n")
    return path


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--drivers", type=int, default=30)
    p.add_argument("--riders", type=int, default=60)
    p.add_argument("--seed", type=int, default=427)
    p.add_argument("--name", type=str, default=None)
    p.add_argument("--layout", choices=["spread", "clustered"], default="spread")
    p.add_argument("--out", type=Path, default=OUT_DIR, help="output folder")
    p.add_argument("--all", action="store_true", help="regenerate all standard scenarios")
    args = p.parse_args()

    G = get_road_graph()
    if args.all:
        for name, (nd, nr, seed, layout) in STANDARD.items():
            path = save(generate(G, nd, nr, seed, layout, name), args.out)
            print(f"wrote {path.relative_to(ROOT) if path.is_relative_to(ROOT) else path}")
        return

    sc = generate(G, args.drivers, args.riders, args.seed, args.layout, args.name)
    path = save(sc, args.out)
    print(f"wrote {path}  ({len(sc['drivers'])} drivers, {len(sc['riders'])} riders)")


if __name__ == "__main__":
    main()

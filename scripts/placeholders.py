"""Fill {{placeholders}} in report and slide text from the real results (used by the deliverable builders).

Every result in docs/report/ and docs/slides/ is written as a placeholder, so rewritten text can't
drift from results/metrics.csv. An unknown placeholder stops the build.

Forms
-----
{{RUN.ALGORITHM.COLUMN}}   one cell of results/metrics.csv
                           RUN = the csv "run" column: tiny, normal, scarce, clustered, spread,
                                 greedy_trap, normal_rush_hour, normal_closure_bellflower,
                                 normal_closure_7th_ca22, normal_closure_i405, sweep_00 ... sweep_20
                           ALGORITHM = greedy | flow | stable
                           COLUMN = any csv header, e.g. riders_matched, riders_total, total_detour_min,
                                 blocking_pairs, blocking_pairs_whole_trip, b_pairs, b_density, ...
                           e.g. {{normal.flow.riders_matched}} -> 60
{{scenario.NAME.drivers|riders|seats}}        sizes of data/scenarios/NAME.json
{{graph.nodes}} {{graph.edges}} {{graph.radius_km}}   data/roads.json
{{runs.count}}                                number of runs in results/metrics.csv
{{tests.count}}                               number of pytest tests (pytest --collect-only)
{{sweep.full.ALGORITHM}}   smallest swept detour limit (min) at which ALGORITHM serves every rider
{{sweep.plateau_min}} {{sweep.plateau_pairs}}   detour limit where B stops growing, and its size
{{constricted.NAME.riders|seats}}   size of the constricted set S and seats(N(S)) (app/constricted.py)
{{bstats.NAME.KEY}}        a number from compatibility.b_stats on scenario NAME (default settings):
                           pairs, density, avgRiderDegree, components, drivers, riders, seats

Filters (optional, after "|"):
    pct  -> value x 100, 1 decimal     ({{normal.flow.b_density|pct}} -> 85.1)
    s1   -> milliseconds as seconds, 1 decimal ({{normal.flow.runtime_ms|s1}} -> 0.4)
Default formatting: whole numbers get thousands separators (1532 -> 1,532); other values are
printed exactly as in the csv (64.0 stays 64.0).
"""

from __future__ import annotations

import csv
import json
import re
import sys
from functools import lru_cache
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
METRICS = ROOT / "results" / "metrics.csv"
PATTERN = re.compile(r"\{\{\s*([^}|]+?)\s*(?:\|\s*(\w+)\s*)?\}\}")


class PlaceholderError(Exception):
    pass


@lru_cache(maxsize=1)
def _rows() -> dict[tuple[str, str], dict]:
    with open(METRICS, newline="") as f:
        return {(r["run"], r["algorithm"]): r for r in csv.DictReader(f)}


def _fmt(raw) -> str:
    s = str(raw)
    if re.fullmatch(r"-?\d+", s):
        return f"{int(s):,}"
    return s


@lru_cache(maxsize=None)
def _graph_facts(name: str) -> dict:
    """Constricted set and B statistics for one scenario with default settings (uses app/)."""
    sys.path.insert(0, str(ROOT))
    from app.compatibility import b_stats
    from app.constricted import find_constricted_set
    from app.pipeline import load_scenario, prepare
    sc = load_scenario(name)
    B = prepare(sc).B
    res = find_constricted_set(B, sc.drivers)
    stats = {k: v for k, v in b_stats(B).items() if isinstance(v, (int, float))}
    return {"constricted": {"riders": res["size"], "seats": res["seats"]}, "bstats": stats}


@lru_cache(maxsize=1)
def _test_count() -> int:
    import subprocess
    out = subprocess.run([sys.executable, "-m", "pytest", "--collect-only", "-q"], cwd=ROOT,
                         capture_output=True, text=True).stdout
    m = re.search(r"(\d+) tests? collected", out)
    if not m:
        raise PlaceholderError("could not count tests with pytest --collect-only")
    return int(m.group(1))


def lookup(key: str):
    """The raw value for a placeholder key (without filter), or PlaceholderError."""
    parts = key.split(".")
    rows = _rows()
    if len(parts) == 3 and (parts[0], parts[1]) in rows:
        row = rows[(parts[0], parts[1])]
        if parts[2] not in row:
            raise PlaceholderError(f"no column '{parts[2]}' in results/metrics.csv")
        return row[parts[2]]
    if parts[0] == "scenario" and len(parts) == 3:
        path = ROOT / "data" / "scenarios" / f"{parts[1]}.json"
        if path.exists():
            sc = json.loads(path.read_text())
            vals = {"drivers": len(sc["drivers"]), "riders": len(sc["riders"]),
                    "seats": sum(d["seats"] for d in sc["drivers"])}
            if parts[2] in vals:
                return vals[parts[2]]
    if parts[0] == "graph" and len(parts) == 2:
        g = json.loads((ROOT / "data" / "roads.json").read_text())
        vals = {"nodes": len(g["nodes"]), "edges": len(g["edges"]), "radius_km": round(g["radius_m"] / 1000)}
        if parts[1] in vals:
            return vals[parts[1]]
    if key == "tests.count":
        return _test_count()
    if key == "runs.count":
        return len({run for run, _ in rows})
    if parts[0] == "sweep":
        sweep = sorted({run for run, _ in rows if run.startswith("sweep_")})
        if len(parts) == 3 and parts[1] == "full":
            for run in sweep:
                r = rows.get((run, parts[2]))
                if r and r["riders_matched"] == r["riders_total"]:
                    return int(float(r["max_detour_min"]))
        if key in ("sweep.plateau_min", "sweep.plateau_pairs"):
            top = max(int(rows[(run, "flow")]["b_pairs"]) for run in sweep)
            first = next(run for run in sweep if int(rows[(run, "flow")]["b_pairs"]) == top)
            return int(float(rows[(first, "flow")]["max_detour_min"])) if key.endswith("min") else top
    if parts[0] in ("constricted", "bstats") and len(parts) == 3:
        if (ROOT / "data" / "scenarios" / f"{parts[1]}.json").exists():
            facts = _graph_facts(parts[1])[parts[0]]
            if parts[2] in facts:
                return facts[parts[2]]
    raise PlaceholderError(f"unknown placeholder {{{{{key}}}}}")


def value(key: str, filt: str | None = None) -> str:
    raw = lookup(key)
    if filt is None:
        return _fmt(raw)
    if filt == "pct":
        return f"{float(raw) * 100:.1f}"
    if filt == "s1":
        return f"{float(raw) / 1000:.1f}"
    raise PlaceholderError(f"unknown filter '|{filt}' in {{{{{key}|{filt}}}}}")


def fill(text: str, where: str = "") -> str:
    """Replace every placeholder in `text`; raise PlaceholderError naming `where` on the first bad one."""
    def sub(m: re.Match) -> str:
        try:
            return value(m.group(1), m.group(2))
        except PlaceholderError as e:
            raise PlaceholderError(f"{where}: {e}") from None
    out = PATTERN.sub(sub, text)
    if "{{" in out or "}}" in out:
        raise PlaceholderError(f"{where}: malformed placeholder near: {out[out.find('{{') - 20:][:60]!r}")
    return out


if __name__ == "__main__":  # quick check: python scripts/placeholders.py "{{normal.flow.riders_matched}}"
    for arg in sys.argv[1:]:
        print(fill(arg, "command line"))

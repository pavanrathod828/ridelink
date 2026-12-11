"""Run every experiment and write the results that the README, slides and report use.

    python scripts/run_scenarios.py        (needs requirements-dev.txt for matplotlib)

Runs all three algorithms (greedy, flow, stable) on:
  * tiny, normal, scarce, clustered, spread, greedy_trap
  * normal + rush hour
  * normal + each of the 3 preset road closures
  * a detour sweep on normal: max detour 0, 2, 4, ... 20 minutes

Writes
  results/metrics.csv          one row per (run, algorithm)
  results/summary.md           the tables below, ready to paste into the README / report
  results/detour_sweep.png     riders matched and total detour vs max detour
  results/compare_normal.png   the three algorithms on the normal scenario

Every number in the repo's results comes from this script. Nothing is typed in by hand.
(runtime_ms depends on the machine, so it changes slightly between runs.)
"""

from __future__ import annotations

import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from app.closures import preset_closures  # noqa: E402
from app.pipeline import MATCHERS, load_scenario, prepare, run_algorithm  # noqa: E402
from app.stability_check import whole_trip_blocking_pairs  # noqa: E402

RESULTS = ROOT / "results"
ALGS = list(MATCHERS)  # greedy, flow, stable
SCENARIOS = ["tiny", "normal", "scarce", "clustered", "spread", "greedy_trap"]
SWEEP = list(range(0, 21, 2))

FIELDS = [
    "run", "scenario", "condition", "algorithm", "max_detour_min",
    "riders_total", "riders_matched", "matched_pct", "seats_total", "seats_filled_pct",
    "total_detour_min", "avg_detour_min", "car_trips_removed", "miles_saved",
    "blocking_pairs", "blocking_pairs_whole_trip", "matched_before_repair", "repair_iterations", "edges_removed_by_repair",
    "b_pairs", "b_density", "degree0_riders", "b_components",
    "riders_saving_money", "riders_reassigned_vs_baseline", "runtime_ms",
]


def whole_trip(prep, res) -> int:
    """Removed pairs that would fit in the driver's final car with both sides preferring each other."""
    sc = prep.scenario
    n, _ = whole_trip_blocking_pairs(prep.B, res.removedEdges, res.assignments, sc.drivers, sc.riders,
                                     prep.node_of, prep.tt, prep.campus, prep.max_detour_override)
    return n


def row(run, scenario, condition, alg, max_detour, res, prep, baseline=None) -> dict:
    m = res.metrics
    reassigned = ""
    if baseline is not None:
        # Riders whose driver changed (or who gained / lost a ride) compared with plain `normal`.
        before = {r: d for d, rs in baseline.assignments.items() for r in rs}
        after = {r: d for d, rs in res.assignments.items() for r in rs}
        reassigned = sum(1 for r in set(before) | set(after) if before.get(r) != after.get(r))
    return {
        "run": run, "scenario": scenario, "condition": condition, "algorithm": alg,
        "max_detour_min": max_detour,
        "riders_total": m["ridersTotal"], "riders_matched": m["ridersMatched"], "matched_pct": m["matchedPct"],
        "seats_total": m["seatsTotal"], "seats_filled_pct": m["seatsFilledPct"],
        "total_detour_min": m["totalDetourMin"], "avg_detour_min": m["avgDetourMin"],
        "car_trips_removed": m["carTripsRemoved"], "miles_saved": m["milesSaved"],
        "blocking_pairs": m["blockingPairs"], "blocking_pairs_whole_trip": whole_trip(prep, res),
        "matched_before_repair": m["matchedBeforeRepair"],
        "repair_iterations": m["repairIterations"], "edges_removed_by_repair": m["edgesRemovedByRepair"],
        "b_pairs": m["bPairs"], "b_density": m["bDensity"], "degree0_riders": m["degree0Riders"],
        "b_components": m["bComponents"], "riders_saving_money": m["ridersSavingMoney"],
        "riders_reassigned_vs_baseline": reassigned, "runtime_ms": m["runtimeMs"],
    }


def run_all() -> list[dict]:
    rows: list[dict] = []

    # 1. Every committed scenario, default settings (each driver's own max detour = 10 min).
    baseline = {}
    for name in SCENARIOS:
        prep = prepare(load_scenario(name))
        for alg in ALGS:
            res = run_algorithm(prep, alg)
            rows.append(row(name, name, "default", alg, 10, res, prep))
            if name == "normal":
                baseline[alg] = res

    normal = load_scenario("normal")

    # 2. Rush hour.
    prep = prepare(normal, rush_hour=True)
    for alg in ALGS:
        rows.append(row("normal_rush_hour", "normal", "rush hour x1.5", alg, 10, run_algorithm(prep, alg), prep,
                        baseline[alg]))

    # 3. Each preset closure.
    for c in preset_closures():
        prep = prepare(normal, closed_roads=c["edges"])
        for alg in ALGS:
            rows.append(row(f"normal_closure_{c['id']}", "normal", c["name"], alg, 10,
                            run_algorithm(prep, alg), prep, baseline[alg]))

    # 4. Detour sweep.
    for minutes in SWEEP:
        prep = prepare(normal, max_detour_override=minutes)
        for alg in ALGS:
            rows.append(row(f"sweep_{minutes:02d}", "normal", f"max detour {minutes} min", alg, minutes,
                            run_algorithm(prep, alg), prep))
    return rows


def write_csv(rows: list[dict]) -> Path:
    RESULTS.mkdir(exist_ok=True)
    path = RESULTS / "metrics.csv"
    with path.open("w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=FIELDS)
        w.writeheader()
        w.writerows(rows)
    return path


# ---------------------------------------------------------------- tables
def md_table(headers: list[str], body: list[list]) -> str:
    lines = ["| " + " | ".join(headers) + " |", "|" + "|".join("---" for _ in headers) + "|"]
    lines += ["| " + " | ".join(str(x) for x in r) + " |" for r in body]
    return "\n".join(lines)


def summary(rows: list[dict]) -> str:
    def pick(run, alg):
        return next(r for r in rows if r["run"] == run and r["algorithm"] == alg)

    out = ["# RideLink results (generated by scripts/run_scenarios.py)\n",
           "Every matching is repaired until every driver's full route passes the detour and arrival checks.\n",
           "* **blocking pairs (reduced B):** blocking pairs of the final matching, judged on B after repair.",
           "* **blocking pairs (whole-trip rule):** pairs that repair REMOVED from B but that would block anyway:",
           "  the rider prefers the driver (or has no ride), and the driver can either add the rider to a free",
           "  seat or swap out a rider it likes less, with the new car passing both full-route checks.",
           "  The two columns do not overlap; add them for the total.\n"]

    out.append("## All scenarios\n")
    body = []
    for name in SCENARIOS:
        for alg in ALGS:
            r = pick(name, alg)
            body.append([name, alg, f"{r['riders_matched']}/{r['riders_total']} ({r['matched_pct']}%)",
                         r["seats_filled_pct"], r["total_detour_min"], r["avg_detour_min"], r["blocking_pairs"],
                         r["blocking_pairs_whole_trip"],
                         f"{r['repair_iterations']} / {r['edges_removed_by_repair']}", r["miles_saved"],
                         r["b_pairs"], r["degree0_riders"]])
    out.append(md_table(["scenario", "algorithm", "riders matched", "seats filled %", "total detour (min)",
                         "avg detour / rider (min)", "blocking pairs (reduced B)", "blocking pairs (whole-trip rule)",
                         "repair rounds / edges removed",
                         "miles saved", "B pairs", "degree-0 riders"], body))

    out.append("\n## normal: rush hour and road closures (vs plain normal)\n")
    body = []
    for alg in ALGS:
        r = pick("normal", alg)
        body.append(["none", alg, r["riders_matched"], r["total_detour_min"], r["blocking_pairs"],
                     r["blocking_pairs_whole_trip"], r["b_pairs"],
                     f"{r['repair_iterations']} / {r['edges_removed_by_repair']}", "-"])
    for run in ["normal_rush_hour"] + [f"normal_closure_{c['id']}" for c in preset_closures()]:
        for alg in ALGS:
            r = pick(run, alg)
            body.append([r["condition"], alg, r["riders_matched"], r["total_detour_min"], r["blocking_pairs"],
                         r["blocking_pairs_whole_trip"], r["b_pairs"], f"{r['repair_iterations']} / {r['edges_removed_by_repair']}",
                         r["riders_reassigned_vs_baseline"]])
    out.append(md_table(["condition", "algorithm", "riders matched", "total detour (min)",
                         "blocking pairs (reduced B)", "blocking pairs (whole-trip rule)",
                         "B pairs", "repair rounds / edges removed", "riders reassigned"], body))

    out.append("\n## Detour sweep on normal (riders matched / total detour min)\n")
    body = []
    for minutes in SWEEP:
        cells = [minutes, pick(f"sweep_{minutes:02d}", "flow")["b_pairs"]]
        for alg in ALGS:
            r = pick(f"sweep_{minutes:02d}", alg)
            cells.append(f"{r['riders_matched']} / {r['total_detour_min']}")
        body.append(cells)
    out.append(md_table(["max detour (min)", "B pairs"] + ALGS, body))
    return "\n".join(out) + "\n"


# ---------------------------------------------------------------- charts
COLORS = {"greedy": "#8c5a00", "flow": "#0e5c3a", "stable": "#1f5fbf"}


def charts(rows: list[dict]) -> None:
    import matplotlib

    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    # Detour sweep: riders matched and total detour vs the detour limit.
    fig, axes = plt.subplots(1, 2, figsize=(11, 4.2))
    for alg in ALGS:
        pts = sorted((r["max_detour_min"], r) for r in rows if r["run"].startswith("sweep_") and r["algorithm"] == alg)
        xs = [p[0] for p in pts]
        axes[0].plot(xs, [p[1]["riders_matched"] for p in pts], marker="o", color=COLORS[alg], label=alg)
        axes[1].plot(xs, [p[1]["total_detour_min"] for p in pts], marker="o", color=COLORS[alg], label=alg)
    axes[0].set(title="Riders matched (of 60)", xlabel="max detour allowed (min)", ylabel="riders")
    axes[1].set(title="Total detour driven", xlabel="max detour allowed (min)", ylabel="minutes")
    for ax in axes:
        ax.grid(alpha=0.3)
        ax.legend()
    fig.suptitle("Detour sweep on the normal scenario (30 drivers, 60 riders)")
    fig.tight_layout()
    fig.savefig(RESULTS / "detour_sweep.png", dpi=150)
    plt.close(fig)

    # The three algorithms on normal.
    metrics = [("riders_matched", "Riders matched"), ("total_detour_min", "Total detour (min)"),
               ("avg_detour_min", "Detour per rider (min)"), ("blocking_pairs", "Blocking pairs")]
    fig, axes = plt.subplots(1, 4, figsize=(13, 3.8))
    normal_rows = {r["algorithm"]: r for r in rows if r["run"] == "normal"}
    for ax, (key, title) in zip(axes, metrics):
        vals = [normal_rows[a][key] for a in ALGS]
        bars = ax.bar(ALGS, vals, color=[COLORS[a] for a in ALGS])
        ax.bar_label(bars, labels=[str(v) for v in vals])
        ax.set_title(title)
        ax.margins(y=0.15)
    fig.suptitle("Greedy vs min-cost flow vs stable on the normal scenario")
    fig.tight_layout()
    fig.savefig(RESULTS / "compare_normal.png", dpi=150)
    plt.close(fig)


def main() -> None:
    rows = run_all()
    path = write_csv(rows)
    text = summary(rows)
    (RESULTS / "summary.md").write_text(text)
    charts(rows)
    print(text)
    print(f"wrote {path.relative_to(ROOT)} ({len(rows)} rows), results/summary.md, "
          "results/detour_sweep.png, results/compare_normal.png")


if __name__ == "__main__":
    main()

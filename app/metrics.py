"""Numbers that describe one matching run (shown in the UI and written to results/metrics.csv).

  ridersMatched / matchedPct  riders with a ride in the final (repaired) matching
  seatsFilledPct              matched riders / total seats offered
  totalDetourMin              sum over drivers of (route time - solo time), minutes
  avgDetourMin                totalDetourMin / ridersMatched (extra driving per rider served)
  carTripsRemoved             = ridersMatched (each rider would otherwise drive alone)
  milesSaved                  sum over cars of (driver solo + riders' solo miles - route miles)
  blockingPairs               blocking pairs of the FINAL matching, judged on the reduced B (stability_check.py)
  matchedBeforeRepair         riders the matcher served on the original B (before any route repair)
  repairIterations            how many times the matcher was rerun on a reduced B (routing.py)
  edgesRemovedByRepair        (driver, rider) edges deleted from B because a full route failed
  bPairsAfterRepair           edges left in B after repair
  bPairs, bDensity, degree0Riders, bComponents   statistics of B (compatibility.py)
  runtimeMs                   whole pipeline for this request, matchMs = matcher only
"""

from __future__ import annotations


def compute_metrics(*, n_riders: int, seats_total: int, final: dict, route_rows: list[dict],
                    blocking_count: int, repair, bstats: dict,
                    runtime_ms: float, match_ms: float, dijkstra_runs: int) -> dict:
    matched = sum(len(rs) for rs in final.values())
    cars = [r for r in route_rows if r["riders"]]  # drivers who carry at least one rider
    total_detour_min = sum(r["detourMin"] for r in cars)
    miles_saved = sum(r["soloMilesAll"] - r["miles"] for r in cars)

    return {
        "ridersMatched": matched,
        "ridersTotal": n_riders,
        "matchedPct": round(100 * matched / n_riders, 1) if n_riders else 0.0,
        "seatsTotal": seats_total,
        "seatsFilledPct": round(100 * matched / seats_total, 1) if seats_total else 0.0,
        "driversUsed": len(cars),
        "totalDetourMin": round(total_detour_min, 1),
        "avgDetourMin": round(total_detour_min / matched, 2) if matched else 0.0,
        "carTripsRemoved": matched,
        "milesSaved": round(miles_saved, 1) + 0.0,  # + 0.0 turns -0.0 into 0.0
        "blockingPairs": blocking_count,
        "matchedBeforeRepair": sum(len(rs) for rs in repair.first_matching.values()),
        "repairIterations": repair.iterations,
        "edgesRemovedByRepair": len(repair.removed_edges),
        "bPairsAfterRepair": repair.B.number_of_edges(),
        "bPairs": bstats["pairs"],
        "bDensity": bstats["density"],
        "degree0Riders": len(bstats["degree0Riders"]),
        "bComponents": bstats["components"],
        "runtimeMs": round(runtime_ms, 1),
        "matchMs": round(match_ms, 2),
        "dijkstraRuns": dijkstra_runs,
    }

"""Numbers that describe one matching run (shown in the UI and written to results/metrics.csv).

  ridersMatched / matchedPct  riders with a ride after the full-route check
  seatsFilledPct              matched riders / total seats offered
  totalDetourMin              sum over drivers of (route time - solo time), minutes
  avgDetourMin                totalDetourMin / ridersMatched (extra driving per rider served)
  carTripsRemoved             = ridersMatched (each rider would otherwise drive alone)
  milesSaved                  sum over cars of (driver solo + riders' solo miles - route miles)
  blockingPairs               blocking pairs in the matcher's output (stability_check.py)
  droppedByRouteCheck         riders removed by routing.py's full-route check
  bPairs, bDensity, degree0Riders, bComponents   statistics of B (compatibility.py)
  runtimeMs                   whole pipeline for this request, matchMs = matcher only
"""

from __future__ import annotations


def compute_metrics(*, n_riders: int, seats_total: int, final: dict, route_rows: list[dict],
                    blocking_count: int, dropped: list[str], matched_before: int, bstats: dict,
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
        "matchedBeforeRouteCheck": matched_before,
        "droppedByRouteCheck": len(dropped),
        "bPairs": bstats["pairs"],
        "bDensity": bstats["density"],
        "degree0Riders": len(bstats["degree0Riders"]),
        "bComponents": bstats["components"],
        "runtimeMs": round(runtime_ms, 1),
        "matchMs": round(match_ms, 2),
        "dijkstraRuns": dijkstra_runs,
    }

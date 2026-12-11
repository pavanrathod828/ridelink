"""Split each car's gas cost, and check that every rider has a reason to join.

Rule
----
* Trip cost = route miles x GAS_RATE_PER_MILE (default $0.18/mile).
* Each person's "solo miles" = the length of their own fastest path to campus.
* Each RIDER pays a share proportional to their solo miles:
      rider pays = trip cost x rider solo miles / (driver solo miles + sum of riders' solo miles)
  and the DRIVER pays the rest.
* Incentive check: a rider "saves money" if they pay less than driving alone
  (their solo miles x rate). We also report the same check for the driver.

This links to strategic behavior: if a rider paid more than driving alone, they
would simply not join, and the carpool would not form.
"""

from __future__ import annotations

GAS_RATE_PER_MILE = 0.18
METERS_PER_MILE = 1609.344


def share_costs(driver_id: str, rider_ids: list[str], route_miles: float, solo_miles: dict[str, float],
                rate: float = GAS_RATE_PER_MILE) -> list[dict]:
    """One row per person in the car (driver first)."""
    trip_cost = route_miles * rate
    total_solo = solo_miles[driver_id] + sum(solo_miles[r] for r in rider_ids)

    rows = []
    rider_total = 0.0
    for r in rider_ids:
        pays = trip_cost * solo_miles[r] / total_solo if total_solo > 0 else 0.0
        rider_total += pays
        rows.append(_row(driver_id, r, "rider", solo_miles[r], pays, rate))
    driver_pays = trip_cost - rider_total
    rows.insert(0, _row(driver_id, driver_id, "driver", solo_miles[driver_id], driver_pays, rate))
    return rows


def _row(driver_id, person_id, role, solo, pays, rate) -> dict:
    solo_cost = solo * rate
    return {
        "driverId": driver_id,
        "personId": person_id,
        "role": role,
        "soloMiles": round(solo, 2),
        "paysUsd": round(pays, 2),
        "soloCostUsd": round(solo_cost, 2),
        "savesMoney": pays < solo_cost,
    }

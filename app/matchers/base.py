"""Common interface for every matcher, plus the preference orders used by stable matching.

Every matcher has the same signature:

    match(B, drivers, riders) -> {driverId: [riderIds]}

  B       : the compatibility graph (edges carry detour_s and arrival_s)
  drivers : list of models.Driver (we use .id and .seats)
  riders  : list of models.Rider  (we use .id)

Every driver appears in the result (possibly with an empty list), no driver gets
more riders than seats, and each rider appears at most once.

Preferences (used by Gale-Shapley and by the blocking-pair checker)
  * A rider prefers the driver that gets them to campus EARLIEST
    (arrival_s on the B edge), ties broken by driver id.
  * A driver prefers the rider with the SMALLEST detour, ties broken by rider id.
Lower key = more preferred.
"""

from __future__ import annotations

import networkx as nx

Matching = dict[str, list[str]]


def rider_key(B: nx.Graph, rider_id: str, driver_id: str) -> tuple:
    """How much rider_id likes driver_id (lower = better)."""
    return (B[driver_id][rider_id]["arrival_s"], driver_id)


def driver_key(B: nx.Graph, driver_id: str, rider_id: str) -> tuple:
    """How much driver_id likes rider_id (lower = better)."""
    return (B[driver_id][rider_id]["detour_s"], rider_id)


def empty_matching(drivers) -> Matching:
    return {d.id: [] for d in drivers}

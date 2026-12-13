# Results

Every number comes from [results/metrics.csv](../results/metrics.csv), written by
`python scripts/run_scenarios.py`. The complete tables are in
[results/summary.md](../results/summary.md).

## By scenario

| Scenario | Algorithm | Riders matched | Total detour | Blocking pairs (reduced B) | Blocking pairs (whole-trip) | Repair rounds / pairs removed |
|---|---|---|---|---|---|---|
| `normal` | Greedy | 59/60 (98.3%) | 71.1 min | 379 | 0 | 1 / 1 |
| `normal` | Min-cost flow | 60/60 (100.0%) | 64.0 min | 396 | 0 | 0 / 0 |
| `normal` | Stable | 60/60 (100.0%) | 113.3 min | 0 | 2 | 10 / 25 |
| `scarce` | Greedy | 28/60 (46.7%) | 27.9 min | 14 | 0 | 0 / 0 |
| `scarce` | Min-cost flow | 28/60 (46.7%) | 22.0 min | 19 | 0 | 0 / 0 |
| `scarce` | Stable | 28/60 (46.7%) | 35.3 min | 0 | 0 | 0 / 0 |
| `greedy_trap` | Greedy | 1/2 (50.0%) | 0.0 min | 0 | 0 | 0 / 0 |
| `greedy_trap` | Min-cost flow | 2/2 (100.0%) | 5.2 min | 1 | 0 | 0 / 0 |
| `greedy_trap` | Stable | 1/2 (50.0%) | 0.0 min | 0 | 0 | 0 / 0 |

The two blocking-pair columns count different pairs; add them for the total
([what they mean](ARCHITECTURE.md#blocking-pairs)).

* **Min-cost flow** serves the most riders with the least detour on `normal`, and needed no repair there.
* **Stable** has zero blocking pairs in the reduced B and also serves all 60, but drives 77% more (113.3 vs 64.0 min): it needed 10 repair rounds and lost 25 pairs from B.
* **Greedy** serves 59 of 60 on `normal`.
* **`scarce`** (10 drivers, 28 seats, 60 riders): every algorithm serves 28, filling every seat. The constricted-set finder returns all 60 riders, whose compatible drivers have only 28 seats.
* **Flow is never beaten on riders served.** After repair it serves at least as many riders as greedy and stable in all 21 runs in `results/metrics.csv`. This is observed, not proven.

## Detour sweep

Riders matched rises quickly, then levels off. Flow serves all 60 from a 6-minute limit, stable from 10 and greedy from 12. From 14 minutes up, B stops growing (1,667 pairs), because the arrival deadlines, not the detour limit, decide who is compatible.

![Riders matched and total detour on normal as the detour limit grows from 0 to 20 minutes](../results/detour_sweep.png)

## Rush hour and road closures

All on `normal`, compared with no closure.

| Condition | Compatible pairs | Riders matched (greedy / flow / stable) | Riders reassigned (greedy / flow / stable) |
|---|---|---|---|
| None | 1,532 | 59 / 60 / 60 | (baseline) |
| Rush hour (×1.5) | 989 | 56 / 60 / 57 | 14 / 10 / 24 |
| Bellflower Blvd closed, Atherton St to 7th St (18 directed segments) | 1,512 | 59 / 60 / 59 | 13 / 10 / 24 |
| 7th St / CA-22 closed east of campus (28 segments) | 1,483 | 59 / 60 / 59 | 14 / 7 / 31 |
| I-405 closed near campus, Bellflower to Studebaker (14 segments) | 1,482 | 58 / 59 / 59 | 4 / 9 / 24 |

All three closures change the matching. Closing the I-405 costs one rider their ride under every algorithm. The 7th St / CA-22 closure reshuffles 31 riders under stable matching. Rush hour removes over a third of the compatible pairs: greedy falls to 56 and stable to 57, while flow still serves all 60.

## Limitations

* **One morning batch.** Matching runs once for the morning commute, not in real time, and there are no return trips.
* **Travel times come from speed limits** (typical speeds where OSM has none), not live traffic. Rush hour is a single factor of 1.5 on every road.
* **People are simulated.** The results show how the methods behave, not real CSULB demand.
* **The map covers 5 km around campus**, and campus is a single point.
* **Route repair is a heuristic.** It deletes one pair per broken car per round, and a deleted pair is never added back. So flow's "most riders" holds on the reduced B, not over every possible set of feasible car trips (finding that is a much harder problem).
* **Repair can hide blocking pairs.** A pair deleted during repair is never added back, even when it would fit in that driver's final car. The "whole-trip rule" column in `results/metrics.csv` counts these pairs. On the default scenarios, only stable on `normal` has any (2), so under the whole-trip rule that matching is not perfectly stable. They also appear at rush hour (stable 2, greedy 1) and at tight detour limits in the sweep (for example, 6 for flow at a 2-minute limit).
* **No accounts, safety checks, payments or preferences** (for example, gender or smoking).

## How we checked it

`pytest` runs 192 tests in about 20 seconds. Among other things, they check:

- Dijkstra on hand-worked graphs, and against NetworkX on 100 random graphs
- a hand-worked flow, a hand-worked Gale–Shapley run, and the greedy trap
- seat capacity for every algorithm and scenario, and that every final route is feasible
- that stable matching leaves no blocking pairs on the reduced B
- constricted sets, cost sharing and every API endpoint

See also the [results table notes](../results/report_table.md).

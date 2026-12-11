<!--
REPORT SECTION 5 of 7: Testing and Results
Owner: Role 7 (Testing, results and report editor). Word budget: ~200 words (plus Table 1).
Rewrite in your own words (Turnitin); numbers come from placeholders, never typed by hand.
When done, change the part line below to: status: rewritten by <your name>
The figure line at the bottom is {optional}: the build keeps it only if the body still fits in
2 pages (right now it does not fit, so the text points to results/detour_sweep.png instead).
Facts and sources: tests/ (test names say what they check; {{tests.count}} counts them);
results/summary.md and results/metrics.csv for every result; constricted set on scarce
({{constricted.scarce.riders}} riders vs {{constricted.scarce.seats}} seats, app/constricted.py).
-->
# Testing and Results

<!-- part: Role 7 | status: AI draft -->
All {{tests.count}} pytest tests pass. They compare our Dijkstra with NetworkX on 100 random graphs, check hand-worked cases, the greedy failure case and seat capacity, confirm that stable matching has no blocking pairs after repair on five scenarios, and confirm that min-cost flow serves at least as many riders as the other matchers on every committed scenario.

| Scenario | Greedy | Flow | Stable |
|---|---|---|---|
| normal ({{scenario.normal.drivers}} drivers, {{scenario.normal.riders}} riders) | {{normal.greedy.riders_matched}} ({{normal.greedy.total_detour_min}}) | {{normal.flow.riders_matched}} ({{normal.flow.total_detour_min}}) | {{normal.stable.riders_matched}} ({{normal.stable.total_detour_min}}) |
| scarce ({{scenario.scarce.drivers}} drivers, {{scenario.scarce.seats}} seats) | {{scarce.greedy.riders_matched}} ({{scarce.greedy.total_detour_min}}) | {{scarce.flow.riders_matched}} ({{scarce.flow.total_detour_min}}) | {{scarce.stable.riders_matched}} ({{scarce.stable.total_detour_min}}) |
| spread | {{spread.greedy.riders_matched}} ({{spread.greedy.total_detour_min}}) | {{spread.flow.riders_matched}} ({{spread.flow.total_detour_min}}) | {{spread.stable.riders_matched}} ({{spread.stable.total_detour_min}}) |
| greedy_trap ({{scenario.greedy_trap.riders}} riders) | {{greedy_trap.greedy.riders_matched}} ({{greedy_trap.greedy.total_detour_min}}) | {{greedy_trap.flow.riders_matched}} ({{greedy_trap.flow.total_detour_min}}) | {{greedy_trap.stable.riders_matched}} ({{greedy_trap.stable.total_detour_min}}) |
| normal, rush hour | {{normal_rush_hour.greedy.riders_matched}} ({{normal_rush_hour.greedy.total_detour_min}}) | {{normal_rush_hour.flow.riders_matched}} ({{normal_rush_hour.flow.total_detour_min}}) | {{normal_rush_hour.stable.riders_matched}} ({{normal_rush_hour.stable.total_detour_min}}) |
| normal, I-405 closed | {{normal_closure_i405.greedy.riders_matched}} ({{normal_closure_i405.greedy.total_detour_min}}) | {{normal_closure_i405.flow.riders_matched}} ({{normal_closure_i405.flow.total_detour_min}}) | {{normal_closure_i405.stable.riders_matched}} ({{normal_closure_i405.stable.total_detour_min}}) |

*Table 1. Riders matched (total detour in minutes) after route repair. Source: results/summary.md.*

On normal, flow served all {{normal.flow.riders_matched}} riders with the least detour; stable also served {{normal.stable.riders_matched}} with no blocking pairs on the repaired graph (greedy {{normal.greedy.blocking_pairs}}, flow {{normal.flow.blocking_pairs}}) but drove {{normal.stable.total_detour_min}} minutes of detour. On scarce, the constricted set is all {{constricted.scarce.riders}} riders against {{constricted.scarce.seats}} seats, so all three fill the {{scenario.scarce.seats}} seats. Rush hour cut B from {{normal.flow.b_pairs}} to {{normal_rush_hour.flow.b_pairs}} pairs. In the detour sweep (results/detour_sweep.png), flow serves all {{normal.flow.riders_total}} riders from a {{sweep.full.flow}}-minute limit, stable from {{sweep.full.stable}} and greedy from {{sweep.full.greedy}}.

![Figure 1. Detour sweep on normal. Source: results/detour_sweep.png.](results/detour_sweep.png){optional}
<!-- end of part -->

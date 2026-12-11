<!--
REPORT SECTION 6 of 7: Evaluation (strengths, limitations, improvements)
Owners: Role 5 writes Part A (strengths and the stable-vs-optimal trade-off);
        Role 1 writes Part B (limitations and improvements).
Word budget: ~120 words in total.
Rewrite in your own words (Turnitin); numbers come from placeholders, never typed by hand.
Edit only your part: the lines between your "part" line and its "end of part" line (keep both;
they stop merge conflicts). When done, change your part line to: status: rewritten by <your name>
Facts and sources: results/metrics.csv (all runs); README.md "Limitations";
docs/TEAM_TASKS.md "Q&A gotchas" (repair is a heuristic; whole-trip rule).
-->
# Evaluation

<!-- part: Role 5 | status: AI draft -->
Min-cost flow matched the most riders, tied or ahead, in all {{runs.count}} runs (observed, not proven), and stable matching had no blocking pairs on the repaired graph in every run. The trade-off is efficiency against stability: on normal, stable drove {{normal.stable.total_detour_min}} minutes of detour against flow's {{normal.flow.total_detour_min}}.
<!-- end of part -->
<!-- part: Role 1 | status: AI draft -->
Limitations: a single morning batch, speed-limit travel times instead of live traffic, and simulated people. Route repair is a heuristic that never restores a removed pair, so flow is optimal only on the reduced graph, and under the whole-trip rule stable has {{normal.stable.blocking_pairs_whole_trip}} hidden blocking pairs on normal. Natural improvements are live travel times, return trips, and re-adding removed pairs that fit a driver's final car.
<!-- end of part -->

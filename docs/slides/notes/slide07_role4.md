<!--
SPEAKER NOTES for slide 7 (Role 4). Slide text is in docs/slides/slides.yaml (id: 7).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 4 | status: AI draft -->
## Talking points

We turn B into a flow network where one unit of flow is one rider getting a ride. The source feeds each driver with capacity equal to its seats. Each compatible pair is an edge of capacity one whose cost is the detour in whole seconds. Each rider reaches the sink with capacity one, so nobody rides twice. Maximum flow gives the most riders; among maximum flows, minimum cost gives the least total detour. On normal, flow serves all {{normal.flow.riders_matched}} riders with {{normal.flow.total_detour_min}} minutes of detour, while greedy serves {{normal.greedy.riders_matched}} with {{normal.greedy.total_detour_min}}.

## Likely questions

**Q:** Why integer costs?
**A:** NetworkX's min-cost flow (network simplex) is only exact with integers, so detours are stored in whole seconds.

**Q:** Is the repaired result still optimal?
**A:** Flow is optimal on the reduced B it ends with. Repair is a heuristic, so we do not claim optimality over every possible set of feasible trips.

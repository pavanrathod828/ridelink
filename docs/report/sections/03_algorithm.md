<!--
REPORT SECTION 3 of 7: Application and Algorithm
Owners: Role 3 writes Part A (stages 1-2: shortest paths, building B);
        Role 4 writes Part B (stages 3-4: matchers, routes and repair). Stable matching is Role 5's
        code, but the plan gives this paragraph to Role 4; ask Role 5 to check that sentence.
Word budget: ~250 words in total.
Rewrite in your own words (Turnitin); numbers come from placeholders, never typed by hand.
Edit only your part: the lines between your "part" line and its "end of part" line (keep both;
they stop merge conflicts). When done, change your part line to: status: rewritten by <your name>
Facts and sources: app/shortest_path.py, app/compatibility.py (detour and arrival rule),
app/matchers/greedy.py, min_cost_flow.py, stable.py, base.py (preferences), app/routing.py
(best_order, match_with_repair). Each file's docstring states the idea and complexity.
-->
# Application and Algorithm

<!-- part: Role 3 | status: AI draft -->
Stage 1 computes shortest paths with our own Dijkstra implementation (binary heap with lazy deletion, O(E log V) per run), run once from every home and pickup and once from campus on the reversed graph: |D| + |R| + 1 runs. Stage 2 builds B. With t(a, b) the shortest travel time and C the campus, detour(d, r) = t(d, r) + t(r, C) − t(d, C). A pair enters B if the detour is at most the driver's limit (10 minutes by default) and departAfter(d) + t(d, r) + t(r, C) ≤ min(arriveBy(d), arriveBy(r)).
<!-- end of part -->

<!-- part: Role 4 | status: AI draft -->
Stage 3 runs one of three matchers. Greedy takes B's edges in order of detour while the driver has a free seat and the rider is unmatched (O(E log E)); it is fast but not optimal. Min-cost max-flow links a source to each driver (capacity = seats), each driver to its compatible riders (capacity 1, cost = detour in seconds) and each rider to a sink (capacity 1); the maximum flow serves the most riders and the minimum cost gives the least total detour (NetworkX; Hagberg et al., 2008). Stable matching is many-to-one Gale–Shapley with riders proposing (Gale & Shapley, 1962): riders rank drivers by earliest arrival, drivers rank riders by smallest detour. Stage 4 keeps the fastest of each car's pickup orders (at most 24). Because B checks pairs one at a time, a full car can still break a limit; then the pair whose removal saves that driver the most time leaves B, and the same matcher reruns until every route is feasible.
<!-- end of part -->

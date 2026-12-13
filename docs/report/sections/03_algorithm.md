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

<!-- part: Role 4 | status: rewritten by An (James) Nguyen -->
RideLink tries three ways to match drivers and riders. Greedy starts with the shortest detour and takes a pair if the driver has a free seat and the rider still needs a ride. In min-cost max-flow, each driver's capacity equals their number of seats, and the cost of a pickup is its detour in seconds. Flow matches as many riders as possible, then minimizes total detour (Hagberg et al., 2008). In Gale–Shapley, riders propose to drivers in order of earliest arrival, and drivers prefer pickups with less detour (Gale & Shapley, 1962). The app then tests pickup orders for each car and keeps the fastest. If a route still exceeds a limit, RideLink removes the pair that saves the driver the most time and runs the same matcher again until every route meets the limits.
<!-- end of part -->

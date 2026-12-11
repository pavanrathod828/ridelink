<!--
REPORT SECTION 2 of 7: Network Perspective
Owners: Role 2 writes Part A (road graph G); Role 5 writes Part B (graph B and the CECS 427 link).
Word budget: ~180 words in total (about 90 each).
Rewrite in your own words (Turnitin); numbers come from placeholders, never typed by hand.
Edit only your part: the lines between your "part" line and its "end of part" line (keep both;
they stop merge conflicts). When done, change your part line to: status: rewritten by <your name>
Facts and sources: G built with OSMnx from OpenStreetMap, nodes/edges/weights, strongly connected
(app/graph_loader.py, scripts/build_map.py, data/roads.json); rush hour x1.5 (apply_conditions);
B bipartite, detour weight, b-matching (app/compatibility.py); B on normal ({{bstats.normal.*}},
{{normal.flow.b_pairs}}); CECS 427 concepts (README.md "CECS 427 concepts used").
-->
# Network Perspective

<!-- part: Role 2 | status: AI draft -->
The road graph G is a weighted, directed graph of the streets within {{graph.radius_km}} km of campus, built from OpenStreetMap data with OSMnx (OpenStreetMap contributors; Boeing, 2017). Nodes are intersections and edges are road segments (one-way streets stay one-way). Each edge weight is travel time in seconds, multiplied by 1.5 at rush hour. G has {{graph.nodes}} nodes and {{graph.edges}} edges in one strongly connected component; homes and pickups snap to the nearest intersection.
<!-- end of part -->

<!-- part: Role 5 | status: AI draft -->
The compatibility graph B is bipartite, with drivers on one side and riders on the other. An edge (d, r) means d can pick up r within d's detour limit with both arriving on time; its weight is the detour. Because a driver has several seats, the assignment is a b-matching. On the normal scenario ({{scenario.normal.drivers}} drivers, {{scenario.normal.riders}} riders, {{scenario.normal.seats}} seats), B has {{normal.flow.b_pairs}} edges and a density of {{normal.flow.b_density|pct}}%. The project applies bipartite matching, constricted sets (Hall's condition), max-flow and min-cut, and stable matching in matching markets (Easley & Kleinberg, 2010, Ch. 10).
<!-- end of part -->

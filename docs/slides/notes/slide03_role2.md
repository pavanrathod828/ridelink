<!--
SPEAKER NOTES for slide 3 (Role 2). Slide text is in docs/slides/slides.yaml (id: 3).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 2 | status: AI draft -->
## Talking points

G is a weighted, directed graph built from OpenStreetMap. Nodes are {{graph.nodes}} intersections within {{graph.radius_km}} km of campus, and edges are {{graph.edges}} road segments. One-way streets stay one-way. All nodes are in one strongly connected component, so every point can reach campus and get back. Each edge weight is travel time in seconds, length divided by speed, and rush hour multiplies every edge by 1.5. Homes and pickups snap to the nearest intersection. Campus snaps to the nearest two-way intersection, on Beach Drive.

## Likely questions

**Q:** Why a directed graph?
**A:** One-way streets: travel from a to b can differ from b to a.

**Q:** Does rush hour change routes?
**A:** No. Every edge is multiplied by the same 1.5, so the fastest path stays the same; times grow, so fewer pairs fit ({{normal.flow.b_pairs}} to {{normal_rush_hour.flow.b_pairs}} on normal).

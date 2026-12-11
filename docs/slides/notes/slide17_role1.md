<!--
SPEAKER NOTES for slide 17 (Role 1). Slide text is in docs/slides/slides.yaml (id: 17).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 1 | status: AI draft -->
## Talking points

Our main limitations. Matching runs once for the morning commute, with travel times from speed limits rather than live traffic. The people are simulated, the map covers {{graph.radius_km}} km, and campus is a single point. Route repair is a heuristic: it never puts a removed pair back, and the whole-trip rule finds {{normal.stable.blocking_pairs_whole_trip}} such pairs that would still block stable on normal. There are no accounts, safety checks, payments or rider preferences. Each card pairs a limitation with a next step.

## Likely questions

**Q:** Is flow optimal over every feasible set of trips?
**A:** No. It is optimal on the reduced B after repair; the best set of feasible car trips is a much harder problem we don't claim to solve.

**Q:** Do the results predict real CSULB demand?
**A:** No. The people are simulated, so the results show how the methods behave, not real demand.

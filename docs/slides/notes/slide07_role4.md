<!--
SPEAKER NOTES for slide 7 (Role 4). Slide text is in docs/slides/slides.yaml (id: 7).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 4 | status: rewritten by An (James) Nguyen -->
## Talking points

Let’s read the diagram from left to right. On the left, each driver can take as many riders as they have seats. In the middle, an arrow means that driver can pick up that rider. The cost is the extra driving time in seconds. R2 has two possible drivers, but the last arrow lets R2 get only one ride. Flow first tries to match as many riders as possible. If two plans match the same number of riders, it picks the one with less extra driving. In the normal scenario, Flow matched {{normal.flow.riders_matched}} riders, and Greedy matched {{normal.greedy.riders_matched}}.

## Likely questions

**Q:** Why integer costs?
**A:** NetworkX's min-cost flow (network simplex) is only exact with integers, so detours are stored in whole seconds.

**Q:** Is the repaired result still optimal?
**A:** Flow is optimal on the reduced B it ends with. Repair is a heuristic, so we do not claim optimality over every possible set of feasible trips.

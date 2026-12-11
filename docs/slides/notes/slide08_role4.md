<!--
SPEAKER NOTES for slide 8 (Role 4). Slide text is in docs/slides/slides.yaml (id: 8).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 4 | status: AI draft -->
## Talking points

After matching, each driver tries every pickup order, at most 4 factorial, which is 24, and keeps the fastest. B checks pairs one at a time, so a car with several riders can still break the detour or arrival limit on its whole trip. When that happens we repair: for each broken car, remove the one pair whose removal saves that driver the most time, rerun the same matcher, and repeat until every route passes. On normal, greedy needed {{normal.greedy.repair_iterations}} round, flow {{normal.flow.repair_iterations}}, and stable {{normal.stable.repair_iterations}} rounds that removed {{normal.stable.edges_removed_by_repair}} pairs.

## Likely questions

**Q:** Is repair optimal?
**A:** No. It removes one pair per broken car per round and never puts a pair back; the best set of feasible trips is a much harder problem.

**Q:** Does flow always serve the most riders after repair?
**A:** It did in all {{runs.count}} runs in results/metrics.csv and on every committed scenario in the tests, but it is observed, not guaranteed.

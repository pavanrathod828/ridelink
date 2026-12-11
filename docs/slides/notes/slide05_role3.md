<!--
SPEAKER NOTES for slide 5 (Role 3). Slide text is in docs/slides/slides.yaml (id: 5).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 3 | status: AI draft -->
## Talking points

B is bipartite: drivers on one side, riders on the other, and each edge's weight is the detour. Each driver has seats, so one driver can take several riders. On the normal scenario there are {{scenario.normal.drivers}} drivers, {{scenario.normal.riders}} riders and {{scenario.normal.seats}} seats. B has {{normal.flow.b_pairs}} compatible pairs, a density of {{normal.flow.b_density|pct}} percent, an average rider degree of {{bstats.normal.avgRiderDegree}}, no rider without a driver, and one connected component. The bold lines are the pairs min-cost flow matched. At rush hour B shrinks to {{normal_rush_hour.flow.b_pairs}} pairs.

## Likely questions

**Q:** Why is B so dense on normal?
**A:** The map covers {{graph.radius_km}} km and the detour limit is 10 minutes, so {{normal.flow.b_density|pct}}% of driver-rider pairs are compatible.

**Q:** What is a degree-0 rider?
**A:** A rider with no compatible driver. No algorithm can serve them.

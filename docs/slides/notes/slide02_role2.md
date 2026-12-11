<!--
SPEAKER NOTES for slide 2 (Role 2). Slide text is in docs/slides/slides.yaml (id: 2).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 2 | status: AI draft -->
## Talking points

CSULB is a commuter campus and most students drive alone. Many drivers pass close to other students' homes, but nobody knows who lives on whose route. RideLink pairs drivers with riders so that the most riders get a ride with the least extra driving. It is a network problem twice: the road graph G gives travel times, and a bipartite graph B says which driver and rider could share a ride. On the tiny scenario shown here, min-cost flow serves {{tiny.flow.riders_matched}} of the {{tiny.flow.riders_total}} riders.

## Likely questions

**Q:** Why is one rider on tiny left out?
**A:** That rider has no compatible driver at all: degree 0 in B (results/summary.md, degree-0 riders = {{tiny.flow.degree0_riders}}).

**Q:** Why is this a matching problem?
**A:** Each driver has a few seats, so assigning riders to drivers is a b-matching on the bipartite graph B; routes are built after the matching.

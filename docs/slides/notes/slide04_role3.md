<!--
SPEAKER NOTES for slide 4 (Role 3). Slide text is in docs/slides/slides.yaml (id: 4).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 3 | status: AI draft -->
## Talking points

We wrote our own Dijkstra with a binary heap and lazy deletion, which is O(E log V) per run. One run from each driver home and rider pickup gives the time from that person to any intersection. To get everyone's time to campus in one go, we run Dijkstra once from campus on the reversed graph. That is |D| + |R| + 1 runs. The detour is the extra time a driver spends to pick a rider up. A pair joins B only if the detour is within the driver's limit, 10 minutes by default, and both people still arrive on time.

## Likely questions

**Q:** Why Dijkstra and not BFS?
**A:** BFS counts edges. Our edges have different travel times, and weights are never negative, so Dijkstra is correct.

**Q:** How do you know it is right?
**A:** Tests compare it with NetworkX on 100 random graphs, plus hand-worked graphs (tests/test_dijkstra.py).

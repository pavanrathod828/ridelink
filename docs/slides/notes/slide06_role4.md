<!--
SPEAKER NOTES for slide 6 (Role 4). Slide text is in docs/slides/slides.yaml (id: 6).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 4 | status: AI draft -->
## Talking points

Greedy sorts every edge of B by detour, smallest first, and takes a pair if the driver still has a seat and the rider is still free. It runs in O(E log E): fast, but not optimal. The greedy_trap scenario shows why. Rider A can ride with either driver, but Rider B must arrive early and only D1 works for her. Greedy gives D1's single seat to Rider A because that detour is smaller, and Rider B gets nothing. Min-cost flow serves both riders.

## Likely questions

**Q:** When is greedy as good as flow?
**A:** When there are plenty of seats and riders don't compete for the same driver. It loses when seats are scarce or a rider has only one option.

**Q:** Why does greedy show 0 detour here?
**A:** It served only one rider, with no extra driving; flow serves {{greedy_trap.flow.riders_matched}} riders for {{greedy_trap.flow.total_detour_min}} minutes in total (results/summary.md).

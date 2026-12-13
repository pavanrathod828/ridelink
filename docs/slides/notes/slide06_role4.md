<!--
SPEAKER NOTES for slide 6 (Role 4). Slide text is in docs/slides/slides.yaml (id: 6).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 4 | status: rewritten by An (James) Nguyen -->
## Talking points

Greedy starts with the pickup that adds the least driving time. Here, Rider A is already on Dana’s way to campus, so Greedy fills Dana's only seat with Rider A. Rider B can only ride with Dana because Marco leaves too late. Once Dana’s seat is taken, B has no other ride. You can see the result on the right: Greedy matches {{greedy_trap.greedy.riders_matched}} rider, and Flow matches {{greedy_trap.flow.riders_matched}} riders. So how does Flow find room for both?

## Likely questions

**Q:** When is greedy as good as flow?
**A:** When there are plenty of seats and riders don't compete for the same driver. It loses when seats are scarce or a rider has only one option.

**Q:** Why does greedy show 0 detour here?
**A:** It served only one rider, with no extra driving; flow serves {{greedy_trap.flow.riders_matched}} riders for {{greedy_trap.flow.total_detour_min}} minutes in total (results/summary.md).

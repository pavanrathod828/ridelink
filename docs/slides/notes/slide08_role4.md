<!--
SPEAKER NOTES for slide 8 (Role 4). Slide text is in docs/slides/slides.yaml (id: 8).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 4 | status: rewritten by An (James) Nguyen -->
## Talking points

Once we’ve matched the riders, we still have to check each car’s whole trip. Two pickups can work on their own, but doing both might make the car late. The app tries the pickup orders and keeps the fastest route. If that route still goes over a limit, we drop the driver-rider pair whose removal saves that driver the most time and run the same matching algorithm again. At the bottom, the first number shows how many repair rounds we ran, and the second shows how many pairs we removed. In this run, Flow needed no repair.

## Likely questions

**Q:** Is repair optimal?
**A:** No. It removes one pair per broken car per round and never puts a pair back; the best set of feasible trips is a much harder problem.

**Q:** Does flow always serve the most riders after repair?
**A:** It did in all {{runs.count}} runs in results/metrics.csv and on every committed scenario in the tests, but it is observed, not guaranteed.

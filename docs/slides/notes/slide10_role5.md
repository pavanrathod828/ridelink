<!--
SPEAKER NOTES for slide 10 (Role 5). Slide text is in docs/slides/slides.yaml (id: 10).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 5 | status: AI draft -->
## Talking points

A constricted set explains why some riders cannot be served whatever we do. Take a set S of riders and the set N(S) of drivers compatible with any of them. If those drivers have fewer seats in total than there are riders in S, someone in S must go without a ride; this is Hall's condition failing. We find such a set with one max-flow and min-cut computation. On the scarce scenario there are {{scenario.scarce.drivers}} drivers with {{scenario.scarce.seats}} seats and {{scenario.scarce.riders}} riders, the constricted set is all {{constricted.scarce.riders}} riders, and every algorithm serves exactly {{scarce.flow.riders_matched}}.

## Likely questions

**Q:** How do you find the set?
**A:** Run max flow from riders to drivers to seats; if it is below the number of riders, the riders on the source side of the minimum cut form S (app/constricted.py).

**Q:** How is that different from a degree-0 rider?
**A:** A degree-0 rider has no compatible driver at all, so it is trivially constricted; those riders are reported separately.

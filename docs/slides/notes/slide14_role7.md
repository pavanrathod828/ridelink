<!--
SPEAKER NOTES for slide 14 (Role 7). Slide text is in docs/slides/slides.yaml (id: 14).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 7 | status: AI draft -->
## Talking points

This table shows riders matched for each algorithm. On normal, flow and stable serve all {{normal.flow.riders_matched}} riders and greedy serves {{normal.greedy.riders_matched}}. On scarce, all three fill all {{scenario.scarce.seats}} seats. On greedy_trap, only flow serves both riders. Rush hour cuts compatible pairs from {{normal.flow.b_pairs}} to {{normal_rush_hour.flow.b_pairs}}, and greedy drops to {{normal_rush_hour.greedy.riders_matched}} riders. With I-405 closed near campus, the counts barely move. On the right is total detour on normal: flow is lowest at {{normal.flow.total_detour_min}} minutes, and stable is highest at {{normal.stable.total_detour_min}}.

## Likely questions

**Q:** What do the results show?
**A:** Min-cost flow serves the most riders with the least detour; stable has zero blocking pairs but more detour; greedy loses riders when seats are scarce; rush hour sharply cuts compatible pairs.

**Q:** Why do greedy and flow have hundreds of blocking pairs?
**A:** They ignore riders' preference for early arrival: {{normal.greedy.blocking_pairs}} and {{normal.flow.blocking_pairs}} on normal.

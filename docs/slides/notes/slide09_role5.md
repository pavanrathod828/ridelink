<!--
SPEAKER NOTES for slide 9 (Role 5). Slide text is in docs/slides/slides.yaml (id: 9).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 5 | status: AI draft -->
## Talking points

Stable matching is many-to-one Gale–Shapley with riders proposing. Riders rank their compatible drivers by earliest arrival; drivers rank riders by smallest detour and hold the best proposals up to their seats. The result has no blocking pair: no driver and rider who both prefer each other to what they got. On normal, greedy has {{normal.greedy.blocking_pairs}} blocking pairs, flow {{normal.flow.blocking_pairs}}, stable {{normal.stable.blocking_pairs}}. Stability costs detour: {{normal.stable.total_detour_min}} minutes against flow's {{normal.flow.total_detour_min}}. Under the whole-trip rule, {{normal.stable.blocking_pairs_whole_trip}} pairs that repair removed would still block stable's matching.

## Likely questions

**Q:** Does it matter who proposes?
**A:** Yes. The proposing side gets its best stable outcome. Riders propose here, so it is rider-optimal.

**Q:** Is the final stable matching really stable?
**A:** On the repaired B, yes ({{normal.stable.blocking_pairs}} blocking pairs). Under the whole-trip rule, normal has {{normal.stable.blocking_pairs_whole_trip}} hidden blocking pairs (results/summary.md).

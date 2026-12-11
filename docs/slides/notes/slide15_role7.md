<!--
SPEAKER NOTES for slide 15 (Role 7). Slide text is in docs/slides/slides.yaml (id: 15).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 7 | status: AI draft -->
## Talking points

Here we vary the maximum detour from 0 to 20 minutes on normal. On the left is riders matched, on the right total detour. Flow serves all {{normal.flow.riders_total}} riders from a {{sweep.full.flow}}-minute limit, stable from {{sweep.full.stable}}, and greedy from {{sweep.full.greedy}}. From {{sweep.plateau_min}} minutes, B stops growing at {{sweep.plateau_pairs}} pairs. Greedy's detour does not shrink smoothly: it is {{sweep_12.greedy.total_detour_min}} minutes at 12 and {{sweep_16.greedy.total_detour_min}} at 16, because a larger B changes which cheap edges greedy grabs first. Flow stays near {{normal.flow.total_detour_min}} minutes.

## Likely questions

**Q:** Why does the sweep level off?
**A:** From {{sweep.plateau_min}} minutes up, B stops growing ({{sweep.plateau_pairs}} pairs): arrival deadlines, not the detour limit, decide who is compatible.

**Q:** Why can greedy's detour go down as the limit goes up?
**A:** A larger B changes which cheap edges greedy grabs first, so this is not a bug (TEAM_TASKS gotcha 4).

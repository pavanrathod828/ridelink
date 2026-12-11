<!--
SPEAKER NOTES for slide 12 (Role 6). Slide text is in docs/slides/slides.yaml (id: 12).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 6 | status: AI draft -->
## Talking points

Now I will show the app live, in this order. Tiny first, to show routes on the map. Then greedy_trap, where greedy strands a rider and flow serves both. Then scarce on the Compare tab, where all three algorithms serve {{scarce.flow.riders_matched}} of {{scarce.flow.riders_total}}. Then I close a road with a preset closure, turn on rush hour, and move the detour slider to watch compatible pairs change. Last, I add myself as a rider and see who I ride with. If anything breaks, we play the backup video.

## Likely questions

**Q:** Where do the algorithms run?
**A:** Only on the back end. The front end sends the scenario and settings and draws the JSON that comes back.

**Q:** Why doesn't the instructor need Node?
**A:** The built front end (frontend/dist) is committed and FastAPI serves it, so pip install and uvicorn are enough.

<!--
SPEAKER NOTES for slide 16 (Role 1). Slide text is in docs/slides/slides.yaml (id: 16).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 1 | status: AI draft -->
## Talking points

The app has three parts. The React front end never computes paths: it sends the scenario and settings as JSON and draws what comes back. FastAPI is stateless: each request carries its scenario, and the road graph stays in memory. The pipeline runs four stages: shortest paths, building B, matching, and routes with iterative repair, then cost sharing and metrics. The cached road graph and scenarios are plain JSON files. OSMnx built the map once, offline. One match on normal takes about {{normal.flow.runtime_ms|s1}} seconds.

## Likely questions

**Q:** Why stateless?
**A:** Each request carries its scenario, so the server keeps no session; only Dijkstra from the scenario's points reruns.

**Q:** Does the app need OSMnx?
**A:** No. OSMnx built data/roads.json once (scripts/build_map.py); the app needs only NetworkX.

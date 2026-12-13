<!--
SPEAKER NOTES for slide 1 (Role 2). Slide text is in docs/slides/slides.yaml (id: 1).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 2 | status: AI draft -->
## Talking points

Hi, we are presenting RideLink. It matches students who drive to CSULB with students who need a ride. The roads in the app are real, taken from OpenStreetMap; the drivers and riders are simulated. Each of us presents one part, in this order: the problem and the road network, shortest paths and the compatibility graph, the matching algorithms, stability and incentives, a live demo, testing and results, and finally the architecture and limitations.

## Likely questions

**Q:** Is the data real?
**A:** The roads are real (OpenStreetMap, credited). The people are simulated, so the results show how the methods behave, not real CSULB demand.

**Q:** Who wrote the code?
**A:** We used Claude Code (Anthropic) throughout the project: to write and test the code under our direction, to work through complex parts like the matching algorithms and route repair, to help each of us understand the codebase, and to coordinate work across the team. Every member reviewed the parts they present. (README, AI assistance)

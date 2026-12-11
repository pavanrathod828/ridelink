<!--
SPEAKER NOTES for slide 13 (Role 7). Slide text is in docs/slides/slides.yaml (id: 13).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 7 | status: AI draft -->
## Talking points

We tested in two layers. First, {{tests.count}} pytest tests in four test files, on small graphs where we know the right answer: Dijkstra against NetworkX on 100 random graphs, hand-worked graphs, the greedy trap, and seat capacity. They also check that stable has zero blocking pairs after repair on five scenarios, and that flow serves at least as many riders as greedy and stable on every committed scenario. Second, scripts/run_scenarios.py runs {{runs.count}} scenario runs and writes every number we show into results.

## Likely questions

**Q:** How do you know the answers are right?
**A:** Unit tests on small graphs with hand-worked answers, plus Dijkstra checked against NetworkX on 100 random graphs.

**Q:** Is 'flow serves the most riders' guaranteed?
**A:** No. It holds in all {{runs.count}} runs and is tested on every committed scenario, but each algorithm's repair removes different pairs.

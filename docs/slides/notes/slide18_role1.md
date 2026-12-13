<!--
SPEAKER NOTES for slide 18 (Role 1). Slide text is in docs/slides/slides.yaml (id: 18).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 1 | status: AI draft -->
## Talking points

To sum up: min-cost flow served the most riders with the least detour in every run; stable matching removed every blocking pair on the repaired graph but cost more detour; constricted sets explain who cannot be served when seats are scarce; and closures and rush hour shrink the compatibility graph. The code, results and this deck are in our repository. The code was developed with Claude Code, and each of us reviewed and tested the module we own. We are happy to take questions.

## Likely questions

**Q:** How did you use AI?
**A:** We used Claude Code (Anthropic) throughout the project: to write and test the code under our direction, to work through complex parts like the matching algorithms and route repair, to help each of us understand the codebase, and to coordinate work across the team. Every member reviewed the parts they present. The prompt is in docs/ai_build_prompt.md.

**Q:** What would you do next?
**A:** Live traffic times, return trips, and putting back removed pairs that fit a driver's final car (see the limitations slide).

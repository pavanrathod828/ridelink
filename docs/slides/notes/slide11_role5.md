<!--
SPEAKER NOTES for slide 11 (Role 5). Slide text is in docs/slides/slides.yaml (id: 11).
Rewrite the talking points in YOUR OWN WORDS: plain sentences you would really say, 60-120 words
(your slot is about 2.5 min across your slides). Keep "## Talking points" and "## Likely questions";
each question is a **Q:** line followed by an **A:** line.
Never type a result: use placeholders like {{normal.flow.riders_matched}} (list in
scripts/placeholders.py); the build fills them from results/metrics.csv.
When you have rewritten these notes, change the part line below to: status: rewritten by <your name>
-->
<!-- part: Role 5 | status: AI draft -->
## Talking points

A carpool only forms if riders want to join, so we check incentives. A trip costs its route miles times 18 cents. Each rider pays a share in proportion to the miles they would have driven alone, and the driver pays the rest. A rider has a reason to join only if they pay less than driving alone. On normal, that holds for {{normal.greedy.riders_saving_money}} of greedy's {{normal.greedy.riders_matched}} matched riders and for all {{normal.flow.riders_saving_money}} riders under flow and stable. The screenshot shows an added rider paying 10 cents instead of 18.

## Likely questions

**Q:** Why would a rider join?
**A:** Cost sharing: each rider pays less than driving alone, so joining beats not joining.

**Q:** What if a rider paid more than driving alone?
**A:** They would not join and the carpool would not form, which is why we check it (app/cost_sharing.py).

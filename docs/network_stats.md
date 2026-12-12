# Road network statistics (Role 2)

> **Draft written by an AI assistant (Claude Code)** from measurements it ran at the request of
> the Role 2 owner. To be reviewed and reworded by the Role 2 owner before merging.

Measured on Fri Dec 11, 2026 from `data/roads.json` and the committed scenarios.

## 1. Road graph G

Counted directly from `data/roads.json` (the `nodes` and `edges` lists):

| Statistic | Value |
|---|---|
| Nodes (intersections) | 4,338 |
| Edges (directed road segments) | 11,610 |
| One-way edges (u→v with no v→u) | 1,816 (15.6% of edges) |
| Average edge travel time | 12.58 s |

How one-way edges were counted: every `(u, v)` pair goes into a set, and an edge is one-way when
its reverse `(v, u)` is not in the set. A two-way street is stored as two edges, so it never
counts.

Node and edge counts match the build's own values:
`python scripts/placeholders.py "{{graph.nodes}} {{graph.edges}}"` → `4,338 11,610`.

Why it matters: about one edge in six has no reverse, so the time from a to b is not always the
time from b to a. That is why G is a **directed** graph.

## 2. Snapping check (`tiny`)

For each person in `data/scenarios/tiny.json`, the distance from their point to the intersection
`graph_loader.snap` picks:

* all 3 drivers and 5 riders: **0.0 m**, because `scenario_gen.py` places people directly on
  intersections, so snapping does not move them;
* campus: **234 m** from the CSULB point to the node `campus_node` picks, which has 2 roads in and
  2 out (a two-way intersection on Beach Drive, not the one-way driveway).

## 3. Seed check

`python scripts/generate_scenario.py --drivers 30 --riders 60 --seed 427 --name seedcheck --out <dir>`

| Run | SHA-1 of `seedcheck.json` |
|---|---|
| seed 427, first run | `9f1c4cb60d49c2568151b7238a96e59b596b8fc6` |
| seed 427, second run | `9f1c4cb60d49c2568151b7238a96e59b596b8fc6` (identical) |
| seed 428 | `57f8c182944472a94db26809cc746ac00ef44ad5` (407 lines differ) |

Same seed → same file, because the generator only uses `random.Random(seed)`. A different seed
gives a different scenario.

## 4. Rush hour on `normal`

From `GET /graph/stats?scenario=normal&rushHour=…` (compatibility graph B):

| | Compatible pairs | Density | Avg rider degree | Components |
|---|---|---|---|---|
| Rush hour off | 1,532 | 85.1% | 25.53 | 1 |
| Rush hour on (×1.5) | 989 | 54.9% | 16.48 | 1 |

Rush hour multiplies **every** edge's travel time by the same 1.5, so the fastest path between any
two points stays the same: routes don't change. But every trip takes 1.5× as long, so detours and
arrival times grow, and 543 pairs (35%) no longer fit within the 10-minute detour limit or the
arrival deadlines.

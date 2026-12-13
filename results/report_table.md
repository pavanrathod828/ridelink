# Results table and chart for the report (Role 7)

Checked on Sat Dec 12, 2026 against `results/metrics.csv` on `main`.

## Fresh-clone check of the README

Followed only the README's **Quick start** and **Testing** sections in a new clone (macOS, Python
3.12):

| Step | Result |
|---|---|
| `python3 -m venv .venv`, `pip install -r requirements.txt` | OK |
| `uvicorn app.main:app` → http://localhost:8000 and `/docs` | both load (HTTP 200) |
| `pytest` | 179 passed (about 25 s) |
| `pip install -r requirements-dev.txt` | OK |
| `python scripts/run_scenarios.py` | 63 rows; every value except `runtime_ms` is identical to the committed `results/metrics.csv` |

No README fixes needed. One thing to update later: the README says "179 tests"; the open role PRs
add more tests, so the count (and the badge, via `scripts/build_readme_assets.py`) should be
refreshed after they merge.

## Table 1: riders matched (total detour in minutes), after route repair

Values from `results/metrics.csv`. These are the numbers in the
[submitted report](https://github.com/pavanrathod828/ridelink/releases/tag/submitted-2026-12-13).

| Scenario | Greedy | Flow | Stable |
|---|---|---|---|
| normal (30 drivers, 60 riders) | 59 (71.1) | 60 (64.0) | 60 (113.3) |
| scarce (10 drivers, 28 seats) | 28 (27.9) | 28 (22.0) | 28 (35.3) |
| spread | 60 (80.6) | 60 (77.7) | 59 (106.7) |
| greedy_trap (2 riders) | 1 (0.0) | 2 (5.2) | 1 (0.0) |
| normal, rush hour | 56 (92.8) | 60 (98.1) | 57 (134.6) |
| normal, I-405 closed | 58 (66.0) | 59 (61.5) | 59 (105.3) |

**Rows: keep all six.** Each row shows something different:

* **normal:** flow serves everyone with the least detour; stable serves everyone but drives the most.
* **scarce:** all three hit the 28-seat ceiling (the constricted set), so only detour differs.
* **spread:** stable can serve fewer riders than flow (59 vs 60).
* **greedy_trap:** the case where greedy strands a rider that flow serves.
* **rush hour:** the biggest gap in riders served (56 / 60 / 57).
* **I-405 closed:** the road-closure (resilience) result.

`clustered` (60 / 60 / 60) and the other two closures were left out: they repeat what `normal`
already shows.

Checks on the draft's text: flow serves at least as many riders as greedy and stable in every row
above (gotcha 2: observed, not guaranteed). Blocking pairs on `normal` are greedy 379, flow 396,
stable 0 (2 under the whole-trip rule).

## The one chart

**`results/detour_sweep.png`.** It shows the trade-off the whole project is about (riders served
vs. detour limit) on one picture, and the report text already refers to it (all 60 riders served
from a 6-minute limit for flow, 10 for stable and 12 for greedy; B stops growing at 1,667 pairs
from 14 minutes).
`compare_normal.png` only repeats the `normal` row of Table 1.

---
Prepared by Aryan Lakhani (team lead) with Claude Code, for Role 7.

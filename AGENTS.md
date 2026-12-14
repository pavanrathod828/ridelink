# CLAUDE.md: instructions for AI assistants working in this repo

RideLink is a finished CECS 427 (Dynamic Networks) group project at CSULB, submitted Dec 13, 2026.
The submitted report, slides and team documents are archived in the
[submitted-2026-12-13](https://github.com/pavanrathod828/ridelink/releases/tag/submitted-2026-12-13)
release. (`AGENTS.md` is a copy of this file for other AI tools. Edit `CLAUDE.md`, then copy it over
`AGENTS.md`.)

## The project

1. **Problem:** match carpool drivers with riders going to CSULB: serve the most riders with the least extra driving.
2. **Road graph G:** weighted, directed, real streets within 5 km of campus (`data/roads.json`). Weights are travel times in seconds.
3. **Compatibility graph B:** bipartite, drivers × riders. Edge (d, r) exists if r's pickup adds at most d's max detour and both still arrive on time. Its weight is the detour, `t(d, r) + t(r, C) − t(d, C)`.
4. **Pipeline:** Dijkstra → build B → matcher (greedy, min-cost flow or stable) → routes and iterative repair.

[docs/ARCHITECTURE.md](docs/ARCHITECTURE.md) has the detail.

## Code map

| Path | What it is |
|---|---|
| `app/main.py` | FastAPI app: JSON API, and serves `frontend/dist` |
| `app/pipeline.py` | The 4-stage pipeline behind "Run match" |
| `app/models.py`, `app/metrics.py` | Data shapes; the numbers for one run |
| `app/graph_loader.py`, `app/closures.py`, `app/scenario_gen.py` | Load G, snap points, rush hour; preset closures; simulated people |
| `app/shortest_path.py`, `app/compatibility.py` | Our own Dijkstra and the detour formula; build B |
| `app/matchers/` | `base.py`, `greedy.py`, `min_cost_flow.py`, `stable.py` |
| `app/routing.py` | Pickup order per car; iterative route repair |
| `app/stability_check.py`, `app/constricted.py`, `app/cost_sharing.py` | Blocking pairs; constricted sets; gas split |
| `frontend/src/` | React app. `frontend/dist/` is the committed build |
| `scripts/` | `build_map.py`, `generate_scenario.py`, `make_greedy_trap.py`, `run_scenarios.py`, `render_readme_media.sh` (sources in `docs/readme/src/`) |
| `results/` | Written by `scripts/run_scenarios.py`. Never edit numbers by hand |
| `tests/` | pytest |

## Commands

Run everything from the repo root with the virtual environment active.

```bash
pip install -r requirements.txt
uvicorn app.main:app                     # http://localhost:8000
pytest                                   # 192 tests, about 20 s

pip install -r requirements-dev.txt      # only for the scripts below
python scripts/run_scenarios.py          # rewrites results/
python -m playwright install chromium    # once, for:
scripts/render_readme_media.sh           # rewrites docs/readme/; its header lists what to install

cd frontend && npm install && npm run build   # rebuild frontend/dist after front-end changes; Node 20+
```

## Rules

* Run `pytest` before every commit. Work on a branch and open a pull request.
* **Don't change algorithm behavior** (`app/matchers/`, `app/routing.py`, `app/compatibility.py`,
  `app/shortest_path.py`, `app/stability_check.py`) without asking. The submitted report depends on
  it. If behavior does change, rerun `python scripts/run_scenarios.py` in the same pull request and
  update the README and `docs/RESULTS.md`.
* **Don't invent numbers or citations.** Every result comes from `results/`.
* If `run_scenarios.py` was run only to check, `git restore results/` (`runtime_ms` always changes).
* Keep `CONTRIBUTIONS.md` honest about who did what and what AI did. Don't rewrite a member's section.

## Things that look like bugs but aren't

1. **Stable is only perfectly stable on the repaired B.** Under the whole-trip rule, `normal` has 2
   blocking pairs: repair removed them, but they would fit in the driver's final car.
2. **"Flow serves at least as many riders" is observed, not guaranteed.** It holds in all 21 runs,
   but each algorithm ends up on its own reduced B.
3. **Route repair is a heuristic.** It removes one pair per broken car per round and never puts one back.
4. **Greedy's total detour can fall as the limit rises** (81.5 min at 12 minutes, 76.6 at 16). A
   larger B changes which cheap edges greedy takes first.
5. **Greedy and flow have hundreds of blocking pairs** (379 and 396 on `normal`). They ignore the
   riders' preference for arriving early.
6. **Rush hour doesn't change routes.** It multiplies every road by 1.5, so the fastest path is the
   same. It removes pairs: 1,532 → 989 on `normal`.

# CLAUDE.md: instructions for AI assistants working in this repo

You are helping **one student** on a 6-person (7-role) CECS 427 (Dynamic Networks) group project at CSULB.
The app is finished and tested. The student's job is to **understand and own one part** of it, make
one real change, and rewrite their speaker notes and report part **in their own words**. Your job is
to get them there quickly, without doing their thinking for them. (`AGENTS.md` is a copy of this
file for other AI tools. Edit `CLAUDE.md`, then copy it over `AGENTS.md`.)

First, find out which role the student has (2–7). Their prompt is in `docs/prompts/roleN.md`.

## The project in 10 lines

1. **Problem:** match carpool drivers with riders going to CSULB: serve the most riders with the least extra driving.
2. **Road graph G:** a weighted, directed graph of real streets within 5 km of campus (OpenStreetMap, `data/roads.json`): nodes are intersections, edges are road segments, weights are travel times in seconds.
3. **Compatibility graph B:** bipartite, drivers × riders. Edge (d, r) exists if r's pickup adds at most d's max detour and both still arrive on time. Its weight is the detour.
4. **Pipeline, stage 1:** our own Dijkstra runs |D| + |R| + 1 times (once from campus on the reversed graph). Code: `app/shortest_path.py`.
5. **Stage 2:** build B with `detour(d, r) = t(d, r) + t(r, C) − t(d, C)` and the arrival rule. Code: `app/compatibility.py`.
6. **Stage 3:** one of three matchers. **Greedy** takes the cheapest edges first. **Min-cost max-flow** serves the most riders, then uses the least total detour. **Stable**: Gale–Shapley, riders propose.
7. **Stage 4:** routing tries every pickup order (at most 4! = 24) and keeps the fastest. Code: `app/routing.py`.
8. **Iterative route repair:** B checks pairs one at a time, so a full car can still break a limit. Repair removes the pair whose removal saves that driver the most time, reruns the same matcher, and repeats until every whole trip is feasible.
9. **Blocking pairs**, two columns in the results:
   * `blocking_pairs`: counted on the reduced (repaired) B. Stable has 0 there.
   * `blocking_pairs_whole_trip`: also counts pairs that repair removed but that would still fit and that both sides prefer. On `normal`, stable has 2.
10. **Extras:** constricted sets via min cut (Hall's condition), cost sharing at $0.18/mile, rush hour (×1.5), road closures. Results for 21 runs are in `results/`.

## Code map (file: what it is, owner)

Roles are assigned by the lead developer: 1 lead developer (Pavan), 2 road network and data, 3 shortest paths and B, 4 greedy, flow and
routing, 5 stability and incentives, 6 front end and demo, 7 testing, results and report.

**app/** (back end, Python 3.11, FastAPI)

| File | What it is | Owner |
|---|---|---|
| `app/main.py` | FastAPI app: JSON API (`/match`, `/compare`, `/graph/stats`, `/scenarios`, `/closures`, `/edge/nearest`) and serves `frontend/dist` | Role 1 |
| `app/pipeline.py` | The 4-stage pipeline behind "Run match" (`load_scenario`, `prepare`, `run_algorithm`, `run_pipeline`, `compare`) | Role 1 |
| `app/models.py` | Pydantic data shapes shared by the API, pipeline and scripts | Role 1 |
| `app/metrics.py` | The numbers for one run (shown in the UI, written to `results/metrics.csv`) | Role 1 / 7 |
| `app/graph_loader.py` | Loads G, snaps points to intersections, rush hour, closures | Role 2 |
| `app/scenario_gen.py` | Places simulated drivers and riders with a fixed seed | Role 2 |
| `app/closures.py` | Three preset road closures near campus | Role 2 |
| `app/shortest_path.py` | Our own Dijkstra (binary heap, lazy deletion), `TravelTimes`, detour formula | Role 3 |
| `app/compatibility.py` | Builds B; `b_stats` (pairs, density, degrees, components) | Role 3 |
| `app/matchers/base.py` | Matcher interface; preference orders used by stable matching | Role 4 |
| `app/matchers/greedy.py` | Greedy matching | Role 4 |
| `app/matchers/min_cost_flow.py` | Min-cost max-flow matching (NetworkX `max_flow_min_cost`) | Role 4 |
| `app/routing.py` | Pickup order per car; iterative route repair (`match_with_repair`) | Role 4 |
| `app/matchers/stable.py` | Many-to-one Gale–Shapley, riders propose | Role 5 |
| `app/stability_check.py` | `blocking_pairs` and `whole_trip_blocking_pairs` | Role 5 |
| `app/constricted.py` | Constricted set via min cut (Hall's condition) | Role 5 |
| `app/cost_sharing.py` | Gas-cost split; checks each rider pays less than driving alone | Role 5 |
| `app/__init__.py`, `app/matchers/__init__.py` | Package markers | Role 1 |

**frontend/src/** (React 19 + Vite; the built app in `frontend/dist/` is committed). Owner: Role 6.

| File | What it is |
|---|---|
| `frontend/src/main.jsx` | Entry point: mounts `App` |
| `frontend/src/App.jsx` | Layout, tabs, app state, calls to the API |
| `frontend/src/api.js` | Axios calls to the back end |
| `frontend/src/components/ControlPanel.jsx` | Scenario, algorithm, detour slider, rush hour, closures, Run match |
| `frontend/src/components/MapView.jsx` | Leaflet map: people, routes, closures |
| `frontend/src/components/GraphView.jsx` | Graph B (force layout): matched edges bold, removed pairs dashed red |
| `frontend/src/components/CompareView.jsx` | Charts and table comparing the three algorithms |
| `frontend/src/components/AddYourself.jsx` | Join a scenario and see your match |
| `frontend/src/components/MetricsStrip.jsx` | The metrics bar under the controls |
| `frontend/src/styles.css` | All styles |

**scripts/**

| File | What it is | Owner |
|---|---|---|
| `scripts/build_map.py` | Downloads the OSM map once into `data/roads.json` (needs osmnx; never needed again) | Role 2 |
| `scripts/generate_scenario.py` | Makes a scenario file in `data/scenarios/` | Role 2 |
| `scripts/make_greedy_trap.py` | Builds `data/scenarios/greedy_trap.json` | Role 4 |
| `scripts/run_scenarios.py` | Runs every experiment; writes `results/` | Role 7 |
| `scripts/build_deliverables.py` | **One command** for the slides, the report and the README contributions table, plus the 2-page check | Role 1 |
| `scripts/build_presentation.py` | Deck from `docs/slides/` (called by `build_deliverables.py`) | Role 1 |
| `scripts/build_report.py` | Report .docx/.pdf from `docs/report/` + `CONTRIBUTIONS.md` (called by `build_deliverables.py`) | Role 1 |
| `scripts/placeholders.py` | Fills `{{placeholders}}` from `results/metrics.csv`; lists every form | Role 1 |
| `scripts/take_screenshots.py` | Screenshots in `docs/screenshots/` (Playwright; slow) | Role 1 / 6 |
| `scripts/record_demo.py` | Backup demo video `deliverables/demo_backup.mp4` (Playwright; slow) | Role 1 / 6 |
| `scripts/update_status.py` | Rewrites the table in `STATUS.md` from GitHub (needs `gh`) | Role 1 |
| `scripts/check_doc_paths.py` | Checks every file path in the docs exists (run in CI) | Role 1 |

**tests/** (pytest). Owner: Role 7, but each role adds its own hand-worked tests.

| File | What it is |
|---|---|
| `tests/conftest.py` | Makes `app` importable when you run plain `pytest` from the repo root |
| `tests/helpers.py` | Small builders: hand-made graphs, drivers, riders |
| `tests/test_dijkstra.py` | Stage 1: Dijkstra vs NetworkX, the 6-node hand-worked test, reversed graph, detour formula (Role 3) |
| `tests/test_matchers.py` | Stage 3: greedy, flow (`two_by_three`), Gale–Shapley, blocking pairs, capacity (Roles 4, 5) |
| `tests/test_routing_and_more.py` | B, routing repair, constricted sets, cost sharing, data and road graph (Roles 2–5) |
| `tests/test_api.py` | API smoke tests (Roles 1, 6) |

**docs/**

| File | What it is | Owner |
|---|---|---|
| `docs/assignment.md` | Course requirements (the Canvas handout) | Role 1 |
| `docs/TEAM_TASKS.md` | Every role's files, checklist, Q&A and gotchas | Role 1 |
| `docs/prompts/START_HERE.md` | First steps for a new teammate | Role 1 |
| `docs/prompts/role2.md` … `docs/prompts/role7.md` | The prompt each student pastes into their AI | Role 1 |
| `docs/report/README.md` | How the report source works (owners, budgets, format) | Role 1 |
| `docs/report/title.md` | Report title page | Role 1 |
| `docs/report/sections/01_problem.md` | Problem Statement | Role 2 |
| `docs/report/sections/02_network.md` | Network Perspective | Role 2 + Role 5 |
| `docs/report/sections/03_algorithm.md` | Application and Algorithm | Role 3 + Role 4 |
| `docs/report/sections/04_implementation.md` | Implementation | Role 1 + Role 6 |
| `docs/report/sections/05_results.md` | Testing and Results | Role 7 |
| `docs/report/sections/06_evaluation.md` | Evaluation | Role 5 + Role 1 |
| `docs/report/sections/07_contributions.md` | Team Contributions (table from `CONTRIBUTIONS.md`) | Role 7 |
| `docs/report/references.md` | References; each is checked at its source | Role 7 |
| `docs/slides/slides.yaml` | Slide text for all 18 slides (each slide has a `role`) | each presenter |
| `docs/slides/notes/slideNN_roleN.md` | Speaker notes, one file per slide | that role |
| `docs/SUBMISSION_CHECKLIST.md` | Every requirement, done or pending | Role 1 |
| `docs/team_plan.pdf` | The original team plan | Role 1 |
| `docs/design_architecture.pdf` | The original design (TEAM_TASKS gotcha 7 lists what changed) | Role 1 |
| `docs/ai_build_prompt.md` | The prompt used to build the app (AI-use disclosure) | Role 1 |
| `docs/screenshots/` | App screenshots used by the slides and README | Role 6 |
| `docs/README.md` | Index of `docs/` | Role 1 |

**deliverables/** (generated: never edit by hand). Owner: Role 1.

| File | Built by |
|---|---|
| `deliverables/RideLink_Presentation.pptx` | `scripts/build_deliverables.py` |
| `deliverables/RideLink_Report.docx`, `deliverables/RideLink_Report.pdf` | `scripts/build_deliverables.py` |
| `deliverables/demo_backup.mp4` | `scripts/record_demo.py` |

**Elsewhere:** `data/roads.json` and `data/scenarios/*.json` (Role 2), `results/` (Role 7),
`README.md`, `STATUS.md`, `CONTRIBUTIONS.md` (each member writes their own section),
`.github/` (PR template, bug template, CI) (Role 1).

## Commands

Run everything from the repo root with the venv active.

```bash
# setup, mac / Linux
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

# setup, Windows (PowerShell)
py -m venv .venv
.venv\Scripts\Activate.ps1        # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt

uvicorn app.main:app              # run the app: http://localhost:8000
pytest                            # all 179 tests, about 20 s; pytest tests/test_dijkstra.py -q for one file

pip install -r requirements-docs.txt   # once, to build the slides and report
python scripts/build_deliverables.py   # slides + report + page check; needs LibreOffice for the PDF

pip install -r requirements-dev.txt    # only for the scripts below
python scripts/run_scenarios.py        # rewrites results/ (only if algorithm behavior changed)
python -m playwright install chromium  # once, for:
python scripts/take_screenshots.py     # rewrites docs/screenshots/ (slow)

cd frontend && npm install && npm run dev   # front-end dev server http://localhost:5173 (keep uvicorn running); Node 20+
cd frontend && npm run build                # rebuild frontend/dist (commit it with front-end changes)
```

`build_deliverables.py` exit codes: 0 = OK; 1 = report body over 2 pages (cut words); 2 = content
error (it names the file, e.g. an unknown placeholder); 3 = LibreOffice missing, so the page check
was skipped. Say so in the PR; the lead developer runs it before merging.

## Sources of truth

| What | Where |
|---|---|
| Numbers | `results/metrics.csv` and `results/summary.md` (written by `scripts/run_scenarios.py`) |
| Report text | `docs/report/sections/` (+ `docs/report/title.md`, `docs/report/references.md`) |
| Slides | `docs/slides/slides.yaml` (slide text) and `docs/slides/notes/` (speaker notes) |
| Tasks | GitHub issues #1–#6 (one per role) and `docs/TEAM_TASKS.md` |
| Status | `STATUS.md` |
| Requirements | `docs/assignment.md` |
| Who did what | `CONTRIBUTIONS.md` |

Role → issue: Role 2 = #1, Role 3 = #2, Role 4 = #3, Role 5 = #4, Role 6 = #5, Role 7 = #6.
Admin issues #7–#11 and #12 (references) are tracked in `STATUS.md`.

## Rules for AI assistants

**Scope and git**
* Work only on your student's role files (see the code map) unless they ask for something else.
* Never push to `main`. Branch `roleN-topic` (e.g. `role3-dijkstra-test`). Open a PR that fills in
  `.github/pull_request_template.md` and says `Closes #N` for the role's issue.
* Run `pytest` before every PR. If report or slide text changed, also run
  `python scripts/build_deliverables.py`.
* **Don't commit regenerated files unless the PR changes their inputs** (`results/`,
  `deliverables/`). In a role PR, run `git restore deliverables/ README.md` before committing:
  the lead developer rebuilds `deliverables/` on `main` after merging, so seven PRs don't conflict on
  binary files. If `pytest` rewrote nothing, `results/` should show no changes; if
  `run_scenarios.py` was run only to check, `git restore results/` (runtime_ms always changes).
* **Never change algorithm behavior** (`app/matchers/`, `app/routing.py`, `app/compatibility.py`,
  `app/shortest_path.py`, `app/stability_check.py`) without the lead developer's approval: every number
  in the slides and report depends on it. If behavior does change, rerun
  `python scripts/run_scenarios.py` and `python scripts/build_deliverables.py` in the same PR.
  Adding tests is always fine.
* **Don't invent numbers or citations.** Every result comes from `results/`; in report and slide
  text, write a placeholder (`{{normal.flow.riders_matched}}`, every form is listed in
  `scripts/placeholders.py`), never a typed number. Every reference must be opened and checked at
  its source by a person before it is marked verified.

**Academic integrity** (`docs/assignment.md`): the student must understand, and be able to explain,
everything they submit. So:
* **Hand-worked tests:** the STUDENT does the hand calculation (distances, flows, proposals). You
  check their working and point to mistakes; you don't produce the answer first. You may help
  with pytest syntax once they have the numbers.
* **Explain code line by line** whenever asked, in plain language, with a tiny example.
* **Report parts and speaker notes:** the student writes. You give feedback only: clarity,
  accuracy against the code and `results/`, and the word budget. **Never write a full rewrite.**
  Pointing at one weak sentence and saying why is fine; writing their paragraph is not.
* **Before the PR, quiz the student** with the "Be ready to answer" questions for their role in
  `docs/TEAM_TASKS.md` plus the gotchas below. Re-explain anything they miss and ask again.
* In the PR description and in `CONTRIBUTIONS.md`, the student records **honestly** what they did
  and what you did.

## Definition of done (per role)

- [ ] The role's issue checklist is ticked.
- [ ] The PR is merged.
- [ ] The student's report part is rewritten in their own words (its part line says `status: rewritten by <name>`).
- [ ] Their speaker notes are edited (each notes file says `status: rewritten by <name>`).
- [ ] They passed the 5-question quiz (they tick it in the issue).
- [ ] Their section of `CONTRIBUTIONS.md` is written.

## Known gotchas for Q&A (from docs/TEAM_TASKS.md)

1. **Stable is only perfectly stable on the repaired B.**
   * On the reduced B, stable has 0 blocking pairs on every generated scenario.
   * Under the whole-trip rule, `normal` has **2** hidden blocking pairs: pairs that repair removed
     but that would fit in the driver's final car, with both sides preferring each other.
   * Source: `results/summary.md`, column "blocking pairs (whole-trip rule)".
2. **"Flow serves at least as many riders" is observed, not guaranteed.**
   * It holds in all 21 runs in `results/metrics.csv` and is tested on every committed scenario.
   * Each algorithm's repair removes different pairs, so they end up matching on different reduced
     B's. Flow's guarantee is "most riders on its own reduced B".
3. **Route repair is a heuristic.**
   * It removes one pair per broken car per round and never puts a pair back.
   * The truly best set of feasible car trips is a much harder problem; we don't claim to solve it.
4. **Greedy's total detour can go *down* as the limit goes *up*.**
   * Detour sweep: 81.5 min at a 12-minute limit, then 76.6 min at 16.
   * A larger B changes which cheap edges greedy grabs first, so this isn't a bug.
5. **Greedy and flow have hundreds of blocking pairs** (379 and 396 on `normal`). They ignore the
   riders' preference for early arrival.
6. **Rush hour doesn't change routes.** It multiplies every road by 1.5, so the fastest path stays
   the same. It removes pairs: 1,532 → 989 on `normal`.
7. **The design doc vs what was built.** `docs/design_architecture.pdf` was the plan. The built app
   differs:
   * the map is `data/roads.json`, not GraphML;
   * one server (`uvicorn`) serves the built front end, so there's no CORS or second terminal;
   * there are no preference filters (gender, smoking);
   * route repair and whole-trip blocking pairs were added.

## Practical notes

* Placeholders: run `python scripts/placeholders.py "{{normal.flow.b_pairs}}"` to see a value.
* The report body has about 3 lines free on page 3. A longer rewrite must cut elsewhere in the
  same part.
* `CONTRIBUTIONS.md` field names (`- **Member:**` etc.) must stay exactly as they are; **Summary**
  is at most 60 characters (one line of the report table).
* Report section files have `<!-- part: Role N | status: ... -->` and `<!-- end of part -->` lines.
  Edit only between your own pair and keep both lines: they prevent merge conflicts. Notes files
  have one owner and only a part line, whose status the student updates.

# Submission checklist

Every requirement below is marked **done** or **pending**, with the file that proves it.

**Where the requirements come from.** [assignment.md](assignment.md) (the Canvas handout and
submission page), the [team plan](team_plan.pdf) (deadlines, Sections 5–8) and the
[build prompt](ai_build_prompt.md) (README contents, "Done means").

Last updated: Dec 10, 2026.

## 1. Software application

| Requirement | Status | Proof |
|---|---|---|
| App runs from a fresh clone with `pip install -r requirements.txt` and `uvicorn app.main:app` | done | [README.md](../README.md) "Install and run"; `requirements.txt`; `frontend/dist/` committed |
| Road network modeled as a weighted directed graph G (OpenStreetMap) | done | `app/graph_loader.py`, `data/roads.json` |
| Compatibility graph B (bipartite, detour + arrival rule) | done | `app/compatibility.py` |
| Shortest paths (own Dijkstra) | done | `app/shortest_path.py` |
| Three matchers: greedy, min-cost max-flow, stable (Gale–Shapley) | done | `app/matchers/` |
| Route building and iterative repair | done | `app/routing.py` |
| Blocking pairs, constricted sets, cost sharing | done | `app/stability_check.py`, `app/constricted.py`, `app/cost_sharing.py` |
| Every UI tab works (Map, Compatibility graph, Compare, Add yourself) | done | `docs/screenshots/` (8 screenshots from `scripts/take_screenshots.py`) |
| Results produced by a script, not by hand | done | `scripts/run_scenarios.py` → `results/metrics.csv`, `results/summary.md` |

## 2. Source code and documentation

| Requirement | Status | Proof |
|---|---|---|
| Source code in a GitHub repository | done | https://github.com/pavanrathod828/ridelink |
| All tests pass | done | `tests/` (179 passed, `pytest -q`) |
| Each algorithm file has a docstring with the idea, inputs, outputs and complexity | done | `app/shortest_path.py`, `app/matchers/*.py`, `app/constricted.py`, `app/stability_check.py` |
| README: overview, network model, setup, testing, dependencies, sample data, results, limitations | done | [README.md](../README.md) |
| README: citations | done | README "Citations" |
| README: AI-use note | done | README "AI assistance" |
| README: each member's real contributions | **pending** | README "Team contributions" table, rebuilt from [CONTRIBUTIONS.md](../CONTRIBUTIONS.md) by `build_deliverables.py`: Role 1 filled, Roles 2–7 TODO. Issue #9 |
| Sample data and how to generate more | done | `data/scenarios/`, `scripts/generate_scenario.py`, README "Sample data" |
| Each teammate's "one real change" merged | **pending** | Issues #1–#6, [TEAM_TASKS.md](TEAM_TASKS.md) |
| Instructor can open the repo (make it public, or add as collaborator) | **pending** | Issue #10. If made public, check the PDFs in `docs/` are OK to publish |

## 3. Report

| Requirement | Status | Proof |
|---|---|---|
| Draft with title page, the 7 sections and references | done (draft) | `deliverables/RideLink_Report.docx`, `.pdf`, built from `docs/report/` by `python scripts/build_deliverables.py` |
| 12 pt Times New Roman, single-spaced, 1-inch margins | done | `scripts/build_report.py` |
| Every number in the report and slides comes from `results/metrics.csv` | done | `{{placeholders}}` filled by `scripts/placeholders.py`; an unknown placeholder fails the build |
| Body at most 2 pages (title page and references don't count) | done | `python scripts/build_deliverables.py` checks it and exits non-zero if over. Body is pages 2–3, references on page 4; about 3 lines are free on page 3 |
| Results table + one chart | partly | Table 1 is in. The detour-sweep chart (`results/detour_sweep.png`) does not fit within 2 pages, so the build leaves it out |
| Each section rewritten by its owner in their own words (the report goes through Turnitin) | **pending** | `docs/report/sections/`: every part still says `status: AI draft`. Owners in [report/README.md](report/README.md); progress in [STATUS.md](../STATUS.md) |
| Team contributions table | **pending** | Built from [CONTRIBUTIONS.md](../CONTRIBUTIONS.md): Role 1 filled, Roles 2–7 TODO (each member adds theirs in their PR). Issue #9 |
| Group member names on the title page | **pending** | From the **Member** lines in [CONTRIBUTIONS.md](../CONTRIBUTIONS.md) |
| Group size matches the handout | **pending** | The handout says six members. We are six people holding seven roles (Aryan Lakhani has Roles 2 and 3). Confirm with the instructor. Issue #11 |
| Repo link in the report PDF | done | Title page (`docs/report/title.md`) |
| Recording link in the report PDF | **pending** | "[RECORDING LINK]" in `docs/report/title.md`. Issues #7, #8 |
| References checked against the real sources | **pending** | Every entry in `docs/report/references.md` is marked "[verify]". Issue #12 (Role 7) |
| One PDF for the whole group, submitted through Turnitin on Canvas by Sun Dec 13, 11:59pm | **pending** | [assignment.md](assignment.md). Pavan submits. Issue #8 |

## 4. Presentation

| Requirement | Status | Proof |
|---|---|---|
| Slide deck in presentation order, with a role tag on each slide and speaker notes | done (draft) | `deliverables/RideLink_Presentation.pptx` (18 slides), built from `docs/slides/slides.yaml` and `docs/slides/notes/` |
| Speaker notes edited by each presenter | **pending** | `docs/slides/notes/slideNN_roleN.md`: every file still says `status: AI draft` |
| Architecture diagram | done | Slide 16 (drawn with shapes) |
| Live demo plan | **pending** | `docs/demo_script.md` is Role 6's task (issue #5) |
| Backup demo video | done | `deliverables/demo_backup.mp4` (3:01, from `scripts/record_demo.py`) |
| Timed Zoom rehearsal | **pending** | Fri Dec 11 (team plan) |
| Zoom recording, 15–18 min, all members speak | **pending** | Issue #7 |
| Recording link in the README and the report | **pending** | Issues #7, #8 |

## 5. Academic integrity

| Requirement | Status | Proof |
|---|---|---|
| AI use disclosed in the README | done | README "AI assistance" |
| AI use disclosed in the report | done | `docs/report/sections/07_contributions.md`: "The code was developed with Claude Code (Anthropic) under the team's direction, and each member reviewed and tested the module they own." |
| The prompt used to build the app is available | done | [ai_build_prompt.md](ai_build_prompt.md) |
| External sources credited (OpenStreetMap, OSMnx, NetworkX, libraries, Easley & Kleinberg, Gale & Shapley, Claude Code) | done | README "Citations", report References |
| Citations verified | **pending** | "[verify]" marks in the report. Role 7 |
| Every member can explain all submitted code, including AI-assisted code | **pending** | Q&A tables and gotchas in [TEAM_TASKS.md](TEAM_TASKS.md); each member passes the quiz in their role prompt (`docs/prompts/roleN.md`) |
| Contributions listed are the ones that really happened | **pending** | [CONTRIBUTIONS.md](../CONTRIBUTIONS.md) (each member writes their own, incl. AI help). Issue #9 |
| Report sections written in each member's own words | **pending** | Report owners. The draft is a starting point only |

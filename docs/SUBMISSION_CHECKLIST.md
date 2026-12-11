# Submission checklist

Every requirement below is marked **done** or **pending**, with the file that proves it.

**Where the requirements come from.** The course handout is not in this repo, so each one is taken
from the [team plan](team_plan.pdf) (deadlines, Sections 5–8) or the
[build prompt](ai_build_prompt.md) (README contents, "Done means"). Before submitting, Pavan should
check this list against the handout on Canvas and add anything it asks for that is missing here.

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
| README: each member's real contributions | **pending** | README "Team contributions" is all TODO. Issue #9 |
| Sample data and how to generate more | done | `data/scenarios/`, `scripts/generate_scenario.py`, README "Sample data" |
| Each teammate's "one real change" merged | **pending** | Issues #1–#6, [TEAM_TASKS.md](TEAM_TASKS.md) |
| Instructor can open the repo (make it public, or add as collaborator) | **pending** | Issue #10. If made public, check the PDFs in `docs/` are OK to publish |

## 3. Report

| Requirement | Status | Proof |
|---|---|---|
| Draft with title page, the 7 sections and references | done (draft) | `deliverables/RideLink_Report.docx`, `.pdf` (from `scripts/build_report.py`) |
| 12 pt Times New Roman, single-spaced, 1-inch margins | done | `scripts/build_report.py` |
| Body at most 2 pages (title page and references don't count) | done | Rendered PDF: body is pages 2–3, references on page 4. Only about 3 lines are free on page 3 |
| Results table + one chart | partly | Table 1 is in. The detour-sweep chart (`results/detour_sweep.png`) does not fit within 2 pages, so the build leaves it out |
| Each section rewritten by its owner in their own words (the report goes through Turnitin) | **pending** | Owners: [report_outline.md](report_outline.md) |
| Team contributions table | **pending** | TODO rows in the report. Issue #9 |
| Group member names on the title page | **pending** | TODO lines on the title page |
| Repo link | done | Title page |
| Recording link | **pending** | "[RECORDING LINK]" on the title page. Issue #8 |
| References checked against the real sources | **pending** | Every entry is marked "[verify]". Role 7 |
| One PDF uploaded to Canvas by Sun Dec 13, 11:59pm | **pending** | Issue #8 |

## 4. Presentation

| Requirement | Status | Proof |
|---|---|---|
| Slide deck in presentation order, with a role tag on each slide and speaker notes | done (draft) | `deliverables/RideLink_Presentation.pptx` (18 slides, from `scripts/build_presentation.py`) |
| Architecture diagram | done | Slide 16 (drawn with shapes) |
| Live demo plan | **pending** | `docs/demo_script.md` is Role 6's task (issue #5) |
| Backup demo video | done | `deliverables/demo_backup.mp4` (3:01, from `scripts/record_demo.py`) |
| Timed Zoom rehearsal | **pending** | Fri Dec 11, 12:00pm (team plan) |
| Zoom recording, 15–18 min, all members speak | **pending** | Issue #7 |
| Recording link in the README and the report | **pending** | Issues #7, #8 |

## 5. Academic integrity

| Requirement | Status | Proof |
|---|---|---|
| AI use disclosed in the README | done | README "AI assistance" |
| AI use disclosed in the report | done | Report, Team Contributions: "The code was developed with Claude Code (Anthropic) under the team's direction, and each member reviewed and tested the module they own." |
| The prompt used to build the app is available | done | [ai_build_prompt.md](ai_build_prompt.md) |
| External sources credited (OpenStreetMap, OSMnx, NetworkX, libraries, Easley & Kleinberg, Gale & Shapley, Claude Code) | done | README "Citations", report References |
| Citations verified | **pending** | "[verify]" marks in the report. Role 7 |
| Every member can explain all submitted code, including AI-assisted code | **pending** | Q&A tables and gotchas in [TEAM_TASKS.md](TEAM_TASKS.md); speaker notes in the deck |
| Contributions listed are the ones that really happened | **pending** | Issue #9 |
| Report sections written in each member's own words | **pending** | Report owners. The draft is a starting point only |

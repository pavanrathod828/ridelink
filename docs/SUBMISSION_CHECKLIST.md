# Submission checklist

Every requirement below is marked **done**, partly done or **pending**, with the file that proves it.

**Where the requirements come from.** [assignment.md](assignment.md) (a summary of
the Canvas handout), the [team plan](team_plan.pdf) (deadlines, Sections 5–8) and the
[build prompt](ai_build_prompt.md) (README contents, "Done means").

Last updated: Dec 13, 2026. Final check: every row was compared with the actual files, the built PDF and a fresh clone.

## 1. Software application

| Requirement | Status | Proof |
|---|---|---|
| App runs from a fresh clone with `pip install -r requirements.txt` and `uvicorn app.main:app` | done | Checked Dec 13 on a new anonymous clone: install, app and `/match` work (normal, flow: 60 of 60 riders, 64.0 min). [README.md](../README.md) "Quick start"; `requirements.txt`; `frontend/dist/` committed |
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
| All tests pass | done | `tests/` (192 passed in the repo and in the fresh clone); CI is green on `main` |
| Each algorithm file has a docstring with the idea, inputs, outputs and complexity | done | `app/shortest_path.py`, `app/matchers/*.py`, `app/constricted.py`, `app/stability_check.py` |
| README: overview, network model, setup, testing, dependencies, sample data, results, limitations | done | [README.md](../README.md) |
| README: citations | done | README "Citations" |
| README: AI-use note | done | README "AI assistance" |
| README: each member's real contributions | done | README "Team contributions" table (role, member, files owned) points to [CONTRIBUTIONS.md](../CONTRIBUTIONS.md), where every role is filled in. Issue #9 |
| Sample data and how to generate more | done | `data/scenarios/`, `scripts/generate_scenario.py`, README "Sample data" |
| Each teammate's "one real change" merged | partly | Merged: Roles 2 and 3 (#13, #14, Aryan), Role 4 (#17, An (James)). Aryan prepared the Role 5 and 7 PRs (#15, #16) for Varshal and Tejas. No Role 6 PR (Fensi) |
| Instructor can open the repo (make it public, or add as collaborator) | done | Public since Dec 13 (#10 closed). `docs/` PDFs checked first; README renders logged out |

## 3. Report

| Requirement | Status | Proof |
|---|---|---|
| Draft with title page, the 7 sections and references | done | `deliverables/RideLink_Report.pdf` (4 pages: title, 2 body pages, references), built from `docs/report/` by `python scripts/build_deliverables.py` |
| 12 pt Times New Roman, single-spaced, 1-inch margins | done | Measured in the .docx: all text 12 pt (title 16 pt), line spacing 1.0, 1-inch margins. The PDF embeds Liberation Serif, LibreOffice's same-width substitute for Times New Roman |
| Every number in the report and slides comes from `results/metrics.csv` | done | `{{placeholders}}` filled by `scripts/placeholders.py`; an unknown placeholder fails the build |
| Body at most 2 pages (title page and references don't count) | done | `python scripts/build_deliverables.py`: "2 of 2 pages", body on pages 2–3, references on page 4 |
| Results table + one chart | done | Table 1 is in the report. The detour-sweep chart is in the repo (`results/detour_sweep.png`) and the [README](../README.md); it does not fit within the report's 2 pages, so the report text points to it |
| Each section rewritten by its owner in their own words (the report goes through Turnitin) | **pending** | `docs/report/sections/`: 1 of 11 parts is rewritten (Role 4, An (James)); the other 10 still say `status: AI draft` |
| Team contributions table | done | Role, member and a one-line contribution for every role, built from [CONTRIBUTIONS.md](../CONTRIBUTIONS.md). Issue #9 |
| Group member names on the title page | done | Title page lists all six members with their roles, from [CONTRIBUTIONS.md](../CONTRIBUTIONS.md) |
| Group size matches the handout | done | The handout says teams of six, and we are six members (seven roles; Aryan Lakhani has Roles 2 and 3). Issue #11, closed Dec 13 |
| Repo link in the report PDF | done | Title page (`docs/report/title.md`) |
| Recording link in the report PDF | done | Clickable on the title page: https://github.com/pavanrathod828/ridelink/releases/tag/presentation-recording |
| References checked against the real sources | done | All 12 entries in `docs/report/references.md` checked on Dec 13 (DOI records and URLs). Issue #12 |
| One PDF for the whole group, submitted through Turnitin on Canvas by Sun Dec 13, 11:59pm | **pending** | Ready to upload: `RideLink_Report.pdf`. Pavan submits. Issue #8 |

## 4. Presentation

| Requirement | Status | Proof |
|---|---|---|
| Slide deck in presentation order, with a role tag on each slide and speaker notes | done | `deliverables/RideLink_Presentation.pptx` (18 slides). The recording uses a redesigned version with the same slides, order and numbers |
| Speaker notes edited by each presenter | **pending** | `docs/slides/notes/`: 3 of 18 files are rewritten (slides 6–8, An (James)); 15 still say `status: AI draft` |
| Architecture diagram | done | Slide 16 (drawn with shapes) |
| Live demo plan | done | `docs/demo_script.md`: the timed narration for the slide 12 demo video |
| Backup demo video | done | `deliverables/demo_backup.mp4` (3:01, from `scripts/record_demo.py`) |
| Timed Zoom rehearsal | **pending** | No record of a rehearsal in the repo |
| Zoom recording, 15–18 min, all members speak | partly | Recorded Dec 13; covers all 18 slides and the demo. 20:16 after trimming silences (originally 21:13), still over the handout's 15–18 min. The team confirms that every member speaks. Issue #7 |
| Recording link in the README and the report | done | [Release page](https://github.com/pavanrathod828/ridelink/releases/tag/presentation-recording), opens and downloads without a login |

## 5. Academic integrity

| Requirement | Status | Proof |
|---|---|---|
| AI use disclosed in the README | done | README "AI assistance" |
| AI use disclosed in the report | done | `docs/report/sections/07_contributions.md`: "We used Claude Code (Anthropic) throughout the project: …" |
| The prompt used to build the app is available | done | [ai_build_prompt.md](ai_build_prompt.md) |
| External sources credited (OpenStreetMap, OSMnx, NetworkX, libraries, Easley & Kleinberg, Gale & Shapley, Claude Code) | done | README "Citations", report References |
| Citations verified | done | `docs/report/references.md`, checked Dec 13 |
| Every member can explain all submitted code, including AI-assisted code | **pending** | Q&A tables and gotchas in [TEAM_TASKS.md](TEAM_TASKS.md); each member passes the quiz in their role prompt (`docs/prompts/roleN.md`) |
| Contributions listed are the ones that really happened | **pending** | [CONTRIBUTIONS.md](../CONTRIBUTIONS.md) (each member writes their own, incl. AI help). Issue #9 |
| Report sections written in each member's own words | **pending** | Report owners. The draft is a starting point only |

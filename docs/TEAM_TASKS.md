# RideLink team tasks

This is Section 5 of the [team plan](team_plan.pdf), updated to match the code as it is now.
The app is built, tested and pushed. Your job is to **own** one part:

* understand it well enough to explain any line;
* check that it works;
* make **one real change** of your own and open a pull request (PR);
* rewrite the speaker notes for your slides in your own words;
* rewrite your report section in your own words.

## Team, roles and presentation order

Roles are **assigned by the lead developer**; nobody needs to claim one. Aryan is also the team
lead: he schedules and hosts the Zoom recording ([#7](https://github.com/pavanrathod828/ridelink/issues/7))
and collects everyone's report sections by 6pm.

| Presents | Person | GitHub | Role | Issue | Slides |
|---|---|---|---|---|---|
| 1st | Aryan Lakhani, team lead | @Aryan4443 | 2: Road network and data | [#1](https://github.com/pavanrathod828/ridelink/issues/1) | 1–3 |
| 2nd | Aryan Lakhani, team lead | @Aryan4443 | 3: Shortest paths and the compatibility graph | [#2](https://github.com/pavanrathod828/ridelink/issues/2) | 4–5 |
| 3rd | James / An Nguyen | @Pleikuuu | 4: Greedy, min-cost flow, route repair | [#3](https://github.com/pavanrathod828/ridelink/issues/3) | 6–8 |
| 4th | Varshal Shingala | @varshalshingala227 | 5: Stability and incentives | [#4](https://github.com/pavanrathod828/ridelink/issues/4) | 9–11 |
| 5th | Fensi Aghera | (no username yet) | 6: Front end and live demo | [#5](https://github.com/pavanrathod828/ridelink/issues/5) | 12 (live demo) |
| 6th | Tejas Diyora | (no username yet) | 7: Testing, results and report editor; also reference verification ([#12](https://github.com/pavanrathod828/ridelink/issues/12)) | [#6](https://github.com/pavanrathod828/ridelink/issues/6) | 13–15 |
| 7th | Pavan Rathod, lead developer | @pavanrathod828 | 1: Lead developer and integration | admin #7–#11 | 16–18 |

Each slide's tag shows the presenter's first name, read from [CONTRIBUTIONS.md](../CONTRIBUTIONS.md).

**Start here:** [docs/prompts/START_HERE.md](prompts/START_HERE.md). It gets you set up and gives
you a prompt to paste into your own AI assistant, which then walks you through everything below.
Rules for AI assistants are in [CLAUDE.md](../CLAUDE.md); progress is in [STATUS.md](../STATUS.md).

Each role has a GitHub issue with the same checklist:
[open issues](https://github.com/pavanrathod828/ridelink/issues). Yours is assigned in the table
above.

**Definition of done** for a role: the issue checklist is ticked, your PR is merged, your report
part is rewritten in your own words, your speaker notes are edited, you have passed the quiz, and
your section of [CONTRIBUTIONS.md](../CONTRIBUTIONS.md) is written.

## Deadlines

| When | What | Who |
|---|---|---|
| Fri Dec 11, morning | App cloned and running on your laptop. Your files read. Your speaker notes ready (`docs/slides/notes/`). | All |
| Fri Dec 11 (time TBD) | Zoom rehearsal, then the final Zoom recording | All |
| Sat Dec 12, 6:00pm | Report part rewritten (`docs/report/sections/`) and your PR merged | All |
| Sun Dec 13, 6:00pm | Final report: cut to 2 pages, references checked, repo + recording links added | Role 7 + Pavan |
| Sun Dec 13, 11:59pm | One PDF submitted through Turnitin on Canvas | Pavan |

## How to commit (never push to `main`)

```bash
git checkout main && git pull
git checkout -b role3-dijkstra-test          # roleN-topic
# ...make your change...
pytest                                       # must pass
python scripts/build_deliverables.py         # if you changed report/slide text: must pass
git restore deliverables/ README.md          # don't commit rebuilt deliverables (Pavan rebuilds after merging)
git add <your files>
git commit -m "Role 3: add hand-worked Dijkstra test"
git push -u origin role3-dijkstra-test
# open the link GitHub prints, click "Create pull request", fill in the template
```

Pavan reviews and merges. The PR template asks what you did yourself, what AI helped with, how you
tested it, and whether you can explain every line. Pavan rebuilds `deliverables/` on `main` after
merging, so PRs never fight over the binary .pptx/.docx files.

## Setup (10 minutes)

See [docs/prompts/START_HERE.md](prompts/START_HERE.md). In short: clone the repo, make a venv,
run `pip install -r requirements.txt`, then `uvicorn app.main:app`, open http://localhost:8000, and
run `pytest`.

---

## Role 1: Lead developer and integration (Pavan)

**Owns:** whole repo, `app/main.py`, `app/pipeline.py`, `README.md`, submission

**Already built:**
- [x] Repo, app, cached map, built front end, results, README
- [x] Invites sent: Pleikuuu, varshalshingala227, Aryan4443

**Still to do:** these are tracked as `admin` issues assigned to Pavan.
- Invite the remaining members
- Review and merge PRs
- Host and record the Zoom presentation
- Fill in the README contributions table
- Give the instructor access
- Submit

**Slides 16–18:** system architecture (front end → API → pipeline → cached data), then limitations
and improvements, then wrap-up (about 2 min). Notes: `docs/slides/notes/slide16_role1.md` to
`slide18_role1.md`.

**Report:** Implementation Part A (`docs/report/sections/04_implementation.md`, with Role 6),
Evaluation Part B (`docs/report/sections/06_evaluation.md`, with Role 5), title page
(`docs/report/title.md`).

---

## Role 2: Road network and data

**Owns:** `app/graph_loader.py`, `app/scenario_gen.py`, `scripts/build_map.py`,
`scripts/generate_scenario.py`, `data/`

**What it is.** `scripts/build_map.py` used OSMnx to download every drivable OpenStreetMap street
within 5 km of CSULB. It kept the largest strongly connected component and wrote
`data/roads.json`.

* **Road graph G:** directed. Nodes are intersections, edges are road segments, and each edge has
  `travel_time` (seconds) and `length` (meters).
* **Snapping:** `graph_loader.snap` attaches each home or pickup to its nearest intersection.
  `campus_node` snaps campus to the nearest *two-way* intersection (on Beach Drive).
* **Rush hour:** multiplies every travel time by 1.5, on a copy of the graph.
* **Scenarios:** `app/scenario_gen.py` places simulated people in Long Beach, Lakewood Village and
  Seal Beach neighborhoods, at least 1.5 km from campus, with a fixed seed.

**Already built:**
- [x] Map downloaded and committed: `data/roads.json`
- [x] Scenarios committed: `tiny`, `normal`, `scarce`, `clustered`, `spread` (plus `greedy_trap`)
- [x] Tests: graph is directed and strongly connected; generator is deterministic; committed files
  match the generator

<!-- role2-checklist-start -->
- [ ] **Start here:** paste [`docs/prompts/role2.md`](prompts/role2.md) into your AI assistant (Claude Code, Cursor, ChatGPT, Copilot)
- [ ] Clone, run the app, run `pytest`
- [ ] Read `app/graph_loader.py` and `app/scenario_gen.py` until you can explain every line
- [ ] Count from `data/roads.json`: nodes, edges, how many edges are one-way (u→v with no v→u), average edge travel time
- [ ] Seed check: run `python scripts/generate_scenario.py --drivers 30 --riders 60 --seed 427 --name seedcheck --out /tmp/a` twice and compare the files; then once with another seed and confirm they differ
- [ ] In the app, pick `tiny`, hover one driver and check that the snapped point is near their home
- [ ] Turn on rush hour on `normal`: note how compatible pairs change (Compatibility graph tab)
- [ ] **Your one real change:** write `docs/network_stats.md` with your counts, the seed check and the rush-hour numbers, and open a PR
- [ ] Slides 1–3 (1. RideLink; 2. The problem: share the ride to CSULB; 3. Road graph G: the streets near campus): rewrite your speaker notes in your own words: `docs/slides/notes/slide01_role2.md`, `docs/slides/notes/slide02_role2.md`, `docs/slides/notes/slide03_role2.md`. Set each file's status to `rewritten by <your name>`. Slide text is under your slide ids in `docs/slides/slides.yaml` (slide 1's team line already lists everyone; fix it if a name is wrong)
- [ ] Report: rewrite `docs/report/sections/01_problem.md` (all) and your part of `02_network.md` (road graph G) in your own words, within the word budget in the file's header; numbers stay as `{{placeholders}}`. Set your part's status to `rewritten by <your name>`
- [ ] `pytest` passes and `python scripts/build_deliverables.py` passes (report body still ≤ 2 pages)
- [ ] Add your section to `CONTRIBUTIONS.md`: what you did yourself and what AI helped with (Summary ≤ 60 characters)
- [ ] Pass the 5-question quiz at the end of your role prompt (questions from "Be ready to answer" for your role in `docs/TEAM_TASKS.md`)
<!-- role2-checklist-end -->

**Be ready to answer:**

| Question | Short answer |
|---|---|
| Why a directed graph? | One-way streets: travel from a to b can differ from b to a. |
| Why travel time, not distance? | Drivers care about minutes and arrival deadlines. A longer freeway route can be faster. |
| What does snapping mean? | Homes aren't intersections, so each point is attached to its nearest node of G. |
| Why is campus on Beach Drive? | The exact CSULB point is on a driveway with one way in. Closing that one segment would cut everyone off, so campus snaps to the nearest two-way intersection. |
| Is the data real? | Roads are real (OpenStreetMap, credited). People are simulated, so results show how the method behaves, not real demand. |
| Does rush hour change routes? | No. Every edge is multiplied by the same 1.5, so the fastest path stays the same. Times grow, so detours and arrivals grow, and fewer pairs fit the limits. |

---

## Role 3: Shortest paths and the compatibility graph

**Owns:** `app/shortest_path.py`, `app/compatibility.py`

**What it is.** Our own Dijkstra (`shortest_path.dijkstra`) uses a binary heap (`heapq`) with
lazy deletion. `TravelTimes` runs it once from every distinct driver home and rider pickup, and
once from campus on the **reversed** graph: |D| + |R| + 1 runs, each O(E log V). Those runs give
every detour:
`detour(d, r) = t(d, r) + t(r, C) − t(d, C)`.

`compatibility.build_compatibility_graph` adds edge (d, r) only if the detour is within d's limit
and both people still arrive on time. `b_stats` reports pairs, density, rider degrees, degree-0
riders and connected components.

**Already built:**
- [x] Hand-worked 6-node test (`tests/test_dijkstra.py::test_hand_worked_six_node_graph`)
- [x] Comparison with NetworkX on 100 random graphs, the reversed-graph test, and two detour-0
  tests

<!-- role3-checklist-start -->
- [ ] **Start here:** paste [`docs/prompts/role3.md`](prompts/role3.md) into your AI assistant (Claude Code, Cursor, ChatGPT, Copilot)
- [ ] Clone, run the app, run `pytest`
- [ ] Read `app/shortest_path.py` line by line until you can explain each line
- [ ] Work out the existing 6-node test in `tests/test_dijkstra.py` on paper and check it matches
- [ ] Explain the detour-0 test using the formula (rider on the driver's fastest path)
- [ ] Run `normal` and record B's stats from the Compatibility graph tab: pairs, density, degree-0 riders, components
- [ ] **Your one real change:** add your OWN hand-worked test: a new 5–6 node graph with at least one one-way edge, distances computed by hand (show the work in a comment), checking `dijkstra` distances and one path. Open a PR.
- [ ] Slides 4–5 (4. Dijkstra and the detour rule; 5. Compatibility graph B): rewrite your speaker notes in your own words: `docs/slides/notes/slide04_role3.md`, `docs/slides/notes/slide05_role3.md`. Set each file's status to `rewritten by <your name>`. Slide text is under your slide ids in `docs/slides/slides.yaml`
- [ ] Report: rewrite your part of `docs/report/sections/03_algorithm.md` (stages 1–2) in your own words, within the word budget in the file's header; numbers stay as `{{placeholders}}`. Set your part's status to `rewritten by <your name>`
- [ ] `pytest` passes and `python scripts/build_deliverables.py` passes (report body still ≤ 2 pages)
- [ ] Add your section to `CONTRIBUTIONS.md`: what you did yourself and what AI helped with (Summary ≤ 60 characters)
- [ ] Pass the 5-question quiz at the end of your role prompt (questions from "Be ready to answer" for your role in `docs/TEAM_TASKS.md`)
<!-- role3-checklist-end -->

**Be ready to answer:**

| Question | Short answer |
|---|---|
| Why Dijkstra and not BFS? | BFS finds the fewest edges. Our edges have different travel times, so we need weighted shortest paths. Weights are never negative, so Dijkstra is correct. |
| Why the reversed graph? | We need t(x, campus) for every x. Reversing every edge and running Dijkstra once from campus gives all of them in one run. |
| What is lazy deletion? | Instead of decreasing a key inside the heap, we push a new entry and skip stale ones when they're popped. |
| Complexity? | O(E log V) per run with a binary heap, times \|D\| + \|R\| + 1 runs. Under half a second for 30 drivers and 60 riders. |
| How do you know Dijkstra is right? | Tests compare it with NetworkX on 100 random graphs, plus hand-worked graphs. |
| Why is B so dense on `normal`? | 5 km map, 10-minute detour limit: 85% of driver–rider pairs are compatible. |

---

## Role 4: Matching algorithms (greedy, min-cost flow, route repair)

**Owns:** `app/matchers/base.py`, `app/matchers/greedy.py`, `app/matchers/min_cost_flow.py`,
`app/routing.py`

**What it is.**

* **Greedy** sorts B's edges by detour and takes each one if the driver has a free seat and the
  rider is still unmatched.
* **Min-cost max-flow** builds this network and calls `nx.max_flow_min_cost`:
  * source → driver: capacity = seats
  * driver → rider: capacity 1, cost = detour in whole seconds
  * rider → sink: capacity 1

  The result is the most riders, then the least total detour.
* **Routing** tries every pickup order (at most 4! = 24) and keeps the fastest. B checks pairs one
  at a time, so a full car can still break a limit. **Iterative repair**
  (`routing.match_with_repair`) handles that: for each broken car, delete from B the one pair whose
  removal saves the most time, rerun the same matcher, and repeat until every route passes.

**Already built:**
- [x] Hand-worked 2-driver, 3-rider flow test
- [x] Greedy-trap test and `data/scenarios/greedy_trap.json` (made by
  `scripts/make_greedy_trap.py`)
- [x] Capacity tests and repair tests

<!-- role4-checklist-start -->
- [ ] **Start here:** paste [`docs/prompts/role4.md`](prompts/role4.md) into your AI assistant (Claude Code, Cursor, ChatGPT, Copilot)
- [ ] Clone, run the app, run `pytest`
- [ ] Read `greedy.py`, `min_cost_flow.py` and `routing.py` until you can explain every line
- [ ] Work the existing 2-driver / 3-rider test (`tests/test_matchers.py::two_by_three`) by hand and check the expected answer
- [ ] Open `data/scenarios/greedy_trap.json` and `scripts/make_greedy_trap.py`. Draw the trap on paper and explain why greedy loses a rider
- [ ] Run `greedy_trap` with all three algorithms in the app; screenshot the difference (or use `docs/screenshots/greedy_trap_compare.png`)
- [ ] Run the capacity tests (`pytest tests/test_matchers.py -k "seats or capacity"`) and explain why no driver can get more riders than seats in the flow model
- [ ] Run `normal` and note "repair rounds / pairs removed" for each algorithm (Compare tab)
- [ ] **Your one real change (a):** add a SECOND hand-worked min-cost flow test with a different small B (e.g. 2–3 drivers, 3–4 riders), answer worked out by hand in a comment
- [ ] **Your one real change (b):** write `docs/greedy_trap_walkthrough.md`: the four detours, what greedy picks and why, what flow picks and why. Open one PR with both.
- [ ] Slides 6–8 (6. Greedy can strand a rider; 7. Min-cost flow: most riders first; 8. Routes and iterative repair): rewrite your speaker notes in your own words: `docs/slides/notes/slide06_role4.md`, `docs/slides/notes/slide07_role4.md`, `docs/slides/notes/slide08_role4.md`. Set each file's status to `rewritten by <your name>`. Slide text is under your slide ids in `docs/slides/slides.yaml`
- [ ] Report: rewrite your part of `docs/report/sections/03_algorithm.md` (stages 3–4) in your own words, within the word budget in the file's header; numbers stay as `{{placeholders}}`. Set your part's status to `rewritten by <your name>`
- [ ] `pytest` passes and `python scripts/build_deliverables.py` passes (report body still ≤ 2 pages)
- [ ] Add your section to `CONTRIBUTIONS.md`: what you did yourself and what AI helped with (Summary ≤ 60 characters)
- [ ] Pass the 5-question quiz at the end of your role prompt (questions from "Be ready to answer" for your role in `docs/TEAM_TASKS.md`)
<!-- role4-checklist-end -->

**Be ready to answer:**

| Question | Short answer |
|---|---|
| Why does flow match the most riders? | Each unit of flow is one rider reaching the sink. Capacities enforce seats and one ride per rider, so max flow = the largest feasible assignment on B. |
| Why integer costs? | NetworkX's min-cost flow is only exact with integers, so detours are stored in seconds. |
| When is greedy as good as flow? | When there are plenty of seats and riders don't compete for the same driver. It loses when seats are scarce or a rider has only one option (`greedy_trap`). |
| What if a driver's full trip is too long? | Iterative repair: remove the one pair whose removal saves that driver the most time, rerun the same matcher, and repeat until every car's whole trip passes. |
| Is the repaired result optimal? | Flow is optimal on the reduced B it ends with. The team plan says "optimal among routes that are actually feasible"; say "on the reduced B" instead, because repair is a heuristic and never puts a removed pair back (gotchas 2–3). |

---

## Role 5: Matching markets, stability and incentives

**Owns:** `app/matchers/stable.py`, `app/stability_check.py`, `app/constricted.py`,
`app/cost_sharing.py`

**What it is.**

* **Stable matching** is many-to-one Gale–Shapley with riders proposing. Riders rank drivers by
  earliest arrival at campus. Drivers rank riders by smallest detour and hold up to `seats`
  proposals. Ties go by id.
* **`stability_check.blocking_pairs`** counts blocking pairs on B.
* **`stability_check.whole_trip_blocking_pairs`** counts pairs that route repair removed but that
  would still block. The rider prefers that driver (or has no ride), and the driver can either add
  the rider to a free seat or swap out a rider it likes less, with the new car passing both
  route checks.
* **`constricted.find_constricted_set`** uses a min cut to find riders S whose compatible drivers
  N(S) have fewer seats than |S| (Hall's condition fails).
* **`cost_sharing`** splits gas cost ($0.18/mile) in proportion to each person's solo distance and
  checks that each rider pays less than driving alone.

**Already built:**
- [x] Gale–Shapley has 0 blocking pairs (on `tiny` and `normal`, and after repair on every
  generated scenario)
- [x] Checker test with a hand-made unstable matching
- [x] Constricted-set tests
- [x] Cost-sharing test
- [x] Whole-trip checker with a small hand-made case

<!-- role5-checklist-start -->
- [ ] **Start here:** paste [`docs/prompts/role5.md`](prompts/role5.md) into your AI assistant (Claude Code, Cursor, ChatGPT, Copilot)
- [ ] Clone, run the app, run `pytest`
- [ ] Read `stable.py`, `stability_check.py`, `constricted.py` and `cost_sharing.py` until you can explain every line
- [ ] Run Gale–Shapley by hand on `tiny` (3 drivers, 5 riders) and check it matches the app (Stable)
- [ ] Run `normal` and record the blocking pairs for greedy, flow and stable (Compare tab)
- [ ] **Your one real change (a):** add a hand-solved Gale–Shapley test on a small case you design (2–3 drivers, 3–5 riders): write both sides' preference lists and every proposal/rejection round in a comment, then assert `stable.match` gives your answer
- [ ] **Your one real change (b):** write `docs/constricted_set_scarce.md`: run `scarce`, open the Compatibility graph tab, record S, N(S), |S| and seats(N(S)), and explain why some riders can't be served whatever algorithm we use (screenshot welcome)
- [ ] *Optional extra (not in the team plan):* add a hand-worked test for `whole_trip_blocking_pairs` on a case different from the existing one (e.g. a full driver who would swap a less-preferred rider), with the reasoning in a comment
- [ ] Check cost sharing on `normal`: every matched rider pays less than driving alone? (Compare tab, "Riders paying less than driving alone")
- [ ] Slides 9–11 (9. Gale–Shapley: a stable matching; 10. Constricted sets: who can't ride; 11. Cost sharing: a reason to join): rewrite your speaker notes in your own words: `docs/slides/notes/slide09_role5.md`, `docs/slides/notes/slide10_role5.md`, `docs/slides/notes/slide11_role5.md`. Set each file's status to `rewritten by <your name>`. Slide text is under your slide ids in `docs/slides/slides.yaml`
- [ ] Report: rewrite your parts of `docs/report/sections/02_network.md` (graph B and the CECS 427 link) and `06_evaluation.md` (strengths, stable vs optimal) in your own words, within the word budget in the file's header; numbers stay as `{{placeholders}}`. Set your part's status to `rewritten by <your name>`
- [ ] `pytest` passes and `python scripts/build_deliverables.py` passes (report body still ≤ 2 pages)
- [ ] Add your section to `CONTRIBUTIONS.md`: what you did yourself and what AI helped with (Summary ≤ 60 characters)
- [ ] Pass the 5-question quiz at the end of your role prompt (questions from "Be ready to answer" for your role in `docs/TEAM_TASKS.md`)
<!-- role5-checklist-end -->

**Be ready to answer:**

| Question | Short answer |
|---|---|
| What's a blocking pair? | A driver and a rider who both prefer each other to what they got (the driver has a free seat or would drop a less-preferred rider). |
| Does it matter who proposes? | Yes. The proposing side gets its best stable outcome. Riders propose here, so it's rider-optimal. |
| Why can stable cost more detour? | Riders pick the earliest arrival, not the smallest detour. On `normal`, stable drives 113.3 min vs flow's 64.0. |
| Is the final stable matching really stable? | On the repaired B, yes (0). Under the whole-trip rule, `normal` has 2 hidden blocking pairs (see gotchas). |
| Why would a rider join? | Cost sharing: each rider pays less than driving alone. |

---

## Role 6: Front end and live demo

**Owns:** `frontend/src/`: `App.jsx`, `api.js`, `components/ControlPanel.jsx`, `MapView.jsx`,
`GraphView.jsx`, `CompareView.jsx`, `AddYourself.jsx`, `MetricsStrip.jsx`, `styles.css`

**What it is.** A React app that never computes paths. It sends a scenario and settings to the API
and draws what comes back.

* **ControlPanel:** scenario picker or Generate, algorithm, detour slider (0–20), rush hour, preset
  closures, click-a-road-to-close, Run match.
* **MapView:** drivers blue, riders orange, unmatched red with the reason, campus a gold star,
  routes in their own colors, closures dashed red.
* **GraphView:** graph B. Matched edges are bold, and pairs removed by repair are dashed red.
* **CompareView:** charts and a metrics table for all three algorithms.
* **AddYourself:** join a scenario and see your match.

The built app in `frontend/dist` is committed and served by FastAPI at `/`.

**Already built:**
- [x] Every tab works and the build is committed
- [x] Screenshots in `docs/screenshots/`

<!-- role6-checklist-start -->
- [ ] **Start here:** paste [`docs/prompts/role6.md`](prompts/role6.md) into your AI assistant (Claude Code, Cursor, ChatGPT, Copilot)
- [ ] Clone, run the app (`uvicorn app.main:app`), click every control in every tab
- [ ] Install Node 20+ (nodejs.org), then `cd frontend && npm install && npm run dev` (keep uvicorn running; dev server on http://localhost:5173)
- [ ] Post any bug as a GitHub issue with a screenshot (or fix it: see below)
- [ ] **Your one real change:** write `docs/demo_script.md`: exact clicks in order for ~3.5 min (suggested: `tiny` → `greedy_trap` (greedy vs. flow) → `scarce` on the Compare tab → close a road → rush hour on → detour slider → Add yourself; use `scarce` and `greedy_trap` to show differences, because `normal` has plenty of seats and the algorithms look alike there), what to say at each click, and a fallback if something breaks. Include any front-end fixes you make (run `npm run build` and commit `frontend/dist` with them). Open a PR.
- [ ] Rehearse the demo twice with a timer; screen-record one clean run as a backup
- [ ] Slide 12 (Live demo): rewrite your speaker notes in your own words: `docs/slides/notes/slide12_role6.md`. Set each file's status to `rewritten by <your name>`. Slide text is under your slide ids in `docs/slides/slides.yaml`
- [ ] Report: rewrite your part of `docs/report/sections/04_implementation.md` (front end) in your own words, within the word budget in the file's header; numbers stay as `{{placeholders}}`. Set your part's status to `rewritten by <your name>`
- [ ] `pytest` passes and `python scripts/build_deliverables.py` passes (report body still ≤ 2 pages)
- [ ] Add your section to `CONTRIBUTIONS.md`: what you did yourself and what AI helped with (Summary ≤ 60 characters)
- [ ] Pass the 5-question quiz at the end of your role prompt (questions from "Be ready to answer" for your role in `docs/TEAM_TASKS.md`)
<!-- role6-checklist-end -->

**Be ready to answer:**

| Question | Short answer |
|---|---|
| How does the front end talk to the back end? | Axios calls (`src/api.js`) send JSON and get JSON back. `POST /match`, `/compare` and `/graph/stats`; `GET /scenarios`, `/closures` and `/edge/nearest`. |
| Where is the algorithm run? | Only on the back end. The front end only draws the result. |
| Why React-Leaflet? | Free OpenStreetMap tiles, easy markers and lines, and the same data source as the roads. |
| Why does the instructor not need Node? | The built app (`frontend/dist`) is committed and FastAPI serves it. Node is only needed to change the front end. |

---

## Role 7: Testing, results and report editor

**Owns:** `tests/`, `scripts/run_scenarios.py`, `results/`, the final report

**What it is.** Testing comes in two layers:

* **Unit tests** (pytest) on small graphs with known answers.
* **Scenario runs** (`scripts/run_scenarios.py`) on `tiny`, `normal`, `scarce`, `clustered`,
  `spread`, `greedy_trap`, `normal` + rush hour, `normal` + each preset closure, and a detour sweep
  from 0 to 20 min. They write `results/metrics.csv`, `results/summary.md`, `detour_sweep.png` and
  `compare_normal.png`.

**Already built:**
- [x] 179 tests
- [x] Results and charts committed (every number comes from the script)

<!-- role7-checklist-start -->
- [ ] **Start here:** paste [`docs/prompts/role7.md`](prompts/role7.md) into your AI assistant (Claude Code, Cursor, ChatGPT, Copilot)
- [ ] **Act as the instructor:** clone the repo fresh and follow ONLY the README. Anything unclear or broken: fix the README.
- [ ] Run `pytest`; all tests must pass. Post failures in the chat.
- [ ] `pip install -r requirements-dev.txt`, run `python scripts/run_scenarios.py`, and check `results/summary.md` matches what's committed (runtime may differ)
- [ ] Check Table 1 in `docs/report/sections/05_results.md` (a draft built from placeholders) against `results/metrics.csv`; decide which rows to keep and pick the one chart (`results/detour_sweep.png` or `compare_normal.png`)
- [ ] **Your one real change:** a PR with your README fixes from the fresh-clone test, plus the results table and chart you'll use in the report (e.g. `results/report_table.md`)
- [ ] Sat 6pm–Sun 6pm: after everyone's parts are merged, run `python scripts/build_deliverables.py` and cut words in `docs/report/sections/` until the body fits in 2 pages (12 pt, single-spaced, 1-inch margins; title page and references don't count). Never shrink the font, margins or spacing.
- [ ] Check every reference in `docs/report/references.md` at its source and mark it `[verified by <name>]` (issue #12). Pavan adds the recording link to `docs/report/title.md`.
- [ ] Slides 13–15 (13. Testing: N tests, all passing; 14. Results across scenarios; 15. Detour sweep on normal): rewrite your speaker notes in your own words: `docs/slides/notes/slide13_role7.md`, `docs/slides/notes/slide14_role7.md`, `docs/slides/notes/slide15_role7.md`. Set each file's status to `rewritten by <your name>`. Slide text is under your slide ids in `docs/slides/slides.yaml`
- [ ] Report: rewrite `docs/report/sections/05_results.md` and your sentence in `07_contributions.md` in your own words, within the word budget in the file's header; numbers stay as `{{placeholders}}`. Set your part's status to `rewritten by <your name>`
- [ ] `pytest` passes and `python scripts/build_deliverables.py` passes (report body still ≤ 2 pages)
- [ ] Add your section to `CONTRIBUTIONS.md`: what you did yourself and what AI helped with (Summary ≤ 60 characters)
- [ ] Pass the 5-question quiz at the end of your role prompt (questions from "Be ready to answer" for your role in `docs/TEAM_TASKS.md`)
<!-- role7-checklist-end -->

**Be ready to answer:**

| Question | Short answer |
|---|---|
| How do you know the answers are right? | Unit tests on small graphs with hand-worked answers, plus Dijkstra checked against NetworkX on 100 random graphs. |
| What do the results show? | On `normal`, flow serves 60/60 with the least detour (64.0 min). Stable serves 60/60 with 0 blocking pairs on repaired B but 113.3 min of detour. Greedy serves 59. On `scarce` all three fill all 28 seats. Rush hour cuts compatible pairs from 1,532 to 989. Quote numbers from `results/metrics.csv`. |
| Why does the detour sweep level off? | From 14 minutes up, B stops growing (1,667 pairs): arrival deadlines, not the detour limit, decide who is compatible. |

---

## Q&A gotchas (everyone should know these)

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
7. **The design doc vs what was built.** [design_architecture.pdf](design_architecture.pdf) was
   the plan. The built app differs:
   * the map is `data/roads.json`, not GraphML;
   * one server (`uvicorn`) serves the built front end, so there's no CORS or second terminal;
   * there are no preference filters (gender, smoking);
   * route repair and whole-trip blocking pairs were added.

<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/hero-dark.svg">
  <img src="docs/readme/hero-light.svg" alt="RideLink: matching CSULB commuters on a real road network" width="100%">
</picture>

**Pair carpool drivers with riders so the most riders get a ride with the least extra driving.**

[![Python 3.11](https://img.shields.io/badge/python-3.11-3776AB?logo=python&logoColor=white)](#quick-start) [![FastAPI](https://img.shields.io/badge/FastAPI-009688?logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com) [![React](https://img.shields.io/badge/React-20232A?logo=react&logoColor=61DAFB)](https://react.dev) [![NetworkX](https://img.shields.io/badge/NetworkX-3.x-4c78a8)](https://networkx.org) [![OpenStreetMap](https://img.shields.io/badge/OpenStreetMap-road%20data-7EBC6F?logo=openstreetmap&logoColor=white)](https://www.openstreetmap.org/copyright) <!-- tests-badge:start -->[![tests: 192 passing](https://img.shields.io/badge/tests-192%20passing-2ea44f?logo=pytest&logoColor=white)](#testing)<!-- tests-badge:end --> [![CI](https://github.com/pavanrathod828/ridelink/actions/workflows/tests.yml/badge.svg)](https://github.com/pavanrathod828/ridelink/actions/workflows/tests.yml)

*CECS 427 (Dynamic Networks) group project · California State University, Long Beach*

</div>

&nbsp;

## What it does

CSULB is a commuter campus. Most students drive alone, which fills parking, costs money and adds
emissions. Many drivers pass right by other students' homes, but nobody knows who lives on whose
route. RideLink finds those matches on the **real road network** around campus (OpenStreetMap).
The drivers and riders are simulated.

Pick a scenario, an algorithm and settings (detour limit, rush hour, road closures), and RideLink
draws every driver's route on a map, shows the compatibility graph, compares three matching
algorithms side by side, and lets you add yourself as a driver or rider.

<div align="center">

<img src="docs/readme/greedy-vs-flow.gif" alt="Demo: on the greedy_trap scenario, greedy serves 1 of 2 riders and min-cost flow serves both" width="820">

<sub>The <code>greedy_trap</code> scenario: greedy serves 1 of 2 riders, min-cost flow serves both.</sub>

</div>

> [!TIP]
> **Teammates — start here.**
> 1. [docs/prompts/START_HERE.md](docs/prompts/START_HERE.md): accept the invite, clone, set up, claim a role, paste your role prompt into your AI assistant.
> 2. [CLAUDE.md](CLAUDE.md) (also `AGENTS.md`): the project in 10 lines, a map of every file and its owner, all commands, and the rules your AI assistant follows.
> 3. [STATUS.md](STATUS.md): who owns which role, what's done, what's left, and the deadlines.
>
> Then take your role's checklist in [docs/TEAM_TASKS.md](docs/TEAM_TASKS.md). Work on a branch (`roleN-topic`), never on `main`, and open a pull request; Pavan reviews and merges.
<!-- This alert can be collapsed into a <details> block (or removed) before submission. -->

&nbsp;

## Quick start

You need **Python 3.11 or newer**. You don't need Node: the built front end is committed in `frontend/dist`.

**macOS / Linux**

```bash
git clone https://github.com/pavanrathod828/ridelink.git
cd ridelink
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app
```

**Windows (PowerShell)**

```powershell
git clone https://github.com/pavanrathod828/ridelink.git
cd ridelink
py -m venv .venv
.venv\Scripts\Activate.ps1     # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
uvicorn app.main:app
```

Then open **<http://localhost:8000>**. The app runs offline, except for the background map tiles,
which load from openstreetmap.org. Interactive API docs are at <http://localhost:8000/docs>.

<details>
<summary><b>Dev mode (front end)</b></summary>

&nbsp;

You need Node 20 or newer. Keep the API running (`uvicorn app.main:app`) in one terminal, then in a second terminal:

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173, API calls are proxied to port 8000
npm run build        # rebuilds frontend/dist (commit it)
```

</details>

&nbsp;

## How it works

Every time you press *Run match*, the pipeline in [app/pipeline.py](app/pipeline.py) runs four stages:

<div align="center">

<img src="docs/readme/pipeline.svg" alt="Pipeline: Dijkstra, build B, match, route repair" width="100%">

</div>

1. **Shortest paths.** Our own Dijkstra runs from every driver home and rider pickup, and once from campus on the reversed graph: |D| + |R| + 1 runs.
2. **Build B.** Add every driver–rider pair that passes the detour and arrival limits.
3. **Match.** Greedy, min-cost max-flow or stable (Gale–Shapley).
4. **Routes and iterative repair.** For each driver, try every pickup order (at most 4! = 24) and keep the fastest. B checks pairs one at a time, so a car with several riders can still break the detour or arrival limit on its whole trip. When that happens, repair ([app/routing.py](app/routing.py)) deletes from B the one (driver, rider) pair whose removal saves that driver the most time, reruns the same matcher on the reduced B, and repeats until every route passes.

With t(a, b) the shortest travel time from a to b and C the campus, a rider r is worth picking up for driver d when the extra driving is small:

$$
\text{detour}(d,r)=t(d,r)+t(r,C)-t(d,C)
$$

<div align="center">
<img src="docs/readme/detour.svg" alt="How detour works: the driver's own route, a rider off the route, and the extra segment" width="560">
</div>

Edge (d, r) is in B only if `detour(d, r) ≤ d's max detour` (10 min by default) **and**
`departAfter(d) + t(d, r) + t(r, C) ≤ min(arriveBy(d), arriveBy(r))`. The edge weight is the detour.
Each driver has `seats` (1–4), so matching is a **b-matching**: one driver can take several riders.

| | **G: road graph** | **B: compatibility graph** |
|---|---|---|
| Type | Weighted, directed | Bipartite (drivers × riders) |
| Nodes | 4,338 street intersections within 5 km of CSULB (OpenStreetMap) | Drivers on one side, riders on the other |
| Edges | 11,610 road segments; one-way streets stay one-way | (d, r) pairs that pass the detour and arrival checks |
| Weight | Travel time in seconds = length ÷ speed (×1.5 at rush hour) | The detour, in minutes |
| Notes | One strongly connected component; campus is the nearest two-way intersection to (33.7838, −118.1141) | Capacity: each driver has 1–4 seats |

```mermaid
flowchart LR
    UI["React front end<br/>Leaflet map, graph, compare, add yourself"] -->|JSON| API["FastAPI<br/>app/main.py"]
    API --> P["Pipeline<br/>Dijkstra → B → matcher → route repair"]
    P --> D[("Cached data<br/>data/roads.json<br/>data/scenarios/*.json")]
    API -.serves.-> UI
```

Afterwards the app works out cost sharing, blocking pairs (on the final matching, using the reduced B) and metrics.

&nbsp;

## The three matchers

| | **Greedy** | **Min-cost max-flow** | **Stable (Gale–Shapley)** |
|---|---|---|---|
| Optimizes | Cheapest edge first | Most riders, then least total detour | Nothing global; riders propose to their favorite driver |
| Guarantee | None | Most riders **on its reduced B** | No blocking pair **in the reduced B** |
| Caveat | Can serve fewer riders than flow (`greedy_trap`: 1 of 2 vs 2 of 2) | "Most riders" is not guaranteed over every set of feasible car trips; hundreds of blocking pairs | Riders prefer early arrival, not small detour, so it drives more and needs more repair |

Both guarantees are stated about the **reduced B** that remains after route repair. Repair is a
heuristic: it removes one pair per broken car per round and never puts a pair back. So a pair
that repair removed can still block under the **whole-trip rule** (the rider prefers that driver and the
driver can fit them in the final car). On the default scenarios only stable on `normal` has any (2),
so under that stricter rule it is not perfectly stable. See [Limitations](#limitations).

&nbsp;

## Results

<div align="center">
<img src="docs/readme/results.svg" alt="Bar chart of riders matched and total detour for greedy, flow and stable on scarce and normal" width="100%">
</div>

All numbers come from `results/metrics.csv`, written by `scripts/run_scenarios.py`. The table below is
generated by `scripts/build_readme_assets.py` from [results/summary.md](results/summary.md); the full
tables are there.

<!-- results:start -->
| Scenario | Algorithm | Riders matched | Total detour | Blocking pairs (reduced B) | Blocking pairs (whole-trip) | Repair rounds / pairs removed |
|---|---|---|---|---|---|---|
| `normal` | Greedy | 59/60 (98.3%) | 71.1 min | 379 | 0 | 1 / 1 |
| `normal` | Min-cost flow | 60/60 (100.0%) | 64.0 min | 396 | 0 | 0 / 0 |
| `normal` | Stable | 60/60 (100.0%) | 113.3 min | 0 | 2 | 10 / 25 |
| `scarce` | Greedy | 28/60 (46.7%) | 27.9 min | 14 | 0 | 0 / 0 |
| `scarce` | Min-cost flow | 28/60 (46.7%) | 22.0 min | 19 | 0 | 0 / 0 |
| `scarce` | Stable | 28/60 (46.7%) | 35.3 min | 0 | 0 | 0 / 0 |
| `greedy_trap` | Greedy | 1/2 (50.0%) | 0.0 min | 0 | 0 | 0 / 0 |
| `greedy_trap` | Min-cost flow | 2/2 (100.0%) | 5.2 min | 1 | 0 | 0 / 0 |
| `greedy_trap` | Stable | 1/2 (50.0%) | 0.0 min | 0 | 0 | 0 / 0 |
<!-- results:end -->

The two blocking-pair columns count different pairs and do not overlap; add them for the total.

* **Min-cost flow** serves the most riders with the least detour on `normal`, and needed no repair there.
* **Stable** has zero blocking pairs in the reduced B and also serves all 60, but drives 77% more (113.3 vs 64.0 min): it needed 10 repair rounds and lost 25 pairs from B.
* **Greedy** serves 59 of 60 on `normal`.
* **`scarce`** (10 drivers, 28 seats, 60 riders): every algorithm serves 28, filling every seat. The constricted-set finder returns all 60 riders, whose compatible drivers have only 28 seats.
* **Flow is never beaten on riders served.** After repair it serves at least as many riders as greedy and stable in all 21 runs in `results/metrics.csv`. This is observed, not proven.

**Detour sweep.** Riders matched rises quickly, then levels off. Flow serves all 60 from a 6-minute limit, stable from 10 and greedy from 12. From 14 minutes up, B stops growing (1,667 pairs), because the arrival deadlines, not the detour limit, decide who is compatible.

![Detour sweep](results/detour_sweep.png)

**Rush hour and road closures** (`normal`, effect versus no closure):

<div align="center">
<img src="docs/readme/road-closure.gif" alt="Demo: closing I-405 near campus on the normal scenario; flow now serves 59 of 60 riders" width="820">
</div>

| Condition | Compatible pairs | Riders matched (greedy / flow / stable) | Riders reassigned (greedy / flow / stable) |
|---|---|---|---|
| None | 1,532 | 59 / 60 / 60 | (baseline) |
| Rush hour (×1.5) | 989 | 56 / 60 / 57 | 14 / 10 / 24 |
| Bellflower Blvd closed, Atherton St to 7th St (18 directed segments) | 1,512 | 59 / 60 / 59 | 13 / 10 / 24 |
| 7th St / CA-22 closed east of campus (28 segments) | 1,483 | 59 / 60 / 59 | 14 / 7 / 31 |
| I-405 closed near campus, Bellflower to Studebaker (14 segments) | 1,482 | 58 / 59 / 59 | 4 / 9 / 24 |

All three closures change the matching. Closing the I-405 costs one rider their ride under every algorithm. The 7th St / CA-22 closure reshuffles 31 riders under stable matching. Rush hour removes over a third of the compatible pairs: greedy falls to 56 and stable to 57, while flow still serves all 60.

&nbsp;

## Features

<table>
<tr>
<td width="50%" valign="top"><b>Real road network</b><br>4,338 intersections and 11,610 directed segments from OpenStreetMap, one-way streets included.</td>
<td width="50%" valign="top"><b>Our own Dijkstra</b><br>Binary heap with lazy deletion, checked against NetworkX on 100 random graphs.</td>
</tr>
<tr>
<td valign="top"><b>Three matchers, one input</b><br>Greedy, min-cost flow and stable run on the same compatibility graph, side by side.</td>
<td valign="top"><b>Route repair</b><br>Every final route passes the whole-trip detour and arrival checks.</td>
</tr>
<tr>
<td valign="top"><b>Compatibility graph view</b><br>Matched edges bold, removed pairs dashed red, plus a constricted set (Hall's theorem) that explains who can't be served.</td>
<td valign="top"><b>Rush hour and road closures</b><br>Preset closures near campus or click a road; see who loses their ride.</td>
</tr>
<tr>
<td valign="top"><b>Cost sharing</b><br>Gas split at $0.18/mile; every rider pays less than driving alone.</td>
<td valign="top"><b>Add yourself</b><br>Drop a pickup point on the map as a rider and get your match, pickup order and share of gas.</td>
</tr>
</table>

<div align="center">
<img src="docs/readme/add-yourself.gif" alt="Demo: add yourself as a rider on the map and get matched to a driver" width="820">
</div>

&nbsp;

## CECS 427 concepts

| Concept | Where in the code |
|---|---|
| Graph representation; weighted directed graphs | Road graph G ([app/graph_loader.py](app/graph_loader.py)) |
| Shortest paths (Dijkstra, binary heap) | Travel times, detours, routes ([app/shortest_path.py](app/shortest_path.py)) |
| Bipartite graphs, matching, b-matching | Graph B ([app/compatibility.py](app/compatibility.py)), [app/matchers/](app/matchers/) |
| Max-flow / min-cut, min-cost flow | [app/matchers/min_cost_flow.py](app/matchers/min_cost_flow.py), [app/constricted.py](app/constricted.py) |
| Constricted sets (Hall's theorem) | Why some riders cannot be served ([app/constricted.py](app/constricted.py)) |
| Matching markets, stability, blocking pairs | Gale–Shapley ([app/matchers/stable.py](app/matchers/stable.py)), [app/stability_check.py](app/stability_check.py) |
| Strategic behavior, incentives | Cost sharing ([app/cost_sharing.py](app/cost_sharing.py)): each rider pays less than driving alone; greedy (first come, first served) vs optimal |
| Network resilience | Road closures and rush hour: which riders lose their ride ([app/closures.py](app/closures.py)) |

&nbsp;

## Testing

```bash
pytest                                  # 192 tests, about 20 s
pip install -r requirements-dev.txt     # adds matplotlib (and OSMnx for rebuilding the map)
python scripts/run_scenarios.py         # rewrites results/metrics.csv, summary.md and the charts
```

**What the tests cover:**

* Dijkstra on a hand-worked 6-node graph, and against NetworkX on 100 random graphs
* the reversed-graph trick
* detour = 0 when the rider is on the driver's own route
* a hand-worked 2-driver, 3-rider flow
* the greedy trap
* zero blocking pairs after Gale–Shapley
* the blocking-pair checker on a hand-made unstable matching
* seat capacity for every algorithm and scenario
* iterative route repair: every final route is feasible
* stable has 0 blocking pairs after repair on every generated scenario
* flow serves at least as many riders as greedy and stable after repair
* constricted sets
* cost sharing
* every API endpoint

**CI.** [GitHub Actions](https://github.com/pavanrathod828/ridelink/actions/workflows/tests.yml) runs
`pytest` and `scripts/check_doc_paths.py` (every file path mentioned in the teammate docs exists) on every push and pull request.

To rebuild the slide deck and the report (from `docs/slides/` and `docs/report/`) and check the report's 2-page limit:

```bash
pip install -r requirements-docs.txt    # python-pptx, python-docx, PyYAML, pypdf
python scripts/build_deliverables.py    # also needs LibreOffice for the PDF and page check
```

To regenerate this README's animations, chart, GIFs, test badge and results table:

```bash
python scripts/build_readme_assets.py   # needs requirements-dev.txt; the GIFs are cut from deliverables/demo_backup.mp4
```

&nbsp;

## Dependencies

| Package | Used for | Where |
|---|---|---|
| FastAPI, Uvicorn, Pydantic | API and serving the front end | `requirements.txt` |
| NetworkX | Graph objects, `max_flow_min_cost`, `minimum_cut` (Dijkstra and Gale–Shapley are our own) | `requirements.txt` |
| pytest, httpx | Tests and the API test client | `requirements.txt` |
| OSMnx | Downloading the map, once, in `scripts/build_map.py` only | `requirements-dev.txt` |
| matplotlib | Charts in `scripts/run_scenarios.py` | `requirements-dev.txt` |
| Playwright | `scripts/take_screenshots.py` (images in `docs/screenshots/`) and `scripts/record_demo.py` (backup video) | `requirements-dev.txt` |
| python-pptx, python-docx, PyYAML, pypdf | `scripts/build_deliverables.py`: slide deck and report in `deliverables/`, page check | `requirements-docs.txt` (included in `requirements-dev.txt`) |
| imageio-ffmpeg | Converts the demo video to .mp4 when the system `ffmpeg` is missing or broken; cuts the README GIFs | `requirements-dev.txt` |
| React, Vite, React-Leaflet, Leaflet, react-force-graph-2d, Recharts, Axios, Overpass font | Front end | `frontend/package.json` |

Built and tested with Python 3.11.5 (NetworkX 3.6, FastAPI 0.167, OSMnx 2.1) and Node 25.

&nbsp;

## Sample data

* **`data/roads.json`:** the road graph, built by `python scripts/build_map.py` from OpenStreetMap. It's committed so the app never needs OSMnx or the internet.
* **`data/scenarios/*.json`:** simulated people, built with fixed seeds. People live at intersections in residential neighborhoods of Long Beach, Lakewood Village and Seal Beach, at least 1.5 km from campus.

| Scenario | Drivers / riders | What it shows |
|---|---|---|
| `tiny` | 3 / 5 | Small enough to work out by hand |
| `normal` | 30 / 60 | The main demo |
| `scarce` | 10 / 60 | Too few seats: constricted sets |
| `clustered` | 30 / 60 | People concentrated in 3–4 neighborhoods |
| `spread` | 30 / 60 | People spread over all neighborhoods (different seed) |
| `greedy_trap` | 2 / 2 | A real-map case where greedy serves fewer riders than flow (`scripts/make_greedy_trap.py`) |

To make more:

```bash
python scripts/generate_scenario.py --drivers 30 --riders 60 --seed 7 --layout clustered --name my_test
python scripts/generate_scenario.py --all      # rebuild the five standard scenarios
```

The same seed always gives the same file. In the app you can also choose **Generate a new one…** (nothing is saved).

Record formats:

* **Driver:** `{id, name, home:[lat,lon], seats, departAfter, arriveBy, maxDetourMin}`
* **Rider:** `{id, name, pickup:[lat,lon], arriveBy}`
* **Scenario:** `{name, destination, drivers[], riders[], closedRoads[]}`

&nbsp;

## API

The API is stateless: every request carries its own scenario.

| Endpoint | What it does |
|---|---|
| `GET /scenarios` | List the saved scenarios |
| `GET /scenarios/{name}` | Get one scenario |
| `POST /scenarios` | Generate a scenario, or validate a full one |
| `POST /match` | Run one algorithm |
| `POST /compare` | Run all three algorithms on the same input |
| `GET /graph/stats?scenario=` (or `POST /graph/stats`) | B's stats, nodes and edges, and a constricted set |
| `GET /closures` | The 3 preset road closures |
| `GET /edge/nearest?lat=&lon=` | The road segment nearest a point, for click-to-close |

&nbsp;

## Limitations

* **One morning batch.** Matching runs once for the morning commute, not in real time, and there are no return trips.
* **Travel times come from speed limits** (typical speeds where OSM has none), not live traffic. Rush hour is a single factor of 1.5 on every road.
* **People are simulated.** The results show how the methods behave, not real CSULB demand.
* **The map covers 5 km around campus**, and campus is a single point.
* **Route repair is a heuristic.** It deletes one pair per broken car per round, and a deleted pair is never added back. So flow's "most riders" holds on the reduced B, not over every possible set of feasible car trips (finding that is a much harder problem).
* **Repair can hide blocking pairs.** A pair deleted during repair is never added back, even when it would fit in that driver's final car. The "whole-trip rule" column in `results/metrics.csv` counts these pairs. On the default scenarios, only stable on `normal` has any (2), so under the whole-trip rule that matching is not perfectly stable. They also appear at rush hour (stable 2, greedy 1) and at tight detour limits in the sweep (for example, 6 for flow at a 2-minute limit).
* **No accounts, safety checks, payments or preferences** (for example, gender or smoking).

&nbsp;

<details>
<summary><b>Repo layout and data sources</b></summary>

&nbsp;

```
app/
  main.py              FastAPI routes + serves frontend/dist
  models.py            Driver, Rider, Scenario, MatchRequest, MatchResult (Pydantic)
  graph_loader.py      load roads.json once; snap points; rush hour; closures (on a copy)
  shortest_path.py     our Dijkstra (heapq, lazy deletion) + detour + reversed-graph run
  compatibility.py     build B + its statistics
  matchers/            base.py (interface + preferences), greedy.py, min_cost_flow.py, stable.py
  stability_check.py   count blocking pairs
  constricted.py       find a constricted set via min cut
  routing.py           best pickup order + full-route repair
  cost_sharing.py      split gas cost; incentive check
  metrics.py           per-run numbers
  closures.py          3 preset road closures
  scenario_gen.py      simulated people with a fixed seed
  pipeline.py          run_pipeline(scenario, algorithm, overrides) -> MatchResult
frontend/              React source (src/) and the committed build (dist/)
data/                  roads.json + scenarios/*.json
scripts/               build_map.py, generate_scenario.py, make_greedy_trap.py, run_scenarios.py,
                       build_deliverables.py (+ build_presentation.py, build_report.py, placeholders.py),
                       build_readme_assets.py, update_status.py, check_doc_paths.py;
                       dev only: take_screenshots.py, record_demo.py
tests/                 pytest
.github/               PR template, bug-report template, CI workflow (pytest + doc-path check)
CLAUDE.md, AGENTS.md   instructions for AI assistants (same file)
STATUS.md              who owns what, what's done, what's left
CONTRIBUTIONS.md       each member's own record of what they did
results/               metrics.csv, summary.md, detour_sweep.png, compare_normal.png
docs/                  assignment, team tasks, role prompts, report and slide source, screenshots,
                       checklist, readme/ (generated README animations and GIFs)
deliverables/          slide deck (.pptx), report draft (.docx + .pdf), backup demo video (.mp4)
```

**Data sources.** Road network: OpenStreetMap contributors (ODbL), downloaded once with OSMnx into
`data/roads.json`. Drivers and riders: simulated by `scripts/generate_scenario.py` with fixed seeds.
Results: `results/metrics.csv`, written by `scripts/run_scenarios.py`.

</details>

&nbsp;

## Team and contributions

Each member writes their own section of [CONTRIBUTIONS.md](CONTRIBUTIONS.md) (including the AI help
they used); `python scripts/build_deliverables.py` copies it into this table and the report. Don't
edit the table here.

**Presentation order** (slide order): Aryan Lakhani, team lead (Roles 2 and 3, back to back), then An (James) Nguyen (Role 4), Varshal Shingala (Role 5), Fensi Aghera (Role 6, live demo), Tejas Diyora (Role 7) and Pavan Rathod, lead developer (Role 1). Roles are assigned in [docs/TEAM_TASKS.md](docs/TEAM_TASKS.md#team-roles-and-presentation-order).

<!-- contributions:start -->
| Role | Member | Owns | What they did |
|---|---|---|---|
| 1. Lead developer and integration | Pavan Rathod, Lead developer (@pavanrathod828) | whole repo, `app/main.py`, `app/pipeline.py`, README, submission | Directed the AI build; repo, deliverables; slides 16–18 |
| 2. Road network and data | Aryan Lakhani, Team lead (@Aryan4443) | `app/graph_loader.py`, `app/scenario_gen.py`, `scripts/build_map.py`, `scripts/generate_scenario.py`, `data/` | Road stats + tests (#13), Role 5 PR (#15); slides 1–3 |
| 3. Shortest paths and the compatibility graph | Aryan Lakhani, Team lead (@Aryan4443) | `app/shortest_path.py`, `app/compatibility.py` | Dijkstra test (#14), Role 7 PR (#16); slides 4–5 |
| 4. Matching algorithms (greedy, min-cost flow, route repair) | An (James) Nguyen (@Pleikuuu) | `app/matchers/base.py`, `app/matchers/greedy.py`, `app/matchers/min_cost_flow.py`, `app/routing.py` | Flow test, greedy-trap walkthrough, and slides 6-8 |
| 5. Matching markets, stability and incentives | Varshal Shingala (@varshalshingala227) | `app/matchers/stable.py`, `app/stability_check.py`, `app/constricted.py`, `app/cost_sharing.py` | Presented stability and incentives (slides 9–11) |
| 6. Front end and live demo | Fensi Aghera | `frontend/src/` | Narrated the slide 12 demo video in the recording |
| 7. Testing, results and report editor | Tejas Diyora | `tests/`, `scripts/run_scenarios.py`, `results/`, the final report | Presented testing and results (slides 13–15) |
<!-- contributions:end -->

&nbsp;

## Citations and acknowledgements

* Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems*, 65, 126–139.
* Easley, D., & Kleinberg, J. (2010). *Networks, Crowds, and Markets: Reasoning About a Highly Connected World*. Cambridge University Press. Ch. 8 (Modeling network traffic using game theory) and Ch. 10 (Matching markets).
* Gale, D., & Shapley, L. S. (1962). College admissions and the stability of marriage. *The American Mathematical Monthly*, 69(1), 9–15.
* Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proceedings of the 7th Python in Science Conference (SciPy 2008)*, 11–15.
* OpenStreetMap contributors. Map data © OpenStreetMap contributors, available under the Open Database License (ODbL). https://www.openstreetmap.org/copyright
* Documentation: FastAPI (https://fastapi.tiangolo.com), React (https://react.dev), Vite (https://vite.dev), React-Leaflet (https://react-leaflet.js.org), react-force-graph (https://github.com/vasturiano/react-force-graph), Recharts (https://recharts.org), Axios (https://axios-http.com).

**AI assistance.** We used Claude Code (Anthropic) throughout the project: to write and test the code under our direction, to work through complex parts like the matching algorithms and route repair, to help each of us understand the codebase, and to coordinate work across the team. Every member reviewed the parts they present. The README's animated assets were also generated with Claude Code (`scripts/build_readme_assets.py`).

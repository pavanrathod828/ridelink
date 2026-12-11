# RideLink: a carpool matcher for CSULB commuters

CECS 427 (Dynamic Networks) group project, California State University, Long Beach.

## Overview

CSULB is a commuter campus. Most students drive alone, which fills parking, costs money and adds
emissions. Many drivers pass right by other students' homes, but nobody knows who lives on whose
route. RideLink finds those matches. It pairs **drivers** with **riders** so that the **most riders**
get a ride with the **least extra driving**.

The app uses the real road network around campus (OpenStreetMap). The drivers and riders are
simulated. You pick a scenario, an algorithm and settings (detour limit, rush hour, road closures),
and RideLink draws every driver's route on a map. It also shows the compatibility graph, compares
the three matching algorithms side by side, and lets you add yourself as a driver or rider.

## Network model

**Road graph G (weighted, directed).**

| | |
|---|---|
| Nodes | Street intersections from OpenStreetMap within 5 km of CSULB. Every home and pickup is snapped to its nearest intersection. Campus is the nearest two-way intersection to (33.7838, −118.1141), on Beach Drive. |
| Edges | Road segments. One-way streets stay one-way. |
| Weight | Travel time in seconds = length ÷ speed. At rush hour every edge is multiplied by 1.5. |
| Size | 4,338 nodes and 11,610 edges, all in one strongly connected component (every point can reach campus and get back). |

**Compatibility graph B (bipartite).** Drivers are on one side and riders on the other. With
t(a, b) = shortest travel time from a to b and C = campus, edge (d, r) exists only if both hold:

```
detour(d, r) = t(d, r) + t(r, C) − t(d, C)          ≤ d's max detour (10 min by default)
departAfter(d) + t(d, r) + t(r, C)                  ≤ min(arriveBy(d), arriveBy(r))
```

The edge weight is the detour. Each driver has `seats` (1–4), so matching is a **b-matching**:
one driver can take several riders.

**The pipeline** (every time you press *Run match*, in [app/pipeline.py](app/pipeline.py)):

1. **Shortest paths.** Our own Dijkstra runs from every driver home and rider pickup, and once from
   campus on the reversed graph. That is |D| + |R| + 1 runs.
2. **Build B.** Add every driver–rider pair that passes the detour and arrival limits.
3. **Match.** Choose one of three matchers:
   * **Greedy:** fast, not optimal.
   * **Min-cost max-flow:** the most riders, then the least total detour.
   * **Stable:** many-to-one Gale–Shapley.
4. **Routes + full-route check.** For each driver, try every pickup order (at most 4! = 24) and keep
   the fastest. If the whole trip breaks the detour or arrival limit, drop the rider whose removal
   saves the most time, and repeat.

Then the app works out cost sharing, blocking pairs and metrics.

## CECS 427 concepts used

| Concept | Where |
|---|---|
| Graph representation; weighted directed graphs | Road graph G ([app/graph_loader.py](app/graph_loader.py)) |
| Shortest paths (Dijkstra, binary heap) | Travel times, detours, routes ([app/shortest_path.py](app/shortest_path.py)) |
| Bipartite graphs, matching, b-matching | Graph B ([app/compatibility.py](app/compatibility.py)), [app/matchers/](app/matchers/) |
| Max-flow / min-cut, min-cost flow | [app/matchers/min_cost_flow.py](app/matchers/min_cost_flow.py), [app/constricted.py](app/constricted.py) |
| Constricted sets (Hall's theorem) | Why some riders cannot be served ([app/constricted.py](app/constricted.py)) |
| Matching markets, stability, blocking pairs | Gale–Shapley ([app/matchers/stable.py](app/matchers/stable.py)), [app/stability_check.py](app/stability_check.py) |
| Strategic behavior, incentives | Cost sharing ([app/cost_sharing.py](app/cost_sharing.py)): each rider pays less than driving alone; greedy (first come, first served) vs optimal |
| Network resilience | Road closures and rush hour: which riders lose their ride ([app/closures.py](app/closures.py)) |

## Install and run

You need Python 3.11 or newer. You don't need Node: the built front end is committed in
`frontend/dist`.

```bash
git clone https://github.com/pavanrathod828/ridelink.git
cd ridelink
python3 -m venv .venv
source .venv/bin/activate            # Windows: .venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app
```

Then open **http://localhost:8000**. The app runs offline, except for the background map tiles,
which load from openstreetmap.org.

## Dev mode (front end)

You need Node 20 or newer. Keep the API running (`uvicorn app.main:app`) in one terminal, then in a
second terminal:

```bash
cd frontend
npm install
npm run dev          # http://localhost:5173, API calls are proxied to port 8000
npm run build        # rebuilds frontend/dist (commit it)
```

## How to test

```bash
pytest                                  # 155 tests, about 12 s
pip install -r requirements-dev.txt     # adds matplotlib (and OSMnx for rebuilding the map)
python scripts/run_scenarios.py         # rewrites results/metrics.csv, summary.md and the charts
```

The tests check, among other things:

* Dijkstra on a hand-worked 6-node graph, and against NetworkX on 100 random graphs
* the reversed-graph trick
* detour = 0 when the rider is on the driver's own route
* a hand-worked 2-driver, 3-rider flow
* the greedy trap
* zero blocking pairs after Gale–Shapley
* the blocking-pair checker on a hand-made unstable matching
* seat capacity for every algorithm and scenario
* route repair
* constricted sets
* cost sharing
* every API endpoint

## Dependencies

| Package | Used for | Where |
|---|---|---|
| FastAPI, Uvicorn, Pydantic | API and serving the front end | `requirements.txt` |
| NetworkX | Graph objects, `max_flow_min_cost`, `minimum_cut` (Dijkstra and Gale–Shapley are our own) | `requirements.txt` |
| pytest, httpx | Tests and the API test client | `requirements.txt` |
| OSMnx | Downloading the map, once, in `scripts/build_map.py` only | `requirements-dev.txt` |
| matplotlib | Charts in `scripts/run_scenarios.py` | `requirements-dev.txt` |
| React, Vite, React-Leaflet, Leaflet, react-force-graph-2d, Recharts, Axios, Overpass font | Front end | `frontend/package.json` |

Built and tested with Python 3.11.5 (NetworkX 3.6, FastAPI 0.167, OSMnx 2.1) and Node 25.

## Sample data

* **`data/roads.json`:** the road graph, built by `python scripts/build_map.py` from OpenStreetMap.
  It's committed so the app never needs OSMnx or the internet.
* **`data/scenarios/*.json`:** simulated people, built with fixed seeds. People live at
  intersections in residential neighborhoods of Long Beach, Lakewood Village and Seal Beach, at
  least 1.5 km from campus.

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

The same seed always gives the same file. In the app you can also choose **Generate a new one…**
(nothing is saved).

Record formats:

* **Driver:** `{id, name, home:[lat,lon], seats, departAfter, arriveBy, maxDetourMin}`
* **Rider:** `{id, name, pickup:[lat,lon], arriveBy}`
* **Scenario:** `{name, destination, drivers[], riders[], closedRoads[]}`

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

Interactive docs are at http://localhost:8000/docs.

## Repo layout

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
scripts/               build_map.py, generate_scenario.py, make_greedy_trap.py, run_scenarios.py
tests/                 pytest
results/               metrics.csv, summary.md, detour_sweep.png, compare_normal.png
docs/                  notes added by each role
```

## Results summary

All numbers come from `results/metrics.csv`, written by `scripts/run_scenarios.py`. The full
tables are in [results/summary.md](results/summary.md).

**`normal` (30 drivers, 90 seats, 60 riders, 1,532 compatible pairs):**

| Algorithm | Riders matched | Total detour | Detour per rider | Blocking pairs | Dropped by route check | Miles saved |
|---|---|---|---|---|---|---|
| Greedy | 59 / 60 | 71.1 min | 1.20 min | 379 | 1 | 142.7 |
| Min-cost flow | **60 / 60** | **64.0 min** | **1.07 min** | 396 | 0 | **150.8** |
| Stable | 58 / 60 | 110.3 min | 1.90 min | **0** | 2 | 115.1 |

![Algorithms on normal](results/compare_normal.png)

What the results show:

* **Min-cost flow** serves the most riders with the least detour.
* **Stable matching** has zero blocking pairs, but serves fewer riders and drives more: riders pick
  the driver who gets them in earliest, not the one with the smallest detour.
* **Greedy** sits in between. On `greedy_trap` it serves 1 of 2 riders where flow serves 2 of 2.
* **`scarce`** (10 drivers, 28 seats, 60 riders): every algorithm serves 28 riders, filling every
  seat. The constricted-set finder returns all 60 riders, whose compatible drivers have only 28
  seats.
* **The route check matters.** Flow maximizes riders on B, which checks pairs one at a time. On
  `clustered`, flow matched 60 but one car's full trip broke a limit, so it ended at 59 (greedy: 60).

**Detour sweep.** Riders matched rises quickly up to about 8–10 minutes, then levels off. Past
12 minutes, B stops growing (1,667 pairs from 14 minutes up), because the arrival deadlines, not
the detour limit, decide who is compatible.

![Detour sweep](results/detour_sweep.png)

**Rush hour and road closures (`normal`, effect versus no closure):**

| Condition | Compatible pairs | Flow riders matched | Riders reassigned (greedy / flow / stable) |
|---|---|---|---|
| None | 1,532 | 60 | (baseline) |
| Rush hour (×1.5) | 989 | 59 | 14 / 12 / 19 |
| Bellflower Blvd closed, Atherton St to 7th St (18 directed segments) | 1,512 | 60 | 13 / 10 / 13 |
| 7th St / CA-22 closed east of campus (28 segments) | 1,483 | 60 | 14 / 7 / 27 |
| I-405 closed near campus, Bellflower to Studebaker (14 segments) | 1,482 | 59 | 4 / 9 / 15 |

All three closures change the matching. Closing the I-405 costs one rider their ride under greedy
and flow. The 7th St / CA-22 closure reshuffles 27 riders under stable matching. Rush hour has the
biggest effect: stable falls from 58 to 49 riders.

## Limitations

* **One morning batch.** Matching runs once for the morning commute, not in real time, and there
  are no return trips.
* **Travel times come from speed limits** (typical speeds where OSM has none), not live traffic.
  Rush hour is a single factor of 1.5 on every road.
* **People are simulated.** The results show how the methods behave, not real CSULB demand.
* **The map covers 5 km around campus**, and campus is a single point.
* **Pairwise rules, then a route check.** B checks pairs one at a time, so a rider can be matched
  and then dropped by the full-route check. Blocking pairs are counted on each matcher's output,
  before that check.
* **No accounts, safety checks, payments or preferences** (for example, gender or smoking).

## Citations

* Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems*, 65, 126–139.
* Easley, D., & Kleinberg, J. (2010). *Networks, Crowds, and Markets: Reasoning About a Highly Connected World*. Cambridge University Press. Ch. 8 (Modeling network traffic using game theory) and Ch. 10 (Matching markets).
* Gale, D., & Shapley, L. S. (1962). College admissions and the stability of marriage. *The American Mathematical Monthly*, 69(1), 9–15.
* Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proceedings of the 7th Python in Science Conference (SciPy 2008)*, 11–15.
* OpenStreetMap contributors. Map data © OpenStreetMap contributors, available under the Open Database License (ODbL). https://www.openstreetmap.org/copyright
* Documentation: FastAPI (https://fastapi.tiangolo.com), React (https://react.dev), Vite (https://vite.dev), React-Leaflet (https://react-leaflet.js.org), react-force-graph (https://github.com/vasturiano/react-force-graph), Recharts (https://recharts.org), Axios (https://axios-http.com).

## AI assistance

Code was written with Claude Code (Anthropic) under the team's direction; every member reviewed and
tested the module they own.

## Team contributions

| Role | Member | Owns | What they did |
|---|---|---|---|
| 1. Tech lead & integration | TODO | Whole repo, `app/main.py`, README, submission | TODO |
| 2. Road network & data | TODO | `app/graph_loader.py`, `scripts/build_map.py`, `scripts/generate_scenario.py`, `data/` | TODO |
| 3. Shortest paths & compatibility graph | TODO | `app/shortest_path.py`, `app/compatibility.py` | TODO |
| 4. Greedy & min-cost flow | TODO | `app/matchers/greedy.py`, `app/matchers/min_cost_flow.py`, `app/routing.py` | TODO |
| 5. Stability & incentives | TODO | `app/matchers/stable.py`, `app/stability_check.py`, `app/cost_sharing.py` | TODO |
| 6. Front end & live demo | TODO | `frontend/src/` | TODO |
| 7. Testing, results & report | TODO | `tests/`, `scripts/run_scenarios.py`, `results/`, final report | TODO |

# Report outline (facts only, no prose)

The report is 2 pages, about 1,000–1,100 words. The title page and references don't count toward
that. The section split comes from the team plan, Section 7.

Each section lists:
* its owner(s) and word budget;
* the facts it can use, each cited to the file it comes from.

Owners write the sentences in the shared Doc. Write a little over budget: Role 7 cuts.
Every result comes from [`results/summary.md`](../results/summary.md) and
[`results/metrics.csv`](../results/metrics.csv). Rerun `python scripts/run_scenarios.py` if the
code changes.

| Section | Owner(s) | Words |
|---|---|---|
| 1. Problem Statement | Role 2 | ~120 |
| 2. Network Perspective | Role 2 + Role 5 | ~180 |
| 3. Application and Algorithm | Role 3 + Role 4 | ~250 |
| 4. Implementation | Role 1 + Role 6 | ~120 |
| 5. Testing and Results | Role 7 (table + 1 chart) | ~200 |
| 6. Evaluation | Role 5 + Role 1 | ~120 |
| 7. Team Contributions | Role 7 | ~60 |
| References | everyone adds; Role 7 checks | not counted |

---

## 1. Problem Statement (Role 2, ~120 words)

* **Goal:** pair commuting drivers with riders so that the most riders get a ride, with the least extra driving. *(README.md, Overview)*
* **Setting:**
  * CSULB is a commuter campus.
  * The roads are real (OpenStreetMap, within 5 km of campus).
  * The people are simulated. *(README.md, Overview; data/roads.json `radius_m` = 5000)*
* **Inputs:**
  * Drivers: home, seats (1–4), leave-after time, arrive-by time, max detour.
  * Riders: pickup, arrive-by time. *(app/models.py)*
* **Output:**
  * who rides with whom;
  * each car's pickup order and route;
  * cost shares;
  * metrics. *(app/models.py `MatchResult`)*

## 2. Network Perspective (Role 2 + Role 5, ~180 words)

**Road graph G (Role 2)**
* Weighted, directed graph. *(app/graph_loader.py)*
  * Nodes: intersections.
  * Edges: road segments, one-way streets kept.
  * Weight: travel time in seconds.
* 4,338 nodes, 11,610 edges, one strongly connected component. *(data/roads.json; README.md, Network model)*
* Rush hour multiplies every weight by 1.5. *(app/graph_loader.py `apply_conditions`)*
* Campus is the nearest two-way intersection to (33.7838, −118.1141), on Beach Drive. *(app/graph_loader.py `campus_node`)*

**Compatibility graph B (Role 5)**
* Bipartite: drivers on one side, riders on the other. Each driver has a seat capacity, so the matching is a b-matching. *(app/compatibility.py; README.md)*
* B on `normal` (30 drivers, 60 riders, 90 seats):
  * 1,532 edges
  * density 85.1%
  * average rider degree 25.53
  * 0 riders of degree 0 *(results/summary.md; `/graph/stats`)*

**CECS 427 concepts used** *(README.md, CECS 427 concepts used)*
* Easley & Kleinberg Ch. 10:
  * bipartite matching
  * constricted sets (Hall's theorem)
  * matching markets and stability
* Max-flow / min-cut and min-cost flow.
* Incentives: cost sharing.
* Network resilience: closures and rush hour.

## 3. Application and Algorithm (Role 3 + Role 4, ~250 words)

**Stage 1: shortest paths (Role 3)**
* The project uses its own Dijkstra: binary heap, lazy deletion, O(E log V). *(app/shortest_path.py)*
* It runs |D| + |R| + 1 times: once per person, plus once from campus on the reversed graph. *(app/shortest_path.py `TravelTimes`)*

**Stage 2: build B (Role 3)**
* Pair (d, r) is an edge of B only if both hold: *(app/compatibility.py)*
  * detour(d, r) = t(d, r) + t(r, C) − t(d, C) ≤ max detour (10 min by default);
  * departAfter(d) + t(d, r) + t(r, C) ≤ min(arriveBy(d), arriveBy(r)).

**Stage 3: matchers (Role 4; stable belongs to Role 5)**
* **Greedy:** sort the edges by detour, then assign while seats remain. O(E log E). Not optimal. *(app/matchers/greedy.py)*
* **Min-cost max-flow:** *(app/matchers/min_cost_flow.py)*
  * source→driver: capacity = seats
  * driver→rider: capacity 1, cost = detour in seconds
  * rider→sink: capacity 1
  * Solved with `networkx.max_flow_min_cost`. Gives the most riders, then the least total detour.
* **Stable:** many-to-one Gale–Shapley with riders proposing. *(app/matchers/stable.py; app/matchers/base.py)*
  * Riders rank drivers by earliest arrival.
  * Drivers rank riders by smallest detour.

**Stage 4: routes and iterative repair (Role 4)**
* Every pickup order is tried (at most 4! = 24), and the fastest is kept. *(app/routing.py `best_order`)*
* If a full car breaks the detour or arrival limit:
  * remove that driver's single pair whose removal saves the most time;
  * rerun the same matcher;
  * repeat until every route passes. *(app/routing.py `match_with_repair`)*
* Blocking pairs are counted on the final matching, using the reduced B. *(app/pipeline.py; app/stability_check.py)*

## 4. Implementation (Role 1 + Role 6, ~120 words)

**Back end (Role 1)**
* Python 3.11, FastAPI, NetworkX. *(requirements.txt; app/main.py)*
* The API is stateless: every request carries the scenario and settings.
* Endpoints: `/scenarios`, `/match`, `/compare`, `/graph/stats`, `/closures`, `/edge/nearest`, `/health`. *(app/main.py)*
* OSMnx builds `data/roads.json` once, offline. The app itself does not need OSMnx. *(scripts/build_map.py; requirements-dev.txt)*
* One `/match` on `normal` takes about 0.4 s. *(results/metrics.csv `runtime_ms`, machine-dependent)*

**Front end (Role 6)**
* React 19 + Vite 8 + Axios. *(frontend/package.json)*
* react-leaflet for the map, react-force-graph-2d for graph B, Recharts for the compare charts. *(frontend/src/components/)*
* There are four tabs: Map, Compatibility graph, Compare, Add yourself. *(frontend/src/App.jsx)*
* The built `frontend/dist` is served by FastAPI, so a single command runs the whole app. *(app/main.py; README.md, Install and run)*

## 5. Testing and Results (Role 7, ~200 words, table + 1 chart)

**Testing**
* 179 tests pass (`pytest -q`), in 4 test files. They check:
  * Dijkstra against NetworkX on random digraphs (`tests/test_dijkstra.py`)
  * the greedy trap (`tests/test_matchers.py`)
  * stable has 0 blocking pairs after repair, on tiny, normal, scarce, clustered and spread
  * flow serves at least as many riders as greedy and stable on every committed scenario
  * the API (`tests/test_api.py`)

**Main results**

Riders matched (greedy / flow / stable) *(results/summary.md)*:

| Scenario | Greedy | Flow | Stable |
|---|---|---|---|
| normal (30 drivers, 60 riders) | 59 | 60 | 60 |
| scarce (10 drivers, 28 seats) | 28 | 28 | 28 |
| clustered | 60 | 60 | 60 |
| spread | 60 | 60 | 59 |
| greedy_trap | 1 | 2 | 1 |

* **Total detour on `normal`:** greedy 71.1, flow 64.0, stable 113.3 min. *(results/summary.md)*
* **Blocking pairs on `normal`:** *(results/summary.md)*
  * Reduced B: greedy 379, flow 396, stable 0.
  * Whole-trip rule: greedy 0, flow 0, stable 2.
* **Miles saved on `normal`:** greedy 142.7, flow 150.8, stable 117.4. *(results/summary.md)*

**Resilience on `normal`** *(results/summary.md)*

| Condition | B pairs | Riders matched (greedy / flow / stable) |
|---|---|---|
| Rush hour | 989 | 56 / 60 / 57 |
| Bellflower closed | 1,512 | 59 / 60 / 59 |
| 7th St / CA-22 closed | 1,483 | 59 / 60 / 59 |
| I-405 closed | 1,482 | 58 / 59 / 59 |

**Chart:** `results/detour_sweep.png`
* B stops growing at a 14-minute limit, at 1,667 pairs.
* Minimum limit at which each algorithm serves all 60 riders: flow 6 min, stable 10, greedy 12. *(results/summary.md, sweep table)*

## 6. Evaluation (Role 5 + Role 1, ~120 words)

**Strengths (facts)**
* Flow matched the most riders (tied or ahead) in all 21 runs *(results/metrics.csv)*:
  * 6 scenarios
  * rush hour
  * 3 closures
  * 11 detour-sweep points
* This was observed, not proven: repair is a heuristic.
* Stable has 0 blocking pairs on the reduced B in all 21 runs. *(results/metrics.csv)*
* Under scarcity, the constricted set explains who is left out: on `scarce`, 60 riders against 28 seats. *(app/constricted.py; `/graph/stats` on scarce)*

**Trade-off (facts)**
* On `normal`, stability costs detour: stable 113.3 min vs. flow 64.0. *(results/summary.md)*
* On `spread`, stable serves 59 riders vs. flow's 60. *(results/summary.md)*

**Limitations** *(README.md, Limitations)*
* One morning batch only, with no live traffic.
* Simulated people.
* A 5 km map, with campus as a single point.
* Repair is a heuristic, and a removed pair is never added back.
* 2 hidden blocking pairs under the whole-trip rule for stable on `normal`.

**Possible improvements**
* Owners choose these. Pull them from the limitations list; don't invent results.

## 7. Team Contributions (Role 7, ~60 words)

* Copy from the README "Team contributions" table, once each member has checked their own row.
* Only real contributions. Link the PRs or commits.
* AI-use disclosure:
  * The code was written with Claude Code under the team's direction.
  * The prompt is in `docs/ai_build_prompt.md`. *(README.md, AI assistance)*

---

## References

All are marked **verify before submitting**. Role 7 checks each one against the real source: authors, year, title, venue, pages.

1. Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems*, 65, 126–139. **[verify before submitting]**
2. Easley, D., & Kleinberg, J. (2010). *Networks, Crowds, and Markets: Reasoning About a Highly Connected World*. Cambridge University Press. Cite the chapters you actually use (Ch. 10, Matching markets). **[verify before submitting]**
3. Gale, D., & Shapley, L. S. (1962). College admissions and the stability of marriage. *The American Mathematical Monthly*, 69(1), 9–15. **[verify before submitting]**
4. Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proceedings of the 7th Python in Science Conference (SciPy 2008)*, 11–15. **[verify before submitting]**
5. OpenStreetMap contributors. Map data © OpenStreetMap contributors, Open Database License (ODbL). https://www.openstreetmap.org/copyright **[verify before submitting]**
6. Software documentation. Give each one an access date. **[verify before submitting]**
   * FastAPI: https://fastapi.tiangolo.com
   * React: https://react.dev
   * Vite: https://vite.dev
   * React-Leaflet: https://react-leaflet.js.org
   * react-force-graph: https://github.com/vasturiano/react-force-graph
   * Recharts: https://recharts.org
7. AI use: Claude Code (Anthropic), used to write the code. The prompt is in `docs/ai_build_prompt.md`. **[verify the course's required AI-citation format before submitting]**

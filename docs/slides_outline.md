# Slides outline (facts only)

Presentation order and times come from the team plan, Section 6. Total 17.5 min.

Each slide lists:
* facts you can put on it, with the file each fact comes from;
* the image to use, from [`docs/screenshots/`](screenshots/).

Write your own words when you speak. If you change a number, re-check it in
[`results/summary.md`](../results/summary.md) first. That file is the source for every result below.

| # | Speaker | Topic | Time |
|---|---|---|---|
| 1 | Role 2 | Problem + road network G | 2.5 min |
| 2 | Role 3 | Dijkstra, detour, compatibility graph B | 2.5 min |
| 3 | Role 4 | Greedy vs. min-cost flow, route repair | 2.5 min |
| 4 | Role 5 | Stable matching, constricted sets, incentives | 2.5 min |
| 5 | Role 6 | Live demo | 3.5 min |
| 6 | Role 7 | Testing and results | 2 min |
| 7 | Role 1 | Architecture, limitations, improvements, wrap-up | 2 min |

---

## Role 2: Problem and road network G

### Slide 2.1: The problem
* Drivers are paired with riders so that the most riders get a ride, with the least extra driving. *(README.md, Overview)*
* The roads are real (OpenStreetMap). The drivers and riders are simulated. *(README.md, Overview; data/scenarios/)*
* The problem has two networks: the road graph G, and the bipartite graph B of drivers and riders who could share a ride. *(README.md, Network model)*
* **Image:** `map_tiny_flow.png` (3 drivers, 5 riders, routes drawn to campus)

### Slide 2.2: Road graph G
* **Nodes:** intersections within 5 km of CSULB (33.7838, −118.1141). **Edges:** road segments, with one-way streets kept one-way. *(data/roads.json `radius_m`, `center`; app/graph_loader.py)*
* **Size:** 4,338 nodes and 11,610 edges, all in one strongly connected component. *(data/roads.json; README.md, Network model)*
* **Weight:** travel time in seconds (length ÷ speed). Rush hour multiplies every edge by 1.5. *(README.md, Network model)*
* **Snapping:** homes and pickups snap to the nearest intersection. Campus snaps to the nearest two-way intersection, on Beach Drive. *(app/graph_loader.py `snap`, `campus_node`)*
* **Image:** `map_scarce_flow.png` (shows how dense the street grid is) or `map_tiny_flow.png`

---

## Role 3: Shortest paths and graph B

### Slide 3.1: Dijkstra and the reversed-graph trick
* The project uses its own Dijkstra, with a binary heap (`heapq`) and lazy deletion. It runs in O(E log V). *(app/shortest_path.py)*
* It runs once from every driver home and every rider pickup. *(app/shortest_path.py, `TravelTimes`)*
* It runs once from campus on the reversed graph, which gives everyone's time *to* campus. That makes |D| + |R| + 1 runs in total. *(app/shortest_path.py)*
* **Image:** none. Draw one edge u→v becoming v→u.

### Slide 3.2: Detour and the compatibility rule
* detour(d, r) = t(d, r) + t(r, C) − t(d, C). *(app/shortest_path.py; README.md)*
* Edge (d, r) is in B only if:
  * the detour is at most the driver's limit (10 min by default), and
  * departAfter(d) + t(d, r) + t(r, C) ≤ min(arriveBy(d), arriveBy(r)). *(app/compatibility.py)*
* **Image:** none. Draw home → pickup → campus, with the direct home → campus path dashed.

### Slide 3.3: Graph B on `normal`
* 30 drivers, 60 riders, 90 seats. *(data/scenarios/normal.json)*
* 1,532 compatible pairs, density 85.1%, average rider degree 25.53, 0 riders with no driver, 1 component. *(results/summary.md; graph tab in the screenshot)*
* At rush hour, B shrinks from 1,532 to 989 pairs. *(results/summary.md, rush hour table)*
* **Image:** `graph_view_normal.png`

---

## Role 4: Greedy vs. min-cost flow, route repair

### Slide 4.1: Greedy and where it fails
* Greedy sorts the edges of B by detour (smallest first) and takes each pair if the driver has a seat and the rider is free. It runs in O(E log E). *(app/matchers/greedy.py)*
* `greedy_trap` has 2 drivers and 2 riders. Greedy serves 1 of 2. Flow serves 2 of 2. *(results/summary.md; data/scenarios/greedy_trap.json)*
* **Image:** `greedy_trap_compare.png`

### Slide 4.2: The flow network
* The network has four layers:
  * source → driver: capacity = seats, cost 0
  * driver → rider: capacity 1, cost = detour in whole seconds
  * rider → sink: capacity 1 *(app/matchers/min_cost_flow.py)*
* Max flow gives the most riders. Among max flows, min cost gives the least total detour. It is solved with `networkx.max_flow_min_cost`. *(app/matchers/min_cost_flow.py)*
* On `normal`:
  * Flow: 60/60 riders, 64.0 min total detour.
  * Greedy: 59/60 riders, 71.1 min. *(results/summary.md)*
* **Image:** none. Draw the four-layer network (source, drivers, riders, sink).

### Slide 4.3: Routes and iterative repair
* For each car, every pickup order is tried (at most 4! = 24) and the fastest is kept. *(app/routing.py `best_order`)*
* B checks pairs one at a time, so a full car can still break a limit. Repair runs in rounds:
  * For each broken car, remove the one pair whose removal saves that driver the most time.
  * Rerun the same matcher, and repeat until every route passes. *(app/routing.py `match_with_repair`)*
* Repair on `normal` (rounds / pairs removed):
  * Greedy: 1 / 1
  * Flow: 0 / 0
  * Stable: 10 / 25 *(results/summary.md)*
* **Image:** `map_tiny_flow.png` (routes), or the repair rows at the bottom of `compare_normal.png`

---

## Role 5: Stable matching, constricted sets, incentives

### Slide 5.1: Gale–Shapley and blocking pairs
* Many-to-one deferred acceptance with riders proposing. *(app/matchers/stable.py)*
  * Riders rank drivers by earliest arrival.
  * Drivers rank riders by smallest detour. *(app/matchers/base.py)*
* Blocking pairs on `normal` (reduced B):
  * Greedy: 379
  * Flow: 396
  * Stable: 0 *(results/summary.md)*
* Stable costs more detour on `normal`:
  * Stable: 113.3 min total
  * Flow: 64.0 min *(results/summary.md)*
* Whole-trip rule: stable on `normal` has 2 pairs that repair removed and that would block anyway. *(results/summary.md; app/stability_check.py `whole_trip_blocking_pairs`)*
* **Image:** `compare_normal.png` (the blocking-pairs chart)

### Slide 5.2: Constricted sets (Hall's theorem)
* If seats(N(S)) < |S|, some rider in S goes unserved under any algorithm. *(app/constricted.py)*
* The set is found with one max-flow / min-cut computation. *(app/constricted.py)*
* On `scarce` (10 drivers, 28 seats, 60 riders), the constricted set is all 60 riders against 28 seats, so every algorithm serves 28 of 60. *(/graph/stats on scarce; results/summary.md)*
* **Image:** `compare_scarce.png`

### Slide 5.3: Incentives
* Cost sharing:
  * Trip cost = route miles × $0.18.
  * Each rider pays in proportion to their solo miles.
  * The driver pays the rest. *(app/cost_sharing.py)*
* A rider "saves money" if they pay less than driving alone. Riders who save money on `normal`: greedy 58 of 59 matched, flow 60 of 60, stable 60 of 60. *(results/metrics.csv `riders_saving_money`)*
* Greedy is first come, first served by detour. Flow is the optimum for most riders, then least detour. *(app/matchers/greedy.py, min_cost_flow.py)*
* **Image:** `add_yourself.png`, which shows "Your share of gas: $0.10 (driving alone: $0.18)"

---

## Role 6: Live demo (3.5 min)

### Slide 6.1: Title slide only
* "RideLink: live demo"
* The full click script is `docs/demo_script.md`, which Role 6 writes.
* Demo order from the team plan: `tiny` → `greedy_trap` (greedy vs. flow) → `scarce` on the Compare tab → close a road → rush hour on → detour slider → Add yourself.
* **Backup images if the demo breaks**, in demo order:
  * `map_tiny_flow.png`
  * `greedy_trap_compare.png`
  * `compare_scarce.png`
  * `map_road_closure.png`
  * `add_yourself.png`

---

## Role 7: Testing and results

### Slide 7.1: How we tested
* 179 tests pass with `pytest`, in 4 test files. *(tests/; `pytest -q`)*
* The tests check:
  * Dijkstra against NetworkX
  * the greedy trap
  * stable: 0 blocking pairs after repair on 5 scenarios
  * flow serves at least as many riders as greedy and stable on every committed scenario
  * the API *(tests/test_dijkstra.py, test_matchers.py, test_routing_and_more.py, test_api.py)*
* **Image:** none, or a terminal screenshot of `pytest -q`

### Slide 7.2: Results table
* **Riders matched** (greedy / flow / stable):

  | Scenario | Greedy | Flow | Stable |
  |---|---|---|---|
  | normal | 59 | 60 | 60 |
  | scarce | 28 | 28 | 28 |
  | clustered | 60 | 60 | 60 |
  | spread | 60 | 60 | 59 |
  | greedy_trap | 1 | 2 | 1 |

  *(results/summary.md)*
* **Total detour on `normal`:** greedy 71.1, flow 64.0, stable 113.3 min. *(results/summary.md)*
* **Rush hour on `normal`:** riders matched 56 / 60 / 57; B pairs drop from 1,532 to 989. *(results/summary.md)*
* **I-405 closed:** riders matched 58 / 59 / 59; B pairs 1,482. *(results/summary.md)*
* **Image:** `compare_normal.png`, or a table built from `results/metrics.csv`

### Slide 7.3: Detour sweep
* B stops growing at a 14-minute limit, at 1,667 pairs. *(results/summary.md, sweep table)*
* Minimum limit at which each algorithm serves all 60 riders:
  * Flow: 6 min
  * Stable: 10 min
  * Greedy: 12 min *(results/summary.md)*
* Greedy's detour does not shrink smoothly: 81.5 min at 12, then 76.6 at 16. Flow's stays near 64. *(results/summary.md)*
* **Image:** `detour_sweep.png`

---

## Role 1: Architecture, limitations, wrap-up

### Slide 1.1: Architecture
* React 19 + Vite front end → FastAPI (stateless) → Python pipeline → `data/roads.json` and scenarios. *(frontend/package.json; app/main.py; app/pipeline.py)*
* The pipeline has six stages:
  1. snap
  2. Dijkstra
  3. build B
  4. match
  5. routes + repair
  6. cost sharing, blocking pairs and metrics *(app/pipeline.py)*
* OSMnx is used once, offline, to build the map. The app itself only needs NetworkX. *(scripts/build_map.py; requirements.txt)*
* One `/match` on `normal` takes about 0.4 s, including all Dijkstra runs. *(results/metrics.csv `runtime_ms`, machine-dependent)*
* **Image:** none. Draw boxes and arrows.

### Slide 1.2: Limitations and improvements
* It is one morning batch, with no return trips and no live traffic. Rush hour is a single ×1.5 factor. *(README.md, Limitations)*
* The people are simulated. The map covers 5 km, and campus is one point. *(README.md, Limitations)*
* Route repair is a heuristic, and a removed pair is never added back. Under the whole-trip rule, stable on `normal` has 2 hidden blocking pairs. *(README.md, Limitations; results/summary.md)*
* There are no accounts, safety checks, payments or rider preferences. *(README.md, Limitations)*
* **Image:** `map_road_closure.png`, which shows I-405 closed: flow 59/60, 430 blocking pairs

### Slide 1.3: Wrap-up
* Repo link, and AI-use disclosure: built with Claude Code; the prompt is in `docs/ai_build_prompt.md`. *(README.md, AI assistance)*
* Team contributions: the table in the README.

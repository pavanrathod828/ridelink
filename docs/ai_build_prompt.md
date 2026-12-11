Prompt used to build this project with Claude Code (AI-use disclosure).

# RideLink — Claude Code build prompt

Paste everything below the line into Claude Code, run from an empty folder named `ridelink` on your laptop. Before you start, make sure `gh auth status` shows you're logged in, and that Python 3.11+ and Node 20 are installed.

---

You're building **RideLink**, a CECS 427 (Dynamic Networks) group project at CSULB. It's due Sunday, and we record the demo Friday morning, so the app must be fully working, tested and pushed tonight. Build it end to end without stopping for approval on routine choices. Ask me only if something blocks you (for example a missing tool or a failed install).

## 0. Repo setup (do first)

1. `git init`. Create a Python 3.11 venv in `.venv`. Add a `.gitignore` for Python, Node and `.venv`. **Do not** ignore `frontend/dist` or `data/`: both must be committed.
2. `gh repo create ridelink --private --source=. --remote=origin`. Push `main` after the first working commit.
3. I'll give you teammates' GitHub usernames as they come in. Invite each one with:
   `gh api -X PUT repos/{owner}/ridelink/collaborators/<username> -f permission=push`

## 1. What the app does

RideLink matches commuter **drivers** with **riders** headed to CSULB. It models the area's roads as a weighted directed graph, and driver–rider compatibility as a bipartite graph. Matching is a b-matching problem: the most riders served, then the least total detour.

**Road graph G (directed).** Nodes are intersections from OpenStreetMap. Edges are road segments, and one-way streets stay one-way. Each edge has a `travel_time` in seconds (length ÷ speed) and a `length` in meters. At rush hour, multiply travel time by a congestion factor (default 1.5).

**Compatibility graph B (bipartite).** Drivers on one side, riders on the other. Edge (d, r) exists only if both of these hold:
- `detour(d, r) = t(d_home, r_pickup) + t(r_pickup, C) − t(d_home, C) ≤ d.maxDetourMin`
- `d.departAfter + t(d_home, r) + t(r, C) ≤ min(d.arriveBy, r.arriveBy)`

The edge weight is the detour. Driver capacity = `seats`.

## 2. Stack and layout

- **Back end:** Python 3.11, FastAPI, Uvicorn, NetworkX, pytest. OSMnx is used **only** in `scripts/build_map.py`, never at runtime: put it in `requirements-dev.txt`, not `requirements.txt`.
- **Front end:** React + Vite, React-Leaflet (OpenStreetMap tiles), react-force-graph-2d, Recharts, Axios. Build it into `frontend/dist` and commit the build. FastAPI serves `frontend/dist` at `/` (mount StaticFiles with `html=True` **after** the API routes). That way the instructor needs only Python: `pip install -r requirements.txt && uvicorn app.main:app`, then open http://localhost:8000.
- **Dev mode:** set up a Vite proxy to the API so `npm run dev` also works.

```
ridelink/
  app/
    main.py              # FastAPI routes + static front end
    models.py            # Pydantic: Driver, Rider, Scenario, MatchRequest, MatchResult
    graph_loader.py      # load data/roads.json into a DiGraph once at startup; snap points; congestion; closures
    shortest_path.py     # OUR Dijkstra (binary heap via heapq) + detour; reversed-graph run from campus
    compatibility.py     # build B; stats: pairs, density, rider degrees, degree-0 riders, components, seats vs riders per component
    matchers/
      base.py            # common interface: match(B, drivers, riders) -> {driverId: [riderIds]}
      greedy.py
      min_cost_flow.py   # networkx.max_flow_min_cost, integer costs (seconds)
      stable.py          # OUR many-to-one Gale–Shapley, riders propose
    stability_check.py   # count blocking pairs for any matching
    constricted.py       # find a constricted set (Hall violator) via min cut
    routing.py           # best pickup order (all permutations, k ≤ 4) + full-route feasibility repair
    cost_sharing.py
    metrics.py
    pipeline.py          # run_pipeline(scenario, algorithm, overrides) -> MatchResult
  frontend/              # src/ + committed dist/
  data/roads.json  data/scenarios/*.json
  scripts/build_map.py  scripts/generate_scenario.py  scripts/run_scenarios.py
  tests/  results/  docs/
  README.md  requirements.txt  requirements-dev.txt
```

## 3. Data

- **`scripts/build_map.py`**: `osmnx.graph_from_point((33.7838, -118.1141), dist=5000, network_type="drive")`, then `add_edge_speeds` and `add_edge_travel_times`. Export a compact `data/roads.json`:
  - nodes: id, lat, lon
  - edges: u, v, travel_time_s, length_m, name
  - Keep only the largest strongly connected component, so every point can reach campus and back.
  - Run it once now on my machine. Commit the output. Print the node and edge counts.
- **Campus destination:** CSULB (33.7838, -118.1141), snapped to the nearest node.
- **`scripts/generate_scenario.py`**: takes `--drivers --riders --seed --name --layout {spread,clustered}`. It places people at random **graph nodes** inside residential parts of the bbox (Long Beach, Lakewood, Seal Beach), not too close to campus (at least 1.5 km away).
  - Drivers: seats 1–4, departAfter 07:00–08:30, arriveBy 08:00–10:00, maxDetourMin 10.
  - Riders: arriveBy 08:00–10:00.
  - Clustered: people are concentrated around 3–4 neighborhood centers.
  - Fixed seed means identical output.
- **Commit these scenarios:**
  - `tiny` (3 drivers, 5 riders; small enough to check by hand)
  - `normal` (30 drivers, 60 riders)
  - `scarce` (10 drivers, 60 riders)
  - `clustered` (30/60)
  - `spread` (30/60)
- **Record formats:**
  - Driver: `{id, name, home:[lat,lon], seats, departAfter, arriveBy, maxDetourMin}`
  - Rider: `{id, name, pickup:[lat,lon], arriveBy}`
  - Scenario: `{name, destination, drivers[], riders[], closedRoads[]}`
  - No preference filters such as gender or smoking.

## 4. Algorithms (the graded part: correct, readable and commented so students can explain them)

1. **Dijkstra (ours).** Use `heapq`, with lazy deletion. Run from every driver home and every rider pickup, plus once from campus on `G.reverse()` to get t(x, C) for all x. Cache per request. Also return predecessor maps so routes can be rebuilt as coordinate lists.
2. **Greedy.** Sort B's edges by detour (ascending). Assign an edge if the driver has a seat left and the rider is unmatched.
3. **Min-cost max-flow.** Build: source → driver (capacity = seats, cost 0) → rider (capacity 1, cost = detour in **integer seconds**) → sink (capacity 1). Use `nx.max_flow_min_cost`. This gives the most riders, then the least total detour.
4. **Stable (many-to-one Gale–Shapley, ours).** Riders propose. Riders rank their B-neighbors by their own arrival time at campus via that driver (`departAfter + t(d,r) + t(r,C)`, earliest first). Drivers rank proposals by detour (lowest first) and hold the best `seats` proposals. Use deterministic tie-breaks by id.
5. **Blocking-pair checker.** A pair (d, r) is blocking if it's an edge of B, r prefers d to r's current match (or r is unmatched), and d has a free seat or prefers r to its worst current rider. Return the count and the list of pairs.
6. **Constricted set.** Build source → rider (cap 1) → driver (cap ∞) → sink (cap seats). If max flow < |R|, take the riders on the source side of the min cut. That set S satisfies `sum(seats of N(S)) < |S|`. Return S, N(S) and both numbers. Compute it only within riders that have degree ≥ 1, and report degree-0 riders separately.
7. **Routing and the feasibility repair.** For each driver with k riders, try all k! pickup orders and keep the fastest. Then check the **full** route:
   - total detour (route time − t(d, C)) ≤ maxDetourMin
   - arrival ≤ the driver's and every rider's arriveBy
   
   If either check fails, remove the rider whose removal saves the most time, mark them `dropped_by_route_check`, and repeat. This applies to every algorithm. Report the dropped count in metrics.
8. **Cost sharing.**
   - Gas cost = route miles × $0.18/mile (make the rate a config constant).
   - Each rider pays a share proportional to their own solo distance to campus. The driver pays the rest.
   - Check that each rider pays less than driving alone (their solo miles × rate). Report pass/fail for each rider.
9. **Metrics, per run:**
   - riders matched (count and %), seats filled %, total and average detour (min)
   - car trips removed, estimated miles saved
   - blocking pairs, dropped by route check
   - B stats: pairs, density, degree-0 riders, number of components
   - runtime in ms

## 5. API

All endpoints are stateless: every request carries its scenario. Load the road graph once at startup. For each request, apply closures and congestion to a **view or copy**, never to the shared graph.

- `GET /scenarios` → list of names
- `GET /scenarios/{name}` → the scenario
- `POST /scenarios` → generator params `{nDrivers, nRiders, seed, layout}` or a full scenario. Returns the scenario (it doesn't need to be saved).
- `POST /match` → `{scenario | scenarioName, algorithm: greedy|flow|stable, maxDetourOverride?, rushHour?: bool, closedRoads?: [[u,v],...]}` → MatchResult:
  - assignments
  - routes as lat/lon polylines per driver
  - unmatched riders, each with a reason: `no_compatible_driver` | `seats_taken` | `dropped_by_route_check`
  - metrics, plus a cost-sharing table
- `POST /compare` → the same input. Returns MatchResults for all three algorithms.
- `GET /graph/stats?scenario=` → B stats, B's nodes and edges for the force graph, and the constricted set.
- `GET /closures` → 3 preset closures (named, each a list of edges).
  - Pick real segments near campus that **actually change** the `normal` result: for example parts of Bellflower Blvd, 7th St / CA-22, or an I-405 ramp.
  - Verify each one changes the matching, and say in the README how much.
- `GET /edge/nearest?lat=&lon=` → nearest edge, for click-to-close on the map.

## 6. Front end

The layout is a left control panel plus tabs: **Map · Compatibility graph · Compare · Add yourself**. The UI should be clean and readable on a projector or shared Zoom screen: large type, clear legend.

- **ControlPanel:**
  - scenario picker, plus a "Generate" option (drivers, riders, seed, layout)
  - algorithm select
  - detour slider (0–20 min)
  - rush hour toggle
  - preset closure dropdown, plus "click a road on the map to close it" mode, with a list of closed roads and a clear button
  - Run match button
- **MapView:**
  - drivers as blue markers, riders orange, campus a star
  - each driver's route as a polyline in its own color
  - unmatched riders red, with the reason in a tooltip
  - closed roads as dashed red lines
  - metrics strip on top: matched %, total detour, blocking pairs
- **GraphView:** react-force-graph-2d of B, drivers on one side and riders on the other. Matched edges bold, hover shows the detour, constricted-set riders highlighted. Stats beside it.
- **CompareView:** a Recharts grouped bar chart (riders matched, total detour, average detour, blocking pairs) plus a metrics table for greedy / flow / stable.
- **AddYourself:** choose driver or rider, click the map to set your location, set seats and times, then run flow and highlight your match.

## 7. Tests (pytest; all must pass)

- Dijkstra on a hand-made 6-node directed graph with known distances. Then matches `nx.dijkstra_path_length` on 100 random weighted digraphs (seeded).
- The reversed-graph run gives the same t(x, C) as running Dijkstra from each x.
- Detour = 0 when the rider is on the driver's shortest path.
- 2 drivers / 3 riders, hand-worked: flow gives the known optimal answer.
- A greedy trap where greedy serves fewer riders than flow. Save it as `data/scenarios/greedy_trap.json` too.
- Gale–Shapley output has 0 blocking pairs on tiny and normal. The checker finds the blocking pair in a hand-made unstable matching.
- Capacity: no driver ever exceeds seats, for any algorithm or scenario.
- Route repair: a case where pairwise-feasible riders together break the detour limit, and one gets dropped.
- Constricted set: `seats(N(S)) < |S|` holds whenever it's returned.
- API smoke tests with FastAPI's TestClient for each endpoint.

## 8. `scripts/run_scenarios.py`

Run all three algorithms on: tiny, normal, scarce, clustered, spread, normal + rush hour, and normal + each preset closure. Also run a detour sweep (0, 2, 4 … 20 min) on normal.
- Write `results/metrics.csv`.
- Save PNG charts with matplotlib (a dev dependency): `results/detour_sweep.png` and `results/compare_normal.png`.
- Print a summary table.
- Run it and commit the outputs. **Never make up numbers. Every result in the repo comes from this script.**

## 9. README.md

Include these sections:
- overview
- network model (G and B, detour formula)
- CECS 427 concepts used
- install and run (the two commands, plus Windows venv activation)
- dev mode (npm)
- how to test (`pytest`, `scripts/run_scenarios.py`)
- dependencies
- sample data (scenarios and how to generate more)
- repo layout
- results summary (from `metrics.csv`)
- limitations
- citations, listed below
- an **AI assistance** note: "Code was written with Claude Code (Anthropic) under the team's direction; every member reviewed and tested the module they own." This is required by the assignment.
- a **Team contributions** table with names left as TODO. The team fills it in.

Citations:
- Boeing 2017 (OSMnx)
- Easley & Kleinberg 2010 (Ch. 8, Ch. 10)
- Gale & Shapley 1962
- Hagberg et al. 2008 (NetworkX)
- OpenStreetMap contributors (ODbL)
- FastAPI, React, Vite, React-Leaflet, react-force-graph, Recharts and Axios docs

## 10. Code style

Explanation matters more than cleverness, because 7 students must explain this code in Q&A.
- Each algorithm file starts with a docstring stating the idea, its inputs and outputs, and its complexity.
- Add comments at each non-obvious step.
- Use clear names, and no premature optimization.

## 11. Done means

- `pip install -r requirements.txt && uvicorn app.main:app` works in a **fresh clone**. Test this by cloning into a temp folder, making a new venv, and running it.
- `pytest` is all green.
- The UI works on every tab.
- Results and charts are committed and pushed to `main`.

When you finish, give me:
- the repo URL
- the test count
- the `normal` scenario numbers for all three algorithms
- the 3 preset closures and their effect
- anything that didn't work

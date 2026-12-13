# Architecture

One FastAPI server answers the JSON API and serves the built React app. It keeps no state between
requests: each one carries its own scenario.

- [The two graphs](#the-two-graphs)
- [The pipeline](#the-pipeline)
- [The three matchers](#the-three-matchers)
- [Blocking pairs](#blocking-pairs)
- [API](#api)
- [Course concepts in the code](#course-concepts-in-the-code)
- [Front-end development](#front-end-development)
- [References](#references)

## The two graphs

| | **G: road graph** | **B: compatibility graph** |
|---|---|---|
| Type | Weighted, directed | Bipartite (drivers × riders) |
| Nodes | 4,338 street intersections within 5 km of CSULB (OpenStreetMap) | Drivers on one side, riders on the other |
| Edges | 11,610 road segments; one-way streets stay one-way | (d, r) pairs that pass the detour and arrival checks |
| Weight | Travel time in seconds = length ÷ speed (×1.5 at rush hour) | The detour, in minutes |
| Notes | One strongly connected component; campus is the nearest two-way intersection to (33.7838, −118.1141) | Capacity: each driver has 1–4 seats |

With t(a, b) the shortest travel time from a to b, and C the campus, the detour is the extra driving
a pickup adds:

$$\text{detour}(d, r) = t(d, r) + t(r, C) - t(d, C)$$

Edge (d, r) is in B only if both of these hold:

- `detour(d, r) ≤ d's max detour` (10 minutes by default)
- `departAfter(d) + t(d, r) + t(r, C) ≤ min(arriveBy(d), arriveBy(r))`

Each driver has 1–4 seats, so this is a **b-matching**: one driver can take several riders.

## The pipeline

Every *Run match* goes through four stages in [app/pipeline.py](../app/pipeline.py).

1. **Shortest paths.** Our own Dijkstra ([app/shortest_path.py](../app/shortest_path.py)) runs from
   every driver home and rider pickup, and once from campus on the reversed graph: |D| + |R| + 1 runs.
2. **Build B.** Add every driver–rider pair that passes the two checks above
   ([app/compatibility.py](../app/compatibility.py)).
3. **Match.** Run greedy, min-cost flow or stable matching on B ([app/matchers/](../app/matchers/)).
4. **Route repair.** For each driver, try every pickup order (at most 4! = 24) and keep the fastest
   ([app/routing.py](../app/routing.py)).

**Why repair is needed.** B checks pairs one at a time, so a car with several riders can still break
the detour or arrival limit on its whole trip. When that happens, repair deletes from B the one
(driver, rider) pair whose removal saves that driver the most time, reruns the same matcher on the
reduced B, and repeats until every full trip passes.

Afterwards the app works out cost sharing ($0.18 per mile), blocking pairs and the metrics.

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
so under that stricter rule it is not perfectly stable. More in [Limitations](RESULTS.md#limitations).

For a worked example of greedy failing, see the [greedy trap walkthrough](greedy_trap_walkthrough.md).
For why some riders can't be served by any algorithm, see the
[constricted set on `scarce`](constricted_set_scarce.md).

## Blocking pairs

A driver and a rider form a blocking pair when both would rather be matched with each other than
with what they have. The results count them in two ways, and the two counts never overlap:

- **Reduced B:** judged on the graph that remains after repair. Stable matching always has 0 here in
  our scenarios.
- **Whole-trip rule:** pairs that repair removed, but that would still fit in the driver's final car
  and that both sides prefer.

The code is in [app/stability_check.py](../app/stability_check.py).

## API

Interactive docs are at `http://localhost:8000/docs` while the app runs.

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

## Course concepts in the code

| Concept | Where in the code |
|---|---|
| Graph representation; weighted directed graphs | Road graph G ([app/graph_loader.py](../app/graph_loader.py)) |
| Shortest paths (Dijkstra, binary heap) | Travel times, detours, routes ([app/shortest_path.py](../app/shortest_path.py)) |
| Bipartite graphs, matching, b-matching | Graph B ([app/compatibility.py](../app/compatibility.py)), [app/matchers/](../app/matchers/) |
| Max-flow / min-cut, min-cost flow | [app/matchers/min_cost_flow.py](../app/matchers/min_cost_flow.py), [app/constricted.py](../app/constricted.py) |
| Constricted sets (Hall's theorem) | Why some riders cannot be served ([app/constricted.py](../app/constricted.py)) |
| Matching markets, stability, blocking pairs | Gale–Shapley ([app/matchers/stable.py](../app/matchers/stable.py)), [app/stability_check.py](../app/stability_check.py) |
| Strategic behavior, incentives | Cost sharing ([app/cost_sharing.py](../app/cost_sharing.py)): each rider pays less than driving alone; greedy (first come, first served) vs optimal |
| Network resilience | Road closures and rush hour: which riders lose their ride ([app/closures.py](../app/closures.py)) |

## Front-end development

You only need this to change the front end; the built app is committed in `frontend/dist`. It needs
Node 20 or newer. Keep `uvicorn app.main:app` running, then in a second terminal:

```bash
cd frontend
npm install
npm run dev      # http://localhost:5173, API calls go to port 8000
npm run build    # rebuilds frontend/dist (commit it)
```

The original plan is in [design_architecture.pdf](design_architecture.pdf). The finished app differs
from it: the map is JSON instead of GraphML, one server serves everything, there are no preference
filters, and route repair and whole-trip blocking pairs were added.

## References

* Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex street networks. *Computers, Environment and Urban Systems*, 65, 126–139.
* Easley, D., & Kleinberg, J. (2010). *Networks, Crowds, and Markets: Reasoning About a Highly Connected World*. Cambridge University Press. Ch. 8 (Modeling network traffic using game theory) and Ch. 10 (Matching markets).
* Gale, D., & Shapley, L. S. (1962). College admissions and the stability of marriage. *The American Mathematical Monthly*, 69(1), 9–15.
* Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). Exploring network structure, dynamics, and function using NetworkX. *Proceedings of the 7th Python in Science Conference (SciPy 2008)*, 11–15.
* OpenStreetMap contributors. Map data © OpenStreetMap contributors, available under the Open Database License (ODbL). https://www.openstreetmap.org/copyright
* Documentation: FastAPI (https://fastapi.tiangolo.com), React (https://react.dev), Vite (https://vite.dev), React-Leaflet (https://react-leaflet.js.org), react-force-graph (https://github.com/vasturiano/react-force-graph), Recharts (https://recharts.org), Axios (https://axios-http.com).

# Data and dependencies

## Road network

`data/roads.json` holds the streets within 5 km of campus, downloaded once from OpenStreetMap with
`python scripts/build_map.py`. It is committed, so the app never needs OSMnx or the internet (only
the background map tiles load online). Measurements are in [Road network statistics](network_stats.md).

## Scenarios

`data/scenarios/*.json` holds simulated people, generated with fixed seeds. They live at
intersections in residential neighborhoods of Long Beach, Lakewood Village and Seal Beach, at least
1.5 km from campus.

| Scenario | Drivers / riders | What it shows |
|---|---|---|
| `tiny` | 3 / 5 | Small enough to work out by hand |
| `normal` | 30 / 60 | The main demo |
| `scarce` | 10 / 60 | Too few seats: constricted sets |
| `clustered` | 30 / 60 | People concentrated in 3–4 neighborhoods |
| `spread` | 30 / 60 | People spread over all neighborhoods (different seed) |
| `greedy_trap` | 2 / 2 | A real-map case where greedy serves fewer riders than flow (`scripts/make_greedy_trap.py`) |

## Make your own

```bash
python scripts/generate_scenario.py --drivers 30 --riders 60 --seed 7 --layout clustered --name my_test
python scripts/generate_scenario.py --all      # rebuild the five standard scenarios
```

The same seed always gives the same file. In the app you can also choose **Generate a new one…**
(nothing is saved).

## Record formats

* **Driver:** `{id, name, home:[lat,lon], seats, departAfter, arriveBy, maxDetourMin}`
* **Rider:** `{id, name, pickup:[lat,lon], arriveBy}`
* **Scenario:** `{name, destination, drivers[], riders[], closedRoads[]}`

Coordinates are `[latitude, longitude]`, times are `HH:MM`.

## Dependencies

| Package | Used for | Where |
|---|---|---|
| FastAPI, Uvicorn, Pydantic | API and serving the front end | `requirements.txt` |
| NetworkX | Graph objects, `max_flow_min_cost`, `minimum_cut` (Dijkstra and Gale–Shapley are our own) | `requirements.txt` |
| pytest, httpx | Tests and the API test client | `requirements.txt` |
| OSMnx | Downloading the map, in `scripts/build_map.py` only | `requirements-dev.txt` |
| matplotlib | Charts in `scripts/run_scenarios.py` | `requirements-dev.txt` |
| Playwright, Pillow | README visuals in `scripts/render_readme_media.sh` | `requirements-dev.txt` |
| HyperFrames, GSAP, Lemo-Opuscar engine, Manim Community | The same visuals; the script installs them, the app never uses them | `docs/readme/src/` |
| React, Vite, React-Leaflet, Leaflet, react-force-graph-2d, Recharts, Axios, Overpass font | Front end | `frontend/package.json` |

Built and tested with Python 3.11.5 (NetworkX 3.6, FastAPI 0.167, OSMnx 2.1) and Node 25.

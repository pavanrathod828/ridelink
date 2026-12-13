<div align="center">

<picture>
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/hero-dark.svg">
  <img src="docs/readme/hero-light.svg" alt="RideLink: carpool matching on a real road network" width="100%">
</picture>

<br><br>

RideLink pairs CSULB drivers with riders so the most people get a ride for the least extra driving.

![Python 3.11](https://img.shields.io/badge/Python-3.11-3f3f46?style=flat-square&labelColor=18181b)
![FastAPI](https://img.shields.io/badge/API-FastAPI-3f3f46?style=flat-square&labelColor=18181b)
![React](https://img.shields.io/badge/UI-React-3f3f46?style=flat-square&labelColor=18181b)
[![Tests](https://img.shields.io/github/actions/workflow/status/pavanrathod828/ridelink/tests.yml?branch=main&style=flat-square&label=tests&labelColor=18181b&color=3f3f46)](https://github.com/pavanrathod828/ridelink/actions/workflows/tests.yml)

[Demo video](https://github.com/pavanrathod828/ridelink/releases/download/submitted-2026-12-13/demo_backup.mp4) &nbsp;·&nbsp; [Report](https://github.com/pavanrathod828/ridelink/releases/download/submitted-2026-12-13/RideLink_Report.pdf) &nbsp;·&nbsp; [Quick start](#quick-start)

<br>

<img src="docs/readme/demo.webp" alt="Greedy matching leaves one of two riders without a ride, min-cost flow serves both, then 60 riders are matched on the full scenario" width="100%">

<sub>Greedy strands a rider. Min-cost flow finds both a ride, then does it for 60.</sub>

</div>

<br>

## Quick start

```bash
git clone https://github.com/pavanrathod828/ridelink.git && cd ridelink
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app
```

Open [localhost:8000](http://localhost:8000). Windows: use `py -m venv .venv` and `.venv\Scripts\Activate.ps1` on line two.

<br>

## How it works

<img src="docs/readme/pipeline.svg" alt="Four stages: shortest paths, build B, match, route repair" width="100%">

A rider is worth picking up when the detour is small:

$$\text{detour}(d, r) = t(d, r) + t(r, C) - t(d, C)$$

- **Graph G** is the road network: 4,338 intersections and 11,610 directed road segments, weighted by travel time.
- **Graph B** links driver *d* to rider *r* when the detour fits and both reach campus *C* on time.
- **Three matchers** run on B: greedy, min-cost flow and stable (Gale–Shapley).

More in [Architecture](docs/ARCHITECTURE.md).

<br>

## Results

<img src="docs/readme/results.svg" alt="Riders matched and total detour for greedy, min-cost flow and stable on the normal and scarce scenarios" width="100%">

| `normal`: 30 drivers, 60 riders | Riders matched | Total detour |
|---|---|---|
| Greedy | 59 of 60 | 71.1 min |
| **Min-cost flow** | **60 of 60** | **64.0 min** |
| Stable | 60 of 60 | 113.3 min |

Rush hour, road closures, the detour sweep and the limitations are in [Results](docs/RESULTS.md).

<br>

## Testing

```bash
pytest                            # 192 tests
python scripts/run_scenarios.py   # rebuilds results/ (needs requirements-dev.txt)
```

Scenarios, record formats and dependencies are in [Data](docs/DATA.md).

<br>

## Project structure

<details>
<summary>Show the tree</summary>

```
app/          FastAPI back end: graphs, matchers, route repair, metrics
frontend/     React app (src/) and its committed build (dist/)
data/         road network and simulated scenarios
results/      metrics, tables and charts from run_scenarios.py
scripts/      map, scenario, experiment and README asset builders
tests/        pytest suite
docs/         architecture, results, data, course documents
```

</details>

<br>

## Team

| | Role | GitHub |
|---|---|---|
| Pavan Rathod | Lead developer, integration | [@pavanrathod828](https://github.com/pavanrathod828) |
| Aryan Lakhani | Team lead, road network, shortest paths | [@Aryan4443](https://github.com/Aryan4443) |
| An (James) Nguyen | Matching algorithms, route repair | [@Pleikuuu](https://github.com/Pleikuuu) |
| Varshal Shingala | Stability and incentives | [@varshalshingala227](https://github.com/varshalshingala227) |
| Fensi Aghera | Front end, demo | [@FensiAghera](https://github.com/FensiAghera) |
| Tejas Diyora | Testing and results | [@TejasDiyora](https://github.com/TejasDiyora) |

Who did what is in [Contributions](CONTRIBUTIONS.md). Our talk is in the [presentation recording](https://github.com/pavanrathod828/ridelink/releases/tag/presentation-recording).

<br>

## Credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL). Built on [OSMnx](https://github.com/gboeing/osmnx), [NetworkX](https://networkx.org), and the ideas in Easley & Kleinberg's *Networks, Crowds, and Markets* and Gale & Shapley (1962). Front end: React, Vite, Leaflet, react-force-graph, Recharts and Axios. Full citations are in [References](docs/ARCHITECTURE.md#references).

Built with Claude Code (Anthropic) under the team's direction; prompt in [docs/ai_build_prompt.md](docs/ai_build_prompt.md).

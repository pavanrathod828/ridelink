<div align="center">

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/still/hero-dark.webp">
  <source media="(prefers-color-scheme: dark)" srcset="docs/readme/hero-dark.webp">
  <img src="docs/readme/hero-light.webp" alt="RideLink: carpool matching on a real road network. Three driver routes trace across the streets around CSULB, picking up riders on the way to campus." width="100%">
</picture>

<br><br>

RideLink pairs CSULB drivers with riders so the most people get a ride for the least extra driving.

![Python 3.11](https://img.shields.io/badge/Python-3.11-52525b?style=flat-square&labelColor=27272a)
![FastAPI](https://img.shields.io/badge/API-FastAPI-52525b?style=flat-square&labelColor=27272a)
![React](https://img.shields.io/badge/UI-React-52525b?style=flat-square&labelColor=27272a)
[![Tests](https://img.shields.io/github/actions/workflow/status/pavanrathod828/ridelink/tests.yml?branch=main&style=flat-square&label=tests&labelColor=27272a&color=52525b)](https://github.com/pavanrathod828/ridelink/actions/workflows/tests.yml)

[Report](https://github.com/pavanrathod828/ridelink/releases/download/submitted-2026-12-13/RideLink_Report.pdf) &nbsp;·&nbsp; [Quick start](#quick-start) &nbsp;·&nbsp; [Architecture](docs/ARCHITECTURE.md)

</div>

## 🎥 Live demo: our class presentation

<a href="https://github.com/pavanrathod828/ridelink/releases/tag/presentation-recording"><img src="docs/readme/presentation-poster.png" alt="Watch our class presentation: CECS 427, 6 presenters, 20 minutes" width="100%"></a>

**[Watch the full 20-min talk →](https://github.com/pavanrathod828/ridelink/releases/tag/presentation-recording)**

<!-- TRAILER: in GitHub's web editor, drag deliverables-media/presentation-trailer.mp4 onto the empty line below.
     GitHub uploads it and inserts a github.com/user-attachments/... link: leave that link alone on its line. -->



<!-- FULL TALK (optional, needs GitHub Pro; 51 MB of the 100 MB limit): drag RideLink_Presentation_Recording_trimmed.mp4
     onto the empty line below for an inline player. -->



## The app

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/still/demo.webp">
  <img src="docs/readme/demo.webp" alt="The RideLink app: greedy leaves one of two riders without a ride, min-cost flow serves both, then 60 of 60 riders are matched on the full scenario" width="100%">
</picture>

Greedy strands a rider. Min-cost flow finds both a ride, then does it for 60. [Longer demo video](https://github.com/pavanrathod828/ridelink/releases/download/submitted-2026-12-13/demo_backup.mp4)

## Quick start

```bash
git clone https://github.com/pavanrathod828/ridelink.git && cd ridelink
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app
```

Open [localhost:8000](http://localhost:8000). Windows: use `py -m venv .venv` and `.venv\Scripts\Activate.ps1` on line two.

## How it works

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/still/pipeline.webp">
  <img src="docs/readme/pipeline.webp" alt="One run in four stages: shortest paths over 4,338 intersections, 1,532 compatible pairs in graph B, 60 of 60 riders matched by min-cost flow, 24 of 24 routes pass the repair check" width="100%">
</picture>

<table>
<tr>
<td width="33%" align="center" valign="top">
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/still/shortest_paths.webp">
  <img src="docs/readme/shortest_paths.webp" alt="Dijkstra settles the nearest node first, then the detour is worked out as 4 + 5 − 7 = 2 minutes" width="100%">
</picture>
<b>Shortest paths</b><br><sub>What does one pickup cost the driver?</sub>
</td>
<td width="33%" align="center" valign="top">
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/still/greedy_vs_flow.webp">
  <img src="docs/readme/greedy_vs_flow.webp" alt="Greedy takes the 0.0 minute pair and serves 1 of 2 riders; min-cost flow serves 2 of 2" width="100%">
</picture>
<b>Greedy vs. min-cost flow</b><br><sub>The cheapest pair first can strand a rider.</sub>
</td>
<td width="33%" align="center" valign="top">
<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/still/stable_matching.webp">
  <img src="docs/readme/stable_matching.webp" alt="Riders propose, drivers keep the best offer, and the result has 0 blocking pairs" width="100%">
</picture>
<b>Stable matching</b><br><sub>No rider and driver would rather switch.</sub>
</td>
</tr>
</table>

A rider is worth picking up when the detour is small:

$$\text{detour}(d, r) = t(d, r) + t(r, C) - t(d, C)$$

- **Graph G** is the road network: 4,338 intersections and 11,610 directed road segments, weighted by travel time.
- **Graph B** links driver *d* to rider *r* when the detour fits and both reach campus *C* on time.
- **Three matchers** run on B: greedy, min-cost flow and stable (Gale–Shapley).

More in [Architecture](docs/ARCHITECTURE.md).

## Results

<picture>
  <source media="(prefers-reduced-motion: reduce)" srcset="docs/readme/still/results.png">
  <img src="docs/readme/results.webp" alt="Total detour on the normal scenario: greedy 71.1, min-cost flow 64.0, stable 113.3 minutes. All 60 riders are matched from a 6 minute detour limit with min-cost flow, 10 with stable and 12 with greedy." width="100%">
</picture>

| `normal`: 30 drivers, 60 riders | Riders matched | Total detour |
|---|---|---|
| Greedy | 59 of 60 | 71.1 min |
| **Min-cost flow** | **60 of 60** | **64.0 min** |
| Stable | 60 of 60 | 113.3 min |

Rush hour, road closures, the detour sweep and the limitations are in [Results](docs/RESULTS.md).

## Testing

```bash
pytest                            # 192 tests
python scripts/run_scenarios.py   # rebuilds results/ (needs requirements-dev.txt)
```

Scenarios, record formats and dependencies are in [Data](docs/DATA.md).

## Team

| | Role | GitHub |
|---|---|---|
| Pavan Rathod | Lead developer, integration | [@pavanrathod828](https://github.com/pavanrathod828) |
| Aryan Lakhani | Team lead, road network, shortest paths | [@Aryan4443](https://github.com/Aryan4443) |
| An (James) Nguyen | Matching algorithms, route repair | [@Pleikuuu](https://github.com/Pleikuuu) |
| Varshal Shingala | Stability and incentives | [@varshalshingala227](https://github.com/varshalshingala227) |
| Fensi Aghera | Front end, demo | [@FensiAghera](https://github.com/FensiAghera) |
| Tejas Diyora | Testing and results | [@TejasDiyora](https://github.com/TejasDiyora) |

Who did what is in [Contributions](CONTRIBUTIONS.md).

## Credits

Map data © [OpenStreetMap contributors](https://www.openstreetmap.org/copyright) (ODbL). Built on [OSMnx](https://github.com/gboeing/osmnx), [NetworkX](https://networkx.org), and the ideas in Easley & Kleinberg's *Networks, Crowds, and Markets* and Gale & Shapley (1962). Front end: React, Vite, Leaflet, react-force-graph, Recharts and Axios. Full citations are in [References](docs/ARCHITECTURE.md#references).

Animations, all rendered by [one script](scripts/render_readme_media.sh) from [these sources](docs/readme/src): [HyperFrames](https://github.com/heygen-com/hyperframes) and its block catalog (Apache-2.0) · [Lemo-Opuscar](https://github.com/lemomo-ai/lemo-opuscar) isometric engine (MIT) and film styles (guides CC BY-NC 4.0) · [Manim Community](https://www.manim.community) (MIT) · [Emil Kowalski's skills](https://github.com/emilkowalski/skills) (MIT) · [Huashu Design](https://github.com/alchaincyf/huashu-design) (MIT) · [GSAP](https://gsap.com) ([standard no-charge license](https://gsap.com/standard-license)) · [Inter](https://rsms.me/inter/) (OFL-1.1).

Built with Claude Code (Anthropic) under the team's direction; prompt in [docs/ai_build_prompt.md](docs/ai_build_prompt.md).

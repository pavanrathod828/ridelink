# README media: sources

`scripts/render_readme_media.sh` rebuilds everything here. Nothing in this folder is used by the app.

**One look.** Huashu Design's "Dark Hairline Terminal" specimen (near-black, 1 px lines, tight sans, a small accent
square before a label) in RideLink's colors: `hyperframes/kit/kit.css`. Amber `#F5B83D` is the only accent; greedy, flow
and stable get their own colors only where they are compared. Motion is `expo.out` to arrive and `power3.inOut` to
travel, with no bounce.

| Asset | Source | Catalog blocks and styles |
|---|---|---|
| `hero-*.webp` | `hyperframes/hero`, `hero_data.py` | `per-word-rise`, `svg-stroke-trace`, `offset-path-traveler`, `yt-camera-move`; Lemo "Dark Tech Keynote" |
| `demo.webp` | `hyperframes/demo`, `capture_app.py` | `browser-device-stage`, `ui-focus-zoom`, `yt-camera-move`, `svg-stroke-trace`, `caption-clip-wipe` |
| `pipeline.webp` | `hyperframes/pipeline`, `pipeline_data.py` | `count-up`; Lemo "Isometric Infographic" and its engine |
| `shortest_paths`, `greedy_vs_flow`, `stable_matching` | `manim/scenes.py` | Manim Community |
| `results.webp`, `still/results.png` | `hyperframes/results`, `results_data.py` | `data-chart` |
| `presentation-poster.png` | `hyperframes/poster`, `talk_clips.py` | none: a still |
| `presentation-trailer.mp4` (not committed) | `hyperframes/trailer`, `talk_clips.py` | `titlecard-lockup`, `lt-dark-card`, `fade-through`, `cta-close` |

Blocks in a `compositions/` folder are catalog files with the changes listed at their top. The others are components:
their script is merged into the film's `index.html` and marked `(catalog)`.

Every number on screen is computed by the app or read from `results/metrics.csv`; the data scripts stop if they disagree.

## Third-party licenses

- **HyperFrames catalog blocks**, © HeyGen, Inc., Apache-2.0, modified: [LICENSE-HYPERFRAMES](hyperframes/LICENSE-HYPERFRAMES).
- **Lemo-Opuscar engine**, © 2026 SecondFirst Pty Ltd, trading as LemoLab, MIT. Downloaded at a fixed commit when
  rendering, not stored here. Its style guides are CC BY-NC 4.0 and are not copied here either.
- **Inter** (`fonts/`), SIL Open Font License 1.1.
- **GSAP**, free under Webflow's standard no-charge license (not open source). Installed by npm.
- **ffmpeg-static** (GPL-3.0-or-later) and **ffprobe-static** (MIT). Installed by npm, render time only.

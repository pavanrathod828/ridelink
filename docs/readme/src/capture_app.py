"""Capture the running app for the demo composition.

    python docs/readme/src/capture_app.py OUT_DIR       # writes PNG layers and capture.js

Setup: pip install -r requirements-dev.txt && python -m playwright install chromium
Needs an internet connection for the OpenStreetMap tiles (cached in docs/readme/src/build/tiles).

Runs greedy and flow on greedy_trap, then flow on normal, in the real app at 2x scale. Each state
is saved in the layers the app already draws: the basemap, the stats strip, the map controls, and
the routes and people as the app's own SVG paths. That keeps lines sharp when the camera moves.

The app is restyled in two ways only: a quieter basemap, and 2x tiles so streets are sharp. (The tab
underline is hidden too, because it would leak into the strip.)
"""

from __future__ import annotations

import io
import json
import re
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from PIL import Image
from playwright.sync_api import sync_playwright

ROOT = Path(__file__).resolve().parents[3]
TILES = Path(__file__).resolve().parent / "build" / "tiles"
PANEL, MAP_W, MAP_H, STRIP_H = 360, 1240, 684, 74      # the control panel stays out of frame

STYLE = f"""
.leaflet-tile-pane {{ filter: saturate(.35) contrast(.5) brightness(1.3); }}
.strip {{ height: {STRIP_H}px; flex-wrap: nowrap !important; overflow: hidden; align-items: center !important; }}
.tabs, .tabs button {{ border-color: transparent !important; }}
"""
BASE_ONLY = ".leaflet-overlay-pane, .leaflet-marker-pane, .leaflet-control-container, .legend { visibility: hidden !important; }"
CLEAR = "html, body, #root, .app, .main, .view, .map, .leaflet-container { background: transparent !important; } .leaflet-tile-pane, .leaflet-overlay-pane { visibility: hidden !important; }"
STAR_ONLY = CLEAR + ".leaflet-control-container, .legend { visibility: hidden !important; }"
CONTROLS_ONLY = CLEAR + ".leaflet-marker-pane { visibility: hidden !important; }"

READ = """() => {
  const xy = (el) => { const m = new DOMMatrix(getComputedStyle(el).transform); return [m.e, m.f]; };
  const [ox, oy] = xy(document.querySelector('.leaflet-map-pane'));
  const routes = [], people = [];
  for (const p of document.querySelectorAll('.leaflet-overlay-pane path')) {
    const fill = p.getAttribute('fill');
    if (fill === 'none') {
      routes.push({ d: p.getAttribute('d'), stroke: p.getAttribute('stroke'), width: +p.getAttribute('stroke-width'),
                    opacity: +p.getAttribute('stroke-opacity') });
    } else {
      const b = p.getBBox();
      people.push({ x: b.x + b.width / 2 + ox, y: b.y + b.height / 2 + oy, r: b.width / 2, fill });
    }
  }
  const [sx, sy] = xy(document.querySelector('.leaflet-marker-pane > *'));
  const tile = document.querySelector('.leaflet-tile').src.match(/org\\/(\\d+)\\//);
  return { origin: [ox, oy], routes, people, campus: [sx + ox, sy + oy], zoom: +tile[1],
           context: document.querySelector('.tabs .context')?.textContent || '' };
}"""


def start_app() -> tuple[subprocess.Popen, str]:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
    proc = subprocess.Popen([sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port)],
                            cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    url = f"http://127.0.0.1:{port}"
    for _ in range(60):
        try:
            urllib.request.urlopen(url + "/health", timeout=1)
            return proc, url
        except OSError:
            time.sleep(0.5)
    proc.kill()
    raise RuntimeError("the app did not start")


def sharp_tile(route) -> None:
    """Answer a 256 px tile request with the same square at 512 px, from the next zoom level."""
    z, x, y = map(int, re.search(r"/(\d+)/(\d+)/(\d+)\.png", route.request.url).groups())
    saved = TILES / f"{z}-{x}-{y}.png"
    if not saved.exists():
        big = Image.new("RGB", (512, 512))
        for dx in (0, 1):
            for dy in (0, 1):
                r = route.fetch(url=f"https://tile.openstreetmap.org/{z + 1}/{2 * x + dx}/{2 * y + dy}.png")
                if not r.ok:
                    raise RuntimeError(f"tile server answered {r.status}")
                big.paste(Image.open(io.BytesIO(r.body())).convert("RGB"), (256 * dx, 256 * dy))
        saved.parent.mkdir(parents=True, exist_ok=True)
        big.save(saved)
    route.fulfill(body=saved.read_bytes(), content_type="image/png")


def main() -> None:
    out = Path(sys.argv[1])
    out.mkdir(parents=True, exist_ok=True)
    server, url = start_app()
    states: dict[str, dict] = {}
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport=dict(width=PANEL + MAP_W, height=900), device_scale_factor=2)
            page.route("**/*tile.openstreetmap.org/**", sharp_tile)
            page.goto(url)
            page.wait_for_selector(".strip .stat", timeout=60_000)
            page.add_style_tag(content=STYLE)
            top = page.locator(".map").bounding_box()["y"]
            page.set_viewport_size(dict(width=PANEL + MAP_W, height=round(top) + MAP_H))

            def settle():
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(1200)

            def layer(name, css, clear=False):
                tag = page.add_style_tag(content=css)
                page.locator(".map").screenshot(path=out / f"{name}.png", omit_background=clear)
                tag.evaluate("e => e.remove()")

            def choose(scenario):
                with page.expect_response(lambda r: r.url.endswith(f"/scenarios/{scenario}")):
                    page.select_option("#scenario", scenario)
                settle()

            def run(algorithm):
                page.get_by_role("button", name=algorithm, exact=True).click()
                with page.expect_response(lambda r: "/graph/stats" in r.url, timeout=120_000):
                    page.get_by_role("button", name="Run match").click()
                page.wait_for_function("document.querySelector('button.run').textContent === 'Run match'")
                settle()

            def state(name):
                states[name] = page.evaluate(READ)
                page.locator(".strip").screenshot(path=out / f"strip-{name}.png")

            choose("greedy_trap")
            state("ready")
            layer("map-trap", BASE_ONLY)
            layer("star-trap", STAR_ONLY, clear=True)
            layer("controls", CONTROLS_ONLY, clear=True)
            run("Greedy")
            state("greedy")
            run("Flow")
            state("flow")
            choose("normal")
            layer("map-normal", BASE_ONLY)
            layer("star-normal", STAR_ONLY, clear=True)
            run("Flow")
            state("normal")
            browser.close()
    finally:
        server.terminate()
        server.wait()
    data = dict(map=[MAP_W, MAP_H], strip=STRIP_H, states=states)
    (out / "capture.js").write_text(f"window.CAPTURE = {json.dumps(data)};\n")
    for name, s in states.items():
        print(f"{name:7} zoom {s['zoom']}, {len(s['routes'])} routes, {len(s['people'])} people: {s['context']}")


if __name__ == "__main__":
    main()

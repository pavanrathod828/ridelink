"""Take the README / slide screenshots of the running app (dev only).

Starts the API (which also serves frontend/dist) on a spare port, drives the page
with Playwright, and saves 1600x1000 PNGs into docs/screenshots/. It also copies
results/detour_sweep.png there so every slide image lives in one folder.

Setup (once):
    pip install -r requirements-dev.txt
    python -m playwright install chromium
Run:
    python scripts/take_screenshots.py
Map tiles come from OpenStreetMap, so this needs an internet connection.
If you change the front end, run `npm run build` in frontend/ first.
"""

from __future__ import annotations

import shutil
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "docs" / "screenshots"
SIZE = {"width": 1600, "height": 1000}


def free_port() -> int:
    with socket.socket() as s:
        s.bind(("127.0.0.1", 0))
        return s.getsockname()[1]


def start_server(port: int) -> subprocess.Popen:
    proc = subprocess.Popen(
        [sys.executable, "-m", "uvicorn", "app.main:app", "--port", str(port)],
        cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL,
    )
    for _ in range(60):
        try:
            urllib.request.urlopen(f"http://127.0.0.1:{port}/health", timeout=1)
            return proc
        except OSError:
            time.sleep(0.5)
    proc.kill()
    raise RuntimeError("the API did not start")


def wait_idle(page: Page, extra_ms: int = 1500) -> None:
    """Let the network (map tiles) settle, then give drawing a moment."""
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(extra_ms)


def run(page: Page, scenario: str, algorithm: str = "Flow", preset: str | None = None) -> None:
    """Pick a scenario, algorithm and (optionally) a closure preset, then Run match and wait."""
    if page.input_value("#scenario") != scenario:
        with page.expect_response(lambda r: r.url.endswith(f"/scenarios/{scenario}")):
            page.select_option("#scenario", scenario)
        page.wait_for_timeout(200)  # let React store the loaded scenario
    page.get_by_role("button", name=algorithm, exact=True).click()
    if preset:
        page.select_option("#preset", preset)
    # /graph/stats is the last request a run makes.
    with page.expect_response(lambda r: "/graph/stats" in r.url, timeout=120_000):
        page.get_by_role("button", name="Run match").click()
    # Done when the header names this scenario and the button is back from "Matching…"
    # (compare + graph stats finish after the match itself).
    page.wait_for_function(
        """(name) => {
            const c = document.querySelector('.context');
            const b = document.querySelector('button.run');
            return c && c.textContent.includes(' on ' + name + ':') && b && b.textContent === 'Run match';
        }""",
        arg=scenario,
        timeout=120_000,
    )


def tab(page: Page, name: str) -> None:
    page.get_by_role("tab", name=name, exact=True).click()


def shot(page: Page, name: str) -> None:
    path = OUT / f"{name}.png"
    page.screenshot(path=str(path))
    print("saved", path.relative_to(ROOT))


def main() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    port = free_port()
    server = start_server(port)
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport=SIZE)
            page.goto(f"http://127.0.0.1:{port}/")
            # The app runs flow on `tiny` by itself when it opens.
            page.wait_for_selector(".context", timeout=60_000)
            wait_idle(page)
            shot(page, "map_tiny_flow")

            run(page, "scarce")
            wait_idle(page)
            shot(page, "map_scarce_flow")
            tab(page, "Compare")
            wait_idle(page, 1000)
            shot(page, "compare_scarce")

            run(page, "normal")
            wait_idle(page, 1000)
            shot(page, "compare_normal")
            tab(page, "Compatibility graph")
            wait_idle(page, 5000)  # let the force layout settle
            shot(page, "graph_view_normal")

            run(page, "greedy_trap")
            tab(page, "Compare")
            wait_idle(page, 1000)
            shot(page, "greedy_trap_compare")

            tab(page, "Map")
            run(page, "normal", preset="i405")
            wait_idle(page)
            shot(page, "map_road_closure")
            page.get_by_role("button", name="Clear all").click()
            run(page, "normal")  # so the metrics strip shows the open-road result again

            tab(page, "Add yourself")
            wait_idle(page, 500)
            box = page.locator(".add .mapwrap .leaflet-container").bounding_box()
            page.mouse.click(box["x"] + box["width"] * 0.42, box["y"] + box["height"] * 0.45)
            page.get_by_role("button", name="Find my match").click()
            page.wait_for_selector(".result-card", timeout=60_000)
            wait_idle(page)
            shot(page, "add_yourself")

            browser.close()
    finally:
        server.terminate()
        server.wait()

    shutil.copy(ROOT / "results" / "detour_sweep.png", OUT / "detour_sweep.png")
    print("saved docs/screenshots/detour_sweep.png (copied from results/)")


if __name__ == "__main__":
    main()

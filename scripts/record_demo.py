"""Record the backup demo video: deliverables/demo_backup.mp4 (dev only).

Runs the demo order from docs/TEAM_TASKS.md (Role 6) in a real browser with Playwright and
records it: Tiny -> greedy_trap (greedy vs flow) -> Scarce on Compare -> close a road ->
rush hour -> detour slider -> Add yourself. A caption at each step says what is on screen,
and pauses keep each result readable. About 3 minutes.

It is a BACKUP in case the live demo breaks; Role 6 still presents live (docs/demo_script.md).
Every number in a caption comes from results/summary.md.

Setup: pip install -r requirements-dev.txt && python -m playwright install chromium
       ffmpeg for .mp4: system ffmpeg, else imageio-ffmpeg (in requirements-dev.txt); else the .webm is kept
Run:   python scripts/record_demo.py
Needs an internet connection for the OpenStreetMap tiles.
"""

from __future__ import annotations

import shutil
import subprocess
import sys
import tempfile
import time
from pathlib import Path

from playwright.sync_api import Page, sync_playwright

sys.path.insert(0, str(Path(__file__).resolve().parent))
from take_screenshots import free_port, run, start_server, tab  # noqa: E402  (same folder)

ROOT = Path(__file__).resolve().parent.parent
OUT = ROOT / "deliverables" / "demo_backup.mp4"
SIZE = {"width": 1600, "height": 1000}

CAPTION_JS = """(msg) => {
  let el = document.getElementById('demo-caption');
  if (!el) {
    el = document.createElement('div');
    el.id = 'demo-caption';
    Object.assign(el.style, {
      position: 'fixed', right: '24px', bottom: '24px', maxWidth: '620px', zIndex: 100000,
      background: 'rgba(14, 92, 58, 0.94)', color: '#fff', font: '600 22px/1.35 Arial, sans-serif',
      padding: '14px 18px', borderRadius: '10px', boxShadow: '0 4px 16px rgba(0,0,0,0.25)',
    });
    document.body.appendChild(el);
  }
  el.textContent = msg;
}"""


def caption(page: Page, msg: str, hold_s: float) -> None:
    page.evaluate(CAPTION_JS, msg)
    page.wait_for_timeout(int(hold_s * 1000))


def settle(page: Page) -> None:
    page.wait_for_load_state("networkidle")
    page.wait_for_timeout(800)


def demo(page: Page, port: int) -> None:
    page.goto(f"http://127.0.0.1:{port}/")
    page.wait_for_selector(".context", timeout=60_000)  # the app runs flow on tiny by itself
    settle(page)
    caption(page, "1. Tiny: 3 drivers, 5 riders. Min-cost flow draws each driver's route to campus "
                  "and serves 4 of 5 riders.", 14)

    caption(page, "2. Switching to greedy_trap and running Greedy…", 0)
    run(page, "greedy_trap", "Greedy")
    settle(page)
    caption(page, "2. greedy_trap with Greedy: D1's only seat goes to Rider A (smaller detour), "
                  "so Rider B gets no ride.", 12)
    caption(page, "Now the same scenario with min-cost flow…", 0)
    run(page, "greedy_trap", "Flow")
    settle(page)
    caption(page, "Min-cost flow sends Rider A with D2 and Rider B with D1: both riders get a ride.", 12)
    tab(page, "Compare")
    settle(page)
    caption(page, "Compare: greedy 1 of 2 riders, min-cost flow 2 of 2, stable 1 of 2.", 12)

    caption(page, "3. Switching to the scarce scenario…", 0)
    run(page, "scarce")
    settle(page)
    caption(page, "3. Scarce: 10 drivers with 28 seats for 60 riders. All three algorithms serve 28 "
                  "and fill every seat.", 15)
    tab(page, "Compatibility graph")
    settle(page)
    caption(page, "The constricted set is all 60 riders against 28 seats, so no algorithm can serve "
                  "more than 28.", 12)

    tab(page, "Map")
    caption(page, "4. Switching to the normal scenario…", 0)
    run(page, "normal")
    settle(page)
    caption(page, "4. Normal day with min-cost flow: 30 drivers, 60 riders, all 60 served.", 10)
    caption(page, "Closing I-405 near campus with a preset closure…", 0)
    run(page, "normal", preset="i405")
    settle(page)
    caption(page, "I-405 closed near campus (dashed red): min-cost flow now serves 59 of 60 riders.", 14)
    caption(page, "5. Reopening I-405 and turning on rush hour…", 0)
    page.get_by_role("button", name="Clear all").click()
    page.locator("label.toggle input[type=checkbox]").check()
    run(page, "normal")
    tab(page, "Compatibility graph")
    settle(page)
    caption(page, "5. Rush hour (every road 1.5x slower): compatible pairs drop from 1,532 to 989.", 14)
    page.locator("label.toggle input[type=checkbox]").uncheck()

    tab(page, "Compare")
    caption(page, "6. Detour slider: lower the limit from 10 to 4 minutes.", 2)
    page.focus("#detour")
    for _ in range(6):
        page.keyboard.press("ArrowLeft")
        page.wait_for_timeout(350)
    run(page, "normal")
    settle(page)
    caption(page, "With a 4-minute limit, min-cost flow serves 59 riders, stable 52 and greedy 50.", 13)
    caption(page, "Back to a 10-minute limit…", 0)
    page.focus("#detour")
    for _ in range(6):
        page.keyboard.press("ArrowRight")
        page.wait_for_timeout(150)
    run(page, "normal")  # so the metrics strip matches the settings Add yourself uses

    tab(page, "Add yourself")
    settle(page)
    caption(page, "7. Add yourself: click the map to set a pickup point, then find your match.", 4)
    m = page.locator(".add .mapwrap .leaflet-container").bounding_box()
    page.mouse.click(m["x"] + m["width"] * 0.42, m["y"] + m["height"] * 0.45)
    page.wait_for_timeout(1200)
    caption(page, "Finding your match with min-cost flow…", 0)
    page.get_by_role("button", name="Find my match").click()
    page.wait_for_selector(".result-card", timeout=60_000)
    settle(page)
    first = page.locator(".result-card p").first.inner_text()
    caption(page, f"{first} The card shows the pickup order, arrival time and your share of gas.", 15)
    caption(page, "End of the backup demo.", 3)


def ffmpeg_candidates() -> list[str]:
    """System ffmpeg first, then the self-contained one from the imageio-ffmpeg package."""
    found = [shutil.which("ffmpeg")]
    try:
        import imageio_ffmpeg
        found.append(imageio_ffmpeg.get_ffmpeg_exe())
    except Exception:  # not installed
        pass
    return [f for f in found if f]


def to_mp4(video: Path) -> Path:
    """Convert Playwright's .webm to H.264 .mp4; keep the .webm if no ffmpeg works."""
    for exe in ffmpeg_candidates():
        res = subprocess.run([exe, "-y", "-loglevel", "error", "-i", str(video), "-c:v", "libx264",
                              "-pix_fmt", "yuv420p", "-crf", "23", "-preset", "medium",
                              "-movflags", "+faststart", str(OUT)], capture_output=True)
        if res.returncode == 0:
            return OUT
        print(f"ffmpeg at {exe} failed; trying the next one")
    out = OUT.with_suffix(".webm")
    shutil.copy(video, out)
    return out


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    port = free_port()
    server = start_server(port)
    t0 = time.time()
    try:
        with tempfile.TemporaryDirectory() as tmp, sync_playwright() as pw:
            browser = pw.chromium.launch()
            ctx = browser.new_context(viewport=SIZE, record_video_dir=tmp, record_video_size=SIZE)
            page = ctx.new_page()
            demo(page, port)
            video = Path(page.video.path())
            ctx.close()  # finishes writing the video
            browser.close()
            out = to_mp4(video)
    finally:
        server.terminate()
        server.wait()
    print(f"saved {out.relative_to(ROOT)} (recorded {time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()

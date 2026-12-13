"""Rebuild the README's visuals in docs/readme/ from the repo's real data.

    python scripts/build_readme_assets.py              # everything
    python scripts/build_readme_assets.py --svg-only   # skip demo.webp (no browser needed)
    python scripts/build_readme_assets.py --demo-only

Setup: pip install -r requirements-dev.txt && python -m playwright install chromium
demo.webp also needs an internet connection for the OpenStreetMap tiles.

hero-dark.svg, hero-light.svg   data/roads.json and the app's own routes for the `tiny` scenario
pipeline.svg                    the four pipeline stages
results.svg                     bars from results/metrics.csv
demo.webp                       the running app, captured frame by frame at 2x

Every SVG is self-contained (no scripts, no external URLs), animates with CSS only, and shows its
finished state under prefers-reduced-motion. Text grows when the image is displayed at phone width.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import socket
import subprocess
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "readme"

FONT = "-apple-system,BlinkMacSystemFont,'SF Pro Display','Segoe UI',Inter,sans-serif"
EASE = "cubic-bezier(.22,1,.36,1)"
DRAW = "cubic-bezier(.45,0,.25,1)"       # route lines: the same calm finish, without the fast start
PHONE = "@media (max-width:560px)"     # inside an <img>, this is the displayed width of the SVG
DARK = dict(bg="#0A0A0B", surface="#111113", border="#26262B", text="#EDEDED", muted="#8B8B93")
LIGHT = dict(bg="#FFFFFF", surface="#FAFAFA", border="#E6E6E9", text="#0A0A0B", muted="#6B6B73")
ACCENT = "#F5B83D"
ALGORITHMS = [("greedy", "Greedy", "#F97316"), ("flow", "Min-cost flow", "#10B981"),
              ("stable", "Stable", "#6366F1")]


def n(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".")


def svg(w: int, h: int, title: str, desc: str, css: str, body: str) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" role="img" '
            f'aria-labelledby="t d" font-family="{FONT}">\n<title id="t">{title}</title>\n'
            f'<desc id="d">{desc}</desc>\n<style>{css}</style>\n{body}\n</svg>\n')


def themed() -> str:
    """CSS variables that follow the reader's color scheme (for SVGs without a <picture> pair)."""
    def block(p):
        return ":root{" + "".join(f"--{k}:{v};" for k, v in p.items()) + "}"
    return block(LIGHT) + "@media (prefers-color-scheme:dark){" + block(DARK) + "}"


# ------------------------------------------------------------------ hero ------------------------

HW, HH, LOOP = 1280, 420, 8.0


def ease_time(progress: float) -> float:
    """When does DRAW reach this progress? (both 0..1), so riders light up as the line arrives."""
    def bez(a, b, t):
        return 3 * a * t * (1 - t) ** 2 + 3 * b * t * t * (1 - t) + t ** 3
    lo, hi = 0.0, 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        lo, hi = (mid, hi) if bez(0, 1, mid) < progress else (lo, mid)
    return bez(0.45, 0.25, lo)


def join(edges: set) -> list[list]:
    """Join edges that share endpoints into the longest runs we can walk."""
    near: dict = {}
    for u, v in edges:
        near.setdefault(u, set()).add(v)
        near.setdefault(v, set()).add(u)
    runs = []
    while any(near.values()):
        open_ends = [k for k, v in near.items() if len(v) % 2] or [k for k, v in near.items() if v]
        cur = min(open_ends)
        run = [cur]
        while near[cur]:
            nxt = min(near[cur])
            near[cur].discard(nxt)
            near[nxt].discard(cur)
            run.append(nxt)
            cur = nxt
        runs.append(run)
    return runs


def simplify(pts: list, tol: float) -> list:
    """Douglas-Peucker."""
    if len(pts) < 3:
        return pts
    (x1, y1), (x2, y2) = pts[0], pts[-1]
    span = math.dist(pts[0], pts[-1])
    def off(p):
        if span < 1e-9:
            return math.dist(p, pts[0])
        return abs((x2 - x1) * (y1 - p[1]) - (x1 - p[0]) * (y2 - y1)) / span
    i = max(range(1, len(pts) - 1), key=lambda k: off(pts[k]))
    if off(pts[i]) <= tol:
        return [pts[0], pts[-1]]
    return simplify(pts[:i + 1], tol)[:-1] + simplify(pts[i:], tol)


def path(pts: list) -> str:
    return "M" + "L".join(f"{n(x)} {n(y)}" for x, y in pts)


def hero_geometry() -> dict:
    """The road network and the tiny scenario's real routes, laid on a tilted plane."""
    from app.models import Scenario
    from app.pipeline import run_pipeline

    roads = json.loads((ROOT / "data" / "roads.json").read_text())
    lat0, lon0 = 33.7765, -118.1135            # the middle of the scenario, not of the map
    turn, tilt, scale = math.radians(-24), 0.60, 74.0
    km_lon = 111.2 * math.cos(math.radians(lat0))

    def proj(lat, lon):
        x, y = (lon - lon0) * km_lon, -(lat - lat0) * 111.2
        return (918 + scale * (x * math.cos(turn) - y * math.sin(turn)),
                221 + scale * tilt * (x * math.sin(turn) + y * math.cos(turn)))

    P = {node["id"]: proj(node["lat"], node["lon"]) for node in roads["nodes"]}

    # Whole streets, not scattered fragments: join each street's edges into runs, straighten runs
    # that are already straight on screen, and add the longest streets until ~300 edges are drawn.
    by_name: dict[str, set] = {}
    length: dict[str, float] = {}
    for e in roads["edges"]:
        by_name.setdefault(e["name"], set()).add(tuple(sorted((e["u"], e["v"]))))
        length[e["name"]] = length.get(e["name"], 0) + e["length_m"]
    length[""] = math.inf                      # unnamed edges are the freeways and ramps: keep them
    streets, drawn = [], 0
    for name in sorted(by_name, key=lambda s: -length[s]):
        runs = [simplify([P[i] for i in run], 1.2) for run in join(by_name[name])]
        runs = [r for r in runs if math.dist(r[0], r[-1]) > (34 if name == "" else 12)]
        streets += runs
        drawn += sum(len(r) - 1 for r in runs)
        if drawn >= 300:
            break

    scen = Scenario(**json.loads((ROOT / "data" / "scenarios" / "tiny.json").read_text()))
    res = run_pipeline(scen, "flow")
    pickup = {r.id: r.pickup for r in scen.riders}
    routes = []
    for r in res.routes:
        pts = [proj(*p) for p in r.polyline]
        cum = [0.0]
        for a, b in zip(pts, pts[1:]):
            cum.append(cum[-1] + math.dist(a, b))
        stops = []
        for rid in r.riderOrder:
            xy = proj(*pickup[rid])
            i = min(range(len(pts)), key=lambda k: math.dist(pts[k], xy))
            stops.append((xy, cum[i] / cum[-1]))
        routes.append(dict(pts=pts, length=cum[-1], stops=stops))
    routes.sort(key=lambda r: -r["length"])
    return dict(roads=streets, drawn=drawn, routes=routes, campus=routes[0]["pts"][-1],
                waiting=[proj(*pickup[u.riderId]) for u in res.unmatched])


def hero(p: dict, g: dict) -> str:
    cx, cy = g["campus"]
    css = [f"""
text{{fill:{p['text']}}} .m{{fill:{p['muted']}}}
.title{{font-size:64px;font-weight:600;letter-spacing:-.02em}}
.sub{{font-size:23px;letter-spacing:-.005em}} .label{{font-size:17px}} .sm{{display:none}}
{PHONE}{{.lg{{display:none}} .sm{{display:inline}} .title{{font-size:104px}} .sub{{font-size:41px}} .map{{opacity:.75}}}}
.cycle{{animation:cycle {LOOP}s linear infinite}}
@keyframes cycle{{0%{{opacity:0}} 3%,91%{{opacity:1}} 99%,100%{{opacity:0}}}}
.ring{{transform-origin:{n(cx)}px {n(cy)}px;opacity:0;animation:ring {LOOP}s infinite}}"""]
    marks, lines = [], []
    arrive = 0.0
    for i, r in enumerate(g["routes"]):
        start = 0.25 + 0.4 * i
        dur = 2.4 + 1.5 * r["length"] / g["routes"][0]["length"]
        a, b = start / LOOP * 100, (start + dur) / LOOP * 100
        d = path(r["pts"])
        css.append(f".r{i}{{animation:r{i} {LOOP}s infinite}}@keyframes r{i}{{0%,{a:.1f}%{{stroke-dashoffset:1;"
                   f"animation-timing-function:{DRAW}}} {b:.1f}%,100%{{stroke-dashoffset:0}}}}")
        lines.append(f'<path class="r{i}" d="{d}" pathLength="1"/>')
        x, y = r["pts"][0]
        marks.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="4.5" fill="{p["bg"]}" stroke="{p["text"]}" stroke-width="1.5"/>')
        arrive = max(arrive, start + dur * ease_time(0.985))
        for j, ((x, y), frac) in enumerate(r["stops"]):
            t = (start + dur * ease_time(min(frac, 0.97))) / LOOP * 100
            css.append(f".s{i}{j}{{animation:s{i}{j} {LOOP}s {EASE} infinite}}@keyframes s{i}{j}"
                       f"{{0%,{t:.1f}%{{opacity:0}} {t + 5:.1f}%,100%{{opacity:1}}}}")
            marks.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="4.5" fill="{p["muted"]}"/>'
                         f'<g class="s{i}{j}"><circle cx="{n(x)}" cy="{n(y)}" r="11" fill="{ACCENT}" opacity=".16"/>'
                         f'<circle cx="{n(x)}" cy="{n(y)}" r="5" fill="{ACCENT}"/></g>')
    for x, y in g["waiting"]:
        marks.append(f'<circle cx="{n(x)}" cy="{n(y)}" r="4.5" fill="{p["muted"]}"/>')
    t0 = (arrive - 0.3) / LOOP * 100
    css.append(f"@keyframes ring{{0%,{t0:.1f}%{{transform:scale(.3);opacity:0}} {t0 + 2:.1f}%{{opacity:.55;"
               f"animation-timing-function:{EASE}}} {t0 + 28:.1f}%,100%{{transform:scale(1);opacity:0}}}}")
    css.append(f".ring.b{{animation-delay:.55s}} .glow{{animation:glow {LOOP}s ease-in-out infinite}}"
               f"@keyframes glow{{0%,{t0:.1f}%{{opacity:.35}} {t0 + 12:.1f}%{{opacity:1}} 100%{{opacity:.5}}}}")
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important}}")

    body = f"""<defs>
<radialGradient id="fade" gradientUnits="userSpaceOnUse" cx="916" cy="212" r="400" gradientTransform="translate(0 72) scale(1 .66)"><stop offset=".45" stop-color="#fff"/><stop offset="1" stop-color="#000"/></radialGradient>
<mask id="m" maskUnits="userSpaceOnUse" x="0" y="0" width="{HW}" height="{HH}"><rect width="{HW}" height="{HH}" fill="url(#fade)"/></mask>
<radialGradient id="route" gradientUnits="userSpaceOnUse" cx="{n(cx)}" cy="{n(cy)}" r="330"><stop offset="0" stop-color="{ACCENT}"/><stop offset=".3" stop-color="{ACCENT}"/><stop offset="1" stop-color="{p['text']}"/></radialGradient>
<radialGradient id="glow"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".30"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient>
<clipPath id="c"><rect width="{HW}" height="{HH}" rx="16"/></clipPath>
</defs>
<rect x=".5" y=".5" width="{HW - 1}" height="{HH - 1}" rx="16" fill="{p['bg']}" stroke="{p['border']}"/>
<g class="map" clip-path="url(#c)">
<path d="{''.join(path(r) for r in g['roads'])}" mask="url(#m)" fill="none" stroke="{p['text']}" stroke-width="1" stroke-opacity="{'.15' if p is DARK else '.17'}" stroke-linecap="round"/>
<circle class="glow" cx="{n(cx)}" cy="{n(cy)}" r="92" fill="url(#glow)"/>
<g class="cycle"><g fill="none" stroke="url(#route)" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1">{''.join(lines)}</g>
{''.join(marks)}</g>
<g fill="none" stroke="{ACCENT}" stroke-width="1.5"><circle class="ring" cx="{n(cx)}" cy="{n(cy)}" r="58"/><circle class="ring b" cx="{n(cx)}" cy="{n(cy)}" r="58"/></g>
<circle cx="{n(cx)}" cy="{n(cy)}" r="7" fill="{ACCENT}" stroke="{p['bg']}" stroke-width="3"/>
</g>
<g class="lg"><text class="title" x="69" y="212">RideLink</text><text class="sub m" x="72" y="252">Carpool matching on a real road network</text><text class="label m" x="72" y="356">CECS 427 · CSULB</text></g>
<g class="sm"><text class="title" x="60" y="196">RideLink</text><text class="sub m" x="66" y="266">Carpool matching on</text><text class="sub m" x="66" y="318">a real road network</text></g>"""
    return svg(HW, HH, "RideLink: carpool matching on a real road network",
               "Three carpool routes draw themselves through the streets of Long Beach to the CSULB campus, "
               "picking up four riders on the way.", "".join(css), body)


# ------------------------------------------------------------------ pipeline --------------------

STAGES = [("Shortest paths", "Dijkstra from each person"), ("Build B", "Every pair that fits"),
          ("Match", "Greedy, flow or stable"), ("Route repair", "Every full trip checked")]


def pipeline() -> str:
    w, h, nw, nh, gap, x0, loop = 1280, 220, 272, 124, 48, 24, 4.8
    y = (h - nh) / 2
    xs = [x0 + i * (nw + gap) for i in range(4)]
    centers = [x + nw / 2 for x in xs]
    at = [8 + 25 * i for i in range(4)]        # when the pulse reaches each node, % of the loop
    css = [themed(), f"""
.bg{{fill:var(--bg);stroke:var(--border)}} .track{{stroke:var(--border)}}
.node{{fill:var(--surface);stroke:var(--border)}} .hot{{fill:none;stroke:{ACCENT};opacity:0}}
.i{{font-size:17px;fill:var(--muted)}} .ih{{font-size:17px;fill:{ACCENT};opacity:0}}
.t{{font-size:27px;font-weight:600;letter-spacing:-.02em;fill:var(--text)}} .d{{font-size:18.5px;fill:var(--muted)}}
{PHONE}{{.d{{display:none}} .i,.ih{{font-size:28px;transform:translateY(8px)}} .t{{font-size:34px;transform:translateY(16px)}}}}
.pulse{{animation:go {loop}s infinite}}
@keyframes go{{0%{{transform:translateX({n(centers[0])}px);opacity:0}}"""]
    for i, (c, t) in enumerate(zip(centers, at)):
        css.append(f"{t}%{{transform:translateX({n(c)}px);opacity:1;animation-timing-function:cubic-bezier(.5,0,.3,1)}}")
    css.append(f"{at[-1] + 6}%,100%{{transform:translateX({n(centers[-1])}px);opacity:0}}}}")
    for i, t in enumerate(at):
        css.append(f".h{i}{{animation:h{i} {loop}s ease-in-out infinite}}"
                   f"@keyframes h{i}{{0%,{max(t - 7, 0)}%{{opacity:0}} {t + 2}%{{opacity:1}} {t + 16}%,100%{{opacity:0}}}}")
    css.append("@media (prefers-reduced-motion:reduce){*{animation:none!important} .pulse{display:none}}")
    nodes = []
    for i, ((title, sub), x) in enumerate(zip(STAGES, xs)):
        box = f'x="{n(x)}" y="{n(y)}" width="{nw}" height="{nh}" rx="14"'
        nodes.append(f'<rect class="node" {box}/><rect class="hot h{i}" {box}/>'
                     f'<text class="i" x="{n(x + 22)}" y="{n(y + 33)}">{i + 1}</text>'
                     f'<text class="ih h{i}" x="{n(x + 22)}" y="{n(y + 33)}">{i + 1}</text>'
                     f'<text class="t" x="{n(x + 21)}" y="{n(y + 72)}">{title}</text>'
                     f'<text class="d" x="{n(x + 22)}" y="{n(y + 101)}">{sub}</text>')
    body = f"""<defs><radialGradient id="g"><stop offset="0" stop-color="{ACCENT}" stop-opacity=".45"/><stop offset="1" stop-color="{ACCENT}" stop-opacity="0"/></radialGradient></defs>
<rect class="bg" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16"/>
<path class="track" d="M{n(centers[0])} {h / 2}H{n(centers[3])}"/>
<g class="pulse"><circle cy="{h / 2}" r="20" fill="url(#g)"/><circle cy="{h / 2}" r="4" fill="{ACCENT}"/></g>
{''.join(nodes)}"""
    return svg(w, h, "The pipeline: shortest paths, build B, match, route repair",
               "Four stages in order. Dijkstra from each person, then every driver and rider pair that fits, "
               "then one of three matchers, then a check of every full trip.", "".join(css), body)


# ------------------------------------------------------------------ results ---------------------

def metrics() -> dict:
    with (ROOT / "results" / "metrics.csv").open() as f:
        return {(r["scenario"], r["algorithm"]): r for r in csv.DictReader(f)
                if r["run"] == r["scenario"] and r["condition"] == "default"}


def results() -> str:
    w, h = 1280, 360
    m = metrics()
    scenarios = ["normal", "scarce"]
    top = {"normal": 98, "scarce": 222}
    panels = [
        (164, 340, "Riders matched", lambda r: int(r["riders_matched"]), 60,
         lambda r: f"{r['riders_matched']} of {r['riders_total']}"),
        (724, 378, "Total detour", lambda r: float(r["total_detour_min"]),
         max(float(m[s, a]["total_detour_min"]) for s in scenarios for a, _, _ in ALGORITHMS),
         lambda r: f"{float(r['total_detour_min']):.1f} min"),
    ]
    css = themed() + f"""
.bg{{fill:var(--bg);stroke:var(--border)}} .base{{stroke:var(--border)}}
text{{fill:var(--text);font-size:18.5px}} .m{{fill:var(--muted)}} .h{{font-size:21px;font-weight:600;letter-spacing:-.02em}}
.v{{font-variant-numeric:tabular-nums}} .sm{{display:none}}
{PHONE}{{text{{font-size:29px}} .h{{font-size:32px}} .lg{{display:none}} .sm{{display:inline}} .v{{transform:translateY(4px)}}}}
.b{{transform-box:fill-box;transform-origin:left;animation:grow .9s {EASE} both}} .v{{animation:show .5s ease-out both}}
@keyframes grow{{from{{transform:scaleX(0)}}}} @keyframes show{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""
    out = [f'<rect class="bg" x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="16"/>']
    for s in scenarios:
        out.append(f'<text class="m" x="36" y="{top[s] + 48}">{s}</text>')
    k = 0
    for px, pw, title, value, peak, label in panels:
        out.append(f'<text class="h" x="{px}" y="52">{title}</text>'
                   f'<path class="base" d="M{px - .5} {top["normal"] - 6}V{top["scarce"] + 94}"/>')
        for s in scenarios:
            for j, (alg, _, color) in enumerate(ALGORITHMS):
                r = m[s, alg]
                bw, y = pw * value(r) / peak, top[s] + j * 32
                out.append(f'<rect class="b" style="animation-delay:{k * .05:.2f}s" x="{px + 1}" y="{y + 4}" '
                           f'width="{n(bw)}" height="16" rx="4" fill="{color}"/>'
                           f'<text class="v" style="animation-delay:{.35 + k * .05:.2f}s" x="{n(px + bw + 14)}" '
                           f'y="{y + 18.5}">{label(r)}</text>')
                k += 1
    # Legend: full names on desktop, short ones (and bigger dots) at phone width.
    for cls, xs, size, cy in (("lg", (928, 1024, 1173), 5, 46), ("sm", (934, 1056, 1146), 8, 42)):
        for (alg, name, color), x in zip(ALGORITHMS, xs):
            name = "Flow" if cls == "sm" and alg == "flow" else name
            out.append(f'<g class="{cls}"><circle cx="{x}" cy="{cy}" r="{size}" fill="{color}"/>'
                       f'<text class="m" x="{x + 14}" y="52">{name}</text></g>')
    desc = "; ".join(f"{s}: " + ", ".join(f"{name} {m[s, a]['riders_matched']} of {m[s, a]['riders_total']} riders, "
                                          f"{m[s, a]['total_detour_min']} min" for a, name, _ in ALGORITHMS)
                     for s in scenarios)
    return svg(w, h, "Riders matched and total detour for each algorithm", desc, css, "\n".join(out))


def build_svgs() -> None:
    OUT.mkdir(parents=True, exist_ok=True)
    g = hero_geometry()
    files = {"hero-dark.svg": hero(DARK, g), "hero-light.svg": hero(LIGHT, g),
             "pipeline.svg": pipeline(), "results.svg": results()}
    for name, text in files.items():
        (OUT / name).write_text(text)
        print(f"{name:16} {len(text) / 1024:5.1f} KB")
    print(f"hero: {g['drawn']} road edges, {len(g['routes'])} routes")


# ------------------------------------------------------------------ demo ------------------------

FPS, SIDEBAR, VIEW_W, VIEW_H = 24, 360, 1240, 800     # the app's control panel is cropped out
CLIP_W, CHROME, EDGE = 1200, 44, 2                    # output width, title bar, transparent margin

# The only restyling in the clip: a quieter basemap, so the routes carry the picture.
QUIET_MAP = ".leaflet-tile-pane { filter: saturate(.22) contrast(.82) brightness(1.1); }"

CURSOR = """() => {
  const el = document.createElement('div');
  el.id = 'demo-cursor';
  el.innerHTML = '<svg width="24" height="28" viewBox="0 0 24 28"><path d="M3 2l17 14.5-8 .9 4.6 8.3-3.4 1.8-4.5-8.4L3 24.500z" fill="#0A0A0B" stroke="#fff" stroke-width="1.8" stroke-linejoin="round"/></svg>';
  Object.assign(el.style, {position: 'fixed', left: 0, top: 0, zIndex: 99999, pointerEvents: 'none', transform: 'translate(-99px,-99px)'});
  document.body.appendChild(el);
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


def smooth(t: float) -> float:
    return t * t * t * (t * (6 * t - 15) + 10)


class Clip:
    """Drives the real app and collects framed screenshots. Time only advances when we say so, so
    playback is perfectly even however slow the capture is."""

    def __init__(self, page):
        from PIL import Image, ImageDraw, ImageFont
        self.page, self.frames, self.pos, self.title = page, [], (SIDEBAR - 40.0, 420.0), ""
        self.Image, self.Draw = Image, ImageDraw
        strip = page.locator(".strip").bounding_box()
        self.top = strip["y"]
        self.clip = dict(x=SIDEBAR, y=self.top, width=VIEW_W, height=VIEW_H)
        k = 3                                            # supersample the window shape
        self.body_h = round(VIEW_H * CLIP_W / VIEW_W)
        self.size = (CLIP_W + 2 * EDGE, self.body_h + CHROME + 2 * EDGE)
        W, H = (v * k for v in self.size)
        box = [EDGE * k, EDGE * k, W - EDGE * k, H - EDGE * k]
        mask = Image.new("L", (W, H), 0)
        ImageDraw.Draw(mask).rounded_rectangle(box, 14 * k, fill=255)
        self.mask = mask.resize(self.size, Image.LANCZOS)
        line = Image.new("RGBA", (W, H), (0, 0, 0, 0))
        ImageDraw.Draw(line).rounded_rectangle(box, 14 * k, outline=(128, 128, 138, 120), width=k)
        self.hairline = line.resize(self.size, Image.LANCZOS)
        bar = Image.new("RGB", (CLIP_W * k, CHROME * k), "#FAFAFA")
        d = ImageDraw.Draw(bar)
        for i in range(3):
            cx, cy = (24 + i * 19) * k, CHROME * k / 2
            d.ellipse([cx - 5 * k, cy - 5 * k, cx + 5 * k, cy + 5 * k], fill="#D6D6DB")
        d.rectangle([0, CHROME * k - k, CLIP_W * k, CHROME * k], fill="#E6E6E9")
        self.bar = bar.resize((CLIP_W, CHROME), Image.LANCZOS)
        self.font = None
        for f in ("/System/Library/Fonts/SFNS.ttf", "C:/Windows/Fonts/segoeui.ttf", "DejaVuSans.ttf"):
            try:
                self.font = ImageFont.truetype(f, 17)
                break
            except OSError:
                continue

    def grab(self):
        import io
        png = self.page.screenshot(clip=self.clip, type="png")
        shot = self.Image.open(io.BytesIO(png)).convert("RGB").resize((CLIP_W, self.body_h), self.Image.LANCZOS)
        out = self.Image.new("RGB", self.size, "#FAFAFA")
        bar = self.bar.copy()
        self.Draw.Draw(bar).text((CLIP_W / 2, CHROME / 2), self.title, font=self.font, fill="#6B6B73", anchor="mm")
        out.paste(bar, (EDGE, EDGE))
        out.paste(shot, (EDGE, EDGE + CHROME))
        return out

    def cursor(self, x: float, y: float) -> None:
        self.page.mouse.move(x, y)
        self.page.evaluate("([x, y]) => { document.getElementById('demo-cursor').style.transform ="
                           " `translate(${x - 3}px,${y - 2}px)` }", [x, y])
        self.pos = (x, y)

    def move(self, x: float, y: float, seconds: float) -> None:
        (x0, y0), steps = self.pos, round(seconds * FPS)
        bend = 0.10 * math.dist((x0, y0), (x, y))         # a slight arc, like a hand
        for i in range(1, steps + 1):
            t = smooth(i / steps)
            self.cursor(x0 + (x - x0) * t, y0 + (y - y0) * t - bend * math.sin(math.pi * t))
            self.frames.append(self.grab())

    def hold(self, seconds: float) -> None:
        self.frames += [self.grab()] * round(seconds * FPS)

    def fade_to(self, image, seconds: float) -> None:
        last, steps = self.frames[-1], round(seconds * FPS)
        self.frames += [self.Image.blend(last, image, smooth(i / steps)) for i in range(1, steps + 1)]

    def save(self, path: Path) -> None:
        out = []
        for f in self.frames:
            rgba = f.convert("RGBA")
            rgba.putalpha(self.mask)
            rgba.alpha_composite(self.hairline)
            out.append(rgba)
        # Equal neighbours become one longer frame, which keeps holds sharp and small.
        kept, times = [], []
        for i, f in enumerate(out):
            ms = round((i + 1) * 1000 / FPS) - round(i * 1000 / FPS)
            if kept and self.frames[i] is self.frames[i - 1]:
                times[-1] += ms
            else:
                kept.append(f)
                times.append(ms)
        kept[0].save(path, save_all=True, append_images=kept[1:], duration=times, loop=0,
                     quality=80, method=6, kmin=0, kmax=0, allow_mixed=False)


def build_demo() -> None:
    """greedy strands a rider -> flow serves both -> the normal scenario's routes appear."""
    from playwright.sync_api import sync_playwright

    server, url = start_app()
    try:
        with sync_playwright() as pw:
            browser = pw.chromium.launch()
            page = browser.new_page(viewport=dict(width=SIDEBAR + VIEW_W, height=VIEW_H + 80), device_scale_factor=2)
            page.goto(url)
            page.wait_for_selector(".strip .stat", timeout=60_000)
            # Fit the window to strip + map, so the map's OpenStreetMap credit stays in frame.
            top = page.locator(".strip").bounding_box()["y"]
            page.set_viewport_size(dict(width=SIDEBAR + VIEW_W, height=round(top) + VIEW_H))
            page.add_style_tag(content=QUIET_MAP)
            page.evaluate(CURSOR)

            def settle():
                page.wait_for_load_state("networkidle")
                page.wait_for_timeout(1200)

            def choose(scenario):
                with page.expect_response(lambda r: r.url.endswith(f"/scenarios/{scenario}")):
                    page.select_option("#scenario", scenario)
                settle()

            def run(algorithm):
                page.get_by_role("button", name=algorithm, exact=True).click()
                with page.expect_response(lambda r: "/graph/stats" in r.url, timeout=120_000):
                    page.get_by_role("button", name="Run match").click()
                page.wait_for_function("document.querySelector('button.run').textContent === 'Run match'")
                # Reopening the map tab redraws people above the new routes.
                page.get_by_role("tab", name="Compare", exact=True).click()
                page.get_by_role("tab", name="Map", exact=True).click()
                page.mouse.move(5, 5)
                settle()

            off = (SIDEBAR - 40.0, 430.0)                 # where the control panel is, out of frame

            choose("greedy_trap")
            run("Greedy")
            c = Clip(page)
            c.title = "Greedy, 2 riders"
            c.cursor(*off)
            first = c.grab()
            c.frames.append(first)
            c.hold(0.5)
            red = page.locator('.leaflet-overlay-pane path[fill="#c8202f"]').bounding_box()   # the stranded rider
            x, y = red["x"] + red["width"] / 2, red["y"] + red["height"] / 2
            c.move(x + 1, y + 1, 1.0)
            c.hold(1.4)
            c.move(*off, 0.7)

            run("Flow")
            c.title = "Min-cost flow, 2 riders"
            c.cursor(*off)
            c.fade_to(c.grab(), 0.4)
            c.hold(0.3)
            c.move(x + 1, y + 1, 0.9)
            c.hold(1.3)
            c.move(*off, 0.7)

            choose("normal")
            c.title = "Min-cost flow, 60 riders"
            c.cursor(*off)
            before = c.grab()
            c.fade_to(before, 0.45)
            c.hold(0.35)
            run("Flow")
            c.cursor(*off)
            # Reveal the finished routes one after another (the app itself draws them all at once).
            count = page.evaluate("""() => { const p = [...document.querySelectorAll('.leaflet-overlay-pane path')]
                .filter(e => e.getAttribute('fill') === 'none'); window.__routes = p; return p.length; }""")
            steps = round(1.5 * FPS)
            for i in range(1, steps + 1):
                page.evaluate("""([t, n]) => window.__routes.forEach((e, i) => {
                    const s = i / n * .65; e.style.opacity = Math.min(1, Math.max(0, (t - s) / .35)); })""", [i / steps, count])
                f = c.grab()
                c.frames.append(c.Image.blend(before, f, min(1, i / 8)) if i < 8 else f)
            c.hold(2.0)
            c.fade_to(first, 0.45)
            browser.close()
    finally:
        server.terminate()
        server.wait()
    OUT.mkdir(parents=True, exist_ok=True)
    c.save(OUT / "demo.webp")
    size = (OUT / "demo.webp").stat().st_size / 1e6
    print(f"demo.webp        {size:.2f} MB, {len(c.frames) / FPS:.1f} s at {FPS} fps, {c.size[0]}x{c.size[1]}")


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    only = ap.add_mutually_exclusive_group()
    only.add_argument("--svg-only", action="store_true")
    only.add_argument("--demo-only", action="store_true")
    args = ap.parse_args()
    if not args.demo_only:
        build_svgs()
    if not args.svg_only:
        build_demo()


if __name__ == "__main__":
    main()

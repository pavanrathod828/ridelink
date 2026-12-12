"""Regenerate the README's animated assets in docs/readme/ from the repo's real data.

    python scripts/build_readme_assets.py              # everything (runs pytest to count tests)
    python scripts/build_readme_assets.py --svg-only   # skip the GIFs (they need the demo video)
    python scripts/build_readme_assets.py --no-gif --no-tests

Writes
  hero-dark.svg, hero-light.svg   animated map of data/roads.json; cars drive real routes of the
                                  `tiny` scenario (the app's own pipeline) to the campus star
  pipeline.svg                    the four pipeline stages lighting up in sequence
  results.svg                     bars from results/metrics.csv (grow on load)
  detour.svg                      "how detour works"
  greedy-vs-flow.gif, road-closure.gif, add-yourself.gif   cut from deliverables/demo_backup.mp4
and rewrites two generated blocks in README.md: the "tests passing" badge and the key-numbers
table (from results/summary.md).

Every SVG: system fonts, no scripts, no external URLs, a <title>, and motion that switches off
under prefers-reduced-motion. SMIL (<animate>) is used because GitHub strips JS and page CSS but
serves SVG files as images, where SMIL runs.
"""

from __future__ import annotations

import argparse
import csv
import json
import math
import random
import re
import subprocess
import sys
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))
OUT = ROOT / "docs" / "readme"
README = ROOT / "README.md"
FONT = "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif"
MONO = "ui-monospace, SFMono-Regular, Menlo, Consolas, monospace"

# App palette (frontend/src/styles.css) plus lighter twins for dark backgrounds.
LIGHT = dict(bg="#f3f6f4", road="#aebdb4", road2="#a9b9b0", ink="#18231f", muted="#5a6762",
             sign="#0e5c3a", gold="#f2c14e", rider="#e8871e", unmatched="#c8202f",
             cars=["#1f5fbf", "#0e8a5a", "#7a42c9"], panel="#ffffff", line="#d9e0dc")
DARK = dict(bg="#0d1713", road="#3a5246", road2="#35493e", ink="#eaf2ee", muted="#9bb0a5",
            sign="#2fbf82", gold="#f2c14e", rider="#f59a3a", unmatched="#ff5c6b",
            cars=["#5b9cf0", "#3ed598", "#a98af0"], panel="#14231c", line="#2a3d33")


def fmt(x: float) -> str:
    return f"{x:.1f}".rstrip("0").rstrip(".")


# ---------------------------------------------------------------- hero banner -------------------

W, H = 1200, 360
LOOP = 10.0  # seconds


def hero_geometry():
    """Project roads.json, the tiny scenario's real routes and its riders into banner pixels."""
    from app.models import Scenario
    from app.pipeline import run_pipeline

    roads = json.loads((ROOT / "data" / "roads.json").read_text())
    nodes = {n["id"]: (n["lat"], n["lon"]) for n in roads["nodes"]}
    clat, clon = roads["center"]
    # Stylized projection: campus at x=730; the east-west scale is 1.5x the north-south one so the
    # 7 km tall scenario fits the banner's height without squashing the street grid too far.
    ky = 41.0                       # px per km north-south
    kx = ky * 1.5
    km_lat, km_lon = 111.2, 111.2 * math.cos(math.radians(clat))
    cx, cy = 735.0, 172.0

    def proj(lat, lon):
        return cx + (lon - clon) * km_lon * kx, cy - (lat - clat) * km_lat * ky

    scen = Scenario(**json.loads((ROOT / "data" / "scenarios" / "tiny.json").read_text()))
    res = run_pipeline(scen, "flow")
    campus = proj(*scen.destination)

    routes = []
    for r in res.routes:
        pts = [proj(*p) for p in r.polyline]
        pts = [p for i, p in enumerate(pts) if i == 0 or p != pts[i - 1]]
        cum = [0.0]
        for a, b in zip(pts, pts[1:]):
            cum.append(cum[-1] + math.dist(a, b))
        stops = []
        riders = {q.id: q for q in scen.riders}
        for rid in r.riderOrder:
            px = proj(*riders[rid].pickup)
            i = min(range(len(pts)), key=lambda k: math.dist(pts[k], px))
            stops.append((rid, cum[i] / cum[-1]))
        routes.append(dict(driver=r.driverId, pts=pts, length=cum[-1], stops=stops))

    unmatched = {u.riderId for u in res.unmatched}
    riders = [dict(id=q.id, xy=proj(*q.pickup), matched=q.id not in unmatched) for q in scen.riders]

    # ~400 real edges, taken as connected street runs (straightest-continuation walks) so the
    # banner reads as streets, not dashes. Seeded, so the file is stable.
    P = {nid: proj(*ll) for nid, ll in nodes.items()}
    adj: dict = {}
    for e in roads["edges"]:
        adj.setdefault(e["u"], set()).add(e["v"])
        adj.setdefault(e["v"], set()).add(e["u"])
    inview = [n for n, (x, y) in P.items() if 380 <= x <= 1080 and 0 <= y <= H]
    rng = random.Random(427)
    used, edges = set(), []
    for _ in range(4000):
        if len(edges) >= 400:
            break
        prev, cur = None, rng.choice(inview)
        for _step in range(rng.randint(6, 14)):
            cands = [n for n in adj[cur] if n != prev and tuple(sorted((cur, n))) not in used]
            if not cands:
                break
            if prev is None:
                nxt = rng.choice(cands)
            else:
                v0 = (P[cur][0] - P[prev][0], P[cur][1] - P[prev][1])
                def turn(n):
                    v1 = (P[n][0] - P[cur][0], P[n][1] - P[cur][1])
                    n0, n1 = math.hypot(*v0) or 1, math.hypot(*v1) or 1
                    return -(v0[0] * v1[0] + v0[1] * v1[1]) / (n0 * n1)
                nxt = min(cands, key=turn)
            used.add(tuple(sorted((cur, nxt))))
            edges.append((P[cur], P[nxt], True))
            prev, cur = cur, nxt
    return dict(routes=routes, riders=riders, campus=campus, edges=edges[:430])


def star_points(r_out=15, r_in=6.5):
    pts = []
    for i in range(10):
        r = r_out if i % 2 == 0 else r_in
        a = -math.pi / 2 + i * math.pi / 5
        pts.append(f"{fmt(r * math.cos(a))},{fmt(r * math.sin(a))}")
    return " ".join(pts)


def typed(lines, x, y0, size, weight, fill, t0, per, dy, cls="typed"):
    """Letter-by-letter reveal; every letter's <animate> shares the loop clock so it loops cleanly."""
    out, t = [], t0
    for li, line in enumerate(lines):
        spans = []
        for ch in line:
            k0 = t / LOOP
            k1 = min(k0 + 0.004, 0.99)
            spans.append(
                f'<tspan opacity="0">{"&#160;" if ch == " " else escape(ch)}'
                f'<animate attributeName="opacity" values="0;0;1;1;0" '
                f'keyTimes="0;{k0:.4f};{k1:.4f};0.93;1" dur="{LOOP}s" repeatCount="indefinite"/></tspan>')
            t += per
        out.append(f'<text class="{cls}" x="{x}" y="{y0 + li * dy}" font-size="{size}" '
                   f'font-weight="{weight}" fill="{fill}" xml:space="preserve">{"".join(spans)}</text>')
    return "\n".join(out), t


def hero(pal: dict, name: str) -> str:
    g = hero_geometry()
    cars = pal["cars"]
    parts = []
    parts.append(f'<rect width="{W}" height="{H}" fill="{pal["bg"]}"/>')
    # real roads
    roads = []
    for a, b, named in g["edges"]:
        roads.append(f'M{fmt(a[0])} {fmt(a[1])}L{fmt(b[0])} {fmt(b[1])}')
    parts.append(f'<path d="{"".join(roads)}" stroke="{pal["road"]}" stroke-width="2.2" '
                 f'stroke-linecap="round" fill="none"/>')

    # --- motion (hidden under prefers-reduced-motion; a still frame replaces it)
    live, still = [], []
    cx, cy = g["campus"]
    t_start = [0.9, 1.5, 2.1]
    speed = 4.4 / max(r["length"] for r in g["routes"])        # longest route takes 4.4 s
    pass_time = {}
    for i, r in enumerate(g["routes"]):
        col = cars[i % len(cars)]
        d = "M" + "L".join(f"{fmt(x)} {fmt(y)}" for x, y in r["pts"])
        ts = t_start[i % 3]
        te = ts + r["length"] * speed
        k_s, k_e = ts / LOOP, te / LOOP
        k_out = min(k_e + 0.035, 0.97)
        still.append(f'<path d="{d}" stroke="{col}" stroke-width="3.2" fill="none" stroke-linecap="round" '
                     f'stroke-linejoin="round" opacity=".85"/>')
        live.append(f'<path d="{d}" stroke="{col}" stroke-width="1.4" fill="none" opacity=".25"/>')
        live.append(
            f'<path d="{d}" pathLength="1000" stroke="{col}" stroke-width="3.2" fill="none" '
            f'stroke-linecap="round" stroke-linejoin="round" stroke-dasharray="1000" stroke-dashoffset="1000">'
            f'<animate attributeName="stroke-dashoffset" values="1000;1000;0;0;0" '
            f'keyTimes="0;{k_s:.4f};{k_e:.4f};{k_out:.4f};1" dur="{LOOP}s" repeatCount="indefinite"/>'
            f'<animate attributeName="opacity" values="1;1;1;0;0;1" '
            f'keyTimes="0;{k_s:.4f};{k_e:.4f};{min(k_out + 0.03, 0.98):.4f};0.985;1" '
            f'dur="{LOOP}s" repeatCount="indefinite"/></path>')
        live.append(
            f'<g opacity="0"><circle r="11" fill="{col}" opacity=".22"/>'
            f'<circle r="6.2" fill="{col}" stroke="{pal["bg"]}" stroke-width="2"/>'
            f'<animateMotion path="{d}" dur="{LOOP}s" repeatCount="indefinite" calcMode="linear" '
            f'keyPoints="0;0;1;1" keyTimes="0;{k_s:.4f};{k_e:.4f};1"/>'
            f'<animate attributeName="opacity" values="0;0;1;1;0;0" '
            f'keyTimes="0;{k_s:.4f};{min(k_s + 0.01, 0.99):.4f};{k_e:.4f};{k_out:.4f};1" '
            f'dur="{LOOP}s" repeatCount="indefinite"/></g>')
        for rid, f in r["stops"]:
            pass_time[rid] = ts + f * (te - ts)
        # driver home marker
        hx, hy = r["pts"][0]
        still.append(f'<circle cx="{fmt(hx)}" cy="{fmt(hy)}" r="5" fill="{col}" stroke="{pal["bg"]}" stroke-width="2"/>')
        live.append(f'<circle cx="{fmt(hx)}" cy="{fmt(hy)}" r="5" fill="{col}" stroke="{pal["bg"]}" stroke-width="2"/>')

    for q in g["riders"]:
        x, y = q["xy"]
        col = pal["rider"] if q["matched"] else pal["unmatched"]
        still.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="6" fill="{col}" stroke="{pal["bg"]}" stroke-width="2"/>')
        pulse = (f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="6" fill="none" stroke="{col}" stroke-width="2">'
                 f'<animate attributeName="r" values="6;17;6" dur="1.6s" repeatCount="indefinite"/>'
                 f'<animate attributeName="opacity" values=".9;0;.9" dur="1.6s" repeatCount="indefinite"/></circle>'
                 f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="6" fill="{col}" stroke="{pal["bg"]}" stroke-width="2"/>')
        if q["matched"]:
            kp = pass_time[q["id"]] / LOOP
            live.append(
                f'<g>{pulse}<animate attributeName="opacity" values="1;1;0;0;1" '
                f'keyTimes="0;{kp:.4f};{min(kp + 0.04, 0.95):.4f};0.95;1" dur="{LOOP}s" repeatCount="indefinite"/></g>')
        else:
            live.append(f'<g>{pulse}</g>')

    star = (f'<g transform="translate({fmt(cx)} {fmt(cy)})"><polygon points="{star_points()}" fill="{pal["gold"]}" '
            f'stroke="{pal["bg"]}" stroke-width="1.5" stroke-linejoin="round">'
            f'<animateTransform attributeName="transform" type="scale" values="1;1.22;1" dur="2.2s" '
            f'repeatCount="indefinite"/></polygon></g>')
    star_still = (f'<g transform="translate({fmt(cx)} {fmt(cy)})"><polygon points="{star_points()}" '
                  f'fill="{pal["gold"]}" stroke="{pal["bg"]}" stroke-width="1.5" stroke-linejoin="round"/></g>')
    parts.append(f'<g class="still">{"".join(still)}{star_still}</g>')
    parts.append(f'<g class="live">{"".join(live)}{star}</g>')

    # --- scrim + title
    parts.append(
        f'<defs><linearGradient id="scrim" x1="0" x2="1"><stop offset="0" stop-color="{pal["bg"]}" stop-opacity="1"/>'
        f'<stop offset=".62" stop-color="{pal["bg"]}" stop-opacity=".94"/>'
        f'<stop offset="1" stop-color="{pal["bg"]}" stop-opacity="0"/></linearGradient></defs>'
        f'<rect width="520" height="{H}" fill="url(#scrim)"/>')
    parts.append(f'<g font-family="{FONT}">'
                 f'<text x="52" y="104" font-size="14" font-weight="700" letter-spacing="2" fill="{pal["sign"]}">'
                 f'CECS 427  ·  CSULB</text>'
                 f'<text x="50" y="176" font-size="76" font-weight="800" letter-spacing="-2" fill="{pal["ink"]}">RideLink'
                 f'<animate attributeName="opacity" values="0;0;1;1;0" keyTimes="0;0.005;0.06;0.93;1" '
                 f'dur="{LOOP}s" repeatCount="indefinite"/></text>')
    sub_lines = ["Matching CSULB commuters", "on a real road network"]
    t_html, _ = typed(sub_lines, 52, 218, 24, 500, pal["muted"], 0.9, 0.065, 32)
    parts.append(t_html)
    parts.append(f'<g class="still-text"><text x="52" y="218" font-size="24" font-weight="500" fill="{pal["muted"]}">{sub_lines[0]}</text>'
                 f'<text x="52" y="250" font-size="24" font-weight="500" fill="{pal["muted"]}">{sub_lines[1]}</text></g></g>')

    title = "RideLink: matching CSULB commuters on a real road network"
    desc = ("Animated map of the road network around CSULB. Three cars drive the shortest routes from their "
            "homes to the campus star, picking up riders on the way.")
    return svg_doc(W, H, title, desc, "\n".join(parts), extra_css=(
        ".still,.still-text{display:none}"
        "@media (prefers-reduced-motion: reduce){.live,.typed{display:none}.still,.still-text{display:inline}}"))


def svg_doc(w, h, title, desc, body, extra_css="", dark_css=False) -> str:
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
            f'role="img" aria-labelledby="t d" font-family="{FONT}">\n<title id="t">{escape(title)}</title>\n'
            f'<desc id="d">{escape(desc)}</desc>\n<style>{extra_css}</style>\n{body}\n</svg>\n')


# ------------------------------------------------------------- themed (auto light/dark) ----------

THEME_CSS = (
    ":root{--bg:#ffffff;--ink:#18231f;--muted:#5a6762;--line:#d9e0dc;--panel:#f3f6f4;--sign:#0e5c3a;"
    "--sign-soft:#d7eadf;--gold:#f2c14e;--rider:#e8871e;--driver:#1f5fbf;--greedy:#d08a1f;--flow:#0e8a5a;"
    "--stable:#1f5fbf;--hot:#e8871e}"
    "@media (prefers-color-scheme: dark){:root{--bg:#0d1117;--ink:#eaf2ee;--muted:#9bb0a5;--line:#2a3d33;"
    "--panel:#14231c;--sign:#2fbf82;--sign-soft:#16382a;--gold:#f2c14e;--rider:#f59a3a;--driver:#5b9cf0;"
    "--greedy:#e0a03a;--flow:#3ed598;--stable:#5b9cf0;--hot:#f59a3a}}"
    ".still{display:none}"
    "@media (prefers-reduced-motion: reduce){.live{display:none}.still{display:inline}}")


# ------------------------------------------------------------------- pipeline animation --------

def pipeline() -> str:
    cyc = 9.0
    stages = [("1", "Dijkstra", "|D| + |R| + 1 runs", "travel times t(a, b)"),
              ("2", "Build B", "detour + arrival checks", "compatibility graph B"),
              ("3", "Match", "greedy · flow · stable", "driver → riders"),
              ("4", "Route repair", "pickup order, fix breaks", "feasible routes + final match")]
    bw, bh, gap, x0, y0 = 232, 96, 44, 36, 56
    body = [f'<rect width="1200" height="200" fill="none"/>']
    live, still = [], []
    xs = [x0 + i * (bw + gap) for i in range(4)]
    for i, (n, name, sub, out) in enumerate(stages):
        x = xs[i]
        a = i * 2.0 / cyc
        b = a + 1.7 / cyc
        live.append(box_live(x, y0, bw, bh, n, name, sub, a, b, cyc))
        still.append(box_still(x, y0, bw, bh, n, name, sub))
        out_t = (f'<text x="{x + bw / 2}" y="{y0 + bh + 34}" text-anchor="middle" font-size="14" '
                 f'font-weight="600" fill="var(--ink)">{escape(out)}</text>')
        body.append(out_t)
        if i < 3:
            ax = x + bw + 6
            ay = y0 + bh / 2
            ex = xs[i + 1] - 6
            arrow = (f'<line x1="{ax}" y1="{ay}" x2="{ex - 8}" y2="{ay}" stroke="var(--muted)" stroke-width="2.5"/>'
                     f'<polygon points="{ex},{ay} {ex - 11},{ay - 6} {ex - 11},{ay + 6}" fill="var(--muted)"/>')
            body.append(arrow)
            ka = (b - 0.01)
            kb = ka + 0.07
            live.append(
                f'<circle r="7" cy="0" cx="0" fill="var(--gold)" stroke="var(--sign)" stroke-width="1.5" opacity="0">'
                f'<animateMotion path="M{ax} {ay} L{ex - 6} {ay}" dur="{cyc}s" repeatCount="indefinite" calcMode="linear" '
                f'keyPoints="0;0;1;1" keyTimes="0;{ka:.4f};{kb:.4f};1"/>'
                f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="0;{ka:.4f};{ka + 0.005:.4f};{kb - 0.005:.4f};{kb:.4f};1" '
                f'dur="{cyc}s" repeatCount="indefinite"/></circle>')
    body.append(f'<g class="still">{"".join(still)}</g><g class="live">{"".join(live)}</g>')
    return svg_doc(1200, 200, "RideLink pipeline: Dijkstra, build B, match, route repair",
                   "Four stages light up in order with a pulse travelling between them; each prints what it produces.",
                   "\n".join(body), THEME_CSS)


def box_live(x, y0, bw, bh, n, name, sub, a, b, cyc):
    """Base box + a green overlay whose opacity animates (SMIL can't animate var() colours)."""
    a = max(a, 0.0005)
    kt = f"0;{a:.4f};{a + 0.02:.4f};{b:.4f};{min(b + 0.03, 0.99):.4f};1"
    base = box_still(x, y0, bw, bh, n, name, sub).replace("var(--sign-soft)", "var(--panel)")
    lit = (f'<g opacity="0"><rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="14" fill="var(--sign)"/>'
           f'<text x="{x + 20}" y="{y0 + 30}" font-size="12.5" font-weight="700" letter-spacing="1" fill="#d9f5e6">STAGE {n}</text>'
           f'<text x="{x + 20}" y="{y0 + 60}" font-size="25" font-weight="800" fill="#ffffff">{escape(name)}</text>'
           f'<text x="{x + 20}" y="{y0 + 82}" font-size="13" fill="#d9f5e6">{escape(sub)}</text>'
           f'<animate attributeName="opacity" values="0;0;1;1;0;0" keyTimes="{kt}" dur="{cyc}s" repeatCount="indefinite"/></g>')
    return base + lit


def box_still(x, y0, bw, bh, n, name, sub):
    return (f'<rect x="{x}" y="{y0}" width="{bw}" height="{bh}" rx="14" fill="var(--sign-soft)" stroke="var(--sign)" stroke-width="2"/>'
            f'<text x="{x + 20}" y="{y0 + 30}" font-size="12.5" font-weight="700" letter-spacing="1" fill="var(--sign)">STAGE {n}</text>'
            f'<text x="{x + 20}" y="{y0 + 60}" font-size="25" font-weight="800" fill="var(--ink)">{escape(name)}</text>'
            f'<text x="{x + 20}" y="{y0 + 82}" font-size="13" fill="var(--muted)">{escape(sub)}</text>')


# ------------------------------------------------------------------------ results chart --------

def load_metrics():
    rows = list(csv.DictReader((ROOT / "results" / "metrics.csv").open()))
    pick = {}
    for r in rows:
        if r["condition"] == "default" and r["scenario"] in ("scarce", "normal"):
            pick[(r["scenario"], r["algorithm"])] = r
    return pick


def results_chart() -> str:
    m = load_metrics()
    algos = [("greedy", "Greedy"), ("flow", "Min-cost flow"), ("stable", "Stable")]
    scen = ["scarce", "normal"]
    panels = [("Riders matched", "riders_matched", 60, [0, 20, 40, 60], "{:.0f}", ""),
              ("Total detour (min)", "total_detour_min", 120, [0, 40, 80, 120], "{:.1f}", "")]
    Wc, Hc = 1200, 440
    body = []
    live, still = [], []
    pw, ph, top = 520, 270, 110
    bw, bgap, ggap = 54, 10, 70
    gw = 3 * bw + 2 * bgap
    for pi, (ptitle, key, vmax, ticks, vf, _) in enumerate(panels):
        px = 60 + pi * 580
        body.append(f'<text x="{px}" y="{top - 28}" font-size="20" font-weight="800" fill="var(--ink)">{ptitle}</text>')
        for tv in ticks:
            y = top + ph - tv / vmax * ph
            body.append(f'<line x1="{px}" x2="{px + pw}" y1="{y:.1f}" y2="{y:.1f}" stroke="var(--line)" stroke-width="1"/>'
                        f'<text x="{px - 10}" y="{y + 4:.1f}" text-anchor="end" font-size="12" fill="var(--muted)">{tv}</text>')
        total_w = 2 * gw + ggap
        gx0 = px + (pw - total_w) / 2
        for si, s in enumerate(scen):
            gx = gx0 + si * (gw + ggap)
            body.append(f'<text x="{gx + gw / 2}" y="{top + ph + 28}" text-anchor="middle" font-size="15" font-weight="700" fill="var(--ink)">{s}</text>')
            for ai, (a, _) in enumerate(algos):
                v = float(m[(s, a)][key])
                h = v / vmax * ph
                x = gx + ai * (bw + bgap)
                y = top + ph - h
                delay = 0.15 * (pi * 6 + si * 3 + ai)
                lbl = vf.format(v)
                still.append(f'<rect x="{x:.1f}" y="{y:.1f}" width="{bw}" height="{h:.1f}" rx="4" fill="var(--{a})"/>'
                             f'<text x="{x + bw / 2:.1f}" y="{y - 8:.1f}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--ink)">{lbl}</text>')
                live.append(
                    f'<rect x="{x:.1f}" y="{top + ph}" width="{bw}" height="0" rx="4" fill="var(--{a})">'
                    f'<animate attributeName="y" from="{top + ph}" to="{y:.1f}" dur="0.9s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/>'
                    f'<animate attributeName="height" from="0" to="{h:.1f}" dur="0.9s" begin="{delay:.2f}s" fill="freeze" calcMode="spline" keySplines=".2 .8 .2 1" keyTimes="0;1"/></rect>'
                    f'<text x="{x + bw / 2:.1f}" y="{y - 8:.1f}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--ink)" opacity="0">{lbl}'
                    f'<animate attributeName="opacity" from="0" to="1" dur="0.3s" begin="{delay + 0.7:.2f}s" fill="freeze"/></text>')
    # legend
    lx = 60
    for a, name in algos:
        body.append(f'<rect x="{lx}" y="{Hc - 38}" width="14" height="14" rx="3" fill="var(--{a})"/>'
                    f'<text x="{lx + 22}" y="{Hc - 26}" font-size="14" fill="var(--ink)">{name}</text>')
        lx += 160
    body.append(f'<text x="{Wc - 60}" y="{Hc - 26}" text-anchor="end" font-size="12" fill="var(--muted)">'
                f'source: results/metrics.csv · 10-minute detour limit</text>')
    body.append(f'<g class="still">{"".join(still)}</g><g class="live">{"".join(live)}</g>')
    return svg_doc(Wc, Hc, "Results: riders matched and total detour for greedy, flow and stable",
                   "Grouped bars for the scarce and normal scenarios, drawn from results/metrics.csv.",
                   "\n".join(body), THEME_CSS)


# --------------------------------------------------------------------------- detour svg ---------

def detour_svg() -> str:
    cyc = 8.0
    D, A, R, B, C = (70, 230), (250, 200), (330, 70), (440, 200), (640, 230)
    base = f"M{D[0]} {D[1]}L{A[0]} {A[1]}L{B[0]} {B[1]}L{C[0]} {C[1]}"
    leg1 = f"M{A[0]} {A[1]}L{R[0]} {R[1]}"
    leg2 = f"M{R[0]} {R[1]}L{B[0]} {B[1]}"

    def draw(path, a, b, color, width, dash=None):
        ka, kb = a / cyc, b / cyc
        return (f'<path d="{path}" pathLength="100" fill="none" stroke="{color}" stroke-width="{width}" stroke-linecap="round" '
                f'stroke-dasharray="100" stroke-dashoffset="100"><animate attributeName="stroke-dashoffset" '
                f'values="100;100;0;0;0" keyTimes="0;{ka:.3f};{kb:.3f};0.93;1" dur="{cyc}s" repeatCount="indefinite"/>'
                f'<animate attributeName="opacity" values="1;1;1;0;0" keyTimes="0;{ka:.3f};0.93;0.99;1" dur="{cyc}s" repeatCount="indefinite"/></path>')

    def fade(inner, a):
        return (f'<g opacity="0">{inner}<animate attributeName="opacity" values="0;0;1;1;0;0" '
                f'keyTimes="0;{a / cyc:.3f};{(a + .4) / cyc:.3f};0.93;0.99;1" dur="{cyc}s" repeatCount="indefinite"/></g>')

    live = [
        draw(base, 0.3, 1.8, "var(--driver)", 5),
        draw(leg1, 2.6, 3.6, "var(--hot)", 4.5),
        draw(leg2, 3.6, 4.6, "var(--hot)", 4.5),
        fade(f'<text x="{(A[0] + R[0]) / 2 - 14}" y="{(A[1] + R[1]) / 2 + 4}" text-anchor="end" font-size="15" font-weight="700" fill="var(--hot)">t(d, r)</text>'
             f'<text x="{(R[0] + B[0]) / 2 + 14}" y="{(R[1] + B[1]) / 2 + 4}" font-size="15" font-weight="700" fill="var(--hot)">t(r, C)</text>', 4.3),
        fade(f'<text x="{(A[0] + B[0]) / 2}" y="{A[1] + 36}" text-anchor="middle" font-size="15" font-weight="700" fill="var(--driver)">t(d, C): the driver\'s own trip</text>', 1.8),
        fade(f'<text x="360" y="296" text-anchor="middle" font-size="17" font-weight="800" fill="var(--ink)">detour = t(d, r) + t(r, C) − t(d, C)</text>', 5.2),
    ]
    still = [
        f'<path d="{base}" fill="none" stroke="var(--driver)" stroke-width="5" stroke-linecap="round"/>',
        f'<path d="{leg1}{leg2.replace("M", "L", 1) if False else ""}" fill="none" stroke="var(--hot)" stroke-width="4.5" stroke-linecap="round"/>',
        f'<path d="{leg2}" fill="none" stroke="var(--hot)" stroke-width="4.5" stroke-linecap="round"/>',
        f'<text x="{(A[0] + R[0]) / 2 - 14}" y="{(A[1] + R[1]) / 2 + 4}" text-anchor="end" font-size="15" font-weight="700" fill="var(--hot)">t(d, r)</text>',
        f'<text x="{(R[0] + B[0]) / 2 + 14}" y="{(R[1] + B[1]) / 2 + 4}" font-size="15" font-weight="700" fill="var(--hot)">t(r, C)</text>',
        f'<text x="360" y="296" text-anchor="middle" font-size="17" font-weight="800" fill="var(--ink)">detour = t(d, r) + t(r, C) − t(d, C)</text>',
    ]
    body = [
        f'<circle cx="{D[0]}" cy="{D[1]}" r="9" fill="var(--driver)"/><text x="{D[0]}" y="{D[1] + 28}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--ink)">driver d</text>',
        f'<g transform="translate({C[0]} {C[1]})"><polygon points="{star_points(17, 7.5)}" fill="var(--gold)" stroke="var(--ink)" stroke-width="1"/></g>'
        f'<text x="{C[0]}" y="{C[1] + 34}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--ink)">campus C</text>',
        f'<circle cx="{R[0]}" cy="{R[1]}" r="8" fill="var(--rider)"><animate attributeName="r" values="8;11;8" dur="1.4s" repeatCount="indefinite"/></circle>'
        f'<text x="{R[0]}" y="{R[1] - 18}" text-anchor="middle" font-size="14" font-weight="700" fill="var(--ink)">rider r (off the path)</text>',
        f'<g class="still">{"".join(still)}</g><g class="live">{"".join(live)}</g>',
    ]
    return svg_doc(720, 320, "How detour works",
                   "A driver's own route to campus, a rider off that route, and the extra segment drawing itself.",
                   "\n".join(body), THEME_CSS)


# ------------------------------------------------------------------------------- GIFs -----------

GIFS = [("greedy-vs-flow.gif", 23.0, 10.0), ("road-closure.gif", 96.0, 10.0), ("add-yourself.gif", 156.0, 10.0)]


def ffmpeg_exe() -> str:
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def make_gif(name: str, start: float, dur: float, fps: int = 12, colors: int = 96) -> None:
    src = ROOT / "deliverables" / "demo_backup.mp4"
    dst = OUT / name
    vf = (f"fps={fps},scale=900:-1:flags=lanczos,split[a][b];[a]palettegen=max_colors={colors}:stats_mode=diff[p];"
          f"[b][p]paletteuse=dither=bayer:bayer_scale=5:diff_mode=rectangle")
    subprocess.run([ffmpeg_exe(), "-v", "error", "-y", "-ss", str(start), "-t", str(dur), "-i", str(src),
                    "-vf", vf, "-loop", "0", str(dst)], check=True)
    size = dst.stat().st_size
    while size > 3.9e6 and colors > 32:      # keep each GIF under 4 MB
        colors -= 16
        return make_gif(name, start, dur, fps, colors)
    print(f"  {name}: {size / 1e6:.2f} MB")


# ------------------------------------------------------------------ README generated blocks -----

def count_tests() -> int:
    py = ROOT / ".venv" / "bin" / "python"
    py = py if py.exists() else Path(sys.executable)
    out = subprocess.run([str(py), "-m", "pytest", "-q", "-p", "no:cacheprovider"], cwd=ROOT,
                         capture_output=True, text=True)
    m = re.search(r"(\d+) passed", out.stdout)
    if out.returncode != 0 or not m:
        raise SystemExit(f"pytest did not pass; not writing a test badge:\n{out.stdout[-800:]}")
    return int(m.group(1))


def results_table() -> str:
    text = (ROOT / "results" / "summary.md").read_text()
    sec = text.split("## All scenarios")[1].split("\n## ")[0]
    rows = [[c.strip() for c in ln.strip("|").split("|")] for ln in sec.splitlines() if ln.startswith("|")]
    head, data = rows[0], rows[2:]
    ix = {h: i for i, h in enumerate(head)}
    names = {"greedy": "Greedy", "flow": "Min-cost flow", "stable": "Stable"}
    out = ["| Scenario | Algorithm | Riders matched | Total detour | Blocking pairs (reduced B) | Blocking pairs (whole-trip) | Repair rounds / pairs removed |",
           "|---|---|---|---|---|---|---|"]
    for sc in ("normal", "scarce", "greedy_trap"):
        for r in data:
            if r[ix["scenario"]] == sc:
                out.append(f"| `{sc}` | {names[r[ix['algorithm']]]} | {r[ix['riders matched']]} | "
                           f"{r[ix['total detour (min)']]} min | {r[ix['blocking pairs (reduced B)']]} | "
                           f"{r[ix['blocking pairs (whole-trip rule)']]} | {r[ix['repair rounds / edges removed']]} |")
    return "\n".join(out)


def replace_block(text: str, start: str, end: str, new: str) -> str:
    pat = re.compile(re.escape(start) + r".*?" + re.escape(end), re.S)
    if not pat.search(text):
        raise SystemExit(f"README.md is missing the markers {start} ... {end}")
    return pat.sub(lambda _m: f"{start}\n{new}\n{end}", text, count=1)


def update_readme(n_tests: int | None) -> None:
    text = README.read_text()
    if n_tests is not None:
        badge = (f"[![tests: {n_tests} passing](https://img.shields.io/badge/tests-{n_tests}%20passing-2ea44f"
                 f"?logo=pytest&logoColor=white)](#testing)")
        text = re.sub(r"<!-- tests-badge:start -->.*?<!-- tests-badge:end -->",
                      lambda _m: f"<!-- tests-badge:start -->{badge}<!-- tests-badge:end -->", text, count=1, flags=re.S)
    text = replace_block(text, "<!-- results:start -->", "<!-- results:end -->", results_table())
    README.write_text(text)


# --------------------------------------------------------------------------------- main --------

def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--no-gif", "--svg-only", dest="no_gif", action="store_true")
    ap.add_argument("--no-tests", action="store_true", help="don't run pytest (keeps the current badge)")
    args = ap.parse_args()
    OUT.mkdir(parents=True, exist_ok=True)
    files = {"hero-dark.svg": hero(DARK, "dark"), "hero-light.svg": hero(LIGHT, "light"),
             "pipeline.svg": pipeline(), "results.svg": results_chart(), "detour.svg": detour_svg()}
    for name, svg in files.items():
        (OUT / name).write_text(svg, encoding="utf-8")
        print(f"  {name}: {len(svg.encode()) / 1e3:.0f} KB")
    if not args.no_gif:
        for g in GIFS:
            make_gif(*g)
    n = None if args.no_tests else count_tests()
    update_readme(n)
    total = sum(p.stat().st_size for p in OUT.iterdir())
    print(f"docs/readme/ total {total / 1e6:.2f} MB; tests badge: {n if n is not None else 'unchanged'}")


if __name__ == "__main__":
    main()

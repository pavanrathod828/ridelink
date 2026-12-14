"""Write docs/readme/results.svg: one CSS-only bar chart, values straight from results/metrics.csv.

    python docs/readme/src/results_svg.py OUT.svg          # needs fonttools (comes with matplotlib)

The bars grow once and stay. The file is self-contained (Inter is embedded, only the letters used),
follows the reader's color scheme, and shows its finished state under prefers-reduced-motion.
"""

from __future__ import annotations

import base64
import csv
import io
import re
import sys
from pathlib import Path

from fontTools import subset
from fontTools.ttLib import TTFont

SRC = Path(__file__).resolve().parent
ROOT = SRC.parents[2]

DARK = dict(bg="#0A0A0B", track="#16161A", text="#EDEDED", muted="#8B8B93")
LIGHT = dict(bg="#FFFFFF", track="#F4F4F5", text="#0A0A0B", muted="#6B6B73")
ALGORITHMS = [("greedy", "Greedy", "#F97316"), ("flow", "Min-cost flow", "#10B981"), ("stable", "Stable", "#6366F1")]
EASE = "cubic-bezier(.16,1,.3,1)"                              # expo.out
PHONE = "@media (max-width:560px)"                             # the displayed width of the image

W, H = 1280, 398
TOP = {"normal": 122, "scarce": 264}
ROW, BAR = 36, 20


def metrics() -> dict:
    with (ROOT / "results" / "metrics.csv").open() as f:
        return {(r["scenario"], r["algorithm"]): r for r in csv.DictReader(f)
                if r["run"] == r["scenario"] and r["condition"] == "default"}


def font_css(used: str) -> str:
    css = ""
    for weight, name in ((400, "Inter-Regular.ttf"), (600, "Inter-SemiBold.ttf")):
        font = TTFont(SRC / "fonts" / name)
        options = subset.Options(flavor="woff", layout_features=["kern", "tnum", "calt"], hinting=False)
        s = subset.Subsetter(options)
        s.populate(text=used)
        s.subset(font)
        font.flavor = "woff"
        out = io.BytesIO()
        font.save(out)
        data = base64.b64encode(out.getvalue()).decode()
        css += f"@font-face{{font-family:Inter;font-weight:{weight};src:url(data:font/woff;base64,{data})}}"
    return css


def chart() -> str:
    m = metrics()
    panels = [
        (190, 350, "Riders matched", lambda r: int(r["riders_matched"]), 60,
         lambda r: f"{r['riders_matched']} of {r['riders_total']}"),
        (760, 350, "Total detour", lambda r: float(r["total_detour_min"]),
         max(float(m[s, a]["total_detour_min"]) for s in TOP for a, _, _ in ALGORITHMS),
         lambda r: f"{float(r['total_detour_min']):.1f} min"),
    ]
    out, k = [], 0
    for s in TOP:
        y = TOP[s] + 1.5 * ROW
        out.append(f'<text class="s" x="40" y="{y}">{s}</text><text class="m lg" x="40" y="{y + 25}">{m[s, "flow"]["riders_total"]} riders</text>')
    for px, pw, title, value, peak, label in panels:
        out.append(f'<text class="h" x="{px}" y="88">{title}</text>')
        for s in TOP:
            for j, (alg, _, color) in enumerate(ALGORITHMS):
                r, y = m[s, alg], TOP[s] + j * ROW
                w = pw * value(r) / peak
                best = alg == "flow"
                out.append(f'<rect class="t" x="{px}" y="{y}" width="{pw}" height="{BAR}" rx="4"/>'
                           f'<rect class="b" style="animation-delay:{k * .05:.2f}s" x="{px}" y="{y}" width="{w:.1f}" '
                           f'height="{BAR}" rx="4" fill="{color}"/>'
                           f'<text class="v{" on" if best else ""}" style="animation-delay:{.3 + k * .05:.2f}s" '
                           f'x="{px + pw + 16}" y="{y + 16.5}">{label(r)}</text>')
                k += 1
    for cls, xs, dot, cy in (("lg", (190, 290, 446), 5, 37.5), ("sm", (190, 340, 450), 8, 33)):
        for (alg, name, color), x in zip(ALGORITHMS, xs):
            name = "Flow" if cls == "sm" and alg == "flow" else name
            out.append(f'<g class="{cls}"><circle cx="{x + dot}" cy="{cy}" r="{dot}" fill="{color}"/>'
                       f'<text class="m" x="{x + 2 * dot + 8}" y="44">{name}</text></g>')
    body = "\n".join(out)
    used = "".join(sorted(set(re.sub(r"<[^>]*>", "", body)) | set("0123456789.")))

    def theme(p):
        return ":root{" + "".join(f"--{k}:{v};" for k, v in p.items()) + "}"

    css = font_css(used) + theme(LIGHT) + "@media (prefers-color-scheme:dark){" + theme(DARK) + "}" + f"""
.bg{{fill:var(--bg)}} .t{{fill:var(--track)}}
text{{fill:var(--text);font:400 19px Inter,system-ui,sans-serif}} .m,.v{{fill:var(--muted)}} .v{{font-feature-settings:"tnum"}}
.h,.s{{font-weight:600;letter-spacing:-.02em;font-size:22px}} .on{{fill:var(--text);font-weight:600}} .sm{{display:none}}
{PHONE}{{text,.h,.s{{font-size:28px}} .lg{{display:none}} .sm{{display:inline}} .v{{transform:translateY(3px)}}}}
.b{{transform-box:fill-box;transform-origin:left;animation:grow 1s {EASE} both}} .v{{animation:show .6s {EASE} both}}
@keyframes grow{{from{{transform:scaleX(0)}}}} @keyframes show{{from{{opacity:0}}}}
@media (prefers-reduced-motion:reduce){{*{{animation:none!important}}}}"""
    desc = "; ".join(f"{s}: " + ", ".join(
        f"{name} {m[s, a]['riders_matched']} of {m[s, a]['riders_total']} riders, {m[s, a]['total_detour_min']} min"
        for a, name, _ in ALGORITHMS) for s in TOP)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t d">\n'
            f'<title id="t">Riders matched and total detour for each algorithm</title>\n<desc id="d">{desc}</desc>\n'
            f'<style>{css}</style>\n<rect class="bg" width="{W}" height="{H}" rx="16"/>\n{body}\n</svg>\n')


if __name__ == "__main__":
    out = Path(sys.argv[1])
    out.write_text(chart())
    print(f"{out.name}: {out.stat().st_size / 1024:.0f} KB")

"""Build deliverables/RideLink_Presentation.pptx (dev only).

Follows docs/slides_outline.md in the team plan's presentation order. Every number on a
slide or in the notes comes from results/summary.md, results/metrics.csv or the code.
16:9, Arial only (opens cleanly in Google Slides), dark text on white, one accent color.
Each slide has a "Role N" tag and speaker notes (talking points + 2 likely questions).

Setup: pip install -r requirements-dev.txt
Run:   python scripts/build_presentation.py
Screenshots come from scripts/take_screenshots.py; rerun that first if the app changes.
"""

from __future__ import annotations

import math
from pathlib import Path

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
SHOTS = ROOT / "docs" / "screenshots"
OUT = ROOT / "deliverables" / "RideLink_Presentation.pptx"

FONT = "Arial"
INK = RGBColor(0x22, 0x22, 0x22)       # body text
MUTED = RGBColor(0x5A, 0x5F, 0x5C)     # captions
ACCENT = RGBColor(0x0E, 0x5C, 0x3A)    # the one accent: the app's freeway-sign green
CARD = RGBColor(0xEE, 0xF2, 0xEF)      # light neutral card fill
LINE = RGBColor(0xB8, 0xC0, 0xBB)      # neutral lines and borders
WHITE = RGBColor(0xFF, 0xFF, 0xFF)

W, H = 13.333, 7.5


# ------------------------------------------------------------------ helpers
def _font(run, size, bold=False, color=INK, italic=False):
    run.font.name = FONT
    run.font.size = Pt(size)
    run.font.bold = bold
    run.font.italic = italic
    run.font.color.rgb = color


def text(slide, x, y, w, h, lines, size=20, color=INK, bold=False, align=PP_ALIGN.LEFT,
         anchor=MSO_ANCHOR.TOP, space_after=6):
    """A plain text box. `lines` is a string or a list of strings / [(text, bold), ...] runs."""
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = anchor
    tf.margin_left = tf.margin_right = Inches(0.05)
    tf.margin_top = tf.margin_bottom = Inches(0.03)
    if isinstance(lines, str):
        lines = [lines]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        p.space_after = Pt(space_after)
        runs = line if isinstance(line, list) else [(line, bold)]
        for t, b in runs:
            _font(p.add_run(), size, b, color)
            p.runs[-1].text = t
    return box


def bullets(slide, x, y, w, h, items, size=22, space_after=14):
    """Up to 4 bullets. An item is a string or (bold lead, rest)."""
    assert len(items) <= 4, "at most 4 bullets per slide"
    box = slide.shapes.add_textbox(Inches(x), Inches(y), Inches(w), Inches(h))
    tf = box.text_frame
    tf.word_wrap = True
    tf.margin_left = tf.margin_right = Inches(0.05)
    for i, item in enumerate(items):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.space_after = Pt(space_after)
        p.line_spacing = 1.05
        pPr = p._p.get_or_add_pPr()
        pPr.set("marL", str(Inches(0.32)))
        pPr.set("indent", str(-Inches(0.32)))
        clr = etree.SubElement(pPr, qn("a:buClr"))
        etree.SubElement(clr, qn("a:srgbClr")).set("val", "0E5C3A")
        etree.SubElement(pPr, qn("a:buFont")).set("typeface", FONT)
        etree.SubElement(pPr, qn("a:buChar")).set("char", "•")
        lead, rest = item if isinstance(item, tuple) else ("", item)
        if lead:
            r = p.add_run()
            r.text = lead + " "
            _font(r, size, True)
        r = p.add_run()
        r.text = rest
        _font(r, size)
    return box


def box(slide, x, y, w, h, lines, size=18, fill=CARD, color=INK, bold_first=True,
        shape=MSO_SHAPE.ROUNDED_RECTANGLE, outline=None, align=PP_ALIGN.CENTER):
    shp = slide.shapes.add_shape(shape, Inches(x), Inches(y), Inches(w), Inches(h))
    if shape == MSO_SHAPE.ROUNDED_RECTANGLE:
        shp.adjustments[0] = 0.12
    if fill is None:
        shp.fill.background()
    else:
        shp.fill.solid()
        shp.fill.fore_color.rgb = fill
    if outline is None:
        shp.line.fill.background()
    else:
        shp.line.color.rgb = outline
        shp.line.width = Pt(1.5)
    shp.shadow.inherit = False
    tf = shp.text_frame
    tf.word_wrap = True
    tf.vertical_anchor = MSO_ANCHOR.MIDDLE
    for m in ("margin_left", "margin_right"):
        setattr(tf, m, Inches(0.1))
    tf.margin_top = tf.margin_bottom = Inches(0.05)
    if isinstance(lines, str):
        lines = [lines]
    for i, line in enumerate(lines):
        p = tf.paragraphs[0] if i == 0 else tf.add_paragraph()
        p.alignment = align
        sz, b = (size, bold_first) if i == 0 else (max(size - 4, 14), False)
        r = p.add_run()
        r.text = line
        _font(r, sz, b and i == 0, color)
    return shp


def stat(slide, x, y, w, h, number, label, num_size=36, label_size=16):
    """A card with a big accent number and a small label under it."""
    shp = box(slide, x, y, w, h, [number], size=num_size, color=ACCENT)
    p = shp.text_frame.add_paragraph()
    p.alignment = PP_ALIGN.CENTER
    r = p.add_run()
    r.text = label
    _font(r, label_size, False, INK)
    return shp


def arrow(slide, x1, y1, x2, y2, color=ACCENT, width=2.25, dashed=False, head=True):
    c = slide.shapes.add_connector(MSO_CONNECTOR.STRAIGHT, Inches(x1), Inches(y1), Inches(x2), Inches(y2))
    c.line.color.rgb = color
    c.line.width = Pt(width)
    if dashed:
        c.line.dash_style = MSO_LINE.DASH
    if head:
        ln = c.line._get_or_add_ln()
        tail = etree.SubElement(ln, qn("a:tailEnd"))
        tail.set("type", "triangle")
        tail.set("w", "med")
        tail.set("len", "med")
    return c


def node(slide, cx, cy, r, label, size=16, fill=ACCENT, color=WHITE):
    return box(slide, cx - r, cy - r, 2 * r, 2 * r, [label], size=size, fill=fill, color=color,
               shape=MSO_SHAPE.OVAL)


def edge(slide, a, b, r=0.32, **kw):
    """Arrow between two circle centers, stopping at the circles' edges."""
    (x1, y1), (x2, y2) = a, b
    d = math.hypot(x2 - x1, y2 - y1)
    ux, uy = (x2 - x1) / d, (y2 - y1) / d
    return arrow(slide, x1 + ux * r, y1 + uy * r, x2 - ux * (r + 0.04), y2 - uy * (r + 0.04), **kw)


def picture(slide, name, x, y, w=None, h=None, folder=SHOTS):
    pic = slide.shapes.add_picture(str(folder / name), Inches(x), Inches(y),
                                   Inches(w) if w else None, Inches(h) if h else None)
    pic.line.color.rgb = LINE
    pic.line.width = Pt(0.75)
    return pic


def caption(slide, x, y, w, s):
    text(slide, x, y, w, 0.4, s, size=13, color=MUTED)


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.n = 0

    def slide(self, title, role, notes, title_size=36):
        self.n += 1
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])  # blank
        if title:
            text(s, 0.6, 0.45, 10.7, 0.9, title, size=title_size, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        tag = box(s, 11.55, 0.6, 1.18, 0.45, [role], size=14, fill=None, color=ACCENT, outline=ACCENT)
        tag.name = "Role tag"
        text(s, 12.2, 6.95, 0.6, 0.35, str(self.n), size=12, color=MUTED, align=PP_ALIGN.RIGHT)
        s.notes_slide.notes_text_frame.text = notes.strip()
        return s


def notes(talk: str, qa: list[tuple[str, str]]) -> str:
    talk = " ".join(talk.split())
    words = len(talk.split())
    assert 60 <= words <= 120, f"talking points must be 60-120 words, got {words}: {talk[:50]}"
    out = ["Talking points:", talk, "", "Likely questions:"]
    for q, a in qa:
        out.append(f"Q: {q}")
        out.append(f"A: {a}")
    return "\n".join(out)


# ------------------------------------------------------------------ slides
def build() -> Deck:
    d = Deck()
    REPO = "github.com/pavanrathod828/ridelink"

    # 1. Title (Role 2 opens)
    s = d.slide(None, "Role 2", notes(
        """Hi, we are presenting RideLink. It matches students who drive to CSULB with students who
        need a ride. The roads in the app are real, taken from OpenStreetMap; the drivers and riders
        are simulated. Each of us presents one part, in this order: the problem and the road network,
        shortest paths and the compatibility graph, the matching algorithms, stability and incentives,
        a live demo, testing and results, and finally the architecture and limitations.""",
        [("Is the data real?", "The roads are real (OpenStreetMap, credited). The people are simulated, so the results show how the methods behave, not real CSULB demand."),
         ("Who wrote the code?", "It was developed with Claude Code (Anthropic) under the team's direction; each member reviewed and tested the module they own (README, AI assistance).")]))
    text(s, 0.6, 1.7, 5.7, 1.1, "RideLink", size=60, bold=True)
    text(s, 0.6, 2.85, 5.7, 1.3, "Matching carpool drivers and riders on the road network around CSULB",
         size=24)
    text(s, 0.6, 4.35, 5.7, 1.4, ["CECS 427, Section 03, Fall 2026", "Team: TODO (member names, Roles 1–7)"],
         size=18, color=INK)
    text(s, 0.6, 5.8, 5.7, 0.5, REPO, size=16, color=ACCENT)
    picture(s, "map_tiny_flow.png", 6.6, 1.85, w=6.13)
    caption(s, 6.6, 5.75, 6.13, "The tiny scenario: 3 drivers, 5 riders, routes drawn to campus")

    # 2. Problem (Role 2)
    s = d.slide("The problem: share the ride to CSULB", "Role 2", notes(
        """CSULB is a commuter campus and most students drive alone. Many drivers pass close to other
        students' homes, but nobody knows who lives on whose route. RideLink pairs drivers with riders
        so that the most riders get a ride with the least extra driving. It is a network problem twice:
        the road graph G gives travel times, and a bipartite graph B says which driver and rider could
        share a ride. On the tiny scenario shown here, min-cost flow serves 4 of the 5 riders.""",
        [("Why is one rider on tiny left out?", "That rider has no compatible driver at all: degree 0 in B (results/summary.md, degree-0 riders = 1)."),
         ("Why is this a matching problem?", "Each driver has a few seats, so assigning riders to drivers is a b-matching on the bipartite graph B; routes are built after the matching.")]))
    bullets(s, 0.6, 1.7, 5.1, 4.8, [
        ("Goal:", "serve the most riders with the least extra driving"),
        ("Drivers", "have a home, seats, a departure time and a detour limit"),
        ("Riders", "have a pickup point and an arrive-by time"),
        ("Two networks:", "road graph G and compatibility graph B"),
    ])
    picture(s, "map_tiny_flow.png", 5.95, 1.6, w=6.8)
    caption(s, 5.95, 5.92, 6.8, "tiny: min-cost flow serves 4 of 5 riders (results/summary.md)")

    # 3. Road graph G (Role 2)
    s = d.slide("Road graph G: the streets near campus", "Role 2", notes(
        """G is a weighted, directed graph built from OpenStreetMap. Nodes are 4,338 intersections within
        5 km of campus, and edges are 11,610 road segments. One-way streets stay one-way. All nodes are
        in one strongly connected component, so every point can reach campus and get back. Each edge
        weight is travel time in seconds, length divided by speed, and rush hour multiplies every edge
        by 1.5. Homes and pickups snap to the nearest intersection. Campus snaps to the nearest two-way
        intersection, on Beach Drive.""",
        [("Why a directed graph?", "One-way streets: travel from a to b can differ from b to a."),
         ("Does rush hour change routes?", "No. Every edge is multiplied by the same 1.5, so the fastest path stays the same; times grow, so fewer pairs fit (1,532 to 989 on normal).")]))
    stat(s, 0.6, 1.65, 2.45, 1.35, "4,338", "intersections (nodes)")
    stat(s, 3.25, 1.65, 2.45, 1.35, "11,610", "road segments (edges)")
    stat(s, 0.6, 3.2, 2.45, 1.35, "5 km", "radius around CSULB")
    stat(s, 3.25, 3.2, 2.45, 1.35, "× 1.5", "travel time at rush hour")
    bullets(s, 0.6, 4.85, 5.15, 2.0, [
        ("Weight:", "travel time in seconds"),
        ("Campus", "snaps to a two-way intersection"),
    ], size=20, space_after=8)
    picture(s, "map_scarce_flow.png", 5.95, 1.6, w=6.8)
    caption(s, 5.95, 5.92, 6.8, "Routes follow shortest paths in G (scarce scenario shown)")

    # 4. Dijkstra and detour (Role 3)
    s = d.slide("Dijkstra and the detour rule", "Role 3", notes(
        """We wrote our own Dijkstra with a binary heap and lazy deletion, which is O(E log V) per run.
        One run from each driver home and rider pickup gives the time from that person to any
        intersection. To get everyone's time to campus in one go, we run Dijkstra once from campus on
        the reversed graph. That is |D| + |R| + 1 runs. The detour is the extra time a driver spends to
        pick a rider up. A pair joins B only if the detour is within the driver's limit, 10 minutes by
        default, and both people still arrive on time.""",
        [("Why Dijkstra and not BFS?", "BFS counts edges. Our edges have different travel times, and weights are never negative, so Dijkstra is correct."),
         ("How do you know it is right?", "Tests compare it with NetworkX on 100 random graphs, plus hand-worked graphs (tests/test_dijkstra.py).")]))
    bullets(s, 0.6, 1.7, 5.3, 5.0, [
        ("Own Dijkstra:", "binary heap with lazy deletion, O(E log V) per run"),
        ("|D| + |R| + 1 runs:", "one per person, one from campus on the reversed graph"),
        ("Pair (d, r) is in B", "only if the detour ≤ the driver's limit (10 min) and both arrive on time"),
    ])
    hd, pr, cc = (6.9, 4.6), (9.3, 2.35), (11.9, 4.6)
    edge(s, hd, pr, r=0.36)
    edge(s, pr, cc, r=0.36)
    edge(s, hd, cc, r=0.36, color=MUTED, dashed=True)
    node(s, *hd, 0.36, "d", size=22)
    node(s, *pr, 0.36, "r", size=22)
    node(s, *cc, 0.36, "C", size=22)
    text(s, hd[0] - 1.0, hd[1] + 0.4, 2.0, 0.4, "driver's home", size=16, align=PP_ALIGN.CENTER)
    text(s, pr[0] + 0.45, pr[1] - 0.2, 2.0, 0.4, "rider's pickup", size=16)
    text(s, cc[0] - 1.0, cc[1] + 0.4, 2.0, 0.4, "campus", size=16, align=PP_ALIGN.CENTER)
    text(s, 7.15, 3.0, 1.6, 0.4, "t(d, r)", size=16, color=ACCENT, bold=True)
    text(s, 10.75, 3.0, 1.6, 0.4, "t(r, C)", size=16, color=ACCENT, bold=True)
    text(s, 8.6, 4.15, 1.6, 0.4, "t(d, C)", size=16, color=MUTED, bold=True, align=PP_ALIGN.CENTER)
    box(s, 6.3, 5.55, 6.45, 0.85, ["detour(d, r) = t(d, r) + t(r, C) − t(d, C)"], size=22)

    # 5. Graph B (Role 3)
    s = d.slide("Compatibility graph B", "Role 3", notes(
        """B is bipartite: drivers on one side, riders on the other, and each edge's weight is the
        detour. Each driver has seats, so one driver can take several riders. On the normal scenario
        there are 30 drivers, 60 riders and 90 seats. B has 1,532 compatible pairs, a density of 85.1
        percent, an average rider degree of 25.53, no rider without a driver, and one connected
        component. The bold lines are the pairs min-cost flow matched. At rush hour B shrinks to 989
        pairs.""",
        [("Why is B so dense on normal?", "The map covers 5 km and the detour limit is 10 minutes, so 85% of driver-rider pairs are compatible."),
         ("What is a degree-0 rider?", "A rider with no compatible driver. No algorithm can serve them.")]))
    stat(s, 0.6, 1.65, 2.45, 1.35, "1,532", "compatible pairs")
    stat(s, 3.25, 1.65, 2.45, 1.35, "85.1%", "density")
    stat(s, 0.6, 3.2, 2.45, 1.35, "25.53", "average rider degree")
    stat(s, 3.25, 3.2, 2.45, 1.35, "989", "pairs at rush hour")
    bullets(s, 0.6, 4.85, 5.15, 2.0, [
        "normal: 30 drivers, 60 riders, 90 seats",
        "Bold lines: pairs matched by min-cost flow",
    ], size=20, space_after=8)
    picture(s, "graph_view_normal.png", 5.95, 1.6, w=6.8)
    caption(s, 5.95, 5.92, 6.8, "Graph B on normal (results/summary.md, /graph/stats)")

    # 6. Greedy (Role 4)
    s = d.slide("Greedy can strand a rider", "Role 4", notes(
        """Greedy sorts every edge of B by detour, smallest first, and takes a pair if the driver still
        has a seat and the rider is still free. It runs in O(E log E): fast, but not optimal. The
        greedy_trap scenario shows why. Rider A can ride with either driver, but Rider B must arrive
        early and only D1 works for her. Greedy gives D1's single seat to Rider A because that detour
        is smaller, and Rider B gets nothing. Min-cost flow serves both riders.""",
        [("When is greedy as good as flow?", "When there are plenty of seats and riders don't compete for the same driver. It loses when seats are scarce or a rider has only one option."),
         ("Why does greedy show 0 detour here?", "It served only one rider, with no extra driving; flow serves two riders for 5.2 minutes in total (results/summary.md).")]))
    bullets(s, 0.6, 1.7, 5.15, 5.0, [
        "Sort B's edges by detour; take each pair if seat and rider are free",
        ("Fast,", "O(E log E), but not optimal"),
        ("greedy_trap:", "Rider B can only ride with D1, but greedy gives D1 to Rider A"),
        ("Result:", "greedy serves 1 of 2 riders, min-cost flow 2 of 2"),
    ])
    picture(s, "greedy_trap_compare.png", 5.95, 1.6, w=6.8)
    caption(s, 5.95, 5.92, 6.8, "greedy_trap on the Compare tab (results/summary.md)")

    # 7. Min-cost flow (Role 4)
    s = d.slide("Min-cost flow: most riders first", "Role 4", notes(
        """We turn B into a flow network where one unit of flow is one rider getting a ride. The source
        feeds each driver with capacity equal to its seats. Each compatible pair is an edge of capacity
        one whose cost is the detour in whole seconds. Each rider reaches the sink with capacity one,
        so nobody rides twice. Maximum flow gives the most riders; among maximum flows, minimum cost
        gives the least total detour. On normal, flow serves all 60 riders with 64.0 minutes of detour,
        while greedy serves 59 with 71.1.""",
        [("Why integer costs?", "NetworkX's min-cost flow (network simplex) is only exact with integers, so detours are stored in whole seconds."),
         ("Is the repaired result still optimal?", "Flow is optimal on the reduced B it ends with. Repair is a heuristic, so we do not claim optimality over every possible set of feasible trips.")]))
    S, T = (1.3, 2.95), (11.3, 2.95)
    D = [(4.3, 2.2), (4.3, 3.7)]
    R = [(7.9, 1.75), (7.9, 2.95), (7.9, 4.15)]
    for dd in D:
        edge(s, S, dd)
    for a, b in ((0, 0), (0, 1), (1, 1), (1, 2)):
        edge(s, D[a], R[b])
    for rr in R:
        edge(s, rr, T)
    node(s, *S, 0.32, "s")
    node(s, *T, 0.32, "t")
    for i, dd in enumerate(D, 1):
        node(s, *dd, 0.32, f"D{i}", size=14)
    for i, rr in enumerate(R, 1):
        node(s, *rr, 0.32, f"R{i}", size=14)
    text(s, 1.6, 4.55, 2.4, 0.8, ["capacity = seats", "cost 0"], size=16, color=MUTED, align=PP_ALIGN.CENTER, space_after=0)
    text(s, 4.8, 4.55, 2.7, 0.8, ["capacity 1", "cost = detour (s)"], size=16, color=MUTED, align=PP_ALIGN.CENTER, space_after=0)
    text(s, 8.4, 4.55, 2.5, 0.8, ["capacity 1", "cost 0"], size=16, color=MUTED, align=PP_ALIGN.CENTER, space_after=0)
    text(s, 0.6, 1.45, 1.5, 0.4, "source", size=14, color=MUTED, align=PP_ALIGN.CENTER)
    text(s, 10.55, 1.45, 1.5, 0.4, "sink", size=14, color=MUTED, align=PP_ALIGN.CENTER)
    bullets(s, 0.6, 5.5, 12.1, 1.4, [
        ("Max flow", "= most riders; among those, min cost = least total detour"),
        ("normal:", "flow 60/60 riders, 64.0 min; greedy 59/60, 71.1 min"),
    ], size=20, space_after=6)

    # 8. Routes and repair (Role 4)
    s = d.slide("Routes and iterative repair", "Role 4", notes(
        """After matching, each driver tries every pickup order, at most 4 factorial, which is 24, and
        keeps the fastest. B checks pairs one at a time, so a car with several riders can still break
        the detour or arrival limit on its whole trip. When that happens we repair: for each broken car,
        remove the one pair whose removal saves that driver the most time, rerun the same matcher, and
        repeat until every route passes. On normal, greedy needed 1 round, flow none, and stable 10
        rounds that removed 25 pairs.""",
        [("Is repair optimal?", "No. It removes one pair per broken car per round and never puts a pair back; the best set of feasible trips is a much harder problem."),
         ("Does flow always serve the most riders after repair?", "It did in all 21 runs in results/metrics.csv and on every committed scenario in the tests, but it is observed, not guaranteed.")]))
    box(s, 0.6, 1.75, 3.2, 1.05, ["Match riders on B"], size=18)
    box(s, 4.25, 1.75, 2.95, 1.05, ["Best route per car", "of ≤ 24 pickup orders"], size=18)
    box(s, 7.65, 1.75, 3.0, 1.05, ["Every route within the limits?"], size=18, fill=ACCENT, color=WHITE)
    box(s, 11.1, 1.75, 1.63, 1.05, ["Done"], size=18)
    box(s, 7.65, 3.45, 3.0, 1.05, ["Remove the pair that saves that driver the most time"], size=16)
    arrow(s, 3.8, 2.275, 4.22, 2.275)
    arrow(s, 7.2, 2.275, 7.62, 2.275)
    arrow(s, 10.65, 2.275, 11.07, 2.275)
    text(s, 10.6, 1.3, 0.6, 0.4, "yes", size=14, color=ACCENT, bold=True, align=PP_ALIGN.CENTER)
    arrow(s, 9.15, 2.8, 9.15, 3.42)
    text(s, 9.25, 2.9, 0.6, 0.4, "no", size=14, color=ACCENT, bold=True)
    arrow(s, 7.65, 3.975, 2.2, 3.975, head=False)
    arrow(s, 2.2, 3.975, 2.2, 2.83)
    text(s, 2.4, 3.5, 5.0, 0.4, "rerun the same matcher on the reduced B", size=14, color=MUTED)
    stat(s, 0.6, 4.95, 3.85, 1.45, "1 / 1", "greedy: rounds / pairs removed", num_size=32)
    stat(s, 4.74, 4.95, 3.85, 1.45, "0 / 0", "flow: rounds / pairs removed", num_size=32)
    stat(s, 8.88, 4.95, 3.85, 1.45, "10 / 25", "stable: rounds / pairs removed", num_size=32)
    caption(s, 0.6, 6.5, 8, "Route repair on normal (results/summary.md)")

    # 9. Gale-Shapley (Role 5)
    s = d.slide("Gale–Shapley: a stable matching", "Role 5", notes(
        """Stable matching is many-to-one Gale–Shapley with riders proposing. Riders rank their compatible
        drivers by earliest arrival; drivers rank riders by smallest detour and hold the best proposals
        up to their seats. The result has no blocking pair: no driver and rider who both prefer each
        other to what they got. On normal, greedy has 379 blocking pairs, flow 396, stable 0. Stability
        costs detour: 113.3 minutes against flow's 64.0. Under the whole-trip rule, 2 pairs that repair
        removed would still block stable's matching.""",
        [("Does it matter who proposes?", "Yes. The proposing side gets its best stable outcome. Riders propose here, so it is rider-optimal."),
         ("Is the final stable matching really stable?", "On the repaired B, yes (0 blocking pairs). Under the whole-trip rule, normal has 2 hidden blocking pairs (results/summary.md).")]))
    bullets(s, 0.6, 1.7, 6.4, 5.0, [
        ("Riders propose;", "each driver holds the best proposals up to its seats"),
        ("Preferences:", "riders want the earliest arrival, drivers the smallest detour"),
        ("Cost of stability:", "113.3 min of detour vs flow's 64.0 on normal"),
        ("Whole-trip rule:", "2 pairs removed by repair would still block stable"),
    ])
    for i, (num, lab) in enumerate((("379", "greedy"), ("396", "min-cost flow"), ("0", "stable"))):
        y = 1.7 + i * 1.45
        shp = box(s, 7.5, y, 5.23, 1.2, [""], fill=CARD)
        text(s, 7.7, y + 0.1, 1.9, 1.0, num, size=40, bold=True, color=ACCENT, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 9.6, y + 0.1, 3.0, 1.0, [lab, "blocking pairs"], size=18, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    caption(s, 7.5, 6.05, 5.23, "Blocking pairs on normal, reduced B (results/summary.md)")

    # 10. Constricted sets (Role 5)
    s = d.slide("Constricted sets: who can't ride", "Role 5", notes(
        """A constricted set explains why some riders cannot be served whatever we do. Take a set S of
        riders and the set N(S) of drivers compatible with any of them. If those drivers have fewer seats
        in total than there are riders in S, someone in S must go without a ride; this is Hall's
        condition failing. We find such a set with one max-flow and min-cut computation. On the scarce
        scenario there are 10 drivers with 28 seats and 60 riders, the constricted set is all 60 riders,
        and every algorithm serves exactly 28.""",
        [("How do you find the set?", "Run max flow from riders to drivers to seats; if it is below the number of riders, the riders on the source side of the minimum cut form S (app/constricted.py)."),
         ("How is that different from a degree-0 rider?", "A degree-0 rider has no compatible driver at all, so it is trivially constricted; those riders are reported separately.")]))
    bullets(s, 0.6, 1.7, 5.15, 5.0, [
        ("If seats(N(S)) < |S|,", "some rider in S goes unserved, whatever the algorithm"),
        ("Found with", "one max-flow / min-cut computation"),
        ("scarce:", "10 drivers, 28 seats, 60 riders"),
        ("S = all 60 riders,", "so every algorithm serves 28"),
    ])
    picture(s, "compare_scarce.png", 5.95, 1.6, w=6.8)
    caption(s, 5.95, 5.92, 6.8, "scarce on the Compare tab: 28 of 60 for all three (results/summary.md)")

    # 11. Cost sharing (Role 5)
    s = d.slide("Cost sharing: a reason to join", "Role 5", notes(
        """A carpool only forms if riders want to join, so we check incentives. A trip costs its route
        miles times 18 cents. Each rider pays a share in proportion to the miles they would have driven
        alone, and the driver pays the rest. A rider has a reason to join only if they pay less than
        driving alone. On normal, that holds for 58 of greedy's 59 matched riders and for all 60 riders
        under flow and stable. The screenshot shows an added rider paying 10 cents instead of 18.""",
        [("Why would a rider join?", "Cost sharing: each rider pays less than driving alone, so joining beats not joining."),
         ("What if a rider paid more than driving alone?", "They would not join and the carpool would not form, which is why we check it (app/cost_sharing.py).")]))
    bullets(s, 0.6, 1.7, 5.15, 5.0, [
        ("Trip cost", "= route miles × $0.18"),
        ("Riders pay", "in proportion to their solo miles; the driver pays the rest"),
        ("Pay less than driving alone", "(normal): greedy 58 of 59, flow 60 of 60, stable 60 of 60"),
        ("Greedy", "is first come, first served; flow is the optimum"),
    ])
    picture(s, "add_yourself.png", 5.95, 1.6, w=6.8)
    caption(s, 5.95, 5.92, 6.8, "Add yourself: $0.10 share instead of $0.18 alone (results/metrics.csv)")

    # 12. Live demo (Role 6)
    s = d.slide("Live demo", "Role 6", notes(
        """Now I will show the app live, in this order. Tiny first, to show routes on the map. Then
        greedy_trap, where greedy strands a rider and flow serves both. Then scarce on the Compare tab,
        where all three algorithms serve 28 of 60. Then I close a road with a preset closure, turn on
        rush hour, and move the detour slider to watch compatible pairs change. Last, I add myself as a
        rider and see who I ride with. If anything breaks, we play the backup video.""",
        [("Where do the algorithms run?", "Only on the back end. The front end sends the scenario and settings and draws the JSON that comes back."),
         ("Why doesn't the instructor need Node?", "The built front end (frontend/dist) is committed and FastAPI serves it, so pip install and uvicorn are enough.")]))
    steps = ["Tiny", "greedy_trap: greedy vs flow", "Scarce on Compare", "Close a road",
             "Rush hour on", "Detour slider", "Add yourself"]
    for i, label in enumerate(steps):
        row, col = divmod(i, 4)
        x = 0.6 + col * 3.07 + (1.535 if row else 0)
        y = 2.0 + row * 1.9
        box(s, x, y, 2.85, 1.45, [f"{i + 1}", label], size=26, fill=CARD, color=INK)
    text(s, 0.6, 6.0, 12.1, 0.5, "Backup if the live demo breaks: deliverables/demo_backup.mp4",
         size=18, color=MUTED)

    # 13. Testing (Role 7)
    s = d.slide("Testing: 179 tests, all passing", "Role 7", notes(
        """We tested in two layers. First, 179 pytest tests in four test files, on small graphs where we
        know the right answer: Dijkstra against NetworkX on 100 random graphs, hand-worked graphs, the
        greedy trap, and seat capacity. They also check that stable has zero blocking pairs after repair
        on five scenarios, and that flow serves at least as many riders as greedy and stable on every
        committed scenario. Second, scripts/run_scenarios.py runs 21 scenario runs and writes every
        number we show into results.""",
        [("How do you know the answers are right?", "Unit tests on small graphs with hand-worked answers, plus Dijkstra checked against NetworkX on 100 random graphs."),
         ("Is 'flow serves the most riders' guaranteed?", "No. It holds in all 21 runs and is tested on every committed scenario, but each algorithm's repair removes different pairs.")]))
    stat(s, 0.6, 1.7, 4.2, 2.1, "179", "pytest tests, all passing", num_size=60, label_size=18)
    stat(s, 0.6, 4.05, 4.2, 2.1, "21", "scenario runs in results/metrics.csv", num_size=60, label_size=18)
    bullets(s, 5.3, 1.7, 7.45, 5.0, [
        ("Dijkstra", "matches NetworkX on 100 random graphs"),
        ("Hand-worked cases:", "small graphs, the greedy trap, seat capacity"),
        ("Stable:", "0 blocking pairs after repair on 5 scenarios"),
        ("Flow", "serves ≥ greedy and stable on every committed scenario"),
    ])

    # 14. Results table (Role 7)
    s = d.slide("Results across scenarios", "Role 7", notes(
        """This table shows riders matched for each algorithm. On normal, flow and stable serve all 60
        riders and greedy serves 59. On scarce, all three fill all 28 seats. On greedy_trap, only flow
        serves both riders. Rush hour cuts compatible pairs from 1,532 to 989, and greedy drops to 56
        riders. With I-405 closed near campus, the counts barely move. On the right is total detour on
        normal: flow is lowest at 64.0 minutes, and stable is highest at 113.3.""",
        [("What do the results show?", "Min-cost flow serves the most riders with the least detour; stable has zero blocking pairs but more detour; greedy loses riders when seats are scarce; rush hour sharply cuts compatible pairs."),
         ("Why do greedy and flow have hundreds of blocking pairs?", "They ignore riders' preference for early arrival: 379 and 396 on normal.")]))
    rows = [("Scenario", "Greedy", "Flow", "Stable"),
            ("normal", "59", "60", "60"), ("scarce (28 seats)", "28", "28", "28"),
            ("clustered", "60", "60", "60"), ("spread", "60", "60", "59"),
            ("greedy_trap (2 riders)", "1", "2", "1"), ("normal, rush hour", "56", "60", "57"),
            ("normal, I-405 closed", "58", "59", "59")]
    tbl = s.shapes.add_table(len(rows), 4, Inches(0.6), Inches(1.65), Inches(7.6), Inches(0.5 * len(rows))).table
    for c, wdt in enumerate((3.4, 1.4, 1.4, 1.4)):
        tbl.columns[c].width = Inches(wdt)
    for r, row in enumerate(rows):
        tbl.rows[r].height = Inches(0.5)
        for c, val in enumerate(row):
            cell = tbl.cell(r, c)
            cell.fill.solid()
            cell.fill.fore_color.rgb = ACCENT if r == 0 else (CARD if r % 2 == 0 else WHITE)
            cell.vertical_anchor = MSO_ANCHOR.MIDDLE
            p = cell.text_frame.paragraphs[0]
            p.alignment = PP_ALIGN.LEFT if c == 0 else PP_ALIGN.CENTER
            run = p.add_run()
            run.text = val
            _font(run, 18, r == 0, WHITE if r == 0 else INK)
    caption(s, 0.6, 5.75, 7.6, "Riders matched (results/summary.md)")
    text(s, 8.75, 1.6, 4.0, 0.5, "Total detour on normal", size=20, bold=True)
    for i, (num, lab) in enumerate((("71.1 min", "greedy"), ("64.0 min", "min-cost flow"), ("113.3 min", "stable"))):
        stat(s, 8.75, 2.2 + i * 1.25, 3.98, 1.1, num, lab, num_size=28, label_size=16)

    # 15. Detour sweep (Role 7)
    s = d.slide("Detour sweep on normal", "Role 7", notes(
        """Here we vary the maximum detour from 0 to 20 minutes on normal. On the left is riders matched,
        on the right total detour. Flow serves all 60 riders from a 6-minute limit, stable from 10, and
        greedy from 12. From 14 minutes, B stops growing at 1,667 pairs. Greedy's detour does not shrink
        smoothly: it is 81.5 minutes at 12 and 76.6 at 16, because a larger B changes which cheap edges
        greedy grabs first. Flow stays near 64 minutes.""",
        [("Why does the sweep level off?", "From 14 minutes up, B stops growing (1,667 pairs): arrival deadlines, not the detour limit, decide who is compatible."),
         ("Why can greedy's detour go down as the limit goes up?", "A larger B changes which cheap edges greedy grabs first, so this is not a bug (TEAM_TASKS gotcha 4).")]))
    picture(s, "detour_sweep.png", 1.4, 1.45, w=10.5)
    stat(s, 0.6, 5.65, 3.85, 1.2, "14 min", "B stops growing (1,667 pairs)", num_size=26)
    stat(s, 4.74, 5.65, 3.85, 1.2, "6 / 10 / 12", "min limit to serve all 60: flow / stable / greedy", num_size=26, label_size=14)
    stat(s, 8.88, 5.65, 3.85, 1.2, "81.5 → 76.6", "greedy detour at 12 → 16 min", num_size=26)

    # 16. Architecture (Role 1)
    s = d.slide("Architecture", "Role 1", notes(
        """The app has three parts. The React front end never computes paths: it sends the scenario and
        settings as JSON and draws what comes back. FastAPI is stateless: each request carries its
        scenario, and the road graph stays in memory. The pipeline runs four stages: shortest paths,
        building B, matching, and routes with iterative repair, then cost sharing and metrics. The
        cached road graph and scenarios are plain JSON files. OSMnx built the map once, offline. One
        match on normal takes about 0.4 seconds.""",
        [("Why stateless?", "Each request carries its scenario, so the server keeps no session; only Dijkstra from the scenario's points reruns."),
         ("Does the app need OSMnx?", "No. OSMnx built data/roads.json once (scripts/build_map.py); the app needs only NetworkX.")]))
    box(s, 0.6, 2.0, 2.55, 2.9, ["Front end", "React 19 + Vite", "Map, Graph, Compare, Add yourself"], size=20)
    arrow(s, 3.2, 3.45, 3.7, 3.45)
    text(s, 3.05, 2.95, 0.8, 0.4, "JSON", size=14, color=MUTED, align=PP_ALIGN.CENTER)
    box(s, 3.75, 2.0, 2.55, 2.9, ["FastAPI", "Stateless API", "/match  /compare  /graph/stats"], size=20)
    arrow(s, 6.35, 3.45, 6.85, 3.45)
    cont = box(s, 6.9, 1.55, 3.55, 3.8, [""], fill=None, outline=ACCENT)
    text(s, 7.0, 1.6, 3.35, 0.45, "Pipeline (app/pipeline.py)", size=16, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    for i, st in enumerate(("1  Shortest paths (Dijkstra)", "2  Build graph B",
                            "3  Match (3 algorithms)", "4  Routes + iterative repair")):
        box(s, 7.1, 2.12 + i * 0.78, 3.15, 0.66, [st], size=15, fill=CARD, align=PP_ALIGN.LEFT)
    arrow(s, 10.5, 3.45, 11.0, 3.45)
    text(s, 10.35, 2.95, 0.8, 0.4, "loads", size=14, color=MUTED, align=PP_ALIGN.CENTER)
    box(s, 11.05, 2.0, 1.68, 2.9, ["Cached data", "data/roads.json", "data/scenarios/"], size=18)
    text(s, 0.6, 5.7, 12.1, 1.0, ["OSMnx built data/roads.json once, offline; the app itself needs only NetworkX.",
                                  "One /match on normal takes about 0.4 s, including every Dijkstra run (results/metrics.csv)."],
         size=16, color=MUTED, space_after=4)

    # 17. Limitations (Role 1)
    s = d.slide("Limitations and next steps", "Role 1", notes(
        """Our main limitations. Matching runs once for the morning commute, with travel times from speed
        limits rather than live traffic. The people are simulated, the map covers 5 km, and campus is a
        single point. Route repair is a heuristic: it never puts a removed pair back, and the whole-trip
        rule finds 2 such pairs that would still block stable on normal. There are no accounts, safety
        checks, payments or rider preferences. Each card pairs a limitation with a next step.""",
        [("Is flow optimal over every feasible set of trips?", "No. It is optimal on the reduced B after repair; the best set of feasible car trips is a much harder problem we don't claim to solve."),
         ("Do the results predict real CSULB demand?", "No. The people are simulated, so the results show how the methods behave, not real demand.")]))
    cards = [("One morning batch, speed-limit travel times", "Next: live traffic and return trips"),
             ("Simulated people, 5 km map, one campus point", "Next: real (anonymized) demand data"),
             ("Repair never puts a removed pair back", "Next: re-add pairs that fit the final car (2 on normal)"),
             ("No accounts, safety checks, payments or preferences", "Next: sign-in and rider preferences")]
    for i, (lim, nxt) in enumerate(cards):
        row, col = divmod(i, 2)
        x, y = 0.6 + col * 6.2, 1.7 + row * 2.5
        box(s, x, y, 5.93, 2.15, [lim, nxt], size=20, align=PP_ALIGN.LEFT)

    # 18. Thank you (Role 1)
    s = d.slide("Thank you. Questions?", "Role 1", notes(
        """To sum up: min-cost flow served the most riders with the least detour in every run; stable
        matching removed every blocking pair on the repaired graph but cost more detour; constricted
        sets explain who cannot be served when seats are scarce; and closures and rush hour shrink the
        compatibility graph. The code, results and this deck are in our repository. The code was
        developed with Claude Code, and each of us reviewed and tested the module we own. We are happy
        to take questions.""",
        [("How did you use AI?", "The code was developed with Claude Code (Anthropic) under the team's direction; the prompt is in docs/ai_build_prompt.md, and each member reviewed and tested their module."),
         ("What would you do next?", "Live traffic times, return trips, and putting back removed pairs that fit a driver's final car (see the limitations slide).")]),
        title_size=40)
    bullets(s, 0.6, 1.8, 5.5, 4.0, [
        ("Flow:", "most riders, least detour"),
        ("Stable:", "no blocking pairs, more detour"),
        ("Constricted sets", "explain scarcity"),
        ("Closures and rush hour", "shrink B"),
    ])
    text(s, 0.6, 5.3, 5.5, 1.3, [REPO, "Code developed with Claude Code (Anthropic); each member reviewed and tested their module."],
         size=16, color=MUTED)
    picture(s, "compare_normal.png", 6.5, 1.6, w=6.23)
    caption(s, 6.5, 5.55, 6.23, "normal on the Compare tab (results/summary.md)")
    return d


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    d = build()
    d.prs.core_properties.title = "RideLink"
    d.prs.save(OUT)
    print(f"saved {OUT.relative_to(ROOT)} ({d.n} slides)")


if __name__ == "__main__":
    main()

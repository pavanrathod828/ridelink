"""Build deliverables/RideLink_Presentation.pptx from docs/slides/ (dev only).

Content lives OUTSIDE this file so presenters can edit it without touching Python:
  docs/slides/slides.yaml          the text on each slide (title, bullets, captions, numbers)
  docs/slides/notes/slideNN_roleN.md   the speaker notes, one file per slide
Every result is a {{placeholder}} filled from results/metrics.csv (scripts/placeholders.py).
This file only draws: one function per `layout` in slides.yaml.

16:9, Arial only (opens cleanly in Google Slides), dark text on white, one accent color.
Each slide gets a "Role N" tag and its speaker notes.

Run everything with: python scripts/build_deliverables.py
Screenshots come from scripts/take_screenshots.py; rerun that first if the app changes.
"""

from __future__ import annotations

import math
import re
import sys
from pathlib import Path

import yaml

from lxml import etree
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.dml import MSO_LINE
from pptx.enum.shapes import MSO_CONNECTOR, MSO_SHAPE
from pptx.enum.text import MSO_ANCHOR, PP_ALIGN
from pptx.oxml.ns import qn
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from placeholders import fill  # noqa: E402  (same folder)

SPEC = ROOT / "docs" / "slides" / "slides.yaml"
NOTES = ROOT / "docs" / "slides" / "notes"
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


class ContentError(Exception):
    """A problem in docs/slides/ that the author must fix (bad layout, too many bullets, ...)."""


class Deck:
    def __init__(self):
        self.prs = Presentation()
        self.prs.slide_width = Inches(W)
        self.prs.slide_height = Inches(H)
        self.n = 0

    def slide(self, title, role, notes, title_size=36, presenter=""):
        self.n += 1
        s = self.prs.slides.add_slide(self.prs.slide_layouts[6])  # blank
        if title:
            text(s, 0.6, 0.45, 10.3 if presenter else 10.7, 0.9, title, size=title_size, bold=True, anchor=MSO_ANCHOR.MIDDLE)
        label = f"{presenter} · Role {role}" if presenter else f"Role {role}"
        w = 1.75 if presenter else 1.18
        tag = box(s, 12.73 - w, 0.6, w, 0.45, [label], size=14, fill=None, color=ACCENT, outline=ACCENT)
        tag.name = "Role tag"
        text(s, 12.2, 6.95, 0.6, 0.35, str(self.n), size=12, color=MUTED, align=PP_ALIGN.RIGHT)
        s.notes_slide.notes_text_frame.text = notes.strip()
        return s


# ------------------------------------------------------------------ reading the content
def _filled(value, where):
    """Fill placeholders in every string of a YAML value."""
    if isinstance(value, str):
        return fill(value, where)
    if isinstance(value, list):
        return [_filled(v, where) for v in value]
    if isinstance(value, dict):
        return {k: _filled(v, where) for k, v in value.items()}
    return value


def _bullet(item: str):
    """'**Lead:** rest' -> ('Lead:', 'rest'); plain text stays a string."""
    m = re.match(r"^\*\*(.+?)\*\*\s*(.*)$", item, re.S)
    return (m.group(1), m.group(2)) if m else item


def _bullets(sp, key="bullets"):
    items = sp.get(key) or []
    if len(items) > 4:
        raise ContentError(f"slide {sp['id']}: {len(items)} bullets; at most 4 per slide")
    return [_bullet(b) for b in items]


def load_notes(n: int, role: int) -> tuple[str, int]:
    """Read docs/slides/notes/slideNN_roleN.md -> (notes text for the .pptx, talking-point words)."""
    path = NOTES / f"slide{n:02d}_role{role}.md"
    rel = path.relative_to(ROOT)
    if not path.exists():
        raise ContentError(f"missing speaker notes file {rel}")
    raw = fill(re.sub(r"<!--.*?-->", "", path.read_text(), flags=re.S), str(rel))
    talk = re.search(r"##\s*Talking points\s*(.*?)(?=##\s*Likely questions|\Z)", raw, re.S)
    qa_block = re.search(r"##\s*Likely questions\s*(.*)", raw, re.S)
    if not talk or not qa_block:
        raise ContentError(f"{rel}: needs '## Talking points' and '## Likely questions' headings")
    talk_text = " ".join(talk.group(1).split())
    qa = re.findall(r"\*\*Q:\*\*\s*(.+?)\s*\n\s*\*\*A:\*\*\s*(.+?)(?=\n\s*\*\*Q:\*\*|\Z)", qa_block.group(1), re.S)
    if not qa:
        raise ContentError(f"{rel}: write each question as a '**Q:** ...' line followed by '**A:** ...'")
    out = ["Talking points:", talk_text, "", "Likely questions:"]
    for q, a in qa:
        out += [f"Q: {' '.join(q.split())}", f"A: {' '.join(a.split())}"]
    return "\n".join(out), len(talk_text.split())


# ------------------------------------------------------------------ layouts (one per `layout:` in slides.yaml)
def L_title(s, sp):
    text(s, 0.6, 1.7, 5.7, 1.1, sp["title"], size=60, bold=True)
    text(s, 0.6, 2.85, 5.7, 1.3, sp["subtitle"], size=24)
    text(s, 0.6, 4.35, 5.7, 1.4, sp["lines"], size=18, color=INK)
    text(s, 0.6, 5.8, 5.7, 0.5, sp["link"], size=16, color=ACCENT)
    picture(s, sp["image"], 6.6, 1.85, w=6.13)
    caption(s, 6.6, 5.75, 6.13, sp["caption"])


def _right_image(s, sp):
    picture(s, sp["image"], 5.95, 1.6, w=6.8)
    caption(s, 5.95, 5.92, 6.8, sp["caption"])


def L_bullets_image(s, sp):
    bullets(s, 0.6, 1.7, 5.15, 5.0, _bullets(sp))
    _right_image(s, sp)


def L_stats_image(s, sp):
    for (x, y), st in zip(((0.6, 1.65), (3.25, 1.65), (0.6, 3.2), (3.25, 3.2)), sp["stats"]):
        stat(s, x, y, 2.45, 1.35, st["value"], st["label"])
    bullets(s, 0.6, 4.85, 5.15, 2.0, _bullets(sp), size=20, space_after=8)
    _right_image(s, sp)


def L_dijkstra_detour(s, sp):
    bullets(s, 0.6, 1.7, 5.3, 5.0, _bullets(sp))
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
    box(s, 6.3, 5.55, 6.45, 0.85, [sp["formula"]], size=22)


def L_flow_network(s, sp):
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
    for x, w, lines in ((1.6, 2.4, ["capacity = seats", "cost 0"]), (4.8, 2.7, ["capacity 1", "cost = detour (s)"]),
                        (8.4, 2.5, ["capacity 1", "cost 0"])):
        text(s, x, 4.55, w, 0.8, lines, size=16, color=MUTED, align=PP_ALIGN.CENTER, space_after=0)
    text(s, 0.6, 1.45, 1.5, 0.4, "source", size=14, color=MUTED, align=PP_ALIGN.CENTER)
    text(s, 10.55, 1.45, 1.5, 0.4, "sink", size=14, color=MUTED, align=PP_ALIGN.CENTER)
    bullets(s, 0.6, 5.5, 12.1, 1.4, _bullets(sp), size=20, space_after=6)


def L_repair_loop(s, sp):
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
    for x, st in zip((0.6, 4.74, 8.88), sp["stats"]):
        stat(s, x, 4.95, 3.85, 1.45, st["value"], st["label"], num_size=32)
    caption(s, 0.6, 6.5, 8, sp["caption"])


def L_bullets_rows(s, sp):
    bullets(s, 0.6, 1.7, 6.4, 5.0, _bullets(sp))
    for i, row in enumerate(sp["rows"]):
        y = 1.7 + i * 1.45
        box(s, 7.5, y, 5.23, 1.2, [""], fill=CARD)
        text(s, 7.7, y + 0.1, 1.9, 1.0, row["value"], size=40, bold=True, color=ACCENT, anchor=MSO_ANCHOR.MIDDLE)
        text(s, 9.6, y + 0.1, 3.0, 1.0, [row["label"], row["sublabel"]], size=18, anchor=MSO_ANCHOR.MIDDLE, space_after=0)
    caption(s, 7.5, 6.05, 5.23, sp["caption"])


def L_steps(s, sp):
    for i, label in enumerate(sp["steps"]):
        row, col = divmod(i, 4)
        x = 0.6 + col * 3.07 + (1.535 if row else 0)
        box(s, x, 2.0 + row * 1.9, 2.85, 1.45, [f"{i + 1}", label], size=26, fill=CARD, color=INK)
    text(s, 0.6, 6.0, 12.1, 0.5, sp["footer"], size=18, color=MUTED)


def L_stats_bullets(s, sp):
    for y, st in zip((1.7, 4.05), sp["stats"]):
        stat(s, 0.6, y, 4.2, 2.1, st["value"], st["label"], num_size=60, label_size=18)
    bullets(s, 5.3, 1.7, 7.45, 5.0, _bullets(sp))


def L_table_stats(s, sp):
    rows = sp["table"]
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
            run.text = str(val)
            _font(run, 18, r == 0, WHITE if r == 0 else INK)
    caption(s, 0.6, 5.75, 7.6, sp["caption"])
    text(s, 8.75, 1.6, 4.0, 0.5, sp["side_title"], size=20, bold=True)
    for i, st in enumerate(sp["stats"]):
        stat(s, 8.75, 2.2 + i * 1.25, 3.98, 1.1, st["value"], st["label"], num_size=28, label_size=16)


def L_image_stats(s, sp):
    picture(s, sp["image"], 1.4, 1.45, w=10.5)
    for x, st in zip((0.6, 4.74, 8.88), sp["stats"]):
        stat(s, x, 5.65, 3.85, 1.2, st["value"], st["label"], num_size=26, label_size=st.get("label_size", 16))


def L_architecture(s, sp):
    box(s, 0.6, 2.0, 2.55, 2.9, sp["front_end"], size=20)
    arrow(s, 3.2, 3.45, 3.7, 3.45)
    text(s, 3.05, 2.95, 0.8, 0.4, "JSON", size=14, color=MUTED, align=PP_ALIGN.CENTER)
    box(s, 3.75, 2.0, 2.55, 2.9, sp["api"], size=20)
    arrow(s, 6.35, 3.45, 6.85, 3.45)
    box(s, 6.9, 1.55, 3.55, 3.8, [""], fill=None, outline=ACCENT)
    text(s, 7.0, 1.6, 3.35, 0.45, sp["pipeline_title"], size=16, bold=True, color=ACCENT, align=PP_ALIGN.CENTER)
    for i, st in enumerate(sp["pipeline"]):
        box(s, 7.1, 2.12 + i * 0.78, 3.15, 0.66, [st], size=15, fill=CARD, align=PP_ALIGN.LEFT)
    arrow(s, 10.5, 3.45, 11.0, 3.45)
    text(s, 10.35, 2.95, 0.8, 0.4, "loads", size=14, color=MUTED, align=PP_ALIGN.CENTER)
    box(s, 11.05, 2.0, 1.68, 2.9, sp["data"], size=18)
    text(s, 0.6, 5.7, 12.1, 1.0, sp["footer"], size=16, color=MUTED, space_after=4)


def L_cards(s, sp):
    for i, card in enumerate(sp["cards"]):
        row, col = divmod(i, 2)
        box(s, 0.6 + col * 6.2, 1.7 + row * 2.5, 5.93, 2.15, [card["title"], card["next"]], size=20, align=PP_ALIGN.LEFT)


def L_closing(s, sp):
    bullets(s, 0.6, 1.8, 5.5, 4.0, _bullets(sp))
    # footer_top / footer_size (optional) make room for a longer footer, e.g. the AI-use statement
    top = sp.get("footer_top", 5.3)
    text(s, 0.6, top, 5.5, 6.6 - top, sp["footer"], size=sp.get("footer_size", 16), color=MUTED)
    picture(s, sp["image"], 6.5, 1.6, w=6.23)
    caption(s, 6.5, 5.55, 6.23, sp["caption"])


LAYOUTS = {name[2:]: fn for name, fn in globals().items() if name.startswith("L_")}


def presenter_names() -> dict[int, str]:
    """Role -> presenter's first name, from the Member field in CONTRIBUTIONS.md (shown on each slide's tag)."""
    import build_report
    return {m.role: (m.get("Member").split() or [""])[0] for m in build_report.read_contributions()}


def build() -> tuple[Deck, list[str]]:
    """Build the deck; returns it plus warnings (e.g. notes outside 60-120 words)."""
    spec = yaml.safe_load(SPEC.read_text())
    deck, warnings = Deck(), []
    presenters = presenter_names()
    for i, raw in enumerate(spec["slides"], 1):
        if raw.get("id") != i:
            raise ContentError(f"slides.yaml: slide {i} has id {raw.get('id')}; ids must run 1, 2, 3, ...")
        if raw.get("layout") not in LAYOUTS:
            raise ContentError(f"slides.yaml slide {i}: unknown layout {raw.get('layout')!r}; one of {sorted(LAYOUTS)}")
        sp = _filled(raw, f"docs/slides/slides.yaml slide {i}")
        notes, words = load_notes(i, sp["role"])
        if not 60 <= words <= 120:
            warnings.append(f"slide {i} notes: talking points are {words} words (aim for 60-120)")
        title = None if sp["layout"] == "title" else sp["title"]
        s = deck.slide(title, sp["role"], notes, title_size=sp.get("title_size", 36),
                       presenter=presenters.get(sp["role"], ""))
        LAYOUTS[sp["layout"]](s, sp)
    deck.prs.core_properties.title = "RideLink"
    return deck, warnings


def main() -> None:
    OUT.parent.mkdir(parents=True, exist_ok=True)
    deck, warnings = build()
    deck.prs.save(OUT)
    for w in warnings:
        print("warning:", w)
    print(f"saved {OUT.relative_to(ROOT)} ({deck.n} slides)")


if __name__ == "__main__":
    main()

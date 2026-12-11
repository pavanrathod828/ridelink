"""Build the report draft: deliverables/RideLink_Report.docx (+ .pdf via LibreOffice) (dev only).

A DRAFT for the section owners to rewrite in their own words (the report goes through Turnitin;
see docs/team_plan.pdf, "About AI and contributions"). Every number comes from
results/summary.md, results/metrics.csv or the code; docs/report_outline.md lists the source
of each fact. Sections follow the team plan's report split (docs/report_outline.md).

Format: US Letter, 12 pt Times New Roman, single-spaced, 1-inch margins. Title page and
references are on their own pages; the body must fit in 2 pages. This script renders the PDF
and prints the body page count. If the body runs long, cut words; never shrink the font,
margins or spacing.

Setup: pip install -r requirements-dev.txt (and LibreOffice, `soffice`, for the PDF)
The detour-sweep chart is included only if the body still fits in 2 pages with it.
Run:   python scripts/build_report.py
"""

from __future__ import annotations

import re
import shutil
import subprocess
import tempfile
from pathlib import Path

from docx import Document
from docx.enum.section import WD_SECTION
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
OUT_DOCX = ROOT / "deliverables" / "RideLink_Report.docx"
OUT_PDF = ROOT / "deliverables" / "RideLink_Report.pdf"
FONT = "Times New Roman"
REPO = "https://github.com/pavanrathod828/ridelink"

ROLES = [
    "Role 1: Tech lead and integration",
    "Role 2: Road network and data",
    "Role 3: Shortest paths and graph B",
    "Role 4: Greedy, min-cost flow, routing",
    "Role 5: Stability and incentives",
    "Role 6: Front end and live demo",
    "Role 7: Testing, results, report editor",
]

# ---------------------------------------------------------------- body text
# Owners (team plan, Section 7) are noted in comments; owners rewrite their part.
SECTIONS: list[tuple[str, list[str]]] = [
    # Role 2, ~120 words
    ("Problem Statement", [
        "California State University, Long Beach (CSULB) is a commuter campus where most students drive "
        "alone, and many drivers pass close to other students' homes without knowing it. RideLink treats "
        "this as a matching problem. Each driver has a home, a number of seats, an earliest departure, a "
        "latest arrival and a maximum detour; each rider has a pickup point and a latest arrival. The goal "
        "is to give rides to as many riders as possible and, among those assignments, to add the least "
        "extra driving, while every car's full route respects the driver's detour limit and every "
        "passenger's deadline. The roads are real; the drivers and riders are simulated.",
    ]),
    # Role 2 (road graph) + Role 5 (CECS 427 link), ~180 words
    ("Network Perspective", [
        "The road graph G is a weighted, directed graph of the streets within 5 km of campus, built from "
        "OpenStreetMap data with OSMnx (OpenStreetMap contributors; Boeing, 2017). Nodes are intersections "
        "and edges are road segments (one-way streets stay one-way). Each edge weight is travel time in "
        "seconds, multiplied by 1.5 at rush hour. G has 4,338 nodes and 11,610 edges in one strongly "
        "connected component; homes and pickups snap to the nearest intersection.",
        "The compatibility graph B is bipartite, with drivers on one side and riders on the other. An edge "
        "(d, r) means d can pick up r within d's detour limit with both arriving on time; its weight is the "
        "detour. Because a driver has several seats, the assignment is a b-matching. On the normal scenario "
        "(30 drivers, 60 riders, 90 seats), B has 1,532 edges and a density of 85.1%. The project applies "
        "bipartite matching, constricted sets (Hall's condition), max-flow and min-cut, and stable matching "
        "in matching markets (Easley & Kleinberg, 2010, Ch. 10).",
    ]),
    # Role 3 (stages 1-2) + Role 4 (stages 3-4), ~250 words
    ("Application and Algorithm", [
        "Stage 1 computes shortest paths with our own Dijkstra implementation (binary heap with lazy "
        "deletion, O(E log V) per run), run once from every home and pickup and once from campus on the "
        "reversed graph: |D| + |R| + 1 runs. Stage 2 builds B. With t(a, b) the shortest travel time and C "
        "the campus, detour(d, r) = t(d, r) + t(r, C) − t(d, C). A pair enters B if the detour is at most "
        "the driver's limit (10 minutes by default) and departAfter(d) + t(d, r) + t(r, C) ≤ "
        "min(arriveBy(d), arriveBy(r)).",
        "Stage 3 runs one of three matchers. Greedy takes B's edges in order of detour while the driver has "
        "a free seat and the rider is unmatched (O(E log E)); it is fast but not optimal. Min-cost max-flow "
        "links a source to each driver (capacity = seats), each driver to its compatible riders (capacity 1, "
        "cost = detour in seconds) and each rider to a sink (capacity 1); the maximum flow serves the most "
        "riders and the minimum cost gives the least total detour (NetworkX; Hagberg et al., 2008). Stable "
        "matching is many-to-one Gale–Shapley with riders proposing (Gale & Shapley, 1962): riders rank "
        "drivers by earliest arrival, drivers rank riders by smallest detour. Stage 4 keeps the fastest of "
        "each car's pickup orders (at most 24). Because B checks pairs one at a time, a full car can still "
        "break a limit; then the pair whose removal saves that driver the most time leaves B, and the same "
        "matcher reruns until every route is feasible.",
    ]),
    # Role 1 (back end) + Role 6 (front end), ~120 words
    ("Implementation", [
        "The back end uses Python 3.11, FastAPI and NetworkX. The API is stateless: each request carries "
        "its scenario and settings, and /match, /compare and /graph/stats return JSON. OSMnx saved the map "
        "once, offline, as data/roads.json, so the app itself needs only NetworkX. The front end uses React "
        "19 and Vite, with React-Leaflet for the map, react-force-graph-2d for graph B, Recharts for charts "
        "and Axios for requests; its tabs are Map, Compatibility graph, Compare and Add yourself. FastAPI "
        "serves the committed front-end build, so pip install -r requirements.txt and uvicorn app.main:app "
        "run everything. One match on the normal scenario takes about 0.4 seconds.",
    ]),
]

RESULTS_INTRO = (
    "All 179 pytest tests pass. They compare our Dijkstra with NetworkX on 100 random graphs, check "
    "hand-worked cases, the greedy failure case and seat capacity, confirm that stable matching has no "
    "blocking pairs after repair on five scenarios, and confirm that min-cost flow serves at least as many "
    "riders as the other matchers on every committed scenario."
)
RESULTS_TABLE = [
    ("Scenario", "Greedy", "Flow", "Stable"),
    ("normal (30 drivers, 60 riders)", "59 (71.1)", "60 (64.0)", "60 (113.3)"),
    ("scarce (10 drivers, 28 seats)", "28 (27.9)", "28 (22.0)", "28 (35.3)"),
    ("spread", "60 (80.6)", "60 (77.7)", "59 (106.7)"),
    ("greedy_trap (2 riders)", "1 (0.0)", "2 (5.2)", "1 (0.0)"),
    ("normal, rush hour", "56 (92.8)", "60 (98.1)", "57 (134.6)"),
    ("normal, I-405 closed", "58 (66.0)", "59 (61.5)", "59 (105.3)"),
]
RESULTS_TABLE_CAPTION = ("Table 1. Riders matched (total detour in minutes) after route repair. "
                         "Source: results/summary.md.")
RESULTS_AFTER = (
    "On normal, flow served all 60 riders with the least detour; stable also served 60 with no blocking "
    "pairs on the repaired graph (greedy 379, flow 396) but drove 113.3 minutes of detour. On scarce, the "
    "constricted set is all 60 riders against 28 seats, so all three fill the 28 seats. Rush hour cut B "
    "from 1,532 to 989 pairs. In the detour sweep ({where}), flow serves all 60 riders from a 6-minute "
    "limit, stable from 10 and greedy from 12."
)
FIGURE_CAPTION = "Figure 1. Detour sweep on normal. Source: results/detour_sweep.png."

EVALUATION = (
    "Min-cost flow matched the most riders, tied or ahead, in all 21 runs (observed, not proven), and "
    "stable matching had no blocking pairs on the repaired graph in every run. The trade-off is "
    "efficiency against stability: on normal, stable drove 113.3 minutes of detour against flow's 64.0. "
    "Limitations: a single morning batch, speed-limit travel times instead of live traffic, and simulated "
    "people. Route repair is a heuristic that never restores a removed pair, so flow is optimal only on the "
    "reduced graph, and under the whole-trip rule stable has 2 hidden blocking pairs on normal. Natural "
    "improvements are live travel times, return trips, and re-adding removed pairs that fit a driver's "
    "final car."
)

AI_SENTENCE = ("The code was developed with Claude Code (Anthropic) under the team's direction, and each "
               "member reviewed and tested the module they own.")

REFERENCES = [
    "Boeing, G. (2017). OSMnx: New methods for acquiring, constructing, analyzing, and visualizing complex "
    "street networks. Computers, Environment and Urban Systems, 65, 126–139.",
    "Easley, D., & Kleinberg, J. (2010). Networks, crowds, and markets: Reasoning about a highly connected "
    "world. Cambridge University Press.",
    "Gale, D., & Shapley, L. S. (1962). College admissions and the stability of marriage. The American "
    "Mathematical Monthly, 69(1), 9–15.",
    "Hagberg, A. A., Schult, D. A., & Swart, P. J. (2008). Exploring network structure, dynamics, and "
    "function using NetworkX. In Proceedings of the 7th Python in Science Conference (SciPy 2008) "
    "(pp. 11–15).",
    "OpenStreetMap contributors. (n.d.). OpenStreetMap [Map data]. Available under the Open Database "
    "License (ODbL). https://www.openstreetmap.org/copyright",
    "FastAPI documentation. https://fastapi.tiangolo.com",
    "React documentation. https://react.dev",
    "Vite documentation. https://vite.dev",
    "React-Leaflet documentation. https://react-leaflet.js.org",
    "react-force-graph documentation. https://github.com/vasturiano/react-force-graph",
    "Recharts documentation. https://recharts.org",
    "Anthropic. Claude Code [AI coding assistant]. Prompt used: docs/ai_build_prompt.md in the repository.",
]


# ---------------------------------------------------------------- docx helpers
def set_font(style_or_run_font, size=12, bold=None, italic=None):
    f = style_or_run_font
    f.name = FONT
    f.size = Pt(size)
    if bold is not None:
        f.bold = bold
    if italic is not None:
        f.italic = italic
    f.color.rgb = RGBColor(0, 0, 0)


def force_rfonts(element):
    """Pin every script to Times New Roman and drop theme-font references (they override `name`)."""
    rpr = element.get_or_add_rPr()
    rfonts = rpr.find(qn("w:rFonts"))
    if rfonts is None:
        rfonts = OxmlElement("w:rFonts")
        rpr.insert(0, rfonts)
    for attr in ("w:asciiTheme", "w:hAnsiTheme", "w:eastAsiaTheme", "w:cstheme"):
        rfonts.attrib.pop(qn(attr), None)
    for attr in ("w:ascii", "w:hAnsi", "w:eastAsia", "w:cs"):
        rfonts.set(qn(attr), FONT)


def para(doc, text="", bold=False, italic=False, align=None, after=6, before=0, keep_next=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after = Pt(after)
    pf.space_before = Pt(before)
    pf.line_spacing = 1.0
    pf.keep_with_next = keep_next
    if align is not None:
        p.alignment = align
    if text:
        r = p.add_run(text)
        set_font(r.font, bold=bold, italic=italic)
    return p


def heading(doc, text):
    p = doc.add_heading(text, level=1)
    pf = p.paragraph_format
    pf.space_before = Pt(8)
    pf.space_after = Pt(2)
    pf.keep_with_next = True
    for r in p.runs:
        set_font(r.font, bold=True)
    return p


def table(doc, rows, widths, header=True):
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Inches(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if j > 0:
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            r = p.add_run(val)
            set_font(r.font, bold=header and i == 0)
            if header and i == 0:
                shd = OxmlElement("w:shd")
                shd.set(qn("w:val"), "clear")
                shd.set(qn("w:color"), "auto")
                shd.set(qn("w:fill"), "E7E7E7")
                cell._tc.get_or_add_tcPr().append(shd)
    return t


def page_number_footer(section):
    p = section.footer.paragraphs[0]
    p.alignment = WD_ALIGN_PARAGRAPH.CENTER
    run = p.add_run()
    set_font(run.font)
    for kind, txt in (("begin", None), (None, "PAGE"), ("end", None)):
        if kind:
            fc = OxmlElement("w:fldChar")
            fc.set(qn("w:fldCharType"), kind)
            run._r.append(fc)
        else:
            it = OxmlElement("w:instrText")
            it.set(qn("xml:space"), "preserve")
            it.text = txt
            run._r.append(it)


def build(include_figure: bool = True) -> int:
    doc = Document()
    sec = doc.sections[0]
    sec.page_width, sec.page_height = Inches(8.5), Inches(11)
    for m in ("left_margin", "right_margin", "top_margin", "bottom_margin"):
        setattr(sec, m, Inches(1))
    sec.different_first_page_header_footer = True  # no page number on the title page
    page_number_footer(sec)

    for name in ("Normal", "Heading 1", "Table Grid"):
        st = doc.styles[name]
        set_font(st.font, bold=(name == "Heading 1"))
        force_rfonts(st.element)
    doc.styles["Normal"].paragraph_format.line_spacing = 1.0
    doc.styles["Normal"].paragraph_format.space_after = Pt(6)

    # ---- title page
    para(doc, "", after=0).paragraph_format.space_before = Pt(144)
    t = para(doc, "RideLink: Matching Carpool Drivers and Riders on the CSULB Road Network",
             bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, after=24)
    t.runs[0].font.size = Pt(16)
    for line in ("CECS 427, Sec03", "Fall 2026"):
        para(doc, line, align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
    para(doc, "Group members", bold=True, align=WD_ALIGN_PARAGRAPH.CENTER, before=24, after=6)
    for role in ROLES:
        para(doc, f"TODO: member name ({role})", align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
    para(doc, f"Repository: {REPO}", align=WD_ALIGN_PARAGRAPH.CENTER, before=24, after=0)
    para(doc, "Recording: [RECORDING LINK]", align=WD_ALIGN_PARAGRAPH.CENTER, after=0)
    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)

    # ---- body
    for title, paras in SECTIONS:
        heading(doc, title)
        for text in paras:
            para(doc, text)

    heading(doc, "Testing and Results")
    para(doc, RESULTS_INTRO)
    table(doc, RESULTS_TABLE, (2.9, 1.2, 1.2, 1.2))
    para(doc, RESULTS_TABLE_CAPTION, italic=True, before=3)
    para(doc, RESULTS_AFTER.format(where="Figure 1" if include_figure else "results/detour_sweep.png"))
    if include_figure:
        pic = para(doc, align=WD_ALIGN_PARAGRAPH.CENTER, after=0, keep_next=True)
        pic.add_run().add_picture(str(ROOT / "results" / "detour_sweep.png"), width=Inches(5.0))
        para(doc, FIGURE_CAPTION, italic=True, align=WD_ALIGN_PARAGRAPH.CENTER)

    heading(doc, "Evaluation")
    para(doc, EVALUATION)

    heading(doc, "Team Contributions")
    table(doc, [("Role", "Member", "Contribution")] + [(r, "TODO", "TODO") for r in ROLES],
          (3.5, 1.5, 1.5))
    para(doc, AI_SENTENCE, before=6)

    # ---- references, on their own page
    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
    heading(doc, "References")
    para(doc, "Every entry is marked [verify] until a team member checks it against the source.", italic=True)
    for ref in REFERENCES:
        p = para(doc, ref + " [verify]")
        p.paragraph_format.left_indent = Inches(0.5)
        p.paragraph_format.first_line_indent = Inches(-0.5)

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    return sum(len(t.split()) for _, ps in SECTIONS for t in ps) + sum(
        len(x.split()) for x in (RESULTS_INTRO, RESULTS_AFTER, EVALUATION, AI_SENTENCE))


def render_pdf() -> None:
    soffice = shutil.which("soffice") or "/Applications/LibreOffice.app/Contents/MacOS/soffice"
    with tempfile.TemporaryDirectory() as tmp:
        subprocess.run([soffice, f"-env:UserInstallation=file://{tmp}/lo", "--headless",
                        "--convert-to", "pdf", "--outdir", str(OUT_PDF.parent), str(OUT_DOCX)],
                       check=True, capture_output=True, timeout=180)


def body_pages() -> tuple[int, int, int]:
    """(total pages, page where the body starts, page where References starts)."""
    out = subprocess.run(["pdftotext", "-layout", str(OUT_PDF), "-"], capture_output=True, text=True,
                         check=True).stdout
    pages = out.split("\f")
    pages = [p for p in pages if p.strip()] if pages[-1].strip() == "" else pages
    start = next(i for i, p in enumerate(pages, 1) if "Problem Statement" in p)
    refs = next(i for i, p in enumerate(pages, 1) if re.search(r"^\s*References\s*$", p, re.M))
    return len(pages), start, refs


def main() -> None:
    # The detour-sweep chart goes in only if the body still fits in 2 pages.
    for include_figure in (True, False):
        words = build(include_figure)
        render_pdf()
        total, start, refs = body_pages()
        body = refs - start
        if body <= 2:
            break
        print(f"with figure={include_figure}: body is {body} pages")
    print(f"detour-sweep figure included: {include_figure}")
    print(f"saved {OUT_DOCX.relative_to(ROOT)} and {OUT_PDF.relative_to(ROOT)}")
    print(f"body words (prose): {words}; PDF pages: {total}; body pages: {body} "
          f"(pages {start}-{refs - 1}); references start on page {refs}")
    if body > 2:
        raise SystemExit("Body is longer than 2 pages: cut words (never shrink font, margins or spacing).")


if __name__ == "__main__":
    main()

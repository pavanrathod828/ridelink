"""Build the report: deliverables/RideLink_Report.docx and .pdf from docs/report/ (dev only).

Content lives OUTSIDE this file, so section owners rewrite markdown, not Python:
  docs/report/title.md                        title page ([[members]] comes from CONTRIBUTIONS.md)
  docs/report/sections/01_*.md ... 07_*.md    the 7 body sections, in file-name order
  docs/report/references.md                   references (own page; not counted)
  CONTRIBUTIONS.md                            the Team Contributions table ([[contributions_table]])
Every result is a {{placeholder}} filled from results/metrics.csv (scripts/placeholders.py).
The markdown the builder understands is described in docs/report/README.md.

Format: US Letter, 12 pt Times New Roman, single-spaced, 1-inch margins. Title page and
references on their own pages. The body (sections 1-7) must fit in 2 pages: the PDF is rendered
with LibreOffice and the pages counted. A figure marked {optional} is kept only if it still fits.
If the body runs long, cut words; never shrink the font, margins or spacing.

Run everything with: python scripts/build_deliverables.py   (this file alone: python scripts/build_report.py)
Needs: pip install -r requirements-docs.txt, and LibreOffice (soffice) to render the PDF.
"""

from __future__ import annotations

import re
import shutil
import subprocess
import sys
import tempfile
from dataclasses import dataclass, field
from pathlib import Path

from docx import Document
from docx.enum.table import WD_TABLE_ALIGNMENT
from docx.enum.text import WD_ALIGN_PARAGRAPH, WD_BREAK, WD_COLOR_INDEX
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Inches, Pt, RGBColor

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))
from placeholders import fill  # noqa: E402  (same folder)

REPORT = ROOT / "docs" / "report"
CONTRIBUTIONS = ROOT / "CONTRIBUTIONS.md"
OUT_DOCX = ROOT / "deliverables" / "RideLink_Report.docx"
OUT_PDF = ROOT / "deliverables" / "RideLink_Report.pdf"
FONT = "Times New Roman"
MAX_BODY_PAGES = 2
SUMMARY_MAX_CHARS = 60  # one line in the report's contributions table

# Short role names for the title page and the contributions table.
ROLE_SHORT = {
    1: "Lead developer and integration", 2: "Road network and data", 3: "Shortest paths and graph B",
    4: "Greedy, min-cost flow, routing", 5: "Stability and incentives", 6: "Front end and live demo",
    7: "Testing, results, report editor",
}


class ReportError(Exception):
    """A problem in docs/report/ or CONTRIBUTIONS.md that its author must fix."""


# ---------------------------------------------------------------- CONTRIBUTIONS.md
@dataclass
class Member:
    role: int
    role_name: str
    fields: dict = field(default_factory=dict)

    def get(self, name: str) -> str:
        """A field's text, or '' while it still says TODO."""
        v = self.fields.get(name, "").strip()
        return "" if v.upper().startswith("TODO") else v


def read_contributions() -> list[Member]:
    text = strip_comments(CONTRIBUTIONS.read_text())
    members = []
    for m in re.finditer(r"^## Role (\d): (.+?)\n(.*?)(?=^## |\Z)", text, re.M | re.S):
        mem = Member(int(m.group(1)), m.group(2).strip())
        for f in re.finditer(r"^- \*\*(.+?):\*\*[ \t]*(.*?)(?=^- \*\*|\Z)", m.group(3), re.M | re.S):
            mem.fields[f.group(1).strip()] = " ".join(f.group(2).split())
        members.append(mem)
    roles = [m.role for m in members]
    if roles != list(range(1, 8)):
        raise ReportError(f"CONTRIBUTIONS.md: expected '## Role 1: ...' to '## Role 7: ...' in order; found roles {roles}")
    for mem in members:
        n = len(mem.get("Summary"))
        if n > SUMMARY_MAX_CHARS:
            raise ReportError(f"CONTRIBUTIONS.md Role {mem.role}: Summary is {n} characters; keep it to "
                              f"{SUMMARY_MAX_CHARS} so it fits on one line of the report's 2-page body")
    return members


# ---------------------------------------------------------------- markdown subset -> blocks
def strip_comments(text: str) -> str:
    """Drop <!-- comments -->. A comment on its own line(s) goes with its line break, so two owners'
    parts on adjacent lines (separated only by their part markers) stay one paragraph."""
    text = re.sub(r"^[ \t]*<!--.*?-->[ \t]*\n", "", text, flags=re.S | re.M)
    return re.sub(r"<!--.*?-->", "", text, flags=re.S)


def blocks(text: str) -> list[tuple[str, object]]:
    """Split the markdown subset (docs/report/README.md) into (kind, data) blocks."""
    out: list[tuple[str, object]] = []
    for chunk in re.split(r"\n\s*\n", text.strip()):
        lines = [ln.strip() for ln in chunk.splitlines() if ln.strip()]
        if not lines:
            continue
        first = lines[0]
        if first.startswith("# ") or first.startswith("## "):
            level = "h1" if first.startswith("# ") else "h2"
            out.append((level, first.lstrip("#").strip()))
            if lines[1:]:
                out.extend(blocks("\n".join(lines[1:])))
        elif first.startswith("|"):
            rows = [[c.strip() for c in ln.strip("|").split("|")] for ln in lines
                    if not re.fullmatch(r"\|[\s:\-|]+\|?", ln)]
            out.append(("table", rows))
        elif first.startswith("!["):
            m = re.fullmatch(r"!\[(.*?)\]\((.*?)\)(\{optional\})?", " ".join(lines))
            if not m:
                raise ReportError(f"bad figure line (expected ![caption](path) or ...{{optional}}): {first}")
            out.append(("figure", (m.group(1), m.group(2), bool(m.group(3)))))
        elif re.fullmatch(r"\[\[\w+\]\]", first):
            out.append(("special", first[2:-2]))
        elif first.startswith("- "):
            out.append(("list", [ln[2:].strip() for ln in lines]))
        elif len(lines) == 1 and re.fullmatch(r"\*[^*].*\*", first):
            out.append(("caption", first[1:-1]))
        else:
            out.append(("para", lines))
    return out


# ---------------------------------------------------------------- docx helpers
def set_font(f, size=12, bold=None, italic=None):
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


def add_inline(p, text: str, bold=False, italic=False):
    """Add text to paragraph p, honouring **bold** and *italic*."""
    for part in re.split(r"(\*\*.+?\*\*|\*[^*\s][^*]*?\*)", text):
        if not part:
            continue
        b, i, t = bold, italic, part
        if part.startswith("**") and part.endswith("**") and len(part) > 4:
            b, t = True, part[2:-2]
        elif part.startswith("*") and part.endswith("*") and len(part) > 2:
            i, t = True, part[1:-1]
        for piece in re.split(r"(https?://[^\s)\]]+|\[RECORDING LINK\])", t):
            if not piece:
                continue
            if piece == "[RECORDING LINK]":    # unfilled placeholder: make it impossible to miss
                run = p.add_run(piece)
                set_font(run.font, bold=True, italic=i)
                run.font.highlight_color = WD_COLOR_INDEX.YELLOW
            elif re.match(r"https?://", piece):
                url = piece.rstrip(".,;:")
                add_link(p, url, b, i)
                if len(url) < len(piece):
                    set_font(p.add_run(piece[len(url):]).font, bold=b, italic=i)
            else:
                set_font(p.add_run(piece).font, bold=b, italic=i)


def add_link(p, url: str, bold=False, italic=False):
    """A clickable external hyperlink (blue, underlined); LibreOffice keeps it as a PDF link."""
    rid = p.part.relate_to(url, RT.HYPERLINK, is_external=True)
    link = OxmlElement("w:hyperlink")
    link.set(qn("r:id"), rid)
    run = p.add_run(url)
    set_font(run.font, bold=bold, italic=italic)
    run.font.color.rgb = RGBColor(0x05, 0x63, 0xC1)
    run.font.underline = True
    p._p.remove(run._r)
    link.append(run._r)
    p._p.append(link)


def para(doc, text="", bold=False, italic=False, align=None, after=6, before=0, keep_next=False):
    p = doc.add_paragraph()
    pf = p.paragraph_format
    pf.space_after, pf.space_before, pf.line_spacing, pf.keep_with_next = Pt(after), Pt(before), 1.0, keep_next
    if align is not None:
        p.alignment = align
    if text:
        add_inline(p, text, bold=bold, italic=italic)
    return p


def heading(doc, text):
    p = doc.add_heading(text, level=1)
    pf = p.paragraph_format
    pf.space_before, pf.space_after, pf.keep_with_next = Pt(8), Pt(2), True
    for r in p.runs:
        set_font(r.font, bold=True)
    return p


def table_widths(n_cols: int) -> tuple:
    return {4: (2.9, 1.2, 1.2, 1.2), 3: (0.5, 1.5, 4.5)}.get(n_cols, tuple([6.5 / n_cols] * n_cols))


def table(doc, rows, where=""):
    widths = table_widths(len(rows[0]))
    t = doc.add_table(rows=len(rows), cols=len(rows[0]))
    t.style = "Table Grid"
    t.alignment = WD_TABLE_ALIGNMENT.CENTER
    t.autofit = False
    for j, w in enumerate(widths):
        t.columns[j].width = Inches(w)
    for i, row in enumerate(rows):
        if len(row) != len(rows[0]):
            raise ReportError(f"{where}: table row {i + 1} has {len(row)} cells but the header has {len(rows[0])}")
        for j, val in enumerate(row):
            cell = t.cell(i, j)
            cell.width = Inches(widths[j])
            p = cell.paragraphs[0]
            p.paragraph_format.space_after = Pt(0)
            p.paragraph_format.line_spacing = 1.0
            if j > 0 and len(rows[0]) == 4:  # the results table: centred numbers
                p.alignment = WD_ALIGN_PARAGRAPH.CENTER
            add_inline(p, val, bold=(i == 0))
            if i == 0:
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


# ---------------------------------------------------------------- build
def section_files() -> list[Path]:
    files = sorted((REPORT / "sections").glob("[0-9][0-9]_*.md"))
    if len(files) != 7:
        raise ReportError(f"docs/report/sections/ must hold 7 files 01_*.md ... 07_*.md; found {len(files)}")
    return files


def source(path: Path) -> list[tuple[str, object]]:
    rel = str(path.relative_to(ROOT))
    return [(k, d) for k, d in blocks(fill(strip_comments(path.read_text()), rel))]


def build(include_optional: bool = True) -> int:
    """Write the .docx and return the number of prose words in the body (paragraphs, not tables)."""
    members = read_contributions()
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
    center = WD_ALIGN_PARAGRAPH.CENTER

    # ---- title page
    para(doc, "", after=0).paragraph_format.space_before = Pt(144)
    prev = None
    for kind, data in source(REPORT / "title.md"):
        if kind == "h1":
            para(doc, data, bold=True, align=center, after=24).runs[0].font.size = Pt(16)
        elif kind == "h2":
            para(doc, data, bold=True, align=center, before=24, after=6)
        elif kind == "special" and data == "members":
            for mem in members:
                who = mem.get("Member") or "TODO: member name"
                if mem.get("Title"):
                    who += f", {mem.get('Title')}"
                para(doc, f"{who} (Role {mem.role}: {ROLE_SHORT[mem.role]})", align=center, after=0)
        elif kind == "para":
            for i, line in enumerate(data):
                gap = 24 if i == 0 and prev not in (None, "h1") else 0
                para(doc, line, align=center, after=0, before=gap)
        else:
            raise ReportError(f"docs/report/title.md: can't use '{kind}' on the title page")
        prev = kind
    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)

    # ---- body
    words = 0
    for path in section_files():
        rel = str(path.relative_to(ROOT))
        prev = None
        for kind, data in source(path):
            if kind == "h1":
                heading(doc, data)
            elif kind == "para":
                text = " ".join(data)
                words += len(text.split())
                para(doc, text, before=6 if prev in ("table", "special") else 0)
            elif kind == "table":
                table(doc, data, rel)
            elif kind == "caption":
                para(doc, data, italic=True, before=3 if prev == "table" else 0)
            elif kind == "figure":
                cap, src, optional = data
                if optional and not include_optional:
                    continue
                if not (ROOT / src).exists():
                    raise ReportError(f"{rel}: figure file {src} does not exist")
                pic = para(doc, align=center, after=0, keep_next=True)
                pic.add_run().add_picture(str(ROOT / src), width=Inches(5.0))
                para(doc, cap, italic=True, align=center)
            elif kind == "special" and data == "contributions_table":
                rows = [["Role", "Member", "Contribution"]]
                rows += [[str(m.role), m.get("Member") or "TODO", m.get("Summary") or "TODO"] for m in members]
                table(doc, rows, "CONTRIBUTIONS.md")
            else:
                raise ReportError(f"{rel}: can't use '{kind}' ({data!r}) in a body section")
            prev = kind

    # ---- references, on their own page
    doc.paragraphs[-1].add_run().add_break(WD_BREAK.PAGE)
    for kind, data in source(REPORT / "references.md"):
        if kind == "h1":
            heading(doc, data)
        elif kind == "caption":
            para(doc, data, italic=True)
        elif kind == "list":
            for ref in data:
                p = para(doc, ref)
                p.paragraph_format.left_indent = Inches(0.5)
                p.paragraph_format.first_line_indent = Inches(-0.5)
        elif kind == "para":
            para(doc, " ".join(data))
        else:
            raise ReportError(f"docs/report/references.md: can't use '{kind}' there")

    OUT_DOCX.parent.mkdir(parents=True, exist_ok=True)
    doc.save(OUT_DOCX)
    return words


SOFFICE_PLACES = [
    "/Applications/LibreOffice.app/Contents/MacOS/soffice",          # mac
    r"C:\Program Files\LibreOffice\program\soffice.exe",           # Windows
    r"C:\Program Files (x86)\LibreOffice\program\soffice.exe",
]
INSTALL_HINT = ("Install LibreOffice (free, libreoffice.org; mac: brew install --cask libreoffice), "
                "then run the build again.")


def find_soffice() -> str | None:
    found = shutil.which("soffice") or shutil.which("libreoffice")
    return found or next((p for p in SOFFICE_PLACES if Path(p).exists()), None)


def render_pdf(soffice: str) -> None:
    with tempfile.TemporaryDirectory() as tmp:
        profile = Path(tmp, "lo").as_uri()  # a throwaway profile: works even if LibreOffice is open
        subprocess.run([soffice, f"-env:UserInstallation={profile}", "--headless",
                        "--convert-to", "pdf", "--outdir", str(OUT_PDF.parent), str(OUT_DOCX)],
                       check=True, capture_output=True, timeout=180)


def page_counts() -> tuple[int, int, int]:
    """(total PDF pages, first body page, References page), read from the PDF with pypdf."""
    from pypdf import PdfReader
    pages = [pg.extract_text() or "" for pg in PdfReader(OUT_PDF).pages]
    first = re.search(r"^# (.+)$", strip_comments(section_files()[0].read_text()), re.M).group(1).strip()
    start = next(i for i, p in enumerate(pages, 1) if first in p)
    refs = next(i for i, p in enumerate(pages, 1) if re.search(r"^\s*References\s*$", p, re.M))
    return len(pages), start, refs


@dataclass
class ReportResult:
    words: int
    total_pages: int = 0
    body_start: int = 0
    refs_page: int = 0
    figure_included: bool = False
    checked: bool = True  # False when LibreOffice is missing: .docx built, PDF and page check skipped

    @property
    def body_pages(self) -> int:
        return self.refs_page - self.body_start

    @property
    def ok(self) -> bool:
        return self.checked and self.body_pages <= MAX_BODY_PAGES


def build_and_check() -> ReportResult:
    """Build with {optional} figures; if the body is over the limit, rebuild without them."""
    soffice = find_soffice()
    if soffice is None:  # still build the .docx, so placeholders and contributions are checked
        return ReportResult(build(include_optional=False), checked=False)
    for include in (True, False):
        words = build(include)
        render_pdf(soffice)
        result = ReportResult(words, *page_counts(), include)
        if result.ok or not include:
            return result
    raise AssertionError("unreachable")


if __name__ == "__main__":
    r = build_and_check()
    if not r.checked:
        print(f"saved {OUT_DOCX.relative_to(ROOT)}; PDF and PAGE LIMIT NOT CHECKED: {INSTALL_HINT}")
        sys.exit(3)
    print(f"saved {OUT_DOCX.relative_to(ROOT)} and {OUT_PDF.relative_to(ROOT)}")
    print(f"optional figure included: {r.figure_included}")
    print(f"body: {r.body_pages} pages (pages {r.body_start}-{r.refs_page - 1}), {r.words} words; "
          f"{r.total_pages} PDF pages in all")
    sys.exit(0 if r.ok else 1)

"""Rebuild every generated deliverable with one command (dev only).

    python scripts/build_deliverables.py

1. Fills every {{placeholder}} from results/metrics.csv (scripts/placeholders.py); an unknown
   placeholder stops the build and names the file.
2. Builds deliverables/RideLink_Presentation.pptx from docs/slides/slides.yaml + docs/slides/notes/.
3. Builds deliverables/RideLink_Report.docx and .pdf from docs/report/ + CONTRIBUTIONS.md.
4. Rewrites the "Team contributions" table in README.md from CONTRIBUTIONS.md.
5. Checks the page limit: the report body (sections 1-7) must fit in 2 pages. Prints the body
   word count and page count.

Exit code: 0 = everything built and the body is within 2 pages
           1 = over the page limit (cut words; never shrink the font, margins or spacing)
           2 = a content error to fix (the message names the file)
           3 = built, but the PDF and page check were skipped because LibreOffice is not installed

Not included (they need a browser and the running app): scripts/take_screenshots.py and
scripts/record_demo.py.

Setup: pip install -r requirements-docs.txt, plus LibreOffice (libreoffice.org) for the PDF and page check.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import build_presentation  # noqa: E402
import build_report  # noqa: E402
from placeholders import PlaceholderError  # noqa: E402

README = ROOT / "README.md"
START, END = "<!-- contributions:start -->", "<!-- contributions:end -->"


def update_readme(members) -> bool:
    """Rewrite the README contributions table between the markers; True if README changed."""
    rows = ["| Role | Member | Owns |", "|---|---|---|"]
    for m in members:
        who = m.get("Member") or "—"
        if m.get("Title"):
            who += f", {m.get('Title')}"
        if m.get("GitHub") and m.get("GitHub") != "—":
            who += f" ({m.get('GitHub')})"
        rows.append(f"| {m.role}. {m.role_name} | {who} | {m.get('Owns') or '—'} |")
    table = "\n".join(rows) + "\n\nEach member's contributions: see [CONTRIBUTIONS.md](CONTRIBUTIONS.md)."

    text = README.read_text()
    if START not in text or END not in text:
        raise build_report.ReportError(f"README.md: the {START} ... {END} markers are missing")
    new = re.sub(re.escape(START) + r".*?" + re.escape(END),
                 lambda _: f"{START}\n{table}\n{END}", text, flags=re.S)
    if new != text:
        README.write_text(new)
    return new != text


def main() -> int:
    try:
        print("1/3 slides: docs/slides/ -> deliverables/RideLink_Presentation.pptx")
        deck, warnings = build_presentation.build()
        build_presentation.OUT.parent.mkdir(parents=True, exist_ok=True)
        deck.prs.save(build_presentation.OUT)
        for w in warnings:
            print("    warning:", w)
        print(f"    {deck.n} slides")

        print("2/3 report: docs/report/ + CONTRIBUTIONS.md -> deliverables/RideLink_Report.docx, .pdf")
        r = build_report.build_and_check()
        if r.checked:
            print(f"    optional figure included: {r.figure_included}")

        print("3/3 README.md: Team contributions table from CONTRIBUTIONS.md")
        changed = update_readme(build_report.read_contributions())
        print("    updated" if changed else "    already up to date")
    except (PlaceholderError, build_report.ReportError, build_presentation.ContentError) as e:
        print(f"\nBUILD FAILED: {e}", file=sys.stderr)
        return 2

    print()
    if not r.checked:
        print(f"Report: .docx built ({r.words} words of prose in the body), but the PDF was not made and the "
              f"PAGE LIMIT WAS NOT CHECKED.\n{build_report.INSTALL_HINT}\n"
              "If you can't install it, say so in your PR; the lead developer runs the check before merging.",
              file=sys.stderr)
        return 3
    print(f"Report body: {r.body_pages} of {build_report.MAX_BODY_PAGES} pages allowed "
          f"(PDF pages {r.body_start}-{r.refs_page - 1} of {r.total_pages}), {r.words} words of prose")
    if not r.ok:
        print("OVER THE PAGE LIMIT: cut words in docs/report/sections/ "
              "(never shrink the font, margins or spacing).", file=sys.stderr)
        return 1
    print("Page limit: OK")
    return 0


if __name__ == "__main__":
    sys.exit(main())

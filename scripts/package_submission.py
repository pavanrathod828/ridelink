"""Build the local submission folder (not committed; it lives outside the repo).

    python scripts/package_submission.py                 # -> ../Submission/ (next to the repo)
    python scripts/package_submission.py --out /some/dir

1. Runs scripts/build_deliverables.py and STOPS if the report's 2-page limit fails (or can't be checked).
2. Copies everything into the folder (re-run it after teammates' PRs merge; it replaces its own contents):

     1_SUBMIT_THIS/RideLink_Report.pdf      the one file Canvas wants
     2_Presentation/                        RideLink_Presentation.pptx, demo_script.md (if it exists), demo_backup.mp4
     3_Editable/RideLink_Report.docx        for last edits / Google Docs
     4_Reference/                           SUBMISSION_CHECKLIST.md, STATUS.md, assignment.md, CONTRIBUTIONS.md,
                                            README.pdf, team_plan.pdf
     SUBMIT_STEPS.md                        what to do, in order, with a live "still TODO" list on top

3. Prints a loud warning if the report still has the [RECORDING LINK] placeholder, and checks that the
   report PDF has a clickable repo link.

Needs requirements-docs.txt, LibreOffice (report PDF), and for README.pdf: the GitHub CLI (`gh`) and
Playwright's Chromium. If those are missing the README.pdf is skipped with a warning.
"""

from __future__ import annotations

import argparse
import re
import shutil
import subprocess
import sys
import urllib.request
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))

import build_report  # noqa: E402

DEFAULT_OUT = ROOT.parent / "Submission"  # ~/Documents/CECS427/Project/Submission, outside the repo
REPO = "pavanrathod828/ridelink"
REPO_URL = f"https://github.com/{REPO}"
PLACEHOLDER = "[RECORDING LINK]"
RED, BOLD, END = "\033[1;31m", "\033[1m", "\033[0m"
OWN_ENTRIES = ["1_SUBMIT_THIS", "2_Presentation", "3_Editable", "4_Reference", "SUBMIT_STEPS.md"]


def loud(msg: str) -> None:
    bar = "!" * 78
    print(f"\n{RED}{bar}\n{msg}\n{bar}{END}\n")


def run(cmd: list[str], **kw) -> subprocess.CompletedProcess:
    return subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, **kw)


# ----------------------------------------------------------------------------- build
def build_deliverables() -> None:
    print("1/5 building deliverables (scripts/build_deliverables.py) ...")
    r = subprocess.run([sys.executable, "scripts/build_deliverables.py"], cwd=ROOT)
    if r.returncode == 1:
        sys.exit(f"{RED}STOP: the report body is over 2 pages. Nothing was packaged.{END}")
    if r.returncode == 3:
        sys.exit(f"{RED}STOP: LibreOffice is missing, so the 2-page limit could not be checked. "
                 f"Install it (libreoffice.org) and re-run.{END}")
    if r.returncode != 0:
        sys.exit(f"{RED}STOP: build_deliverables.py failed (exit {r.returncode}). Nothing was packaged.{END}")


def check_report_pdf(pdf: Path) -> tuple[bool, bool]:
    """(has_recording_placeholder, has_clickable_repo_link) for the built report PDF."""
    from pypdf import PdfReader
    reader = PdfReader(str(pdf))
    text = "\n".join(p.extract_text() or "" for p in reader.pages)
    links = []
    for page in reader.pages:
        for a in page.get("/Annots") or []:
            uri = a.get_object().get("/A", {}).get("/URI")
            if uri:
                links.append(str(uri).rstrip("/"))
    return PLACEHOLDER in text, REPO_URL in links


# ----------------------------------------------------------------------------- README.pdf
def render_readme_pdf(dest: Path) -> str | None:
    """Render README.md like GitHub does (gh api markdown) and print it to PDF with Chromium."""
    md = run(["gh", "api", "markdown", "-f", f"text={(ROOT / 'README.md').read_text()}",
              "-f", "mode=gfm", "-f", f"context={REPO}"])
    if md.returncode != 0:
        return f"README.pdf skipped: `gh api markdown` failed ({md.stderr.strip()[:120]})"
    try:
        css = urllib.request.urlopen("https://cdn.jsdelivr.net/npm/github-markdown-css@5/github-markdown.css",
                                     timeout=15).read().decode()
    except Exception:  # offline: plain, readable fallback
        css = "body{font-family:-apple-system,Helvetica,Arial,sans-serif;line-height:1.5}table{border-collapse:collapse}td,th{border:1px solid #ccc;padding:4px 8px}"
    html = (f'<!doctype html><meta charset="utf-8"><base href="{ROOT.as_uri()}/">'
            f"<style>{css}.markdown-body{{box-sizing:border-box;max-width:900px;margin:0 auto;padding:24px;font-size:14px}}"
            "img{max-width:100%}pre{white-space:pre-wrap}</style>"
            f'<article class="markdown-body">{md.stdout}</article>')
    tmp = ROOT / ".readme_render.html"
    tmp.write_text(html, encoding="utf-8")
    try:
        from playwright.sync_api import sync_playwright
        with sync_playwright() as p:
            b = p.chromium.launch()
            pg = b.new_page()
            pg.goto(tmp.as_uri())
            pg.wait_for_timeout(1500)
            pg.pdf(path=str(dest), format="Letter", print_background=True,
                   margin={"top": "0.5in", "bottom": "0.5in", "left": "0.5in", "right": "0.5in"})
            b.close()
    except Exception as e:  # noqa: BLE001
        return f"README.pdf skipped: Playwright/Chromium failed ({str(e)[:120]}). Run: python -m playwright install chromium"
    finally:
        tmp.unlink(missing_ok=True)
    return None


# ----------------------------------------------------------------------------- live status
def gather_todo(has_placeholder: bool, has_link: bool) -> list[str]:
    todo: list[str] = []
    if has_placeholder:
        todo.append("**Recording link:** the report still says `[RECORDING LINK]` (docs/report/title.md).")
    if not has_link:
        todo.append("**Repo link:** the report PDF has no clickable link to the repo (this is a bug; ask for a fix).")

    for m in build_report.read_contributions():
        missing = [f for f in ("Summary", "What I did myself", "AI assistance I used", "Pull requests") if not m.get(f)]
        who = m.get("Member") or "(nobody named yet)"
        if missing:
            todo.append(f"**CONTRIBUTIONS.md, Role {m.role} ({who}):** still TODO: {', '.join(missing)}.")

    refs = (ROOT / "docs" / "report" / "references.md").read_text()
    unverified = len([ln for ln in refs.split("# References", 1)[-1].splitlines()
                      if ln.startswith("- ") and "[verify]" in ln])
    if unverified:
        todo.append(f"**References:** {unverified} still marked `[verify]` (issue #12, Tejas).")

    part = re.compile(r"<!-- part: Role (\d) \| status: (.*?) -->")
    pending: dict[int, int] = {}
    for f in sorted((ROOT / "docs" / "report" / "sections").glob("*.md")):
        for role, status in part.findall(f.read_text()):
            if not status.startswith("rewritten by"):
                pending[int(role)] = pending.get(int(role), 0) + 1
    if pending:
        todo.append("**Report parts not yet rewritten by their owner:** "
                    + ", ".join(f"Role {r} ({n})" for r, n in sorted(pending.items())) + ".")
    notes = [f.name for f in sorted((ROOT / "docs" / "slides" / "notes").glob("slide*_role*.md"))
             if "status: rewritten by" not in f.read_text()]
    if notes:
        todo.append(f"**Speaker notes not yet rewritten:** {len(notes)} of 18 slides.")

    if "PLACEHOLDER" in (ROOT / "docs" / "assignment.md").read_text():
        todo.append("**docs/assignment.md** is still the placeholder (the real Canvas handout hasn't been pasted).")
    if not (ROOT / "docs" / "demo_script.md").exists():
        todo.append("**docs/demo_script.md** doesn't exist yet (Role 6, Fensi); the folder has no demo script.")

    vis = run(["gh", "repo", "view", REPO, "--json", "visibility", "-q", ".visibility"])
    if vis.returncode == 0 and vis.stdout.strip().upper() != "PUBLIC":
        todo.append("**Repo is private.** Make it public (step 4) so the link in the report works for the grader.")
    prs = run(["gh", "pr", "list", "--state", "open", "--json", "number,title", "-q",
               '.[]|"#\\(.number) \\(.title)"'])
    if prs.returncode == 0 and prs.stdout.strip():
        todo.append("**Open PRs not merged yet** (their work isn't in this package): "
                    + "; ".join(prs.stdout.strip().splitlines()) + ".")
    run(["git", "fetch", "-q", "origin"])
    behind = run(["git", "rev-list", "--count", "HEAD..origin/main"]).stdout.strip()
    if behind not in ("", "0"):
        todo.append(f"**This checkout is {behind} commit(s) behind origin/main.** Run `git pull` and re-run this script.")
    dirty = run(["git", "status", "--porcelain"]).stdout.strip()
    if dirty:
        todo.append("**Uncommitted changes in the repo** are included in this package but not on GitHub.")
    return todo


def submit_steps(todo: list[str], built: str) -> str:
    status = ("\n".join(f"- [ ] {t}" for t in todo)
              if todo else "- Nothing left to do. Everything this script checks is complete.")
    return f"""# Submit RideLink: steps, in order

> **Live status** (generated {built} by `python scripts/package_submission.py`; re-run it to refresh)
>
> Still TODO ({len(todo)}):
>
{chr(10).join('> ' + line if line else '>' for line in status.splitlines())}

**Deadline: Sun Dec 13, 11:59pm.** Final report edit by Sun 6pm. Only the **one PDF**
(`1_SUBMIT_THIS/RideLink_Report.pdf`) goes to Canvas.

## 1. Record the Zoom

All 6 members speak, 15–18 minutes, with the live demo (Fensi). Presenting order: Aryan (Roles 2 and 3),
An (James), Varshal, Fensi (demo), Tejas, Pavan. Aryan hosts it (issue #7). Upload it as a YouTube
**unlisted** video or a Google Drive file shared with **"Anyone with the link"**, then copy the link.
Open the link in a private window to make sure it plays without signing in.

## 2. Put the link in the report

Edit `docs/report/title.md` in the repo and replace `[RECORDING LINK]` with the URL (it becomes
a clickable link automatically). From the repo folder, with the virtual environment active:

```bash
cd ~/Documents/CECS427/Project/ridelink
source .venv/bin/activate
sed -i '' 's|\\[RECORDING LINK\\]|PASTE-THE-URL-HERE|' docs/report/title.md
python scripts/package_submission.py
git add docs/report/title.md && git commit -m "Add recording link" && git push
```

The script rebuilds the report and refreshes this folder. It prints a red warning while the
placeholder is still there.

## 3. Final checks

- Every member's `CONTRIBUTIONS.md` section is filled in (the status list above names who isn't done).
- References are verified: no `[verify]` marks left in `docs/report/references.md` (issue #12).
- The report body is at most 2 pages. The script stops by itself if it isn't, so a finished run means it is.
- Open `1_SUBMIT_THIS/RideLink_Report.pdf` and look at it: title page names everyone, the repo
  and recording links are clickable, the page count is 4 (title, 2 body pages, references).
- Merge the teammates' ready PRs, `git pull`, and re-run this script so the folder has their work.

## 4. Make the repo public

The report links to the repo, and the instructor has to be able to open it (issue #10).
Settings → General → Danger Zone → **Change visibility**, or:

```bash
gh repo edit {REPO} --visibility public --accept-visibility-change-consequences
```

Then open {REPO_URL} in a **private/incognito window** (logged out) and confirm the README renders
and the pictures load.

## 5. Submit on Canvas

Canvas → CECS 427 → Assignments → **Project Submission** → Upload →
`1_SUBMIT_THIS/RideLink_Report.pdf` → **Submit**. The submission counts for the whole group, so only
**one** person submits. Deadline Sun Dec 13, 11:59pm. Check that Turnitin shows the file afterwards.

---
Folder map: `1_SUBMIT_THIS` (upload this), `2_Presentation` (slides, demo script, backup video),
`3_Editable` (Word version of the report), `4_Reference` (checklist, status, handout, contributions,
README as PDF, team plan).
"""


# ----------------------------------------------------------------------------- main
def inside_repo(path: Path) -> bool:
    try:
        path.resolve().relative_to(ROOT)
        return True
    except ValueError:
        return False


def main() -> int:
    ap = argparse.ArgumentParser()
    ap.add_argument("--out", type=Path, default=DEFAULT_OUT)
    ap.add_argument("--skip-build", action="store_true", help="reuse the existing deliverables/ (skips the page check!)")
    args = ap.parse_args()
    out = args.out.expanduser().resolve()

    if inside_repo(out):   # never let the folder get committed
        rel = out.relative_to(ROOT).as_posix()
        gi = ROOT / ".gitignore"
        if rel + "/" not in gi.read_text().splitlines():
            gi.write_text(gi.read_text().rstrip("\n") + f"\n\n# Local submission folder (script output)\n{rel}/\n")
            print(f"added {rel}/ to .gitignore")

    if not args.skip_build:
        build_deliverables()
    d = ROOT / "deliverables"

    print("2/5 checking the report PDF ...")
    has_placeholder, has_link = check_report_pdf(d / "RideLink_Report.pdf")
    if not has_link:
        loud(f"The report PDF has NO clickable link to {REPO_URL}. Check docs/report/title.md "
             f"(the 'Repository:' line) before submitting.")
    if has_placeholder:
        loud(f"THE REPORT STILL SAYS {PLACEHOLDER}.\n"
             f"Record the Zoom, then put its link in docs/report/title.md and re-run this script.\n"
             f"Do NOT submit this PDF to Canvas yet.")

    print(f"3/5 copying into {out} ...")
    out.mkdir(parents=True, exist_ok=True)
    for name in OWN_ENTRIES:
        p = out / name
        shutil.rmtree(p) if p.is_dir() else p.unlink(missing_ok=True)
    for sub in OWN_ENTRIES[:4]:
        (out / sub).mkdir()
    shutil.copy2(d / "RideLink_Report.pdf", out / "1_SUBMIT_THIS" / "RideLink_Report.pdf")
    shutil.copy2(d / "RideLink_Presentation.pptx", out / "2_Presentation")
    shutil.copy2(d / "demo_backup.mp4", out / "2_Presentation")
    if (ROOT / "docs" / "demo_script.md").exists():
        shutil.copy2(ROOT / "docs" / "demo_script.md", out / "2_Presentation")
    shutil.copy2(d / "RideLink_Report.docx", out / "3_Editable")
    ref = out / "4_Reference"
    for src in ("docs/SUBMISSION_CHECKLIST.md", "STATUS.md", "docs/assignment.md", "CONTRIBUTIONS.md", "docs/team_plan.pdf"):
        shutil.copy2(ROOT / src, ref)

    print("4/5 rendering README.pdf ...")
    warn = render_readme_pdf(ref / "README.pdf")
    if warn:
        print(f"  warning: {warn}")

    print("5/5 writing SUBMIT_STEPS.md ...")
    todo = gather_todo(has_placeholder, has_link)
    (out / "SUBMIT_STEPS.md").write_text(submit_steps(todo, datetime.now().strftime("%a %b %d, %H:%M")))

    print(f"\n{BOLD}Package ready: {out}{END}")
    for p in sorted(out.rglob("*")):
        if p.is_file():
            print(f"  {p.relative_to(out)}  ({p.stat().st_size / 1e6:.2f} MB)")
    print(f"\nStill TODO ({len(todo)}):")
    for t in todo:
        print("  -", t.replace("**", ""))
    return 0


if __name__ == "__main__":
    sys.exit(main())

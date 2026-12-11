"""Check that every file path mentioned in the teammate docs exists (run by CI on every push and PR).

    python scripts/check_doc_paths.py

Scans CLAUDE.md, AGENTS.md, docs/prompts/*.md and docs/TEAM_TASKS.md for
  * repo paths such as `app/routing.py`, `docs/report/sections/`, `README.md`
    (anything starting with a top-level folder, or a root file), and
  * relative markdown links such as [TEAM_TASKS.md](../TEAM_TASKS.md#role-3).
Skipped: URLs, absolute paths, patterns (`slideNN_roleN.md`, `roleN.md`, `*`, `<name>`), and the
files teammates create in their own PRs (EXPECTED below). A `::test_name` suffix is ignored.
Exit code 1 lists every missing path with the file and line that mentions it.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DOCS = ["CLAUDE.md", "AGENTS.md", "docs/TEAM_TASKS.md", *sorted(
    str(p.relative_to(ROOT)) for p in (ROOT / "docs" / "prompts").glob("*.md"))]

# Files that teammates add in their own PRs (docs/TEAM_TASKS.md); fine if they don't exist yet.
EXPECTED = {
    "docs/network_stats.md",            # Role 2
    "docs/greedy_trap_walkthrough.md",  # Role 4
    "docs/constricted_set_scarce.md",   # Role 5
    "docs/demo_script.md",              # Role 6
    "results/report_table.md",          # Role 7
}
TOP = r"(?:\.github|app|data|deliverables|docs|frontend|results|scripts|tests)"
ROOT_FILES = r"(?:README|CLAUDE|AGENTS|STATUS|CONTRIBUTIONS)\.md|requirements(?:-dev|-docs)?\.txt"
REPO_PATH = re.compile(rf"(?<![\w./-])({TOP}/[\w./*<>()\-]*|{ROOT_FILES})")
MD_LINK = re.compile(r"\]\(([^)\s]+)\)")
PATTERN = re.compile(r"NN|roleN|<|\*|\.\.\.|…")


def candidates(doc: str):
    text = (ROOT / doc).read_text()
    for lineno, line in enumerate(text.splitlines(), 1):
        for m in REPO_PATH.finditer(line):
            yield lineno, m.group(1), ROOT
        for m in MD_LINK.finditer(line):
            target = m.group(1)
            if not re.match(r"[a-z]+:", target) and not target.startswith("#"):
                yield lineno, target, (ROOT / doc).parent


def clean(path: str) -> str:
    path = path.split("#")[0].split("::")[0]
    path = re.sub(r"\(.*$", "", path)  # "frontend/src/ (App.jsx, ...)"
    return path.rstrip(".,;:)`'\"")


def main() -> int:
    missing = []
    checked = 0
    for doc in DOCS:
        for lineno, raw, base in candidates(doc):
            path = clean(raw)
            if not path or path.startswith("/") or PATTERN.search(path):
                continue
            target = (base / path).resolve()
            rel = target.relative_to(ROOT).as_posix() if target.is_relative_to(ROOT) else str(target)
            checked += 1
            if not target.exists() and rel not in EXPECTED:
                missing.append(f"{doc}:{lineno}: {raw} -> {rel} does not exist")
    for m in missing:
        print(m)
    print(f"checked {checked} path mentions in {len(DOCS)} files: "
          + ("all exist" if not missing else f"{len(missing)} missing"))
    return 1 if missing else 0


if __name__ == "__main__":
    sys.exit(main())

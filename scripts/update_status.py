"""Rewrite the tables in STATUS.md from GitHub and the repo (lead developer; run on an up-to-date main).

    python scripts/update_status.py           (needs the GitHub CLI `gh`, logged in)

Role table, one row per role issue (#1-#6):
  owner       issue assignees; else whoever commented "I'll take this" (marked "claimed"); else TBD
  tasks       ticked / total checkboxes in the issue body
  PR          pull requests that close the issue, mention "#N" in their body, or use a roleN- branch
  section     Y when every report part for the role says "status: rewritten by ..." on this checkout
  notes       Y when every docs/slides/notes/slideNN_roleN.md says "status: rewritten by ..."
  quiz        Y when the issue's quiz checkbox is ticked
Admin table: issues #7 and up, with state and assignees.

Only the text between the <!-- status:... --> markers in STATUS.md is rewritten.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
STATUS = ROOT / "STATUS.md"
SECTIONS = ROOT / "docs" / "report" / "sections"
NOTES = ROOT / "docs" / "slides" / "notes"
ROLE_ISSUES = {2: 1, 3: 2, 4: 3, 5: 4, 6: 5, 7: 6}
PART = re.compile(r"<!-- part: Role (\d) \| status: (.*?) -->")


def gh(*args: str):
    try:
        out = subprocess.run(["gh", *args], cwd=ROOT, capture_output=True, text=True, check=True).stdout
    except FileNotFoundError:
        sys.exit("The GitHub CLI `gh` is not installed: https://cli.github.com")
    except subprocess.CalledProcessError as e:
        sys.exit(f"gh {' '.join(args)} failed:\n{e.stderr.strip()}\n(Run `gh auth login` first.)")
    return json.loads(out)


def part_status(files, role: int) -> str:
    """Y / N / 'k of n' for the role's parts in these files (rewritten = status starts 'rewritten by')."""
    states = [st for f in files for r, st in PART.findall(f.read_text()) if int(r) == role]
    if not states:
        return "-"
    done = sum(st.strip().startswith("rewritten by") for st in states)
    return "Y" if done == len(states) else ("N" if done == 0 else f"{done} of {len(states)}")


def checkboxes(body: str) -> tuple[int, int, bool]:
    boxes = re.findall(r"^\s*- \[( |x|X)\] (.*)$", body or "", re.M)
    done = sum(mark.lower() == "x" for mark, _ in boxes)
    quiz = any(mark.lower() == "x" and "quiz" in text.lower() for mark, text in boxes)
    return done, len(boxes), quiz


def owner(issue: dict) -> str:
    """Assignee(s) plus the name in the issue title "... (Full Name)"; else a claim comment; else TBD."""
    named = re.search(r"\(((?:[^()]|\([^()]*\))+)\)\s*$", issue.get("title", ""))  # allows "An (James) Nguyen"
    name = named.group(1) if named else ""
    if issue["assignees"]:
        who = ", ".join("@" + a["login"] for a in issue["assignees"])
        return f"{name} ({who})" if name else who
    if name:
        return name
    for c in issue.get("comments", []):
        if re.search(r"i'?ll take (this|it)", c.get("body", ""), re.I):
            return f"@{c['author']['login']} (claimed)"
    return "TBD"


def linked_prs(n: int, role: int | None, issue: dict, prs: list[dict]) -> str:
    nums = {p["number"] for p in issue.get("closedByPullRequestsReferences", []) or []}
    for p in prs:
        if re.search(rf"#{n}\b", p.get("body") or "") or (role and p["headRefName"].startswith(f"role{role}-")):
            nums.add(p["number"])
    by_num = {p["number"]: p for p in prs}
    out = []
    for k in sorted(nums):
        p = by_num.get(k)
        state = ("merged" if p and p.get("mergedAt") else (p["state"].lower() if p else "?"))
        out.append(f"[#{k}](https://github.com/pavanrathod828/ridelink/pull/{k}) {state}")
    return ", ".join(out) or "none"


def replace_block(text: str, name: str, body: str) -> str:
    start, end = f"<!-- status:{name}:start -->", f"<!-- status:{name}:end -->"
    if start not in text or end not in text:
        sys.exit(f"STATUS.md is missing the {start} ... {end} markers")
    return re.sub(re.escape(start) + r".*?" + re.escape(end), lambda _: f"{start}\n{body}\n{end}", text, flags=re.S)


def main() -> None:
    fields = "number,title,state,assignees,body,comments,labels,closedByPullRequestsReferences"
    issues = {i["number"]: i for i in gh("issue", "list", "--state", "all", "--limit", "200", "--json", fields)}
    prs = gh("pr", "list", "--state", "all", "--limit", "200",
             "--json", "number,title,state,body,headRefName,mergedAt")
    sections = sorted(SECTIONS.glob("*.md"))
    url = "https://github.com/pavanrathod828/ridelink/issues"

    rows = ["| Role | Owner | Issue | Tasks done | PR | Section rewritten | Notes edited | Quiz passed |",
            "|---|---|---|---|---|---|---|---|"]
    for role, n in ROLE_ISSUES.items():
        iss = issues.get(n)
        if iss is None:
            rows.append(f"| {role} | ? | #{n} missing | | | | | |")
            continue
        done, total, quiz = checkboxes(iss["body"])
        title = re.sub(r"^Role \d+\s*[—-]\s*", "", iss["title"])
        state = "" if iss["state"] == "OPEN" else " (closed)"
        rows.append(f"| {role}: {title} | {owner(iss)} | [#{n}]({url}/{n}){state} | {done}/{total} | "
                    f"{linked_prs(n, role, iss, prs)} | {part_status(sections, role)} | "
                    f"{part_status(sorted(NOTES.glob(f'slide*_role{role}.md')), role)} | {'Y' if quiz else 'N'} |")

    admin = ["| Issue | Item | State | Assignee |", "|---|---|---|---|"]
    for n in sorted(k for k in issues if k > max(ROLE_ISSUES.values())):
        iss = issues[n]
        who = ", ".join("@" + a["login"] for a in iss["assignees"]) or "unassigned"
        done, total, _ = checkboxes(iss["body"])
        progress = f" ({done}/{total} ticked)" if total else ""
        admin.append(f"| [#{n}]({url}/{n}) | {iss['title']} | {iss['state'].lower()}{progress} | {who} |")

    text = STATUS.read_text()
    text = replace_block(text, "roles", "\n".join(rows))
    text = replace_block(text, "admin", "\n".join(admin))
    stamp = f"_Tables last updated: {datetime.now():%a %b %d, %Y %H:%M} by `python scripts/update_status.py`._"
    text = re.sub(r"^_Tables last updated:.*$", lambda _: stamp, text, flags=re.M)
    STATUS.write_text(text)
    print("\n".join(rows + [""] + admin))


if __name__ == "__main__":
    main()

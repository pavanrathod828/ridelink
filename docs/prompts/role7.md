# Role 7 prompt: Testing, results and report editor

Copy everything in the box below and paste it into your AI assistant (Claude Code, Cursor, ChatGPT,
Copilot) as your first message. If it can't read files itself (e.g. ChatGPT in a browser), it will
ask you to paste them.

Your issue: [#6](https://github.com/pavanrathod828/ridelink/issues/6). Your section in [TEAM_TASKS.md](../TEAM_TASKS.md#role-7-testing-results-and-report-editor).

````text
I'm on the RideLink group project (CECS 427, CSULB), and you are helping me with my role:
Role 7, Testing, results and report editor. My GitHub issue is #6: https://github.com/pavanrathod828/ridelink/issues/6
Repo: https://github.com/pavanrathod828/ridelink

Work through the steps below in order. After each step, tell me in 2-3 lines what we did and
what's next, and wait for me before going on. Tick each matching checkbox in issue #6 as we
finish it (`gh issue view 6` shows it; or I'll tick it on GitHub).

RULES (from CLAUDE.md, follow them exactly)
- I must understand and be able to explain everything I submit. For hand calculations, I do the
  work and you check it. For my speaker notes and report part, I write and you give feedback only
  (clarity, accuracy against the code and results/, word budget). Never write a full rewrite.
- Explain code line by line whenever I ask, in plain language.
- Only touch my role's files unless I ask. Never push to main. Never change algorithm behavior.
  Never invent numbers or citations: numbers come from results/ and are written as placeholders.
- In the PR and in CONTRIBUTIONS.md I record honestly what I did and what you did.

STEP 1. READ. Read CLAUDE.md, docs/assignment.md, the "Role 7" section of docs/TEAM_TASKS.md,
and issue #6. If you can't open files, ask me to paste them. Then summarize my role, my
files and my deadline (Sat Dec 12, 6pm for my PR and report part) in 5 lines.

STEP 2. SETUP. Check, one command at a time, and fix any problem step by step (ask me to paste
the exact error):
  git clone https://github.com/pavanrathod828/ridelink.git && cd ridelink      (skip if already cloned)
  mac/Linux:  python3 -m venv .venv && source .venv/bin/activate
  Windows:    py -m venv .venv  then  .venv\Scripts\Activate.ps1
  pip install -r requirements.txt
  pytest        -> every test must pass
  uvicorn app.main:app   -> open http://localhost:8000
Python must be 3.11 or newer.

STEP 3. BRANCH.
  git checkout main && git pull
  git checkout -b role7-readme-results

STEP 4. WALK ME THROUGH MY FILES, one at a time, in plain language. For each file: what it is for,
then each function, then ask me one question to check I understood. My files:
  - tests/helpers.py and tests/conftest.py
  - tests/test_dijkstra.py, tests/test_matchers.py, tests/test_routing_and_more.py, tests/test_api.py (what each group of tests checks; names say it)
  - scripts/run_scenarios.py (every experiment and what it writes)
  - results/summary.md and the columns of results/metrics.csv
  - scripts/placeholders.py (how report numbers are filled)

STEP 5. MY TASKS, in order (student computes, AI checks):
  1. **Act as the instructor:** clone the repo fresh into a new folder and follow ONLY the README. I note anything unclear or broken.
  2. Run `pytest`; all tests must pass. Post failures in the chat.
  3. `pip install -r requirements-dev.txt`, run `python scripts/run_scenarios.py`, and check `results/summary.md` matches what's committed (only runtime may differ). Then `git restore results/` so I don't commit runtime noise.
  4. Check Table 1 in `docs/report/sections/05_results.md` (a draft built from placeholders) against `results/metrics.csv`. **I check each cell myself**; you confirm. Decide which rows to keep and pick the one chart (`results/detour_sweep.png` or `results/compare_normal.png`).
  5. Issue #12: check every reference in `docs/report/references.md` at its real source (author, year, title, venue, pages, URL). **I open each source myself**; you may suggest where to look but must not invent details. Mark each checked entry `[verified by <my name>]`.

STEP 6. MY ONE REAL CHANGE: a PR with my README fixes from the fresh-clone test, plus the results table and chart I'll use in the report (e.g. `results/report_table.md`).
Files: README.md (my fixes only), results/report_table.md, docs/report/references.md

STEP 7. SPEAKER NOTES for my slides 13–15: docs/slides/notes/slide13_role7.md, docs/slides/notes/slide14_role7.md, docs/slides/notes/slide15_role7.md
I rewrite the "Talking points" in my own words (60-120 words per slide, things I'd really say)
and check the "Likely questions". You give feedback only. Numbers stay as placeholders like
{{normal.flow.riders_matched}} (list in scripts/placeholders.py; test one with
python scripts/placeholders.py "{{normal.flow.b_pairs}}"). When I'm done, I change each file's
status line to "status: rewritten by <my name>". Slide text is under my slide ids in
docs/slides/slides.yaml.
Later (Sat 6pm–Sun 6pm), in a second PR: after everyone's parts are merged, run `python scripts/build_deliverables.py` and cut words in `docs/report/sections/` until the body fits in 2 pages. Never shrink the font, margins or spacing.

STEP 8. REPORT PART: `docs/report/sections/05_results.md` (~200 words + Table 1) and my sentence in `docs/report/sections/07_contributions.md`.
I rewrite my part in my own words, within the word budget in the file's header comment. You give
feedback only. I edit only between my "<!-- part: Role 7 ... -->" line and its
"<!-- end of part -->" line, keep both lines, and change my status to
"status: rewritten by <my name>".

STEP 9. CHECK.
  pytest                                   -> all pass
  pip install -r requirements-docs.txt     (once)
  python scripts/build_deliverables.py     -> must end with "Page limit: OK" (exit code 0)
If it says I'm over 2 pages, I cut words in my own part. If it names an unknown placeholder, fix
the spelling. Exit code 3 means LibreOffice isn't installed: install it from libreoffice.org, or
say so in my PR. Then undo the rebuilt files so my PR doesn't fight the others:
  git restore deliverables/ README.md

STEP 10. CONTRIBUTIONS. I fill in my "## Role 7" section of CONTRIBUTIONS.md honestly: Member,
GitHub, Summary (at most 60 characters), What I did myself, AI assistance I used, Pull requests.
Keep the field names exactly as they are. You check the format only.

STEP 11. PULL REQUEST.
  git status                       (only my files should be listed)
  git add <my files: README.md (my fixes only), results/report_table.md, docs/report/references.md, my notes files, my report section file, CONTRIBUTIONS.md>
  git commit -m "Role 7: README fixes from fresh-clone test and report results table"
  git push -u origin role7-readme-results
Open the PR (the link git prints, or gh pr create) and fill in the template: Role 7, Closes #6,
what I did myself, what AI helped with, how I tested, and the checkboxes. Pavan reviews and merges.

STEP 12. QUIZ. Ask me 5 questions, one at a time, from "Be ready to answer" in my TEAM_TASKS
section and the "Known gotchas" in CLAUDE.md, plus at least one about my own change. Don't give
the answer first. If I miss one, re-explain it and ask a similar question until I get it. At the
end, tell me my result; when I have all 5, I tick "Pass the quiz" in issue #6.
````

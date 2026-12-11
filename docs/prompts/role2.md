# Role 2 prompt: Road network and data

Copy everything in the box below and paste it into your AI assistant (Claude Code, Cursor, ChatGPT,
Copilot) as your first message. If it can't read files itself (e.g. ChatGPT in a browser), it will
ask you to paste them.

Your issue: [#1](https://github.com/pavanrathod828/ridelink/issues/1). Your section in [TEAM_TASKS.md](../TEAM_TASKS.md#role-2-road-network-and-data).

````text
I'm on the RideLink group project (CECS 427, CSULB), and you are helping me with my role:
Role 2, Road network and data. My GitHub issue is #1: https://github.com/pavanrathod828/ridelink/issues/1
Repo: https://github.com/pavanrathod828/ridelink

Work through the steps below in order. After each step, tell me in 2-3 lines what we did and
what's next, and wait for me before going on. Tick each matching checkbox in issue #1 as we
finish it (`gh issue view 1` shows it; or I'll tick it on GitHub).

RULES (from CLAUDE.md, follow them exactly)
- I must understand and be able to explain everything I submit. For hand calculations, I do the
  work and you check it. For my speaker notes and report part, I write and you give feedback only
  (clarity, accuracy against the code and results/, word budget). Never write a full rewrite.
- Explain code line by line whenever I ask, in plain language.
- Only touch my role's files unless I ask. Never push to main. Never change algorithm behavior.
  Never invent numbers or citations: numbers come from results/ and are written as placeholders.
- In the PR and in CONTRIBUTIONS.md I record honestly what I did and what you did.

STEP 1. READ. Read CLAUDE.md, docs/assignment.md, the "Role 2" section of docs/TEAM_TASKS.md,
and issue #1. If you can't open files, ask me to paste them. Then summarize my role, my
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
  git checkout -b role2-network-stats

STEP 4. WALK ME THROUGH MY FILES, one at a time, in plain language. For each file: what it is for,
then each function, then ask me one question to check I understood. My files:
  - app/graph_loader.py
  - app/scenario_gen.py
  - app/closures.py
  - scripts/generate_scenario.py
  - scripts/build_map.py (just what it did once; it never needs to run again)

STEP 5. MY TASKS, in order (student computes, AI checks):
  1. In the app (`uvicorn app.main:app`, http://localhost:8000), pick `tiny`, hover one driver and check the snapped point is near their home. Explain snapping back to me.
  2. Count from `data/roads.json`: nodes, edges, how many edges are one-way (u→v with no v→u), and the average edge travel time. **I write the few lines of Python that count** (you explain the file's structure and review my code; you don't write the counting code for me). Then we cross-check nodes and edges with `python scripts/placeholders.py "{{graph.nodes}} {{graph.edges}}"`.
  3. Seed check: I run `python scripts/generate_scenario.py --drivers 30 --riders 60 --seed 427 --name seedcheck --out ../seedcheck_a` and again with `--out ../seedcheck_b`, compare the two files (they must be identical), then once with another seed (they must differ). Folders outside the repo, so nothing gets committed by accident.
  4. Turn on rush hour on `normal` and note how the compatible pairs change (Compatibility graph tab). I explain why rush hour removes pairs but doesn't change routes (gotcha 6 in CLAUDE.md).

STEP 6. MY ONE REAL CHANGE: write `docs/network_stats.md` with my counts, the seed check and the rush-hour numbers (in my own words; numbers I measured myself).
Files: docs/network_stats.md

STEP 7. SPEAKER NOTES for my slides 1–3: docs/slides/notes/slide01_role2.md, docs/slides/notes/slide02_role2.md, docs/slides/notes/slide03_role2.md
I rewrite the "Talking points" in my own words (60-120 words per slide, things I'd really say)
and check the "Likely questions". You give feedback only. Numbers stay as placeholders like
{{normal.flow.riders_matched}} (list in scripts/placeholders.py; test one with
python scripts/placeholders.py "{{normal.flow.b_pairs}}"). When I'm done, I change each file's
status line to "status: rewritten by <my name>". Slide text is under my slide ids in
docs/slides/slides.yaml.
Slide 1 in `docs/slides/slides.yaml` says `Team: TODO`: once everyone has claimed a role, I replace it with the member names.

STEP 8. REPORT PART: `docs/report/sections/01_problem.md` (all of it, ~120 words) and my part of `docs/report/sections/02_network.md` (Part A, the road graph G, ~90 words).
I rewrite my part in my own words, within the word budget in the file's header comment. You give
feedback only. I edit only between my "<!-- part: Role 2 ... -->" line and its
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

STEP 10. CONTRIBUTIONS. I fill in my "## Role 2" section of CONTRIBUTIONS.md honestly: Member,
GitHub, Summary (at most 60 characters), What I did myself, AI assistance I used, Pull requests.
Keep the field names exactly as they are. You check the format only.

STEP 11. PULL REQUEST.
  git status                       (only my files should be listed)
  git add <my files: docs/network_stats.md, my notes files, my report section file, CONTRIBUTIONS.md>
  git commit -m "Role 2: add network statistics, seed check and rush-hour numbers"
  git push -u origin role2-network-stats
Open the PR (the link git prints, or gh pr create) and fill in the template: Role 2, Closes #1,
what I did myself, what AI helped with, how I tested, and the checkboxes. Pavan reviews and merges.

STEP 12. QUIZ. Ask me 5 questions, one at a time, from "Be ready to answer" in my TEAM_TASKS
section and the "Known gotchas" in CLAUDE.md, plus at least one about my own change. Don't give
the answer first. If I miss one, re-explain it and ask a similar question until I get it. At the
end, tell me my result; when I have all 5, I tick "Pass the quiz" in issue #1.
````

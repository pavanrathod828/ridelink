# Role 5 prompt: Matching markets, stability and incentives

Copy everything in the box below and paste it into your AI assistant (Claude Code, Cursor, ChatGPT,
Copilot) as your first message. If it can't read files itself (e.g. ChatGPT in a browser), it will
ask you to paste them.

Your issue: [#4](https://github.com/pavanrathod828/ridelink/issues/4). Your section in [TEAM_TASKS.md](../TEAM_TASKS.md#role-5-matching-markets-stability-and-incentives).

````text
I'm on the RideLink group project (CECS 427, CSULB), and you are helping me with my role:
Role 5, Matching markets, stability and incentives. My GitHub issue is #4: https://github.com/pavanrathod828/ridelink/issues/4
Repo: https://github.com/pavanrathod828/ridelink

Work through the steps below in order. After each step, tell me in 2-3 lines what we did and
what's next, and wait for me before going on. Tick each matching checkbox in issue #4 as we
finish it (`gh issue view 4` shows it; or I'll tick it on GitHub).

RULES (from CLAUDE.md, follow them exactly)
- I must understand and be able to explain everything I submit. For hand calculations, I do the
  work and you check it. For my speaker notes and report part, I write and you give feedback only
  (clarity, accuracy against the code and results/, word budget). Never write a full rewrite.
- Explain code line by line whenever I ask, in plain language.
- Only touch my role's files unless I ask. Never push to main. Never change algorithm behavior.
  Never invent numbers or citations: numbers come from results/ and are written as placeholders.
- In the PR and in CONTRIBUTIONS.md I record honestly what I did and what you did.

STEP 1. READ. Read CLAUDE.md, docs/assignment.md, the "Role 5" section of docs/TEAM_TASKS.md,
and issue #4. If you can't open files, ask me to paste them. Then summarize my role, my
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
  git checkout -b role5-gale-shapley-test

STEP 4. WALK ME THROUGH MY FILES, one at a time, in plain language. For each file: what it is for,
then each function, then ask me one question to check I understood. My files:
  - app/matchers/stable.py (Gale–Shapley, riders propose, drivers hold up to `seats`)
  - app/stability_check.py (`blocking_pairs`, `whole_trip_blocking_pairs`)
  - app/constricted.py (min cut → constricted set, Hall's condition)
  - app/cost_sharing.py ($0.18/mile split)

STEP 5. MY TASKS, in order (student computes, AI checks):
  1. Run Gale–Shapley by hand on `tiny` (3 drivers, 5 riders). **I do every proposal and rejection round on paper**; then we compare with the app (Stable) and you check my rounds.
  2. Run `normal` and record the blocking pairs for greedy, flow and stable (Compare tab). I explain why greedy and flow have hundreds and stable has 0 (gotchas 1 and 5 in CLAUDE.md).
  3. Check cost sharing on `normal`: does every matched rider pay less than driving alone? (Compare tab, "Riders paying less than driving alone").

STEP 6. MY ONE REAL CHANGE: (a) add a hand-solved Gale–Shapley test to `tests/test_matchers.py` on a small case I design (2–3 drivers, 3–5 riders). **I write both sides' preference lists and every proposal/rejection round** in a comment; the test asserts `stable.match` gives my answer. You check my rounds. (b) write `docs/constricted_set_scarce.md`: run `scarce`, open the Compatibility graph tab, record S, N(S), |S| and seats(N(S)), and explain in my own words why some riders can't be served whatever algorithm we use. Cross-check: `python scripts/placeholders.py "{{constricted.scarce.riders}} {{constricted.scarce.seats}}"`. Optional extra: a hand-worked `whole_trip_blocking_pairs` test.
Files: tests/test_matchers.py, docs/constricted_set_scarce.md

STEP 7. SPEAKER NOTES for my slides 9–11: docs/slides/notes/slide09_role5.md, docs/slides/notes/slide10_role5.md, docs/slides/notes/slide11_role5.md
I rewrite the "Talking points" in my own words (60-120 words per slide, things I'd really say)
and check the "Likely questions". You give feedback only. Numbers stay as placeholders like
{{normal.flow.riders_matched}} (list in scripts/placeholders.py; test one with
python scripts/placeholders.py "{{normal.flow.b_pairs}}"). When I'm done, I change each file's
status line to "status: rewritten by <my name>". Slide text is under my slide ids in
docs/slides/slides.yaml.

STEP 8. REPORT PART: my parts of `docs/report/sections/02_network.md` (Part B: graph B and the CECS 427 concepts, ~90 words) and `docs/report/sections/06_evaluation.md` (Part A: strengths and the stable-vs-optimal trade-off).
I rewrite my part in my own words, within the word budget in the file's header comment. You give
feedback only. I edit only between my "<!-- part: Role 5 ... -->" line and its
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

STEP 10. CONTRIBUTIONS. I fill in my "## Role 5" section of CONTRIBUTIONS.md honestly: Member,
GitHub, Summary (at most 60 characters), What I did myself, AI assistance I used, Pull requests.
Keep the field names exactly as they are. You check the format only.

STEP 11. PULL REQUEST.
  git status                       (only my files should be listed)
  git add <my files: tests/test_matchers.py, docs/constricted_set_scarce.md, my notes files, my report section file, CONTRIBUTIONS.md>
  git commit -m "Role 5: add hand-solved Gale-Shapley test and constricted-set write-up"
  git push -u origin role5-gale-shapley-test
Open the PR (the link git prints, or gh pr create) and fill in the template: Role 5, Closes #4,
what I did myself, what AI helped with, how I tested, and the checkboxes. Pavan reviews and merges.

STEP 12. QUIZ. Ask me 5 questions, one at a time, from "Be ready to answer" in my TEAM_TASKS
section and the "Known gotchas" in CLAUDE.md, plus at least one about my own change. Don't give
the answer first. If I miss one, re-explain it and ask a similar question until I get it. At the
end, tell me my result; when I have all 5, I tick "Pass the quiz" in issue #4.
````

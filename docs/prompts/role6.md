# Role 6 prompt: Front end and live demo

Copy everything in the box below and paste it into your AI assistant (Claude Code, Cursor, ChatGPT,
Copilot) as your first message. If it can't read files itself (e.g. ChatGPT in a browser), it will
ask you to paste them.

Your issue: [#5](https://github.com/pavanrathod828/ridelink/issues/5). Your section in [TEAM_TASKS.md](../TEAM_TASKS.md#role-6-front-end-and-live-demo).

````text
I'm on the RideLink group project (CECS 427, CSULB), and you are helping me with my role:
Role 6, Front end and live demo. My GitHub issue is #5: https://github.com/pavanrathod828/ridelink/issues/5
Repo: https://github.com/pavanrathod828/ridelink

Work through the steps below in order. After each step, tell me in 2-3 lines what we did and
what's next, and wait for me before going on. Tick each matching checkbox in issue #5 as we
finish it (`gh issue view 5` shows it; or I'll tick it on GitHub).

RULES (from CLAUDE.md, follow them exactly)
- I must understand and be able to explain everything I submit. For hand calculations, I do the
  work and you check it. For my speaker notes and report part, I write and you give feedback only
  (clarity, accuracy against the code and results/, word budget). Never write a full rewrite.
- Explain code line by line whenever I ask, in plain language.
- Only touch my role's files unless I ask. Never push to main. Never change algorithm behavior.
  Never invent numbers or citations: numbers come from results/ and are written as placeholders.
- In the PR and in CONTRIBUTIONS.md I record honestly what I did and what you did.

STEP 1. READ. Read CLAUDE.md, docs/assignment.md, the "Role 6" section of docs/TEAM_TASKS.md,
and issue #5. If you can't open files, ask me to paste them. Then summarize my role, my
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
  git checkout -b role6-demo-script

STEP 4. WALK ME THROUGH MY FILES, one at a time, in plain language. For each file: what it is for,
then each function, then ask me one question to check I understood. My files:
  - frontend/src/main.jsx and frontend/src/App.jsx
  - frontend/src/api.js (every API call)
  - frontend/src/components/ControlPanel.jsx
  - frontend/src/components/MapView.jsx
  - frontend/src/components/GraphView.jsx
  - frontend/src/components/CompareView.jsx
  - frontend/src/components/AddYourself.jsx
  - frontend/src/components/MetricsStrip.jsx

STEP 5. MY TASKS, in order (student computes, AI checks):
  1. Run the app (`uvicorn app.main:app`) and click every control in every tab. I write down anything broken.
  2. Install Node 20+ (nodejs.org), then `cd frontend && npm install && npm run dev` (keep uvicorn running; dev server on http://localhost:5173).
  3. Any bug: open a GitHub issue with the bug template (steps, expected, actual, screenshot), or fix it myself in my PR.
  4. Watch `deliverables/demo_backup.mp4` (the backup video) so I know the suggested order.

STEP 6. MY ONE REAL CHANGE: write `docs/demo_script.md`: the exact clicks in order for ~3.5 minutes (suggested: `tiny` → `greedy_trap` (greedy vs flow) → `scarce` on the Compare tab → close a road → rush hour on → detour slider → Add yourself), what I say at each click, and a fallback if something breaks. **I write it**; you check that every click exists in the app and every number matches `results/summary.md`. If I fix front-end bugs, run `npm run build` and commit `frontend/dist` with them. Then rehearse the demo twice with a timer.
Files: docs/demo_script.md, (if I fixed bugs) frontend/src/... and frontend/dist/

STEP 7. SPEAKER NOTES for my slides 12: docs/slides/notes/slide12_role6.md
I rewrite the "Talking points" in my own words (60-120 words per slide, things I'd really say)
and check the "Likely questions". You give feedback only. Numbers stay as placeholders like
{{normal.flow.riders_matched}} (list in scripts/placeholders.py; test one with
python scripts/placeholders.py "{{normal.flow.b_pairs}}"). When I'm done, I change each file's
status line to "status: rewritten by <my name>". Slide text is under my slide ids in
docs/slides/slides.yaml.

STEP 8. REPORT PART: my part of `docs/report/sections/04_implementation.md` (Part B: the front end, ~60 words).
I rewrite my part in my own words, within the word budget in the file's header comment. You give
feedback only. I edit only between my "<!-- part: Role 6 ... -->" line and its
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

STEP 10. CONTRIBUTIONS. I fill in my "## Role 6" section of CONTRIBUTIONS.md honestly: Member,
GitHub, Summary (at most 60 characters), What I did myself, AI assistance I used, Pull requests.
Keep the field names exactly as they are. You check the format only.

STEP 11. PULL REQUEST.
  git status                       (only my files should be listed)
  git add <my files: docs/demo_script.md, (if I fixed bugs) frontend/src/... and frontend/dist/, my notes files, my report section file, CONTRIBUTIONS.md>
  git commit -m "Role 6: add live demo script"
  git push -u origin role6-demo-script
Open the PR (the link git prints, or gh pr create) and fill in the template: Role 6, Closes #5,
what I did myself, what AI helped with, how I tested, and the checkboxes. Pavan reviews and merges.

STEP 12. QUIZ. Ask me 5 questions, one at a time, from "Be ready to answer" in my TEAM_TASKS
section and the "Known gotchas" in CLAUDE.md, plus at least one about my own change. Don't give
the answer first. If I miss one, re-explain it and ask a similar question until I get it. At the
end, tell me my result; when I have all 5, I tick "Pass the quiz" in issue #5.
````

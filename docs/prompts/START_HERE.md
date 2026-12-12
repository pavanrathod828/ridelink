# Start here (teammates)

Welcome to RideLink. The app is built and tested. You own one part of it: you'll understand it,
make one real change, rewrite your speaker notes and report part in your own words, and pass a
short quiz. Your own AI assistant can walk you through all of it. This page takes about 15 minutes.

**Deadline:** your PR and report part by **Sat Dec 12, 6:00pm**. All dates are in
[STATUS.md](../../STATUS.md).

## 1. Accept the invite

Check your email (or https://github.com/notifications) for the invitation to
`pavanrathod828/ridelink` and accept it. No invite? Message Pavan your GitHub username.

## 2. Install the tools (once)

* **Git:** https://git-scm.com/downloads
* **Python 3.11 or newer:** https://www.python.org/downloads/ (Windows: tick "Add python.exe to
  PATH")
* **LibreOffice** (free, https://www.libreoffice.org/download/), so you can check the report still
  fits in 2 pages. Optional, but without it you'll have to say so in your PR.
* Role 6 only: **Node.js 20+** (https://nodejs.org).
* Optional: the GitHub CLI `gh` (https://cli.github.com), so your AI can read your issue.

## 3. Clone and set up

mac / Linux:

```bash
git clone https://github.com/pavanrathod828/ridelink.git
cd ridelink
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
pytest                      # every test should pass
uvicorn app.main:app        # open http://localhost:8000, Ctrl+C to stop
```

Windows (PowerShell):

```powershell
git clone https://github.com/pavanrathod828/ridelink.git
cd ridelink
py -m venv .venv
.venv\Scripts\Activate.ps1  # if blocked: Set-ExecutionPolicy -Scope CurrentUser RemoteSigned
pip install -r requirements.txt
pytest
uvicorn app.main:app
```

Stuck? Paste the exact error into your AI assistant together with this page.

## 4. Find your role

Roles are assigned by the lead developer; you don't need to claim one. The table in
[TEAM_TASKS.md](../TEAM_TASKS.md#team-roles-and-presentation-order) and [STATUS.md](../../STATUS.md)
show who has which role, and your name is in the title of your role's issue. Aryan Lakhani is the
team lead: he hosts the Zoom recording and collects the report sections.

| Role | Issue | Prompt to paste |
|---|---|---|
| 2: Road network and data | [#1](https://github.com/pavanrathod828/ridelink/issues/1) | [role2.md](role2.md) |
| 3: Shortest paths and the compatibility graph | [#2](https://github.com/pavanrathod828/ridelink/issues/2) | [role3.md](role3.md) |
| 4: Greedy, min-cost flow, route repair | [#3](https://github.com/pavanrathod828/ridelink/issues/3) | [role4.md](role4.md) |
| 5: Stability and incentives | [#4](https://github.com/pavanrathod828/ridelink/issues/4) | [role5.md](role5.md) |
| 6: Front end and live demo | [#5](https://github.com/pavanrathod828/ridelink/issues/5) | [role6.md](role6.md) |
| 7: Testing, results and report editor | [#6](https://github.com/pavanrathod828/ridelink/issues/6) | [role7.md](role7.md) |

## 5. Paste your role prompt into your AI

Open your role's prompt file above, copy the whole box, and paste it into your AI assistant
(Claude Code, Cursor, ChatGPT, Copilot) as the first message. If it can read the repo (Claude
Code, Cursor, Copilot in your editor), open it in the `ridelink` folder first. It already knows
the rules from [CLAUDE.md](../../CLAUDE.md) / `AGENTS.md`.

It will take you through 12 steps: read, set up, branch, learn your files, do your tasks, make
your one real change, rewrite your notes and report part, check, fill in
[CONTRIBUTIONS.md](../../CONTRIBUTIONS.md), open your PR, and a 5-question quiz.

## The rules, in short

* **You do the thinking.** Hand calculations are yours; the AI checks them. Your notes and report
  part are in your own words; the AI gives feedback, not rewrites. The report goes through
  Turnitin, and you must be able to explain everything you submit.
* **Never push to `main`.** Work on a branch `roleN-topic` and open a pull request. Pavan merges.
* **Never type a result.** Numbers in the report and slides are placeholders such as
  `{{normal.flow.riders_matched}}`, filled from `results/metrics.csv`.
* **Be honest** in your PR and CONTRIBUTIONS.md about what you did and what the AI did.

You're done when everything in the "Definition of done" in your issue is ticked.

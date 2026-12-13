# Contributions

One section per member. **Each member writes their own section, in their own PR**, and lists only
what really happened: what you did yourself, and what an AI assistant did for you. The course
requires honest contribution records (see [docs/assignment.md](docs/assignment.md)).

`python scripts/build_deliverables.py` reads this file to fill:

* the report's Team Contributions table (from **Summary**: at most 60 characters, so it fits on one line;
  the report body must stay within 2 pages);
* the group-members list on the report's title page (from **Member**);
* the Team contributions table in [README.md](README.md).

Keep the field names (`- **Member:**` and the others) exactly as they are, because the builder
looks for them. `Title` is optional (team lead, lead developer); it is shown next to the member's
name. `—` under GitHub means the member has no GitHub account.

## Role 1: Lead developer and integration

- **Member:** Pavan Rathod
- **GitHub:** @pavanrathod828
- **Title:** Lead developer
- **Owns:** whole repo, `app/main.py`, `app/pipeline.py`, README, submission
- **Summary:** AI build, repo, deliverables, talk script; slides 16–18
- **What I did myself:** I directed the build with Claude Code, reviewed it, and set up the repo,
  issues and deliverables. In detail: planned the project and the team roles, and directed the build with
  Claude Code through written prompts (`docs/ai_build_prompt.md` and follow-up requests: iterative
  route repair for all matchers, blocking pairs counted on the final matching, the whole-trip
  blocking-pair column). Reviewed the code, tests and results it produced, ran the app and the
  tests, and decided what to fix. Set up the repository, collaborator invites, team tasks, GitHub
  issues and the deliverable pipeline (deck, report draft, backup demo video). Wrote the spoken
  presentation script (the speaker notes each presenter reads) and presented slides 16–18.
- **AI assistance I used:** Claude Code (Anthropic) wrote the application code, the tests, the
  documentation, the results scripts and the deliverable generators from my prompts, and ran the
  GitHub setup commands I asked for. I reviewed its output and asked for corrections.
- **Pull requests:** initial build committed directly to `main` (see `git log`), before teammates
  joined

## Role 2: Road network and data

- **Member:** Aryan Lakhani
- **GitHub:** @Aryan4443
- **Owns:** `app/graph_loader.py`, `app/scenario_gen.py`, `scripts/build_map.py`, `scripts/generate_scenario.py`, `data/`
- **Summary:** Road stats + tests (#13), Role 5 PR (#15); slides 1–3
- **What I did myself:** Claimed Role 2 and brainstormed with an AI assistant what to check and
  add for the road network: which statistics to measure, which behaviors needed tests (snapping,
  rush hour, scenario placement, closures). Ran the app, checked the results and reviewed the
  changes before committing. As team lead, also asked for the Role 5 work in PR #15, agreed it with
  Varshal (his repo invite was pending), reviewed it and merged it. Presented slides 1–3.
- **AI assistance I used:** Claude Code (Anthropic) ran the measurements (graph counts from
  `data/roads.json`, the snapping check on `tiny`, the seed check, rush-hour compatible pairs on
  `normal`), drafted `docs/network_stats.md`, and wrote the 9 tests in
  `tests/test_road_network.py`. For PR #15 it designed and hand-solved the second Gale–Shapley test
  and wrote `docs/constricted_set_scarce.md`.
- **Pull requests:** #13 (`role2-network-stats`); #15 (`role5-stability-tests`, Role 5 work)

- **Title:** Team lead

## Role 3: Shortest paths and the compatibility graph

- **Member:** Aryan Lakhani
- **GitHub:** @Aryan4443
- **Owns:** `app/shortest_path.py`, `app/compatibility.py`
- **Summary:** Dijkstra test (#14), Role 7 PR (#16); slides 4–5
- **What I did myself:** Claimed Role 3 and brainstormed with an AI assistant what the new test
  should cover (lazy deletion, fewest edges vs fastest route, one-way asymmetry). Ran the tests.
  As team lead, also asked for the Role 7 work in PR #16, agreed it with Tejas (not in the repo
  yet), reviewed it and merged it. Presented slides 4–5.
- **AI assistance I used:** Claude Code (Anthropic) designed the 6-node graph, worked out the
  Dijkstra steps by hand in the test comment, wrote the two tests in `tests/test_dijkstra.py`, and
  read the compatibility graph stats for `normal` from the app's API. For PR #16 it ran the
  fresh-clone README check, reran the scenarios, checked Table 1 against `results/metrics.csv` and
  wrote `results/report_table.md`.
- **Pull requests:** #14 (`role3-dijkstra-test`); #16 (`role7-results-table`, Role 7 work)

- **Title:** Team lead

## Role 4: Matching algorithms (greedy, min-cost flow, route repair)

- **Member:** An (James) Nguyen
- **GitHub:** @Pleikuuu
- **Owns:** `app/matchers/base.py`, `app/matchers/greedy.py`, `app/matchers/min_cost_flow.py`, `app/routing.py`
- **Summary:** Flow test, greedy-trap walkthrough, and slides 6-8
- **What I did myself:** I ran RideLink on my computer and compared the results for
  `greedy_trap` and `normal` in the app. I ran the original test suite and then ran
  the new flow test after it was added. I also reviewed slides 6-8 and practiced
  explaining the matching results and route repair.
- **AI assistance I used:** Codex drafted the flow test, walkthrough, report section,
  and speaker notes, for me and helped me revise slides 6-8.
- **Pull requests:** #17 (`role4-flow-test`), closes issue #3

## Role 5: Matching markets, stability and incentives

- **Member:** Varshal Shingala
- **GitHub:** @varshalshingala227
- **Owns:** `app/matchers/stable.py`, `app/stability_check.py`, `app/constricted.py`, `app/cost_sharing.py`
- **Summary:** Presented stability and incentives (slides 9–11)
- **What I did myself:** Presented slides 9–11 (Gale–Shapley, constricted sets, cost sharing)
  in the recorded presentation. Agreed that Aryan would prepare the Role 5 PR (#15) while my repo
  invite was pending.
- **AI assistance I used:** None in the repository under my name. The Role 5 test and
  constricted-set document in #15 were prepared by Aryan with Claude Code.
- **Pull requests:** none; the Role 5 work is in #15 (prepared by Aryan)
## Role 6: Front end and live demo

- **Member:** Fensi Aghera
- **GitHub:** —
- **Owns:** `frontend/src/`
- **Summary:** Narrated the slide 12 demo video in the recording
- **What I did myself:** Narrated the slide 12 demo video (the app running seven steps) during
  the recorded presentation.
- **AI assistance I used:** None in the repository under my name. The demo video was recorded
  by a Playwright script that Claude Code wrote for Pavan.
- **Pull requests:** none
## Role 7: Testing, results and report editor

- **Member:** Tejas Diyora
- **GitHub:** —
- **Owns:** `tests/`, `scripts/run_scenarios.py`, `results/`, the final report
- **Summary:** Presented testing and results (slides 13–15)
- **What I did myself:** Presented slides 13–15 in the recorded presentation. Agreed that Aryan
  would prepare the Role 7 PR (#16) while I wasn't in the repo yet.
- **AI assistance I used:** None in the repository under my name. The Role 7 results check in
  #16 was prepared by Aryan with Claude Code, and the references were checked against their
  sources with Claude Code for Pavan.
- **Pull requests:** none; the Role 7 work is in #16 (prepared by Aryan)
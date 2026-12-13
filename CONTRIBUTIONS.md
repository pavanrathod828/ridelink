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
looks for them. `TODO` means nobody has filled the field in yet. `Title` is optional (team lead,
lead developer); it is shown next to the member's name.

## Role 1: Lead developer and integration

- **Member:** Pavan Rathod
- **GitHub:** @pavanrathod828
- **Title:** Lead developer
- **Owns:** whole repo, `app/main.py`, `app/pipeline.py`, README, submission
- **Summary:** Directed the Claude Code build; repo, issues, deliverables
- **What I did myself:** I directed the build with Claude Code, reviewed it, and set up the repo,
  issues and deliverables. In detail: planned the project and the team roles, and directed the build with
  Claude Code through written prompts (`docs/ai_build_prompt.md` and follow-up requests: iterative
  route repair for all matchers, blocking pairs counted on the final matching, the whole-trip
  blocking-pair column). Reviewed the code, tests and results it produced, ran the app and the
  tests, and decided what to fix. Set up the repository, collaborator invites, team tasks, GitHub
  issues and the deliverable pipeline (deck, report draft, backup demo video).
- **AI assistance I used:** Claude Code (Anthropic) wrote the application code, the tests, the
  documentation, the results scripts and the deliverable generators from my prompts, and ran the
  GitHub setup commands I asked for. I reviewed its output and asked for corrections.
- **Pull requests:** initial build committed directly to `main` (see `git log`), before teammates
  joined

## Role 2: Road network and data

- **Member:** Aryan Lakhani
- **GitHub:** @Aryan4443
- **Owns:** `app/graph_loader.py`, `app/scenario_gen.py`, `scripts/build_map.py`, `scripts/generate_scenario.py`, `data/`
- **Summary:** Road network stats and tests, with AI help
- **What I did myself:** Claimed Role 2 and brainstormed with an AI assistant what to check and
  add for the road network: which statistics to measure, which behaviors needed tests (snapping,
  rush hour, scenario placement, closures). Ran the app, checked the results and reviewed the
  changes before committing.
- **AI assistance I used:** Claude Code (Anthropic) ran the measurements (graph counts from
  `data/roads.json`, the snapping check on `tiny`, the seed check, rush-hour compatible pairs on
  `normal`), drafted `docs/network_stats.md`, and wrote the 9 tests in
  `tests/test_road_network.py`.
- **Pull requests:** #13 (`role2-network-stats`)

- **Title:** Team lead

## Role 3: Shortest paths and the compatibility graph

- **Member:** Aryan Lakhani
- **GitHub:** @Aryan4443
- **Owns:** `app/shortest_path.py`, `app/compatibility.py`
- **Summary:** Second hand-worked Dijkstra test, with AI help
- **What I did myself:** Claimed Role 3 and brainstormed with an AI assistant what the new test
  should cover (lazy deletion, fewest edges vs fastest route, one-way asymmetry). Ran the tests.
- **AI assistance I used:** Claude Code (Anthropic) designed the 6-node graph, worked out the
  Dijkstra steps by hand in the test comment, wrote the two tests in `tests/test_dijkstra.py`, and
  read the compatibility graph stats for `normal` from the app's API.
- **Pull requests:** #14 (`role3-dijkstra-test`)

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
- **Summary:** TODO: add what you did in your PR
- **What I did myself:** TODO: add what you did in your PR
- **AI assistance I used:** TODO
- **Pull requests:** TODO

## Role 6: Front end and live demo

- **Member:** Fensi Aghera
- **GitHub:** TODO
- **Owns:** `frontend/src/`
- **Summary:** TODO: add what you did in your PR
- **What I did myself:** TODO: add what you did in your PR
- **AI assistance I used:** TODO
- **Pull requests:** TODO

## Role 7: Testing, results and report editor

- **Member:** Tejas Diyora
- **GitHub:** TODO
- **Owns:** `tests/`, `scripts/run_scenarios.py`, `results/`, the final report
- **Summary:** TODO: add what you did in your PR
- **What I did myself:** TODO: add what you did in your PR
- **AI assistance I used:** TODO
- **Pull requests:** TODO

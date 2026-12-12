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
looks for them. `TODO` means nobody has filled the field in yet.

## Role 1: Tech lead and integration

- **Member:** Pavan
- **GitHub:** @pavanrathod828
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
- **Pull requests:** branch `role2-network-stats` (PR to be opened)

## Role 3: Shortest paths and the compatibility graph

- **Member:** TODO
- **GitHub:** TODO
- **Owns:** `app/shortest_path.py`, `app/compatibility.py`
- **Summary:** TODO
- **What I did myself:** TODO
- **AI assistance I used:** TODO
- **Pull requests:** TODO

## Role 4: Matching algorithms (greedy, min-cost flow, route repair)

- **Member:** TODO
- **GitHub:** TODO
- **Owns:** `app/matchers/base.py`, `app/matchers/greedy.py`, `app/matchers/min_cost_flow.py`, `app/routing.py`
- **Summary:** TODO
- **What I did myself:** TODO
- **AI assistance I used:** TODO
- **Pull requests:** TODO

## Role 5: Matching markets, stability and incentives

- **Member:** TODO
- **GitHub:** TODO
- **Owns:** `app/matchers/stable.py`, `app/stability_check.py`, `app/constricted.py`, `app/cost_sharing.py`
- **Summary:** TODO
- **What I did myself:** TODO
- **AI assistance I used:** TODO
- **Pull requests:** TODO

## Role 6: Front end and live demo

- **Member:** TODO
- **GitHub:** TODO
- **Owns:** `frontend/src/`
- **Summary:** TODO
- **What I did myself:** TODO
- **AI assistance I used:** TODO
- **Pull requests:** TODO

## Role 7: Testing, results and report editor

- **Member:** TODO
- **GitHub:** TODO
- **Owns:** `tests/`, `scripts/run_scenarios.py`, `results/`, the final report
- **Summary:** TODO
- **What I did myself:** TODO
- **AI assistance I used:** TODO
- **Pull requests:** TODO

# RideLink status

What's done, what's left and who's on it. New here? Start with
[docs/prompts/START_HERE.md](docs/prompts/START_HERE.md).

_Tables last updated: Sun Dec 13, 2026 12:27 by `python scripts/update_status.py`._

## Roles

Section and notes columns read the `status:` lines in `docs/report/sections/` and
`docs/slides/notes/` on `main`; "Quiz passed" is the quiz checkbox in the role's issue. A role is
done when every column is filled (see the Definition of done in [CLAUDE.md](CLAUDE.md)).

<!-- status:roles:start -->
| Role | Owner | Issue | Tasks done | PR | Section rewritten | Notes edited | Quiz passed |
|---|---|---|---|---|---|---|---|
| 2: Road network & data (Aryan Lakhani) | Aryan Lakhani (@Aryan4443) | [#1](https://github.com/pavanrathod828/ridelink/issues/1) | 0/13 | [#13](https://github.com/pavanrathod828/ridelink/pull/13) merged | N | N | N |
| 3: Shortest paths & the compatibility graph (Aryan Lakhani) | Aryan Lakhani (@Aryan4443) | [#2](https://github.com/pavanrathod828/ridelink/issues/2) | 0/12 | [#14](https://github.com/pavanrathod828/ridelink/pull/14) merged | N | N | N |
| 4: Matching algorithms: greedy & min-cost flow (An (James) Nguyen) | An (James) Nguyen (@Pleikuuu) | [#3](https://github.com/pavanrathod828/ridelink/issues/3) (closed) | 0/15 | [#17](https://github.com/pavanrathod828/ridelink/pull/17) merged | Y | Y | N |
| 5: Matching markets, stability & incentives (Varshal Shingala) | Varshal Shingala | [#4](https://github.com/pavanrathod828/ridelink/issues/4) | 0/14 | [#15](https://github.com/pavanrathod828/ridelink/pull/15) merged | N | N | N |
| 6: Front end & live demo (Fensi Aghera) | Fensi Aghera | [#5](https://github.com/pavanrathod828/ridelink/issues/5) | 0/11 | none | N | N | N |
| 7: Testing, results & report editor (Tejas Diyora) | Tejas Diyora (@TejasDiyora) | [#6](https://github.com/pavanrathod828/ridelink/issues/6) | 0/13 | [#16](https://github.com/pavanrathod828/ridelink/pull/16) merged | N | N | N |
<!-- status:roles:end -->

## Admin items (Pavan) and shared tasks

<!-- status:admin:start -->
| Issue | Item | State | Assignee |
|---|---|---|---|
| [#7](https://github.com/pavanrathod828/ridelink/issues/7) | Record Zoom presentation (15–18 min, all members speak) + upload link | open (0/7 ticked) | @Aryan4443 |
| [#8](https://github.com/pavanrathod828/ridelink/issues/8) | Final 2-page report PDF with repo + recording links | open (0/7 ticked) | @pavanrathod828 |
| [#9](https://github.com/pavanrathod828/ridelink/issues/9) | Fill Team contributions table in README (real contributions only) | open (1/4 ticked) | @pavanrathod828 |
| [#10](https://github.com/pavanrathod828/ridelink/issues/10) | Give instructor repo access (public or add as collaborator) before submitting | closed (0/3 ticked) | @pavanrathod828 |
| [#11](https://github.com/pavanrathod828/ridelink/issues/11) | Invite remaining members | closed (0/5 ticked) | @pavanrathod828 |
| [#12](https://github.com/pavanrathod828/ridelink/issues/12) | Verify every reference at its source (Tejas Diyora) | open (0/5 ticked) | @TejasDiyora |
<!-- status:admin:end -->

## Deadlines

| When | What | Who |
|---|---|---|
| Fri Dec 11 (time TBD) | Zoom rehearsal, then the final Zoom recording (15–18 min, everyone speaks) | All |
| Sat Dec 12, 6:00pm | Report parts rewritten (`docs/report/sections/`) and every role PR merged | Roles 2–7 |
| Sun Dec 13, 6:00pm | Final report: 2-page body, references verified, repo + recording links | Role 7 + Pavan |
| Sun Dec 13, 11:59pm | One PDF submitted through Turnitin on Canvas | Pavan |

## What's left, in priority order

1. **Roles are assigned** (no claiming): Aryan Lakhani (team lead) Roles 2 and 3, An (James) Nguyen
   Role 4, Varshal Shingala Role 5, Fensi Aghera Role 6, Tejas Diyora Role 7 + references (#12),
   Pavan Rathod lead developer (Role 1). All six are invited (#11 closed Dec 13); still to do:
   Varshal (@varshalshingala227) and Fensi (@FensiAghera) accept the repo invite. Group size: the handout says six
   members; we are six people (Aryan holds Roles 2 and 3), so that matches.
2. **Replace the placeholder `docs/assignment.md`** with the real Canvas handout (Pavan), then
   re-check `docs/SUBMISSION_CHECKLIST.md` against it line by line.
   *Dec 12: still blocked. `../assignment.md` isn't on disk (searched `~/Documents`, `~/Downloads`),
   so the placeholder and the checklist are unchanged. Save the handout as `docs/assignment.md`
   and the checklist re-check can run.*
3. **Speaker notes rewritten** by each presenter before the recording (`docs/slides/notes/`).
   Presenting order: Aryan (Roles 2 and 3), An (James), Varshal, Fensi (live demo), Tejas, Pavan.
4. **Zoom recording: done Dec 13** (21:13, [release page](https://github.com/pavanrathod828/ridelink/releases/tag/presentation-recording)). The link is in
   `docs/report/title.md` and the README.
5. **Role PRs merged by Sat 6pm**: one real change, report part, notes, quiz and CONTRIBUTIONS.md
   line per role (#1–#6).
6. **References verified at their sources** (#12): done Dec 13.
7. **Final edit Sun 6pm** (Role 7 + Pavan): `python scripts/build_deliverables.py` on `main`,
   body ≤ 2 pages, contributions table complete (#9), PDF checked (#8).
8. **Instructor access** to the repo (#10): done, the repo is public.
9. **Submit** the one PDF through Turnitin on Canvas by Sun 11:59pm (#8).

## How this page is updated

Pavan runs `python scripts/update_status.py` on an up-to-date `main` (it needs the GitHub CLI) and
commits the result. The deadlines and the "what's left" list are edited by hand.

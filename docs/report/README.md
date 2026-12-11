# Report source

The report (`deliverables/RideLink_Report.docx` and `.pdf`) is built from these files by
`python scripts/build_deliverables.py`. Never edit the .docx by hand: edit the markdown here.

| File | Section | Owner(s) | Words |
|---|---|---|---|
| [title.md](title.md) | Title page | Role 1 | - |
| [sections/01_problem.md](sections/01_problem.md) | Problem Statement | Role 2 | ~120 |
| [sections/02_network.md](sections/02_network.md) | Network Perspective | Role 2 (Part A) + Role 5 (Part B) | ~180 |
| [sections/03_algorithm.md](sections/03_algorithm.md) | Application and Algorithm | Role 3 (Part A) + Role 4 (Part B) | ~250 |
| [sections/04_implementation.md](sections/04_implementation.md) | Implementation | Role 1 (Part A) + Role 6 (Part B) | ~120 |
| [sections/05_results.md](sections/05_results.md) | Testing and Results | Role 7 | ~200 |
| [sections/06_evaluation.md](sections/06_evaluation.md) | Evaluation | Role 5 (Part A) + Role 1 (Part B) | ~120 |
| [sections/07_contributions.md](sections/07_contributions.md) | Team Contributions | Role 7 (table comes from [CONTRIBUTIONS.md](../../CONTRIBUTIONS.md)) | ~60 |
| [references.md](references.md) | References (own page, not counted) | Role 7 checks; everyone adds theirs | - |

## Rules

* **Write in your own words.** The report goes through Turnitin, and you must be able to explain
  everything in it ([assignment](../assignment.md)). The text here starts as an AI draft.
* **Edit only your part.** Each part starts with a `<!-- part: Role N | status: ... -->` line and
  ends with an `<!-- end of part -->` line. Keep both: the unchanged end line between two parts is
  what lets two people edit one file without a merge conflict, and `scripts/update_status.py`
  reads the status. When you have rewritten your part, change its status to
  `rewritten by <your name>`. Two parts on adjacent lines print as one paragraph.
* **Never type a result.** Write placeholders such as `{{normal.flow.riders_matched}}`; the build
  fills them from `results/metrics.csv` and stops on a typo. Every form is listed at the top of
  [scripts/placeholders.py](../../scripts/placeholders.py).
* **Body ≤ 2 pages.** The build renders the PDF and fails if the body (sections 1–7) is longer than
  2 pages. Cut words; never change the font, margins or spacing.

## Format the builder understands

`# Heading`, blank-line-separated paragraphs, `**bold**`, `*italic*` (a whole italic line is a
caption), markdown tables (`| a | b |`), `![caption](path){optional}` for a figure that is kept only
if it fits, and `<!-- comments -->` (never printed). `[[members]]` and `[[contributions_table]]`
are filled from CONTRIBUTIONS.md.

# Turn 18F: Instructional clarity and recall feedback

Parent: 93af784994374593b82d27c85edc9c9b832c786a. Development branch only.

## Changes

- Reviewed the authored teaching, worked examples, misconceptions and recall tasks across the 30 lessons. Added a short, optional native "Compare your recall" answer guide to every lesson (89 authored comparison points total). Learners explain first and then open the guide. No score, submission or progress mark is created. The existing 300 practice questions, their prompts, answers, option order, IDs and difficulty remain byte-equivalent at record level. The 225-minute estimate still covers core learning; these additional recall explanations are optional.
- Addressed terminology and sequencing in lessons L03, L04, L07, L10, L14, L15, L16, L22, L23, L24. Expand position abbreviations before the position questions, define wheel/trips, explain big-blind units and ICM, distinguish overcards from paired ranks, define probability shortcuts, introduce expected pot share before call pricing, and define P/C/E and EV in the formula.
- Reconciled L10's statement about not deciding odd-chip awards with the existing optional odd-counter exercise (q.l10.012). Explain only that exercise's stated remainder convention and keep live venue rulings out of scope. This is a substantive core correction: L10 content version changes 1 to 2 in both catalog and bank, so existing L10 marks require review under the current progress controller. The other edits clarify existing content or add optional study aids; other lesson versions are unchanged.
- Specified concrete inputs for L18 and L24 recall tasks. L21 recall compares target cards with actual known-opponent winning rivers, and L29 recall reconciles contribution layers across independent hands.

## Verification and boundaries

Connector-side structural check: all 30 lessons received 2 to 4 distinct nonempty comparison points, all 300 question records unchanged, catalog unchanged except the L10 version bump, all lesson quotas and prior answer-position balance preserved. Added strict recall validation and escaped native disclosure renderer; existing per-question feedback markers remain unchanged. Four actual local Python unit methods passed against the standalone helper (Git blob e27f03cb6e0b6517d3cb5af88ef70a15c2e9f67f, test blob 5f569214c48e85fdbd583a343888647410d16e9b). Added full-bank integration and corruption regressions; they have not run in a complete checkout. The direct git ls-remote attempt failed with "Could not resolve host: github.com".

This is an AI editorial improvement, not a completed independent teaching review or observed learner study. Difficulty labels and time estimates are not empirically validated. The question bank remains draft. No generated public HTML, full build, browser validation, merge or deployment.

Next: run the full draft integration and release gates in a complete checkout, and organize independent teaching-review evidence before promoting the draft.

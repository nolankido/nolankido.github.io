# T17F: Complete draft question-bank presentation and structural review

Parent: 806d5dbb18d3cd76d28153acce5d54c2ae720acd. Source development only; no release approval or production deployment.

## Findings and implemented improvements

- All 300 questions, 30 lesson allocations, stable IDs, exact scenario signatures, source references, option/answer IDs and draft metadata audited. The broader card-permutation audit found no duplicate scenario groups. 86 typed scenario kinds. 5 same-hero/board groups have distinct tasks or candidate holdings; retained intentionally. This is a bounded permutation and shared-deal review, not proof of absence of every semantic near-duplicate.
- Fixed position bias with a constrained offline search. For 250 three-choice questions, correct positions moved from 59/103/88 to 83/83/84. Two-choice 14/14, four-choice 4/4/4/4, and six-choice 1/1/1/1/1/1 are balanced. Each lesson's same-choice-count groups differ by at most one, and the longest within-lesson run is now 2 rather than 5. 74 question option orders changed, with all IDs, labels and correct answers unchanged. Static order avoids runtime randomization and preserves the native no-JS lesson experience.
- Replaced 102 generic wrong-option feedback strings in 51 questions (original Module 5 questions and all capstone judgment cases). Repeated within-question feedback groups decreased from 106 to 55. Remaining IDs are reported for targeted follow-up. Existing answer keys, correct feedback, question versions, prompts, lesson content and routes retained.
- Closed a validation gap: the three legacy mechanical scenario kinds previously checked option IDs but not their labels. Canonical labels for fold-winner, showdown and shared-cards are now validated.
- Added `python _scripts/poker_foundations_quality_audit.py --check` and `--write`, a committed quality snapshot and unit tests. The existing exact question inventory report remains unchanged because no difficulty or allocation was changed.

## Evidence and boundary

Connector-side checks independently verified every question against structural and reference checks; no structural issues, no missing references, no normalized duplicate groups. 18 source references are supplemental to the lesson-level reference list, all are registered public routes. All 300 question records retain original non-option fields. Prior module-specific answer evidence is preserved; this turn did not independently re-execute every mechanical answer or the full Python suite. The direct git checkout was retried and failed DNS resolution. Full build, actual browser/mobile accessibility, independent teaching review, difficulty calibration based on learner data and release validation remain outstanding. All 300 items remain draft. The residual generic-feedback inventory is explicit, not a claim that each item is editorially finished.

Next: address remaining 55 questions with repeated distractor feedback and run full integration/teaching review before any public launch.

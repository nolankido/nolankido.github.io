# T19C: Correct stale expanded-course inventory and derive its public overview

Date: 2026-12-03 Pacific. Parent fdbe8c249789f30b6916c20783a159e525a4a88c.

## Observed integration defect

The expanded curriculum summary in _source/poker/beginner-learning-path.html still reported 199 draft questions after the bank reached 300. Five module counts were stale. This is a source defect, independently verified at the pinned parent. If built as written, the public overview would disagree with the actual exercises and dashboard.

| Module | Previous overview | Actual bank |
|---|---:|---:|
| M01 | 38 | 70 |
| M02 | 34 | 60 |
| M03 | 30 | 45 |
| M04 | 32 | 45 |
| M05 | 35 | 50 |
| M06 | 30 | 30 |
| Total | 199 | 300 |

## Implemented

- Replace the manually maintained summary with a single source marker and a native HTML renderer. The validated curriculum and question bank determine total authored lessons, total actual questions, per-module counts, module titles, and first available lesson links. Preserve the overview ID, six module topics, draft/review boundaries, and free original-course link.
- Use one validated catalog and bank in the course-map decorator for the new summary and expanded dashboard configuration. Both the main site build and the Poker Finder course-map generation use this decorator.
- Require the complete derived overview fragment in the existing release parity auditor, in addition to lesson/tool/dashboard checks. Stale overview wording cannot pass exact fragment parity.
- Add a full-checkout integration test and five isolated tests of count changes, missing or mismatched records, planned lesson availability, escaping and single-use source insertion. Do not change any question or lesson content, canonical URL or saved progress schema.

## Actual verification

GitHub connector read the complete catalog and bank at the pinned parent (blobs dd202b3295b8074a877eac9ce5db2e1f47cd9d9d and 670b90a4ad05e0fce8a9643791a1ce2634152e07). Confirmed all 30 lesson IDs and all 300 ordered question IDs agree, sequential IDs match, and all records are draft. The local Python renderer was executed with an exact projection of those fields (module titles/IDs, lesson IDs, status, routes, anchors and question IDs, not the full question bodies). It generated 30/30 lessons, 300 questions, the six actual module totals above, and all six correct module start destinations.

Local Python:
    PYTHONPATH=_scripts:_tests python -m unittest test_poker_foundations_release_audit test_poker_foundations_overview.OverviewTests -q

25/25 passed (20 existing audit controls and five new overview controls). Tested blob hashes: renderer b7148e2f1d79e7c5d735110504419fdf30298453; new tests 2c2d890b23faa9bf09e79f18a3ff5d613e905023; revised audit 20286d5e97de4d46d7cf1663239ba2ebea7a193b; existing audit tests 9e887e972b228c3aca397413825b4b797a8be0bb. The full-checkout integration test was authored, not executed.

## Release status and next turn

Fresh git ls-remote failed with Could not resolve host: github.com. Full checkout, actual complete site rebuild, actual nine-route parity, full historical and browser regression, teaching review and publication decision remain open. The generated public HTML and search snapshot were not changed. No merge, workflow, new service, or deployment.

T19D: obtain the complete branch checkout and run the actual preview and isolated rebuild. If still unavailable, inspect remaining concrete learner-navigation defects, especially original six-stage links on pages shared with expanded lessons. Do not restart course content authoring or claim that scoped fixtures establish a complete release.

# T19A: Generated-course parity and release acceptance

Parent: b7ce0d95d6471792724c3acdc4eed7723ee8485a. Draft branch only.

## Confirmed blocker

Read the committed course map and six legacy lesson HTML files at the pinned parent. All seven omit the expanded course: zero expanded lesson markers, zero practice-attempt markers, zero recall-guide markers, no expanded dashboard, and none of the 12 expanded tool anchors on the course map. The source catalog and bank contain 30 lessons, 300 questions and 30 recall guides (89 comparison points). This is expected source/output drift after the development sprints, but it must not pass as a publishable expansion. The original six-lesson path remains present. The original Study Desk retains course-progress; the beginner checkpoint retains course-hand and six situation anchors.

| Generated route | Expected expanded lessons | Expected questions | Observed expanded lessons/questions |
|---|---:|---:|---:|
| /poker/free-poker-learning-path/ | 0 (dashboard and 12 tools) | 0 | 0/0; no dashboard/tools |
| /poker/first-decisions/ | 5 | 38 | 0/0 |
| /poker/starting-hand-decisions/ | 6 | 61 | 0/0 |
| /poker/first-flop-decisions/ | 6 | 87 | 0/0 |
| /poker/turn-and-river-decisions/ | 5 | 46 | 0/0 |
| /poker/ranges-for-beginners/ | 3 | 24 | 0/0 |
| /poker/betting-with-a-purpose/ | 5 | 44 | 0/0 |

## Implemented

- Add a read-only generated-course parity gate. It derives exact current lesson, dashboard, progress configuration and seven tool-renderer fragments using existing validated source; checks their actual presence, unique targets, course ID and ordered lesson/question inventories, recall disclosure count and content-hashed expanded CSS/deferred JavaScript. Checks nine routes, including original Study Desk and beginner checkpoint isolation. Requires aggregate 30 lessons, 300 questions, 30 recall guides and 12 tool roots. Reports individual route failures and never reports publication approval.
- Register this gate in the existing local release checklist. It complements (does not replace) deterministic build, whole-site link/HTML5 and browser checks.
- Correct the course map's practice-menu wording: the original six-lesson course and the expanded draft are alternative paths, rather than calling only the six lessons the course.
- Add [release acceptance checklist](release-acceptance.md) distinguishing generated output, mechanical tests, actual browser journeys, independent teaching review, owner decision and post-publication verification.

## Actual verification

Direct git ls-remote failed with "Could not resolve host: github.com". The new parity helper and eight standalone regression tests ran in an isolated local directory with Python 3.13.5; 8/8 passed in 0.010s. Tested Git blob hashes: helper 35871a1143be9a2e5b57f1614b5b628be6224b33; test 0723dcb1f1ba4eb804fd5d1444a496e868a0a461. Controls cover stale answer text with unchanged IDs, hidden comment and duplicate target, missing question/recall/legacy anchor, stale/duplicate/unexpected/nondeferred assets, legacy isolation, missing generated file and asset hash calculation.

The pinned committed HTML was inspected through GitHub; the complete new source-based CLI could not be executed in a full checkout. No generated public HTML or search snapshot changed. Do not claim all nine real-page checks passed. No browser or independent teaching approval. All 300 questions remain draft; no merge or deployment.

Next T19B: obtain a complete checked-out candidate, regenerate actual output and run the release suite, addressing real failures. If direct checkout remains unavailable, focus on bounded source checks and preparing reproducible local execution rather than inventing passing receipts.

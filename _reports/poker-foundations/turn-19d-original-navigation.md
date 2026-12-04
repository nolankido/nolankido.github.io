# T19D: Keep the original six-stage course navigation distinct

Date: 2026-12-03 Pacific. Parent: 9062d9e069ba24a1131628071dca6dc385095b58.

## Concrete integration defect

The expanded lesson renderer places its lessons before the original short lesson section on six shared pages. The original start, next, previous and menu links used bare page URLs. After rebuilding the expanded course, those links would arrive at a different learning path.

Independently inspected the pinned original course map source and all seven existing generated route documents. Found exactly 54 bare legacy navigation destinations in the affected regions: one main entry action, seven original map links, ten forward buttons (two for each of stages 1 through 5), six previous/return links and thirty other-stage menu links. Stage 6 checkpoint links already target the separate checkpoint page and remain unchanged.

## Implemented

- Add a native fragment navigation adapter. Rewrite bare original-course destinations to #course-first-pass-title and the first-stage return to #beginner-practice. Restrict rewriting to actual anchor href attributes in designated original navigation regions. Preserve article references, expanded lesson links, checkpoint destinations, existing fragments and unrelated markup.
- Integrate in the original lesson decorator, course map, header start action and six-stage menu. Preserve the original instructional renderers and saved-progress fingerprint inputs: poker_course.py, poker_lessons.py, poker_final_hands.py, original lesson sources and material JSON are unchanged.
- Add a release audit check for the exact original start, map, forward/backward and menu destinations, in addition to the expanded content and cross-route fragment checks.
- Update the existing current six-stage test expectations to assert the new native destinations on both next-stage controls. Leave historical predecessor hash tests unchanged.

## Verification actually performed

A fresh git ls-remote attempt failed with Could not resolve host: github.com. Used a scoped local Python 3.13.5 checkout projection for these commands:

    PYTHONPATH=_scripts:_tests python -m unittest test_poker_foundations_release_audit test_poker_foundations_overview.OverviewTests test_poker_foundations_legacy_nav -q

All 32 tests passed: 20 prior audit controls, five overview controls and seven new native navigation tests, including all six stages, wrong-stage/expanded destinations, exact scope, idempotence, comment/script exclusions, single-quoted anchors and invalid region rejection.

The exact tested blobs were committed: navigation helper c36485dc1aceec01a077aeaba68176da82b624f2, new tests 1afadb2ff130b416415f23127928a13f2d16dc78, integrated audit 3145a7b5affa732c38e1a606f51630a5bec8314a. Connector inspection confirmed the generator and current test integration. This is scoped verification, not a full site build, full historical suite or browser run.

## Release status

The 30 authored lessons, 300 draft questions, 12 tools, and progress data schema were not changed. The 54 source-generated navigation corrections are not yet deployed. Existing generated output, complete preview/rebuild, browser validation, independent teaching review and release decision remain outstanding. No merge, new workflow or publication.

Next T19E: prioritize a complete checkout and actual build. If access remains blocked, resolve a concrete issue in release preparation or course usability rather than repeat completed navigation and content changes.

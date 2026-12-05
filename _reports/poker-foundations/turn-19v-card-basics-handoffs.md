# T19V: Original card-basics handoffs and native browser contract repair

Date: 2026-12-05 Pacific. Parent checkpoint `65ecad46b96f6fceaca96c096ce9bd574895f261`. New substantive candidate `7d679d2bb09ffaa8e04552c6b93faa56e28ec78e`.

## Observed defects and scope

Fresh native `git ls-remote` again failed with exit 128, "Could not resolve host: github.com". No complete checkout or full build was available. The actual unchanged legacy hand-lab renderer (Git blob `0737ea0d1d089e262b85ad0e1b0418d8836efab6`) still emits three "Begin lesson 1" links to bare `/poker/first-decisions/`. On the expanded shared route, the original short lesson follows the expanded lesson blocks; a bare URL no longer guarantees arrival at the original lesson. Separately, the inherited `learning_path_browser.py` still selects bare lesson links in the map and original menu and expects bare URLs, despite T19D/T19S pinning those routes. The old card-basics assertion in `test_course_route.py` also expected a bare URL. These are actual source-confirmed mismatches, not an observed complete site browser failure.

## Changes

- Adapt exactly the three original card-basics lesson-start anchors at home-page composition: label "Begin original lesson 1", destination `/poker/first-decisions/#course-first-pass-title`. The adapter validates the three original anchor tags, labels and routes, fails closed on missing/duplicated/misdirected controls, and changes no other markup. The legacy renderer and its data are untouched.
- Add the entire adapted card-basics fragment to the generated-course parity plan. All ten practice exercises, repair destinations, optional guided hand, return-to-map link, native disclosure contents and expected anchors remain part of exact verification.
- Reconcile the inherited browser's six map routes, five original menu routes and no-script flop arrival with the existing fragment destinations; require the original lesson heading in view. Extend the card-basics browser journey to all three link controls in each existing normal/no-script/blocked-script entry context. Update the existing current-home test to require exactly the three labeled destinations and no bare start.
- Add eight native unittest methods under the existing course Python discovery pattern. No historical baseline, predecessor adapter or test guard is weakened. The 421-ID home expectation and all original progress material fingerprints remain unchanged.

## Actual validation

Python ran 8/8 scoped tests. Seven exercise the adapter using fixture markup: exact output, reversal byte equality, unrelated links, Unicode offsets, missing/duplicated/wrong labels, wrong stages, expanded/wrong/external destinations, pretransformed input, comment/script stand-ins and extra bare targets. One ran the actual recovered hand-lab renderer with the actual ten-case JSON (Git blob `b83af211b45c4f07c8dfa0045f06f5193d681446`), the recovered cards() helper, and simplified fixture ranking rows/repair headings. The local hand-lab module and JSON match the exact committed blobs. Original count 3, corrected count 3, exercises 10; reversing only the three changes reproduces all original rendered bytes. The real full-repository test is registered but the full source tree and generated-site browser journey have not run. No independent teaching review or observed learner outcome.

| File | Verified Git blob |
|---|---|
| _scripts/poker_foundations_legacy_nav.py | b8fbf33eb512588bb08749d5a08189eec14e63e6 |
| _tests/test_poker_foundations_card_handoff.py | 7e4a782ef4ecbc8486ce00dd077f90a4971702c7 |
| _scripts/poker_beginner_path.py | d250a7ddd408282662d78a25ac4507b7f03adfec |
| _scripts/poker_foundations_release_audit.py | a4393ef299070ca968437080b94f08a60157ee09 |
| _tests/learning_path_browser.py | 7e18650aa8d5d6b0a3c3c5d49687d59ce1b45f61 |
| _tests/test_course_route.py | 939524002da3d31690589eae17be38ad012cbc8c |

The first two blobs match locally tested bytes. The remaining four are committed readbacks of the bounded composition/audit/browser/test edits; full integration unexecuted. The substantive commit changes only these six paths. All 300 expanded question records, 30 lessons, review worksheet, historical integrity contracts and generated HTML unchanged. The prior T19U inventory remains pinned historical evidence for T19S, not the new candidate. The T19V launcher repins T19T's exact receipt and local full-repository logic without other code changes.

## Release boundary and next turn

[T19V launcher](poker_foundations_release_launcher_t19v.py) validates the new candidate from a full local repository or the existing GitHub fetch path. Use the T19U inventory for the historical checkpoint and this turn's exact six-file delta for reconciliation. No new curriculum, full build, historical compatibility resolution, generated-site browser pass, human review, merge or deployment claimed. T19W: prioritize complete checkout, actual deterministic rebuild, generated parity and exact historical test reconciliation; incorporate only demonstrated defects while technical and teaching gates remain open.

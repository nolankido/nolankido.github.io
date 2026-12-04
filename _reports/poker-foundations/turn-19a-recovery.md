# Turn 19A recovery: unavailable-content parity controls

Date: 2026-12-03 (Pacific). Recovered T19A commit e7221fafae8207ef0dd2273b78eddf6121b5b6f7 on the existing course development branch. No reset, merge, deployment, new service or workflow.

## Recovered evidence

Independently read the complete curriculum and pilot bank at the recovered commit using the GitHub connector. Catalog blob dd202b3295b8074a877eac9ce5db2e1f47cd9d9d; bank blob 670b90a4ad05e0fce8a9643791a1ce2634152e07. All 30 catalog lessons match their bank lesson, pilot status, contentVersion, ordered practiceIds and questionQuota; 300 distinct question IDs, 30 nonempty recall guides and 89 recall comparison points. These are inventory checks, not comprehensive validation of answers.

| Module | Lessons | Questions |
|---|---:|---:|
| M01 | 5 | 70 |
| M02 | 5 | 60 |
| M03 | 5 | 45 |
| M04 | 5 | 45 |
| M05 | 5 | 50 |
| M06 | 5 | 30 |

Read all nine committed route files at that revision. The seven expanded-course routes still have zero expanded lesson, question, recall, dashboard or expanded asset markers; the two legacy-only routes also contain no expanded markers, as expected. This confirms the source/output gap rather than a rendered-site pass.

## Corrected parity false-pass

The old parser accepted an intact expected lesson fragment placed inside hidden, template, inert or aria-hidden wrappers. The four examples were reproduced locally against the recovered, Git-blob-verified original helper. Exact raw fragment matching alone did not establish that the fragment was available to a learner.

The revised parser tracks explicit unavailable ancestor contexts (hidden, inert, aria-hidden=true, template, noscript). It compares expected versus observed unavailable target/recall counts and rejects course asset references in unavailable contexts. This preserves intended hidden enhancement controls and normal closed native details. Original required legacy anchors are included. It does not evaluate CSS visibility, actual script execution, browser DOM repair or accessibility conformance; real browser and HTML5 checks remain required.

## Actual local tests and committed bytes

Reconstructed the two original files exactly from the pinned GitHub source, confirmed their Git blob hashes (35871a1143be9a2e5b57f1614b5b628be6224b33 and 0723dcb1f1ba4eb804fd5d1444a496e868a0a461), and ran all eight original tests successfully. After the changes, ran:

    python -m unittest discover -s _tests -p 'test_poker_foundations_release_audit.py' -v

All 12 test methods passed, including unavailable wrappers, native disclosure and hidden-control positive controls, an inert legacy target and asset placement. Exact locally tested new blobs match the committed GitHub blobs:
- helper 38936565fe0383a573d5ee02989af3529f61053c (commit 84b2f22844299d386291880911c16f156e9ce474);
- tests aad646849b1c8175ca81fcc6bbccece905987475 (commit 02f8e157267a826e91cac5fe1fc2f7d6ffc1a106).

## Remaining release work (T19B)

Direct git ls-remote still fails with Could not resolve host: github.com in the local execution environment. The complete source checkout, deterministic site rebuild, nine-route real-output parity, full Python/Node/browser release suites, independent teaching review and owner publication decision are not complete. All 300 questions remain draft. No generated HTML or search snapshot was changed.

Use the existing release-acceptance.md and rebuild_release_candidate.py from a complete checkout of the current reviewed branch head. Do not claim production readiness or deployment from these scoped tests. Do not restart completed curriculum turns.

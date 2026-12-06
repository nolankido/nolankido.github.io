# T20B: Correct the full-call and short-all-in teaching boundary

Date: 2026-12-05 Pacific. Parent checkpoint `4c88a5eb0e800fbf52531a2d84d482d6719d4327`. Substantive candidate `6b4a0cb30711f6b97642995e4aeff431610f22ee`.

## Observed teaching inconsistency

The L08 recall guide said "A full call is capped by the chips remaining." A full call matches the outstanding current-street wager; a player with fewer chips than the amount owed can make a legal short all-in call, which does not fully match the wager. The original recall wording contradicted the existing L08 question feedback, especially q.l08.006, q.l08.007 and q.l08.008. The initial teaching paragraph also compressed the distinction into one ambiguous sentence.

## Correction

Distinguish amount owed, actual additional payment and action type in the existing teaching paragraph, worked example and recall feedback. Keep the same bounded scenario: current wager 9, paid this street 2, prior street payment 5. With 30 behind, a full call adds 7. With exactly 7 behind, the same payment is a full call all-in. With only 3 behind, paying all 3 is a short all-in call, bringing the player's street contribution to 5 while the outstanding wager remains 9. Earlier street payments do not offset the current amount owed. No wager or strategic recommendation is added.

Increment L08 contentVersion from 1 to 2 in both catalog and bank. All other 29 lesson records and metadata are identical; all 300 complete ordered question records, options, expected answers, explanations and question versions are identical. All 89 recall points are retained as an inventory (one L08 point clarified). No other version changes. The question-bank coverage and quality reports depend on unchanged quotas and question data, not this prose correction.

## Actual verification

Direct native git ls-remote exited 128, unable to resolve github.com. No full repository checkout is available. Fetched eight complete source/test files at the exact parent, independently verified each Git blob hash, applied bounded line-preserving text replacements, and compared complete parsed source records. The actual edited L08 fields and twelve scenario/expected-answer records were projected into a small native Python fixture. Both canonical projection SHA-1 digests matched the source-derived projection independently in the connector: bank 4cc2f560a6d2e1494d3bca8dc92c454b01995565; catalog 30dac1dda9d2e14a58b042934195a4064c6d0070. Three native unittest methods passed, covering distinct wording, all three worked-example stack boundaries, and independent arithmetic for all twelve existing questions. This was a source-projection test, not the full Python renderer or general betting arbiter.

Added one progress continuity case: L08's version-1 completion alone becomes a review mark after the correction, the other 29 remain complete, no record is written just by reviewing the new version, and explicit completion stores version 2. The unchanged actual expanded-progress JavaScript, actual current curriculum, exact archived v1 configuration, existing progress suite and updated continuity helper ran in the connector V8 environment with minimal mocked Node file/path/assertion interfaces and JSON clone of plain fixtures. All 35/35 test bodies passed, 601 assertion calls, including the new L08 case. The Python wrapper now requires 35/35 native progress tests. This is not a native Node CLI or browser run.

Added a complete rendered L08 regression (unexecuted pending full checkout). The new native Python test file matches the locally tested Git blob.

| Changed path | Verified Git blob |
|---|---|
| _source/poker/foundations-curriculum.json | 3a44e97ff786de550abeb893c1dded6a4d2a2e03 |
| _source/poker/foundations-pilots.json | dcf5a8766d0bc9cfa881110837fd6c76e641f41a |
| _tests/pf_progress_continuity.cjs | bb2d206e2b176a49d3afa130651447c6af59df86 |
| _tests/test_poker_foundations_progress.py | e8eaa9c7ce08e5166c48934f5b29d556fa294a5c |
| _tests/test_poker_foundations_v2.py | 31f41432ca12c26c7d93286f3589e780550042d6 |
| _tests/test_poker_foundations_call_boundary.py | 646b8542c9e6cebf9077266e096e61e89ac6e276 |

## Review and release boundary

Repinned the blank teaching-review worksheet to the exact substantive candidate and new source blobs; updated the L08 content-version locator. Source line counts are unchanged; all 30 lesson headings, 300 question rows, and existing NOT REVIEWED dispositions retained. This is an AI-assisted editorial correction, not independent human approval. No reviewer or learner results claimed. [T20B launcher](poker_foundations_release_launcher_t20b.py) repins the existing full-history release logic. Full Python and Node integration, generated site, historical compatibility and browser validation remain outstanding. No generated public HTML, original-course material, original progress schema, main branch, workflow or deployment changed. T20C: actual full-history checkout, deterministic rebuild and observed failure reconciliation remain priority; do not expand course scope.

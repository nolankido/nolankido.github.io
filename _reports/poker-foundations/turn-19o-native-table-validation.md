# T19O: Native table-rule validation and exhaustive boundary regressions

Date: 2026-12-04 Pacific. Parent checkpoint 2b9f97419191a2dc71f460f11f4b4076aac10197. New substantive candidate fd1c800777b87fbf03925165155f03aafdb65300.

## Actual recovery and authored-question verification

Fresh direct git ls-remote exited 128 with "Could not resolve host: github.com". Complete checkout remains unavailable.

Recovered the exact Python table modules through the GitHub connector and verified their local Git blobs: _scripts/poker_foundations_table.py (09089e540a4d88b6b492654df18a430c38df5fb3) and _scripts/poker_foundations_table_extra.py (6da23a64ce2a10be17309658c024d5e0beda2cc5). Reused and rechecked the shared rules module (05bbaaab803d9fc6bbbe875314ca19ef8e44d04e).

Extracted all 63 authored table-kind questions (60 in L06-L10 and three in L29) from pinned bank blob b19d4ed1f12ae181c96fb6d469f07e0d617d3341. The transported projection includes complete scenario fields, question IDs, expected choices, ordered option IDs/text labels and claim types, grouped by kind with a label dictionary. Its compact ASCII JSON is 10,800 bytes without a terminal newline; SHA256 8f77b954645df79eb2216f8ade3d0a0b4e2b20152f09e5960b5ccd7d6272b399 matched both connector-side and local hashes. No complete bank reconstruction.

Native Python 3.13.5: all 63 expected answers, all 178 option labels and all 23 table scenario kinds agreed with the actual question contract and label generator. A separate local calculation agreed on all answers, including 315 five-card selections for the authored pot-winner/award cases and per-counter allocation for odd chips. Rendered all 63 scenario fragments using simplified fixture card markup, verified card order where applicable, and found no script, form, iframe or input. All 23 negative controls removing the correct choice were rejected. This does not test full lesson rendering or prose feedback.

Combined with T19N's 55 math-kind checks, 118 distinct authored question records now have native Python contract checks and a separate computational answer comparison in these two turns. No discrepancy was found in the tested scope.

## Permanent improvement

Added _tests/test_poker_foundations_table_exhaustive.py, verified Git blob 055e3cd3217b65c80b203b56991bf9cf3248e8d6. All three new unittest methods passed natively (rerun: 0.502 s). The existing local release checks' test_poker_foundations*.py discovery pattern includes the new file. The full tracked-inventory check has not run.

| New regression coverage | Observed count |
|---|---:|
| First/last action at every supported 2-, 6- and 9-seat button/street/active-subset combination (at least two active seats) | 38,896 |
| Cumulative two-short-all-in reopening checks, opening amounts 2-15 | 3,045 |
| Permitted minimum raise-to totals | 1,575 |
| Non-reopened minimum raise requests rejected | 1,470 |
| Positive small contribution vectors (2-4 seats, 1-5 counters each), fold subsets with eligible recipients | 6,625 |
| Contribution/fold states with no eligible recipient rejected | 4,475 |

The independent per-counter layer oracle also verifies exact pot amounts, eligibility, refunds, conservation and exclusion of folded players. These are bounded deterministic coverage counts, not learner trials, real-game verification or a proof of every venue rule. Existing Module 2 tests and complete bank integration were not executed; the new standalone methods require no generated site.

## Handoff and release boundary

Course content, question data, lesson versions, application code, independent teaching-review worksheet and generated public HTML remain unchanged. The new regression is the only change to the substantive candidate. The T19M JS results and T19N math checks apply to unchanged tested inputs.

Repinned the existing hardened launcher without changing its logic: [T19O launcher](poker_foundations_release_launcher_t19o.py), Git blob 9f8062d9333480824b748c2e9b730c4efdc782d1, SHA256 284afa5c80c2c63d18afa5caf226e9ee7b57d61958de2d69534dfd8f05654d77. Syntax and CLI help checked; no Windows execution or actual rebuild claimed. This supersedes the T19K launcher so the new regression is included in the intended run.

Complete checkout, full native bank validation, actual lesson-page assembly, historical Python inventory, generated-site browser checks, independent teaching review and owner publication approval remain outstanding. No merge or deployment.

T19P: prioritize recovery of remaining basic/preflop/postflop/capstone validators or an actual complete checkout. Continue toward a real generated-course parity result rather than expanding the curriculum.

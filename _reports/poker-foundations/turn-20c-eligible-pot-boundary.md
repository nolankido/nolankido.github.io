# T20C: Teach the eligible-pot denominator for short all-in calls

Date: 2026-12-06 Pacific. Parent checkpoint `fd49f902da863fa2468fb3c518c11ae586daaaf4`. Substantive candidate `6e2ad8598a23eb8dfaf6619018781c91e9fb93a6`.

## Observed teaching gap

Lesson L23 already defines the eligible pre-call pot and gives correct answers for fully matched and stack-limited calls, including q.l23.012. Its worked example, however, only shows a fully matched call. Its recall prompt does not ask the learner to remove an uncalled excess. After T20B clarified the distinction between full and short all-in calls, L23 needs an explicit bridge from the L08 call-price and L10 pot-accounting concepts to the eligible denominator. This is a missing instructional example, not a previously incorrect answer key or a change to the math engine.

## Improvement

Retain the original fully matched worked example. Clarify that the simple model assumes no fees and excludes uncalled excess and ineligible pots. Add a separate fictional heads-up example with a 60-counter eligible pot before a new 50-counter bet, 20 behind and nothing paid this street; no other action or fees.

| Quantity | Worked example | Changed recall example |
|---|---:|---:|
| Eligible pot before new bet | 60 | 80 |
| Opponent bet | 50 | 60 |
| Available stack and additional call | 20 | 20 |
| Uncalled return | 30 | 40 |
| Eligible pot before call, including matched opponent wager | 80 | 100 |
| Final eligible pot | 100 | 120 |
| Break-even expected pot share | 1/5 (20%) | 1/6 (about 16.67%) |

The wrong worked-example denominator 130 would include 30 returned counters that cannot be won. The changed recall example uses different amounts from the worked example and the existing q.l23.012 question (100, 80, 30), rather than providing that question's answer in advance. These are single-pot chip calculations, not tournament payout or strategy advice.

Increment only L23 contentVersion from 1 to 2 in both catalog and bank. Parsed comparison of the complete parent and updated source shows all 300 ordered question records unchanged, all other 29 lesson records and metadata unchanged, 89 recall points retained, and source line counts preserved. Existing question coverage and quality reports measure unchanged question data and allocations.

## Actual validation

Fresh native git ls-remote returned exit 128: Could not resolve host github.com. No complete checkout was obtained. Recovered the exact unchanged rules and math modules and verified their complete local bytes using native git hash-object:
- _scripts/poker_foundations_rules.py: 05bbaaab803d9fc6bbbe875314ca19ef8e44d04e
- _scripts/poker_foundations_math.py: 70f5038cfbce34b3ae0bf2b5c4553287caaae63c

Three native Python 3.13.5 unittest methods passed using those actual modules and source-derived L23 projections. The projections contain the exact edited teaching/recall/worked fields, 12 scenarios, expected answers and ordered option IDs/text, plus the catalog version, quota and IDs. Native canonical JSON SHA-1 matched independently derived connector digests: bank 604d934448da4826616bf6bae5869e7d8f810548, catalog b6284b48d0c9b286c43f1caa1b869d57ece6c26d. These are scoped projection tests, not a full-source build.

- Reconciled both short-call examples and the original full-call example against the actual rules contribution ledger, actual call-cost function, exact math question contract and an independent arithmetic ledger.
- All 12 existing L23 expected answers and 36 ordered option labels matched the production math contract; independent exact Fraction arithmetic confirmed each expected answer.
- Exhaustively checked 1,440 bounded ledger scenarios: ten positive even initial pots, bets 1 through 12, stacks 1 through 12. All 660 short calls, 120 exact-stack full calls and 660 fully affordable calls preserved counter totals, correct refund, eligibility, matched pot and exact break-even fraction.

All 36 progress test bodies ran successfully (645 assertion calls) in the connector JavaScript execution environment using the exact verified progress JavaScript, actual updated full curriculum, exact historical legacy configuration and updated continuity helper, with minimal mocked Node fs/path/assert interfaces and JSON clone for plain fixtures. The added L23 test requires only L23's v1 completion to become review, preserves the other 29, performs no automatic write on loading, and permits explicit v2 completion without changing the original Study Desk or unrelated storage. This is not a native Node or browser run. The Python wrapper now requires 36/36; added a full-render L23 regression for execution in a complete checkout.

| Changed path | Verified Git blob |
|---|---|
| _source/poker/foundations-curriculum.json | 9abc6596777e8bc07d932648a568bd253801c9ab |
| _source/poker/foundations-pilots.json | 6b74cb488578b5cfbb3bf34aac65eaa13bb46b29 |
| _tests/pf_progress_continuity.cjs | 4635da70d719f49a0fdc610c4a391495189fbebf |
| _tests/test_poker_foundations_progress.py | fc626593dcca82831572989413ec67c4a316799e |
| _tests/test_poker_foundations_v2.py | e23f0a2e9265089a6e817dd77cc683bf595b85c2 |
| _tests/test_poker_foundations_pot_boundary.py | df6b69c47aa3c3fed5a1b59c6af6a4f3a4b1f1b2 |

The last blob matches the executed native test bytes; the other source blobs are verified exact committed readbacks of the prepared changes. Full Python validator, renderer and native Node wrapper remain unexecuted.

## Review and release boundary

Repinned the blank independent teaching-review worksheet to the new candidate and source blobs, updating the L23 version while keeping all 30 lesson and 300 question entries and NOT REVIEWED dispositions. This is AI-assisted teaching development, not independent approval. [T20C launcher](poker_foundations_release_launcher_t20c.py) repins the full-history T20B launcher with no logic change. No question versions, other lessons, legacy progress material, generated HTML, original historical baseline, main, workflow or deployment changed. No full build or real browser pass claimed. T20D: prioritize obtaining a complete checkout and resolving actual integration failures; avoid speculative curriculum expansion.

# T20D: Clarify checking and the free-card boundary

Date: 2026-12-06 Pacific. Parent checkpoint `e51d0b3613b07de848ca6d6c2bc9c167a24d15fe`. Substantive candidate `e04354e9917cbf0ae6984288f0ea2740c58eaeaf`.

## Observed ambiguity

The T19I revision correctly distinguished the end of community-card dealing from the end of river betting. Question q.l20.003 still compressed an earlier-street check and the condition for seeing a free card into "seeing the next card requires no subsequent bet." This can obscure the distinction between a player's stated purpose and what the other player does afterward. The existing scenario key and choice are correct. The updated feedback explicitly states that a later player may still bet, and the next community card is free only if the betting round closes without another payment from the player and that player remains in the hand.

## Improvement

Retain the existing river example and add a separate fictional heads-up flop with 30 counters in the pot, ample stacks, zero current-street contributions and no fees or side pots. A checks first. The following are separate alternatives, not sequential actions:

| Subsequent action | Additional A payment | Matched pot | Outcome |
|---|---:|---:|---|
| B checks | 0 | 30 | Turn dealt |
| B bets 10; A calls 10 | 10 | 50 | Turn dealt |
| B bets 10; A folds | 0 | 30 | B wins; 10 uncalled returned; no turn dealt |

The example demonstrates action and accounting, not an action recommendation. The existing recall point now explicitly distinguishes a check from a guaranteed free next card. Increment L20 contentVersion from 2 to 3 in both sources, and q.l20.003 question version from 1 to 2. Only the question's explanation, correct-choice feedback and version changed; all scenarios, expected answer keys, option IDs/text/order, other feedback, references, prompt and difficulty are unchanged. All 299 other complete question records and 29 other lesson records are identical to the parent. All 300 questions, 30 lessons and 89 recall points retained. Source line counts unchanged.

## Actual validation

A fresh native git ls-remote failed with exit 128, Could not resolve host github.com. Full checkout remains blocked. Three native Python 3.13.5 unittest methods ran against the actual changed L20 field projections, checking explicit conditional feedback, all three flop alternatives with chip conservation, and an independent classification of all eight existing L20 expected answers. The bank/catalog canonical JSON projection SHA-1 digests independently matched between native Python and the connector-derived data: 1b0daf59fccbe5ec5bc32547c9eda82bc50b2f3f and 6a08f1c30117ab39690773cad68ac5292bfbd163. These are source-projection tests and independent bounded arithmetic, not execution of the complete production rule engine or full renderer.

The eight complete input source/test blobs independently matched Git object hashes. Executed 37/37 progress test bodies in the connector V8 environment (689 assertion calls) with actual unchanged progress JavaScript, updated full catalog, legacy configuration and test helpers, using minimal mocked Node filesystem/path/assert and JSON-clone interfaces. Retained the original T19I v1-to-v2 regression using an explicit v2 target fixture; added the v2-to-v3 case. The new case proves that only L20's previous completion requires review, the other 29 remain complete, loading does not write, and explicit completion stores version 3 without changing original or unrelated storage. This is not a native Node or browser run. Updated the Python wrapper receipt to 37/37 and extended the existing full-render L20 regression for later execution.

| Changed path | Git blob |
|---|---|
| _source/poker/foundations-curriculum.json | 335f4240a2100689788da55548ce542508b2fb2e |
| _source/poker/foundations-pilots.json | 783cb1b991d913f3b6c22bc5a2942d3242b71a68 |
| _tests/pf_progress_continuity.cjs | 1f00ae29a2fbaf6320edfa3260746608e55927d4 |
| _tests/test_poker_foundations_check_boundary.py | 2597d9c7cdd73ea42d45a19f7ac147469b09fdc6 |
| _tests/test_poker_foundations_progress.cjs | 68e04ed1d75f69d520aef2505cf3da95813ab9f7 |
| _tests/test_poker_foundations_progress.py | 4235183de70f48b2ebcdb1b3d8bd0aa55adf93db |
| _tests/test_poker_foundations_v2.py | a4c6010a899eb4a0f70262505a45f01ee6e8504b |

The native test blob exactly matches the tested local file. The complete source comparison and progress test execution occurred before the substantive tree was written; a transient connector disconnect interrupted the first readback and the saved tree was subsequently retrieved and committed. The report does not claim an executed full Python renderer or native Node wrapper. Existing question bank coverage/quality reports measure the unchanged inventory, answer positions and distinct nonempty feedback; the corrected feedback remains distinct within its four options. Complete report validation remains pending.

## Review and release boundary

Repinned the blank independent teaching-review worksheet to the new source commit and blobs, updating the L20 lesson and q.l20.003 question version locators; all 30 lesson and 300 question entries and existing NOT REVIEWED dispositions retained. No independent teaching approval. The [T20D launcher](poker_foundations_release_launcher_t20d.py) repins T20C without changing transport or receipt logic. No other lesson, original-course material, storage schema, generated public output, main, workflow or deployment changed. Full checkout/build, historical integration, actual generated-site browser checks and independent teaching review remain pending. Next T20E: prioritize full checkout and actual integration failures, not curriculum expansion.

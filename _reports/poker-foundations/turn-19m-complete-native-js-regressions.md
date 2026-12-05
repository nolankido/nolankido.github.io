# T19M: Complete the scoped native JavaScript regression evidence

Date: 2026-12-04 Pacific. Parent checkpoint e38ef4c3f86c49172e814c246e1f53b03eb020e7. Substantive candidate 99e77a9d09460ccdbc6687830ff23d4deb6abb55.

T19L had already been committed before the interrupted conversation: two standalone suites and the progress suite had native Node results. T19M recovered the remaining five suites and ran all seven together through the existing per-suite runner. No source change was warranted by these runs.

## Actual observed execution

Fresh direct git ls-remote exited 128 with "Could not resolve host: github.com". Retrieved source, test and fixture files through the GitHub connector at the exact substantive candidate. Reconstructed the exact bytes of 16 additional dependencies for the five remaining suites, including the seven-hand replay bank with all 70 stored frames, without generating those expected frames from the code being tested. Verified each local Git blob against the pinned source. Reused the 11 byte-exact T19L dependencies and the verified curriculum field projection consumed by the progress test. Recovered the exact release gate and evidence modules as well.

Ran native Node v22.16.0, with native module loading and assertions. Each of the seven actual test entry points was executed through the unchanged `poker_foundations_js_gate.run_suite` function, including timeout, clean NODE_OPTIONS/NODE_PATH, exit status and the actual evidence-floor check. All seven exited zero and met every reviewed floor. Ran the exact progress entry point separately with the same clean environment; 34/34 passed.

| Standalone suite | Observed receipt |
|---|---|
| Betting / side pots | 1,010 rounds; 4,940 transitions; 2,010 settlements; 27 negative checks |
| Starting-hand / board texture | 12 starting-hand cases; 16 boards; 176 fields; 1,112 negative checks; 181,501 subsets; 608 next cards; 8,379 backdoor pairs; 28 mocked control cases |
| Pot odds / equity | 2,056 odds cases; 2,203 runouts; 92,526 evaluations; 120 predictions; 32 negative checks; 11 mocked DOM cases |
| Guided replays / tournament | 7 hands; 70 frames; 40 actions; 20 negative checks; 309 navigation checks; 33 tournament steps |
| Hand rankings / best five | 14 comparisons and 12 builders |
| Position trainer | 59,400 answer combinations across 18 cases |
| Range explorer | 34,307 class checks; 241,085 physical combination checks; 203 partitions; 2,012 weighted cases; 24 negative checks; 12 worked UI fixtures |

These counters describe different types of assertions or test coverage; they are not distinct learner trials and should not be summed into a single accuracy statistic.

## Recovered exact additional blobs

| File | Git blob |
|---|---|
| assets/poker-foundations-betting-tools.js | d01bf69cd2ce9423654f508f8b1e797a85ff55e2 |
| _source/poker/foundations-betting-tools.json | ecd87ad3838ebe8940b6d50f2537e5decb219ead |
| _tests/test_poker_foundations_betting_tools.cjs | 8000d44b9d1856e1834df7c9958098aa2f8d3719 |
| assets/poker-foundations-context-tools.js | 854a90870c7a1bf51acdd34eefb50fe2cc7dfcbf |
| _source/poker/foundations-context-tools.json | 496b2501818a6f20bdb45244f4545fde957dc30c |
| _tests/test_poker_foundations_context_tools.cjs | 4a39fa8f3af04eeaa744cdd572ff9e683b785ad2 |
| assets/poker-foundations-equity-tools.js | 06a1d8286d2fd1ceec71ab0e51b3a94e411ae47d |
| _source/poker/foundations-equity-tools.json | 876131a40bfa30b636e645a1072fafd711e2048d |
| _tests/test_poker_foundations_equity_tools.cjs | 9e6260c09bbcad098331f74560da117785e48074 |
| assets/poker-foundations-guided-replays.js | 7ec8f2ec1fa718d74c93b1860ab23612138c8ce5 |
| _scripts/poker_foundations_guided_replays.cjs | 4d2245044c560fe21eef8a1c493e756cf3509107 |
| _source/poker/foundations-guided-replays.json | 65aba84b3603184e75c4765d864619db8b2072c5 |
| _tests/test_poker_foundations_guided_replays.cjs | ee9f2b6a16d313066396bd2d107a168aa128cb32 |
| assets/poker-foundations-range-explorer.js | d22c10814678e9fac9a4da58617d818e73aca5ce |
| _source/poker/foundations-range-explorer.json | e19b13019ae57e8d0a55641eea2a70c6ade1fcc7 |
| _tests/test_poker_foundations_range_explorer.cjs | 0dfc5e9841158438be6b5c4f4d43a1a5157991b6 |
| _scripts/poker_foundations_js_gate.py | c6f008f7efc59919558a77adef622bca287dc092 |
| _scripts/poker_foundations_js_evidence.py | d134476095b5b274ea58dbe4e7a78545f2a59cd2 |

The 11 previously recovered files are recorded in [T19L](turn-19l-native-js-regressions.md). The curriculum projection remains a projection, not a byte-exact whole catalog checkout.

## Release boundary

All seven standalone suite receipts and the native 34-test progress result are now available, without mocks of Node file loading or assertions. Several suites deliberately use simulated DOM or storage fixtures; these are not real generated-site browser runs. The full gate's tracked-inventory checks and the Python progress wrapper/full regression suite were not executed, because a complete Git checkout is still unavailable. Full website generation, generated-course parity, historical Python checks, real browser tests, independent teaching review and explicit owner approval remain outstanding. No lesson, question, application code, generated output, launcher pin, merge or deployment changed.

Next T19N: pursue the complete-checkout or recover actual Python validation dependencies where possible; prioritize demonstrated failures and full build evidence over additional features.

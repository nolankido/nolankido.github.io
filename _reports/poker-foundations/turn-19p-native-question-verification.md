# T19P: Complete native question-contract and shared scenario-renderer verification

Date: 2026-12-04 Pacific. Parent checkpoint e32c5a479eb2517defe607a965e3d5d5d7f67899. Substantive candidate remains fd1c800777b87fbf03925165155f03aafdb65300.

## Actual source recovery and scope

Fresh git ls-remote exited 128: Could not resolve host: github.com. Complete checkout remains unavailable. Recovered and verified these six additional exact Python blobs through the GitHub connector:

| File | Verified Git blob |
|---|---|
| _scripts/poker_foundations_basics.py | f385d83369eb28c0efd53f2959ab3a908216c532 |
| _scripts/poker_foundations_preflop.py | af5cf8a13c9e76f58d54170235a617c01074662c |
| _scripts/poker_foundations_postflop.py | ba0db55889041410f568bf7427eef8d3fbf5c61c |
| _scripts/poker_foundations_capstone.py | 1c451d3b41fcd6b8155bb06f5c0bc53e41fae7bb |
| _scripts/poker_foundations_components.py | 4dc2410ed7886b18ebcd25792a754e8f1df7d270 |
| _scripts/poker_foundations_lesson_access.py | ccaf8b6e7271b6f09dd9edf9a85c1da6cbb66d55 |

Reused and rechecked the T19N/T19O shared rules, math, table and extended table modules. The actual pinned curriculum (49029b10cffe2e40972b9572342bfffdd25fcf15) and bank (b19d4ed1f12ae181c96fb6d469f07e0d617d3341) remain unchanged. Transported complete scenario objects, expected IDs, ordered choice IDs and applicable claim types for the 182 remaining questions via grouped JSON projections; verified their SHA256 against the connector's pinned source data. No complete question-bank bytes were reconstructed.

## Actual native Python 3.13.5 results

| Question kind family | Records | Option labels | Kinds |
|---|---:|---:|---:|
| Foundational rules (including legacy fold/shared/showdown) | 73 | 218 | 16 |
| Table mechanics (T19O) | 63 | 178 | 23 |
| Preflop | 47 | 155 | 13 |
| Postflop | 46 | 142 | 18 |
| Mathematics (T19N) | 55 | 165 | 15 |
| Capstone judgment | 16 | 48 | 1 |
| Total | 300 | 906 | 86 |

All 182 newly recovered scenario contracts and ordered option labels matched the bank. A separate calculation/reasoning comparison agreed on the new expected answers, including 938 five-card selections for the basic questions and 2,253 for the postflop questions. For all 16 capstone judgment cases, the separate editorial answer comparison and matching case lesson, prompt, explanation and reference fields agreed with the authored bank. Editorial comparison is not independent teaching approval.

Then combined all six question-kind families using the earlier verified math and table projections. Ran the exact shared rules.question_contract and components.scenario_view for all 300 unique question IDs, with the actual card-group wrapper and a simplified accessible card-face fixture. All expected choices and exact option sets matched, and all 300 fragments rendered nonempty with no script, form, iframe or input. Observed 277 named card groups and 856 fixture card faces. This uses the real scenario dispatcher, not the complete lesson renderer or generated website.

Verified the SHA256 of the complete sorted roster, all ordered option-label strings, and canonical scenario/expected/ordered-option-ID records against the corresponding complete pinned source projections. The roster also exactly matches the 300 catalog practice IDs. Thus the scoped native pass covers every authored scenario, not just a sample.

| Compact JSON projection (no terminal newline) | SHA256 |
|---|---|
| Basic 73 grouped records | d7811978fbeac01faa8aa8ef4426b3bd21c680e6cbc74d548345dc788707a851 |
| Preflop 47 grouped records | 5993907033d2ff7d67cb56ba0ba5555e096496d02bcf7d7578bd3def6ceb7608 |
| Postflop and judgment 62 grouped records | d6d2c536467d17ba94726a45b2c20743d0f9d7cfd229caa904e3e2fce75ee496 |
| Sorted capstone ID, lesson, prompt, explanation and reference | c0784f8793a6c63b25c6e8b761edf0a83855eaeeb1ce326c4707b5f1fac95fad |
| Sorted all 300 question IDs | 94bef04016bd91e959c7175cc91f8ae9c6596a31adc9e9cb9946a6e6eefbcbef |
| Sorted all 300 ID/ordered label lists | 3276dbc6b9d00a45710273cc9e36e2d3764b968398eed0c661593b0a77a3fd77 |
| Sorted all 300 ID/scenario/expected/ordered option ID lists, object keys sorted recursively | 6a2c470f2e765489b10b9b41984a10627bba7a7e94d715bd53e259932416c6cc |

## Release boundary

No reproducible discrepancy in this scope, so no application code, teaching content, question records, versions, launcher pin or independent-review worksheet changed. Existing all-bank schema validation and full lesson/page assembly (including actual card renderer, prose, feedback, progress, all original navigation and tool integrations), complete tracked Python test inventory, original site builds, generated-course parity/browser checks and independent teaching approval remain outstanding. Do not interpret the full scenario-contract pass as a full bank or release pass, WCAG certification or observed student learning.

Next T19Q: recover the actual full lesson renderer and its page-assembly dependencies or execute a complete checkout. Prioritize rendered integration evidence over further scenario-only coverage. No merge or deployment.

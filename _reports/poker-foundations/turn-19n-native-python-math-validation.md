# T19N: Native Python mathematics and range validation

Date: 2026-12-04 Pacific. Parent checkpoint b63b1b114d8f851576f9bdfa1eded1a4c15cde87. Substantive candidate remains 99e77a9d09460ccdbc6687830ff23d4deb6abb55.

## Actual source recovery

A fresh direct git ls-remote attempt failed with "Could not resolve host: github.com". Recovered the following exact committed files through the GitHub connector and checked their local Git object hashes:

| File | Verified Git blob |
|---|---|
| _scripts/poker_foundations_rules.py | 05bbaaab803d9fc6bbbe875314ca19ef8e44d04e |
| _scripts/poker_foundations_math.py | 70f5038cfbce34b3ae0bf2b5c4553287caaae63c |
| _scripts/poker_foundations_range_explorer.py | 0dbe2de04ca6ad6d6624cd2ef85859a966224e73 |
| _tests/test_poker_foundations_range_explorer.py | 351a60f396d5647ddd068183bb243e8b6f8a81dc |

Reused and rechecked the exact range fixture (e19b13019ae57e8d0a55641eea2a70c6ade1fcc7), range browser module (d22c10814678e9fac9a4da58617d818e73aca5ce) and equity fixture (876131a40bfa30b636e645a1072fafd711e2048d) from T19M.

Extracted every math-kind question from the actual pinned bank (b19d4ed1f12ae181c96fb6d469f07e0d617d3341). The field projection consists of each record's ID, complete scenario object, expected choice ID, ordered option IDs/texts and claim type. Serialized as compact JSON with no terminal newline, the 55-record projection has 11,404 ASCII bytes and SHA256 037212176f5cd5f8d6153cf8901c90318be60a2dce2af65cfb0a0189005afc08. The connector-side SHA256 matched the locally reconstructed projection. No complete bank bytes or complete checkout were reconstructed.

## Actual observed execution

Python 3.13.5, native unittest, no mocked evaluator.

The three existing arithmetic/validation methods from the exact range explorer test module passed: class partitions and known-card removal, fixed and seeded weights, negative and corrupted fixtures. These exercise all 169 canonical classes across five card-removal partitions, 12 authored presets, 160 seeded weighting cases, and the existing negative controls. The separate integration method requires unavailable full-checkout dependencies and was not executed.

A supplemental local verification script called the exact Python math evaluator for all 55 math-kind records (50 Module 5 records plus five capstone records). Every expected choice, all 165 option ID/text labels and claim types matched. All 15 supported math scenario kinds were represented. A second calculation using exact fractions, direct enumeration, separate five-card ranking predicates and explicit suit-pair counting agreed on every expected answer. For the river cases that second calculation evaluated 9,450 five-card selections. Scenario markup rendered exactly one figure per question, with no script, iframe, form or input, using a simplified fixture card renderer. Full lesson rendering was not tested.

The actual range explorer renderer generated the 12 closed native worked-example disclosures and 12 matching serialized presets; all 14 IDs were unique. The render-only check is not the full integration test.

Recomputed all ten known-hand equity fixtures using the actual Python shared rules and separately enumerated category predicates. Across 2,203 runouts, the second calculation made 92,526 five-card evaluations and agreed exactly with every stored win/tie/loss count and the production Python evaluator. All eight authored pot-odds presets also matched the Python exact threshold and applicable conditional EV calculations. These are rules-level checks, not execution of the complete Python equity-tools renderer/test module.

| Check | Observed result |
|---|---|
| Existing native range arithmetic and validation methods | 3/3 passed |
| Math scenario expected answers | 55/55 matched |
| Math option labels | 165/165 matched |
| Math scenario kinds | 15/15 represented |
| Range native worked examples and presets | 12/12 verified |
| Known-hand equity fixtures | 10/10 matched |
| Known-hand complete runouts | 2,203 checked |
| Pot-odds fixtures | 8/8 matched |

The supplemental oracle is a separate calculation, not an independent human teaching review. No reproducible discrepancy was found within this scope, so no lesson, application code, question, fixture, progress version or launcher pin was changed.

## Release boundary

Native Python validation is still partial. The full bank validator, remaining course-specific Python modules, original range integration method, tracked historical inventory, full generated site, browser integration, independent teaching review and publication decision remain outstanding. T19M's seven native standalone JS passes and 34 native progress tests remain valid for the unchanged candidate.

T19O should prioritize the full checkout or recover additional Python build/validator dependencies, especially non-math scenario validation and actual page assembly. Do not treat the scoped checks as a release pass. No merge or deployment.

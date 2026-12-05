# Strategic Turn 29: shared financial model contract

December 5, 2026. Parent checkpoint bede0a2ba5064ea6cef813bc9a95e57c2e1f09b4. Nonproduction draft work in PR 485 only.

## Changes

- Wrote a common units, valuation, ramp, quality, payback, and model-comparison contract in turn29-financial-contract/model-contract.md.
- Corrected phantom lost tasks at exact ramp boundaries (90 target, month 7 of 10: old 62, correct 63).
- Scenario and risk tools now contain an identical offline cash-flow kernel. Nominal deterministic arithmetic uses exact BigInt units; sampled and discounted paths use floating point. The risk model remains explicitly limited to common economic/cash fixed costs and zero fee delta, rather than silently dropping unsupported scenario inputs.
- All three calculators default to quality unknown; explicit assumed equivalence is not real approval. Zero initial outlay no longer produces a numeric payback; operating losses remain visible. Turn 25 permits zero tasks as the nonnegative recovery threshold when all fixed costs are zero.
- Tightened scenario/risk core input validation to at most two decimal places, and updated Turn 28 handoff copy without changing its worksheet script.

## Verification

28 cross-tool regression groups executed successfully in an isolated JavaScript runtime on the exact candidate cores and again using Git blob readback. Includes 12,810 ramp boundary combinations per model, degenerate risk and discounted scenario equivalence, signed fees, partial cash realization, exact decimal nominal recovery, quality holds, zero outlay, invalid inputs, seeded reproducibility, percentiles, noindex, inline script and kernel parity. Original and corrected ramp values independently compared. The fictional shared anchor retains $180 monthly economic benefit, $1,560 undiscounted 12-month economic NPV, and at full cash realization $1,560 cash NPV. With 50% cash realization cash NPV is $120. No measured return or adoption recommendation.

Exact candidate blobs:
- turn25-workflow-economics/calculator.html: 66ced36fce97bac3df663fddec5adabc1b83ee0a
- turn26-investment-analysis/scenarios.html: 306210f1fef5869db9b757fe26dbced7ded1d3c7
- turn27-investment-risk/risk.html: 35983959779ce12bc50e2a81e75fae4da57b9530
- turn28-decision-center/index.html: 2454732be2724a5dd436bd6dd39fa14de2463754
- turn29-financial-contract/test-financial-contract.mjs: 6798d210a664a60ba70045a58cf5d9cbf1a5c6f2
- turn29-financial-contract/model-contract.md: f2dbc29554156b56f5dd198f7decbf35d1f867a8

The Node CLI wrapper is committed for local use; the suite's function executed in the isolated JavaScript runtime, not the Node file-loading wrapper. Node 22.16.0 is installed locally, but GitHub DNS still fails and html5lib is absent. No complete checkout, browser run, strict HTML5 validation, deterministic site build, full release suite, live HTTP, or production deployment was performed. Turn 28 worksheet script is unchanged. No new tracking, network dependence, external service, Actions, main or production changes.

## Next

Turn 30: qualify the integrated offline four-page workflow with actual browser navigation, input/render/reset/hold transitions, mobile and print checks, and a portable reproducible local preview. Continue full site release qualification only after checkout and dependencies are available.

# T19W: Require reviewed, active course asset declarations

Date: 2026-12-05 Pacific. Parent checkpoint `8b303f089f5e1dbfaa38952d1cae4337f331023f`. Substantive candidate `2156921db64c4d0e422db1382026c7d1cc4d668d`.

## Observed failure

Fresh native `git ls-remote https://github.com/nolankido/nolankido.github.io.git HEAD` failed with exit 128 because github.com could not be resolved. No full checkout was available. Recovered the exact previous parity auditor (Git blob `a4393ef299070ca968437080b94f08a60157ee09`) and original-navigation dependency (Git blob `b8fbf33eb512588bb08749d5a08189eec14e63e6`); verified both complete files with native `git hash-object`.

The previous auditor compares a three-field asset tuple but ignores execution and stylesheet applicability attributes. Native Python reproduction on that exact prior source accepted all 18 altered declarations: non-JavaScript script types, nomodule, async, invalid integrity, duplicated src/defer; print-only or disabled stylesheets, incorrect type or integrity, duplicate href/rel; assets moved to body; extra preload and masked duplicate-attribute references. These are controlled mutations, not evidence that deployed assets are defective.

## Implementation

Inspected all eight expanded course head renderers and the two final style/font post-processors. The reviewed renderers emit ordinary versioned stylesheet links (rel and href) and deferred classic scripts (defer and src), intended as direct head children. Require that exact attribute-name contract and location for course asset references, including non-stylesheet links and any raw duplicated attribute values matching the course asset path prefix. Attribute order and quoting do not matter. Existing inventory/version/defer, hidden-context, fragment, anchor and navigation checks remain intact. Other site assets are outside this new contract. No learner content, renderer, asset file, generated output, original progress material, or historical baseline changed.

## Verification

- Exact previous inspector: 18/18 adverse variants falsely passed.
- Corrected inspector: all 18 rejected, with explicit reviewed-head-attribute diagnostics.
- New native test module: 6/6 passed. Positive controls cover standard declarations, reordered attributes, unrelated assets, and comment/inline text isolation. Negative controls also cover legacy pages and inactive wrappers.
- Existing exact recovered parity test module (Git blob `9e887e972b228c3aca397413825b4b797a8be0bb`): 20/20 passed.
- Total: 26 passing native unittest methods on Python 3.13.5; both committed source and new test blobs match the locally tested bytes.

| File | Tested Git blob |
|---|---|
| _scripts/poker_foundations_release_audit.py | 92050158ee6b4901a96d65da0a51048d81ded1bc |
| _tests/test_poker_foundations_asset_contract.py | 2f99d0226f74ec23559880d9d6dfef7813560d61 |

The new test is picked up by the existing course Python discovery pattern. The new guard tests source declarations, not browser execution, network delivery, CSP, or a full generated-site rebuild. Scope is the existing root-relative course asset prefix, not general URL resolution or HTML validation.

## Release boundary

Repin the existing offline-capable [T19W release launcher](poker_foundations_release_launcher_t19w.py) to the substantive candidate; no launcher logic change. T19U is retained as historical pinned inventory; T19V and T19W are bounded follow-on deltas. All 30 draft lessons, 300 questions, 12 tools, original progress inputs, generated public HTML and independent-review worksheet remain unchanged. No full build, browser pass, historical reconciliation, independent teaching review, merge, or deployment. T19X: prioritize actual full-checkout release validation and real generated output failures. Avoid further speculative course expansion.

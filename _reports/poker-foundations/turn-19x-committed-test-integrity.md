# T19X: Bind course test evidence to committed test contents

Date: 2026-12-05 Pacific. Parent checkpoint `bba4bc43b9729c555c362a22aec5ca8800d3a0ef`. Substantive candidate `dc57a236392ff774ed4cb0f62e50f7157a0ab4a7`.

## Observed defect

Fresh native `git ls-remote https://github.com/nolankido/nolankido.github.io.git HEAD` exited 128: Could not resolve host: github.com. A complete checkout and full release build remain unavailable.

Recovered the exact committed JavaScript gate, evidence helper, and regression module; native git hash-object matched their respective blobs c6f008f7efc59919558a77adef622bca287dc092, d134476095b5b274ea58dbe4e7a78545f2a59cd2, and 19df004f913a869cf36baf770c8b2895ddb08588. In a temporary native Git repository, committed the seven standalone suite files and two progress entry points as fixtures, then replaced all seven standalone suites in the working copy with scripts that merely printed the expected receipt. The old inventory accepted the names, and actual Node execution returned seven reported passes with gate exit 0. This is a reproduced false pass for altered working-copy test contents, not a claim that any real committed poker suite is defective.

## Correction

Read the exact HEAD commit and its _tests Git tree entries, including object kind, mode and blob ID. Retain the existing required filename inventory, and check that each relevant local file is regular, not a symlink, and hashes byte-for-byte to its committed Git blob (SHA-1 or SHA-256 according to the object ID length). Include the wrapped progress JavaScript suite and all matching course Python test files. Preserve the public inventory API and the existing Node exit/output receipt floors. Main captures the full revision/test snapshot before execution and rechecks it after every suite, blocking before another suite runs if the snapshot changes. A clean checkout is required; staged-only edits or checkout byte conversions do not qualify as committed bytes.

## Actual validation

Python 3.13.5, Node v22.16.0, Git 2.47.3. The five existing native regression methods passed before the patch. All eleven methods passed after the patch (six new, five existing), including actual Node subprocess execution and real temporary Git repositories.

New coverage: receipt-only working-copy replacements blocked before execution; staged modifications rejected; both progress files' bytes checked; committed synthetic positive control accepted; a native suite that modifies the following suite is stopped before the latter runs (sentinel absent); and a HEAD advance with identical test files is rejected after the first suite. The positive synthetic fixture tests the gate, not poker behavior.

| File | Native-tested Git blob |
|---|---|
| _scripts/poker_foundations_js_gate.py | c103dd3680aa8f07a7784635a4229529f8b60fd7 |
| _tests/test_poker_foundations_js_gate.py | 580536e0f47873802d9c2383d63b0444c972c110 |

Committed source and test blobs match the locally tested bytes. The existing test discovery pattern includes the expanded module.

## Scope and release boundary

This is a direct committed-test integrity check, not a sandbox for malicious committed code, an audit of every transitive dependency, or protection against concurrent transient file changes between snapshots. Real full-site and actual course suite execution on the complete candidate, historical compatibility, browser validation and independent teaching review remain outstanding. The full gate requires a byte-exact checkout (including line endings). No course data, original or expanded lesson, learning tool, generated HTML, frozen historical inventory, independent review worksheet, main branch or deployment changed. The [T19X launcher](poker_foundations_release_launcher_t19x.py) is repinned to the substantive candidate with no logic change. T19Y: obtain the full checkout, run the pinned release and address actual build failures; avoid additional curriculum expansion.

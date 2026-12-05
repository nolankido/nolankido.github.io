# T19S: Restore original study handoffs and reconcile current home contracts

Date: 2026-12-04 Pacific. Parent checkpoint fe695569411a24e96c2ec04b8318c202404c0ee6. New substantive candidate 0f86971313c14a69125259a1e758731ad50162d0.

## Observed problems

The exact current original-map source contains a link to #beginner-next-step but no such ID. Four IDs present in the older published course HTML and 181-anchor historical baseline were absent from the current map source: beginner-next-step, beginner-next-step-heading, return-practice, return-practice-title. The older course-route test also still permits only one new anchor (practice-tools) and only three optional-practice links despite the expanded home renderer. These are source-confirmed incompatibilities; no full-site failing test run was available.

## Changes

Restored the original two study sections and all four historical IDs with concise checkpoint and later-review guidance. The restored text offers a complete fictional hand, fresh practice, recall, correction and a private study note, without requiring a wager or claiming a measured learning schedule. Existing map bytes are unchanged apart from the insertion immediately before course-finish. No lesson or question record changed.

Replaced the obsolete current-home anchor assumption with a strict Counter equality: all 181 historical IDs plus exactly 240 explicitly enumerated additions, with each ID required once. The 421-ID total is an expected generated-page contract, not an observed complete render. The additions cover the dashboard, expanded overview, practice menu, 12 tool roots/headings, authored exercise IDs and 84 best-five card controls. Independently enumerated these additions from the pinned tool renderer literals and fixture IDs; the sorted compact JSON checksum FNV-1a aa9e7955 matched the locally tested roster. No blanket prefix exemption or acceptance of arbitrary new IDs.

Replaced the old three-link menu expectation with the exact 15 ordered destinations, required unique targets, descriptive link text and explanations. The original three entries retain their previous minimum total description length. Retained the 1,000-word introductory budget before the first learning map, now the expanded dashboard. Added order requirements including the restored sections and expanded overview. Only the two current-home methods and imports changed in the inherited test module. Its full predecessor hash/inventory method and exercise byte-preservation method are unchanged (AST comparison verified); the frozen historical baseline and history adapter remain byte-identical. Do not treat this correction as resolution of all historical release failures.

Added four scoped unittest methods, and made the generated parity plan require the four restored anchors. Extended the original generated-site browser journey with two local review arrivals and the complete-hand checkpoint link. These generated-site checks remain unexecuted.

## Actual verification

Direct git ls-remote again exited 128: Could not resolve host: github.com. Recovered the exact original map and actual poker_beginner_path.py through the connector; both local Git object hashes matched. Locally reproduced the missing source target before changing the map. The patched source preserves the old bytes when the inserted sections are removed. Python 3.13.5: all four new source/contract tests passed, including 19 negative controls for missing, duplicated, unavailable or wrong targets, incorrect heading association, bad menu entries, descriptions and unexpected inventory. The tests inspect actual map markup and extract the literal menu from the byte-exact builder module with the Python AST; they do not call the complete home builder. The inherited test file was syntax-checked.

Native Chromium using page.set_content on the exact revised map fragment: four contexts (320 and 768 CSS px, JavaScript enabled and disabled). Eight local Enter arrivals at the two restored sections/headings passed, and eight checkpoint href/count assertions passed. This is an isolated source fragment without production CSS or actual cross-page navigation.

| File | Verified Git blob |
|---|---|
| _source/poker/beginner-learning-path.html | 60fd4434aeb2d7a477bd101fea11bd915ff70d6e |
| _tests/course_home_contract.py | 88c2b5a7a8e3ba3d49e713262487b3434e0c5639 |
| _tests/test_poker_foundations_home_contract.py | f8ae2731652f6c411736d78106731d6cb9eeb936 |
| _tests/test_course_route.py | 54502f009a2b6fe43432c6ff2ee3984b445feb79 |
| _scripts/poker_foundations_release_audit.py | d0d4dc76af764bc4633fdbd6677697ecfd957a4b |
| _tests/poker_foundations_paths_browser.py | 73f10e5cb47dc4383357a4988f97db06e5336d8a |

The first four changed-file blobs match the locally tested or syntax-checked bytes. The last two are verified committed readbacks of the small generated-site gate edits. The existing test_poker_foundations*.py discovery includes the new test module.

## Release boundary

The exact curriculum and bank blobs, original Study Desk material fingerprint inputs, historical baseline and independent-review worksheet remain unchanged. The two restored course-map sections are navigation/review guidance, not modifications to the 30 authored lessons or their 300 questions. No generated public HTML, merge or deployment.

Repinned the existing hardened [T19S launcher](poker_foundations_release_launcher_t19s.py) without changing its logic. Git blob 02bfb8a9b77c5bd86310ca1761a2c4bf52df27f3; SHA256 e11c95c222232622114adb65986e5c54bc49710e03586f570224d2676fe55263. Syntax and CLI help passed. Full checkout/build, whole generated-home anchor inventory, historical source/output hash reconciliation, full native regression, generated-site browser traversal, independent teaching review and owner publication decision remain outstanding. Local html5lib is not installed, so the historical module was not executed. No full historical-suite pass claimed.

T19T: prioritize an actual complete checkout and full site render; reconcile exact historical source/output deltas against real generated bytes without weakening predecessor integrity tests. Avoid further course expansion until these release blockers are resolved.

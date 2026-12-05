# T19R: Explicit start and resume actions for both learning paths

Date: 2026-12-04 Pacific. Parent checkpoint 9a19fd762f99ec26c00fe011c56ae79710d700c1. New substantive candidate f156c3d2d435fcb9718bdba9ea1c3b9604b94276.

## Observed navigation inconsistency

The course-home title row still labeled the original six-stage destination "Start lesson 1", with no direct expanded-course start in that row. Its generic resume label led only to the original Study Desk. The body did distinguish the courses further down. This was observed in the actual pinned source, not a claim about a newly generated or live page.

Replaced the title row's three anchors with five clearly labeled native anchors:

| Label | Destination after original entry relocation and pinning |
|---|---|
| Start expanded draft course (primary button) | /poker/first-decisions/#pf-l01 |
| Start original six-stage course | /poker/first-decisions/#course-first-pass-title |
| Resume expanded lessons | #pf-dashboard |
| Original Study Desk | /poker/study/#course-progress |
| New to cards? | #card-basics |

Making the expanded draft start primary is an editorial design choice for the current development course. The original short route remains directly available, and the draft label must remain until review. No new JS, storage, tracking, CSS or account requirement. The existing poker_course.entry function still locates and moves the row by its unchanged bare original source href and card-basics href. The original wrapper pins just the original start; other fragments are unchanged. The material files hashed by the original Study Desk configuration are untouched.

Updated the exact entry destination contract in the existing parity/legacy navigation helper, and added six negative entry mutations in a new unittest method. Updated the generated-site two-path suite to require all five entry arrivals (four width/script contexts); updated the inherited learning-path browser journey to select the explicitly named original start, rather than the primary button. Updated the current header/map destination assertions in the older course-route test. No historical hash checks were removed or relaxed.

## Actual verification

Fresh direct git ls-remote returned exit 128, "Could not resolve host: github.com". The full checkout and rebuild remain unavailable. Chromium also refused navigation to a synthetic intercepted origin with ERR_BLOCKED_BY_ADMINISTRATOR, so browser work was restricted to in-memory fixtures.

Recovered the exact native legacy navigation helper/test files (old blobs c36485dc1aceec01a077aeaba68176da82b624f2 and 1afadb2ff130b416415f23127928a13f2d16dc78) and rechecked the four existing T19Q audit/assembly files by Git hash. All seven original legacy-navigation tests passed before modification. After modification, all eight legacy-navigation and all 24 prior parity/shared-assembly unittest methods passed, 32/32 total, Python 3.13.5. Six incorrect entry permutations or omissions were correctly rejected. The committed helper and regression test blobs match the exact local tested bytes.

Recovered the actual poker_course.entry function excerpt and original source row from the pinned files. Length and connector-derived FNV checksums matched locally (entry 683 characters, 9cb4b485; old row 331 characters, b7fac362; revised row 502 characters, 59c1d1a3). The exact function executed locally in an isolated namespace with its real route and re import, using the actual revised row in a minimal body/header fixture. Confirmed relocation immediately below the title, removal of the source row, preservation of unrelated fixture bytes, correct pinned destination list, unchanged non-home route and rejection of the old three-link header. These are verified excerpts, not byte-exact full poker_course.py or full HTML recovery.

Native Chromium 144.0.7559.96, isolated page.set_content with the relocated markup and scoped production CSS declarations (not the complete site stylesheet/font/layout). Eight cases: 320, 390 and 768 px at standard text size plus 390 px with a 32 px root size, each with and without page JavaScript. All eight cases passed; 40 link-size and accessible-name/href checks, 40 native Tab focus checks and 16 Enter arrivals at the local dashboard and card-basics placeholder fragments. All five links measured at least 43.9 CSS pixels high in each case. No row or fixture horizontal overflow. Cross-page arrivals were not exercised; the new generated-site browser and historical current-entry tests have not run. The first enlarged-text fixture had an overflowing default unstyled heading; adding the actual site's page-title wrapping declarations corrected the fixture, not production code.

| Changed file | Verified Git blob |
|---|---|
| _source/poker/free-poker-learning-path.html | 92cf448fc7ce3538317b57aa5b524c20a8fa4969 |
| _scripts/poker_foundations_legacy_nav.py | d8ac1b9434f519066869e6b0cfe6cfecfd3f7ccc |
| _tests/test_poker_foundations_legacy_nav.py | 3860c4304acaede76d57b7764c30a0637d2594eb |
| _tests/poker_foundations_paths_browser.py | 94c69a36eb9be1c419d3ec629d4fa47bc67b6421 |
| _tests/learning_path_browser.py | 0026b0794356d7c22375e4674304f4bd8bc08995 |
| _tests/test_course_route.py | f8e1103552c7699d857308ddef95b4661f1b563e |

## Release limitations and next action

The curriculum and bank blobs (49029b10cffe2e40972b9572342bfffdd25fcf15 and b19d4ed1f12ae181c96fb6d469f07e0d617d3341) and independent review worksheet (0afe09ef20f9b667a295c59da8203970ba030b7f) remain unchanged. All prior scoped answer, progress, and JS evidence still applies. The full 30-lesson renderer and whole-site build were not recovered in this turn.

Identified existing historical test incompatibilities by reading the actual source: test_course_route.py still requires the only new anchor to be practice-tools, whereas the baseline lacks pf-dashboard and the current expanded dashboard introduces it; the same test module still expects a three-link optional menu, whereas the pinned renderer has 15 links. These are preexisting mismatches, not observed full-run failures. The exact predecessor hash and inventory contracts must also be reconciled through reviewed history boundaries, not by dropping assertions or accepting arbitrary changes. They remain intact. The original card-basics follow-on links also retain their bare lesson destination and should be reviewed for path clarity.

Repinned the unchanged hardened launcher: [T19R launcher](poker_foundations_release_launcher_t19r.py), Git blob bbab960bd6f93d0d6758d830b59c21b2632968d6, SHA256 2309a411fd8e4f7336b9f52795eb945dbfd4c6a0f44e9652a4ea76379a274dff. Syntax and CLI help passed; Windows and actual rebuild untested. Complete checkout, historical suite reconciliation, full rendering/parity, generated-site browser checks, independent teaching review and owner publication decision remain outstanding. No generated HTML was committed, no merge or deployment.

T19S: prioritize demonstrated inherited test incompatibilities and actual full-renderer/checkout recovery, preserving exact predecessor protections.

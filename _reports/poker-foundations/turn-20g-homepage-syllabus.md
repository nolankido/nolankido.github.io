# T20G: Direct homepage syllabus handoffs to the original short lessons

Date: 2026-12-06 Pacific. Parent checkpoint `2a8fec18b57ebcecf30a00880d7277593840c35e`. Substantive candidate `0d2d6f80e99cf4c4092eaf4ccd57a8eed8dfd377`.

## Observed navigation defect

The Poker homepage describes a six-stage course and says each lesson has a short first pass. Its six syllabus links nevertheless point to bare shared lesson routes. After the expansion is built, these lead to the page entrance and expanded lesson chooser rather than the promised original short lesson. The original six-stage map, lesson menus, card basics and practice-room full references already have distinct native destinations.

Read the actual committed homepage (Git blob 0944f40ea0be4c6f93707dc0cb1772677c600dab), original course data (18b2ec9d3c33eeea87fbd163f9adb5e4c19027de) and unchanged syllabus renderer (e258bd883671ba3c43497cb644ea3e0bb1f89489). The exact six ordered titles, goals and bare routes match the original course roster. The extracted syllabus fragment SHA-1 is efaf3845e0a2e6e507d865fb73ca81e9da341951. All six committed destination documents contain exactly one h2 with id="course-first-pass-title" and text "Start with the short lesson." These are committed-object observations, not live or rebuilt-candidate evidence.

## Improvement

Adapt the existing syllabus renderer in the main builder using the original-navigation module. The adapter requires the ordered six actual anchor destinations and original list wrapper, then adds only #course-first-pass-title to the href values. Retain every title, goal, item order and other byte in the syllabus. Do not edit poker_course.py or the original course data, avoiding an unnecessary original-progress fingerprint change. All other navigation, course material and storage behavior are unchanged.

Extend the generated-course parity plan from ten to eleven routes by including /poker/. Require the exact adapted syllabus fragment, the original homepage heading, a single native syllabus list outside hidden/inactive contexts and disclosures, and its six ordered destinations. Reuse existing route-bound link validation to require the real short-lesson target on every shared page. This is a source-level availability check, not CSS visibility or a complete HTML/browser conformance check.

Add a full-repository regression using the actual syllabus renderer and require 36 keyboard arrivals in the existing learning-path browser suite: six syllabus links at each of four normal viewport widths, plus six with scripting disabled and six with scripts blocked. Neither full-repository renderer nor browser arrival test has executed.

## Actual validation

Fresh native git ls-remote failed with exit 128, Could not resolve host github.com. The direct checkout remains blocked. Reused the exact locally recovered T20F navigation and auditor modules and three scoped regression modules, with native git hash-object matching their actual Git blobs.

Reconstructed the original six-row syllabus from the actual committed homepage. The native SHA-1 matched the independently calculated connector fragment digest. Ran all six new native HomeSyllabusTests methods using this exact archived markup fixture: all six hrefs changed, reversing those additions restored every original byte, titles/goals/unrelated Unicode and attribute bytes survived, wrong/missing/extra/pre-pinned routes failed closed, unavailable/duplicate/comment-only syllabuses were rejected, unrelated page links could not substitute for the list, and each destination was resolved against its correct route.

Reran the eight original-navigation, seven practice-link and six repair-target fixture methods. All 21 passed. Total 27 passing scoped native methods. The initial discovery of the previous fixture tree ran those 21 passing methods but also raised ModuleNotFoundError for the existing full-repository practice renderer because poker_practice and its dependencies were not present. The scoped rerun explicitly selected fixture classes; this is not a full discovery pass. The new full-repository syllabus regression is likewise unexecuted. No browser retry or browser pass claimed following the T20E administrator block.

| Path | Committed Git blob |
|---|---|
| _scripts/build.py | 3aeeb68d39de82f5ad17ec5de1422d6a34befa80 |
| _scripts/poker_foundations_legacy_nav.py | 9cd9d30988f0774e7933eda8b7ffbd0f7ef268ad |
| _scripts/poker_foundations_release_audit.py | fe2ff00fdf7bf7916cb17a20d78317167c105223 |
| _tests/learning_path_browser.py | 6e1a94af05c1e497279347317ca493551d527c0d |
| _tests/test_poker_foundations_home_syllabus.py | 308510d68dbc7ee027ca25666e12ef16c70c80a5 |

The navigation adapter, parity auditor and new regression blobs match the native-tested files. Build and browser integration edits are source-reviewed, not executed. The original course data, syllabus renderer and committed homepage blob were read back unchanged at the substantive candidate; all six original heading counts were verified.

## Release boundary

The [T20G launcher](poker_foundations_release_launcher_t20g.py) repins the existing full-history T20F launcher without changing execution. No expanded curriculum, 300 question records, 89 recall points, 12 tools, original practice exercises, original material fingerprint inputs, historical frozen hashes, teaching-review worksheet or generated public outputs were changed. All 330 teaching dispositions remain NOT REVIEWED. No merge, workflow or deployment occurred. Full-checkout deterministic rebuild, historical reconciliation, complete parity and browser tests, independent review and owner publication decision remain outstanding. T20H priority: obtain full-checkout release results and address demonstrated failures.

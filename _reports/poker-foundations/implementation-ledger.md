# Poker Foundations implementation ledger and T01 baseline

Updated 2026-12-03 (Pacific date). Master specification: Poker_Foundations_Master_Implementation_Plan.md v1.0, supplied by owner in the project conversation. This is an audit of the existing site and repository, not a release of the new curriculum.

## Current implementation state

| Item | State |
|---|---|
| Repository | https://github.com/nolankido/nolankido.github.io |
| Audited default branch | main |
| Pinned source revision | b7a354a752da816b11ebf5771b25cd3417ca0f76 |
| T01 branch | poker-foundations-t01-baseline-2026-12-01 |
| Production revision | Unknown; public content retrieval is not byte-level deploy verification |
| T01 | Audit complete with documented environment limitations; scoped static and data checks pass. Not a deployment/release certification. |
| T02 | Source implementation and T02B integration guard complete; actual generated output and full local release gate OPEN (environment blocked). |
| T03 | Implemented in branch; five focused tests pass, full generated-site integration and release checks outstanding. |
| T04 | Implemented in branch; 17 focused Node scenarios, 10 Python methods, 10 isolated browser fixture cases passed. Full-site release and native-storage navigation outstanding. |
| T05 | Shared rules and native components implemented; 10 focused Python methods and 10 isolated browser fixture cases passed. Complete site release validation pending. |
| T06 | Module 1 source and typed question checks implemented; five draft lessons, 38 questions, 16 scoped Python tests passed. Full generated-site and updated integration suites pending. |
| T07 | Module 2 authored in branch; 10 draft lessons total, 72 draft questions, 22 scoped Python methods passed. Updated integration and complete-site release validation pending. |
| T08 | Module 3 authored in branch; 15 draft lessons total, 102 draft questions, six new scoped Python methods passed. Full integration and complete-site release validation pending. |
| T09 | Module 4 authored in branch; 20 draft lessons total, 134 draft questions, six new scoped Python methods passed. Full integration and complete-site release validation pending. |
| T10 | Module 5 authored in branch; 25 draft lessons total, 169 draft questions, six scoped Python methods and 24 progress scenarios passed in isolated fixtures. Full integration and complete-site release validation pending. |
| T11 | Ready for isolated Module 6 authoring after reviewing outstanding release requirements. |
| T12–T25 | Not started |
| Deployment | None for T01–T10; production unchanged. |

The main HEAD commit is the November 26 SEO/GEO and book discovery release (Turns 108–141), which itself states that complete local build/browser and audit regeneration remained outstanding. Open PRs #483 (seo-geo-turn143-book-author-paths) and #484 (author-book-discovery-2026-11-29-turn1) were observed; a bounded compare of both pinned heads against main is recorded in the T01B closeout below. Do not modify, merge, rebase or deploy those branches as part of this course work. Compare their actual diffs and current HEAD before editing shared build or metadata files.

The canonical website is nolankido.com. The repository README and AGENTS.md describe static Python-generated HTML and branch-based GitHub Pages publishing; actual hosting/CDN/provider configuration and live production SHA remain unverified. No assumption that Cloudflare Pages is the current origin. AGENTS.md prohibits GitHub Actions, new CI/CD, scheduled jobs and paid APIs without specific approval.

## Baseline counts and interpretation

- Six existing published core lessons, not 30 new-format lessons.
- Six worked practice models plus 18 changed questions (six units, three per unit).
- Six guided hand scenes in beginner-course.json; two complete checkpoint hands in final-hands.json; six individual checkpoint prompts plus six retry prompts (12 situations), in _source/poker/beginner-checkpoint.html. These are separate inventory categories, not a deduplicated question count.
- Ten best-five hand lab cases plus one worked example; three betting-round starting cases (preflop, flop, raise).
- 72 authored draft transfer cases (12 per skill) in _reports/poker-transfer/cases.json, schema 2, status draft-qualified-human-review-pending. Existing verifier and historical integrity tests are documented but not rerun in this turn. Do not add 72 to 18 and call the result validated, unique, or released. Deduplicate and review independently.
- Six further draft beginner observation tasks in _reports/poker-beginner-baseline/tasks.json. Separate observation protocol, not a question bank or completed study.
- Two generated beginner TXT resources: study card and checkpoint. Additional existing downloads need classification against the nine-resource target.
- Twelve planned interactive capabilities are not twelve delivered tools. See mapping below.
- No verified original course video count, student completion, impressions, traffic, learner outcomes, or defect-free guarantee. Unknown is not zero.
- No newly implemented L01–L30 lessons or newly approved bank items in T01.

## Primary course inventory and route migration

All paths below are repository-relative and pinned to the audited SHA. Public URLs use https://nolankido.com plus the listed path. Source files are confirmed through the manifest and/or repository tree; generated public files are poker/<slug>/index.html. All ten primary generated pages were fetched and inspected, and all have their own canonical, sitemap inclusion, and no explicit HTML meta robots tag. Actual HTTP headers, robots directives, search indexing, redirects and public byte parity not tested. Public page content was retrieved for all ten through web retrieval; crawl recency varies. Counts in the inbound column are other pages among these ten with a matching href prefix (not whole-site inbound totals).

| ID | Public route | Authored source | Current function / reusable assets | Scoped inbound pages | Tests | Planned destination | Decision / risk |
|---|---|---|---|---:|---|---|---|
| A01 | /poker/free-poker-learning-path/ | _source/poker/free-poker-learning-path.html; _source/poker/beginner-learning-path.html | Six-stage map, onboarding, course guide, tools, printed study card | 9 | test_poker_course.py; learning_path_browser.py; poker_course_browser.py | Main course entry; all L/P links | Extend in place. High anchor/build risk |
| A02 | /poker/first-decisions/ | _source/poker/first-decisions.html | Cards, actions, best five, accounting | 9 | test_poker_course.py; first_steps_browser.py | L01–L10 | Preserve canonical deep reference; extract focused learning steps |
| A03 | /poker/starting-hand-decisions/ | _source/poker/starting-hand-decisions.html | Position, prior action, stacks, call price | 9 | test_poker_course.py; preflop_browser.py | L07, L11–L15 | Preserve exercises and published book links |
| A04 | /poker/first-flop-decisions/ | _source/poker/first-flop-decisions.html | Made hands, draws and board reading | 9 | test_poker_course.py; flop_browser.py | L16–L18, L20–L22 | Preserve worked cases; avoid universal strategic answers |
| A05 | /poker/turn-and-river-decisions/ | _source/poker/turn-and-river-decisions.html | Re-read board, river price, tie equity | 9 | test_poker_course.py; river_browser.py | L05, L10, L19, L23–L24 | Preserve assumptions and river examples |
| A06 | /poker/ranges-for-beginners/ | _source/poker/ranges-for-beginners.html | Known cards, possible hands and weighting | 9 | test_poker_course.py; ranges_browser.py | L25 | Reuse existing blocker explanations |
| A07 | /poker/betting-with-a-purpose/ | _source/poker/betting-with-a-purpose.html | Worse calls, better folds, checking alternative | 9 | test_poker_course.py | L20, L24 | Preserve conditional examples |
| A08 | /poker/beginner-practice/ | _source/poker/beginner-practice.html; _source/poker/beginner-practice.json | Six worked models, 18 questions, native feedback and optional JS | 8 | test_poker_practice.py; poker_practice_browser.py | Practice hub, L01–L30 bank | Extend; preserve existing IDs, repairs and no answer spoilers |
| A09 | /poker/beginner-checkpoint/ | _source/poker/beginner-checkpoint.html; _source/poker/final-hands.json | Two complete hands, six skill checks, remediation | 9 | checkpoint_browser.py; test_poker_course.py | L29–L30 | Reuse, not a validated mastery credential |
| A10 | /poker/study/#course-progress | _source/poker/study.html; _scripts/poker_progress.py | Optional local marks, resume, import/export, reset | 9 | test_poker_progress.py; poker_progress_browser.py | T04 cross-course progress | Extend; highest migration risk, see storage contract |

Generated metadata titles verified at the pinned revision (decoded for display): Poker Foundations: Free Texas Hold’em Beginner Course; Poker for Beginners: First Decisions & Practice; Poker Starting Hands for Beginners; Poker After the Flop: Beginner Lessons & Practice; Poker Turn & River: Beginner Decisions & Practice; Poker Ranges for Beginners: Explained Practice; Poker Betting for Beginners: Value, Bluffs & Checks; Free Beginner Poker Practice: Worked Examples & Questions; Beginner Poker Checkpoint: Explain, Repair & Retry; Poker Study Desk: Hand Reviews & Practice. All end with | Nolan Kido. Landing page public retrieval shows the existing start lesson 1 CTA, 14-section outline and about 50-minute full-page estimate; 6 lesson full-page estimates 16, 17, 15, 15, 14, 14 minutes. These are reading estimates, not core classroom duration.

### Interactive capability map

The following sources and route files exist in the pinned tree. Embedded hand, round and course data were parsed; supporting stand-alone sources are inventory candidates rather than fully browser-tested implementations.

| Capability | Existing asset and location | Planned work |
|---|---|---|
| P01 Hand ranking trainer | /poker/hand-rankings/ -> _source/poker/hand-rankings.html; _source/poker/hand-lab.json; _scripts/poker_hand_lab.py; assets/poker-hand-lab.js/.css | Extend existing evaluator and comparison exercise; cover ties/wheels/kickers |
| P02 Best-five builder | /poker/free-poker-learning-path/ embedded hand lab; hand-lab.json has ten cases plus example | Reuse accessible card controls and evaluator; preserve fallback; accept equally optimal five-card selections |
| P03 Guided table | beginner-course.json + _scripts/poker_course.py + assets/poker-course.js/.css; six guided scenes; /poker/holdem-basics/ | Extend scripted scenario data, not a second engine |
| P04 Position trainer | /poker/position-and-stacks/ -> _source/poker/position-and-stacks.html; beginning lesson position exercises; round-practice.json | Extend position tasks with HU, six/nine seat cases |
| P05 Betting simulator | _source/poker/round-practice.json; _scripts/poker_round_practice.py; assets/poker-round-practice.js/.css; /poker/betting-and-pots/ | Extend preflop/flop/raise cases; independently verify legal bounds |
| P06 Starting hand explorer | /poker/starting-hand-decisions/, /poker/reading-preflop-charts/; matching _source/poker/*.html | Reuse qualitative context; create accessible new explorer only for gaps |
| P07 Board texture | /poker/reading-the-board/, /poker/first-flop-decisions/; existing practice unit flop | Extend questions and card component; no guaranteed wins |
| P08 Pot odds | /poker/pot-odds-workshop/, /poker/study-calculators/, /poker/poker-math/; _source/poker/pot-odds-sensitivity-lab.html; assets/poker-study-tools.js/.css | Reuse existing calculation contracts and add beginner explanations |
| P09 Equity | /poker/poker-math/, /poker/decision-lab/, /poker/poker-under-uncertainty/ | Extend or create visualizer only after exact model/oracle review |
| P10 Side pots | /poker/side-pot-lab/ -> _source/poker/side-pot-lab.html; existing three-all-in worked examples | Extend ledger to legal cases, uncalled refunds, ties |
| P11 Range explorer | /poker/range-combinations/, /poker/ranges-for-beginners/ -> matching _source files | Extend existing worked combination/weight explanations |
| P12 Tournament intro | /poker/tournament-formats/, /poker/first-live-tournament/, /poker/tournament-day/ | Reuse references; create risk-free scripted simulation |

Additional related canonical references exist: /poker/no-limit-holdem-guide/, /poker/getting-started/, /poker/glossary/, /poker/table-etiquette/, /poker/variance-and-results/, /poker/first-live-cash-game/, /poker/practice-room/, /poker/poker-math-reference/, /poker/comics/, /poker/poker-access-and-protection/, /poker/poker-rules-and-fair-play/, /poker/start-here/, /poker/topics/learn/, /poker/poker-books-and-courses/, /poker/school/. Matching source paths exist under _source/poker/ (verify manifest mappings, not guessed filenames). /poker/school/ is distinct from the free course; do not imply its offer is required. Preserve beginner guide's search intent and current book companion paths. Relevant source file _source/books/how-to-play-no-limit-texas-holdem.html also exists. Do not publish duplicate SEO articles.

### L01–L30 content migration map

| Lessons | Reuse from current assets | Gap to fill |
|---|---|---|
| L01 objective; L02 cards | holdem-basics; first-decisions; landing card basics | First-time learner micro-lessons |
| L03 hand ranking; L04 best five | hand-rankings; hand-lab.json | Full comparisons, accessible step feedback |
| L05 complete hand | beginner-course.json hand; holdem-basics; final-hands.json | One short beginner walkthrough |
| L06 blinds; L07 position | betting-and-pots; position-and-stacks; first-decisions | HU and table size cases |
| L08 actions; L09 min raises/all-ins | first-decisions; round-practice; betting-and-pots | Full raise/reopening tests |
| L10 pots, side pots, showdown | side-pot-lab; first-decisions; final-hands.json | Tie and refund coverage |
| L11 strength; L12 position; L13 prior action; L14 effective stack; L15 preflop reasoning | starting-hand-decisions; position-and-stacks; reading-preflop-charts | Split into five distinct tasks |
| L16 flop; L17 hands and draws; L18 texture | first-flop-decisions; reading-the-board | New texture and card variants |
| L19 turn/river; L20 purpose | turn-and-river-decisions; betting-with-a-purpose | Focused street and checking decisions |
| L21 outs; L22 probabilities; L23 pot odds; L24 EV/equity | poker-math; poker-math-reference; pot-odds-workshop; study-calculators; decision-lab; turn-and-river-decisions | Exact arithmetic and accessible examples |
| L25 ranges | ranges-for-beginners; range-combinations | Beginner weighted-range activity |
| L26 formats; L27 etiquette; L28 variance/responsible play | tournament-formats; first-live-cash-game; table-etiquette; variance-and-results; poker-access-and-protection | Core learning sequence and safer-choice questions |
| L29 simulation; L30 assessment | final-hands.json; beginner-checkpoint; beginner-practice; draft transfer bank | Balanced new assessment and personalized review |

The mapping is a migration design, not proof that all objectives are fully implemented. Retain existing canonical lesson routes as valuable references unless a tested, explicitly reviewed route migration is needed. Do not change URLs or anchors during T01.

## Actual data and build architecture

- _source/pages.json is the authored manifest (138 records at baseline, not entire sitemap count); _source/layout.html and _source/site.json provide shared layout and identity. _scripts/build.py is the deterministic generator; edit source, then regenerate committed output rather than hand-editing generated HTML. Existing reader metadata and search builders must remain coherent.
- _source/poker/beginner-course.json (v1, six lesson records and hand with six scenes); _source/poker/course-lessons.json (v1, six short lesson objects with slug, idea, teach, worked, attempt, recall); _source/poker/beginner-practice.json (v1, six units calls/position/flop/river/ranges/purpose, each example and three cases); _source/poker/hand-lab.json (v1, example plus ten cases); _source/poker/round-practice.json (v1, preflop/flop/raise); _source/poker/final-hands.json (v1, two hands).
- _scripts/poker_course.py generates syllabus, guided hand, lesson support, workbook and entry; _scripts/poker_lessons.py, poker_beginner_path.py, poker_checkpoint.py, poker_final_hands.py, poker_practice.py, poker_hand_lab.py, poker_round_practice.py and poker_progress.py implement reusable contracts. Use actual build integration before adding a renderer.
- Existing assets: poker-course.js/.css, poker-hand-lab.js/.css, poker-round-practice.js/.css on landing; poker-beginner-practice.js/.css on practice; poker-progress.js/.css on Study Desk. The six core lesson HTML files and checkpoint have no deferred poker-specific JS in the audited heads. Shared page scripts are separate. Inspect CSS with keyboard/mobile tests rather than assuming accessibility.
- _scripts/check_live.py includes existing downloads and course-specific assets; maintain its explicit inventory.
- Generated landing page uses Article JSON-LD and a self-canonical; Study Desk uses WebPage JSON-LD. Existing Umami script is configured with data-do-not-track=true on sampled landing and Study Desk pages. No new analytics service, event collection or tracking changes; no data ingestion verified.
- _reports/poker-transfer/README.md and cases.json, build_packet.py, verify.py, individual cards and review forms provide reusable review infrastructure. Existing test_poker_transfer.py independently cross-checks hand evaluator. _reports/poker-beginner-baseline/README.md, tasks.json, check_kit.py and protocol/forms provide a pending beginner study kit. No human reviews or participant observations recorded as completed; never put private completed forms in the public repository.

## Existing progress storage contract (T04 migration warning)

Source: _scripts/poker_progress.py (blob dec074dafb6be4567b6fa483861cc3c93993be2b) and assets/poker-progress.js (blob 4d753131b2c27b3d252f7d1b5f653d0bfea16068).

- Format nolan-kido-poker-progress, schema version 1, course poker-foundations, localStorage key nolan-kido:poker-foundations:progress:v1, 8192-byte limit.
- Exact exported record keys: format, version, course, revision, next, lessons. Lesson IDs are six current slugs; statuses not-started, working, practiced, revisit. Next-task IDs are read:<slug>, practice:<slug>, foundations, checkpoint. Read targets point to #course-first-pass-title. Six marks are explicitly not mastery or grades.
- Storage is opt-in, off by default; temporary page state, export/import, preview, reset and remove are already present. JS handles storage failures and cross-tab updates; behavior not run in browser this turn. Preserve no answer or personal-data collection.
- Revision is a SHA-256 of canonical JSON containing the three material JSON files (beginner-course, course-lessons, final-hands), six lesson source bodies, checkpoint source body, and the three generator files poker_course.py, poker_lessons.py, poker_final_hands.py. Parser rejects changed revision and exact lesson-key mismatches. Therefore even an instructional source edit can invalidate a stored v1 record.
- T02 must avoid accidental progress fingerprint changes. If landing generator or lesson material must change, first design compatibility or explicitly preserve its revision inputs with a scoped change. Test previously exported v1 records; never silently erase or upgrade old marks into mastery. T04 should implement explicit, reversible v1-to-v2 mapping with import preview, known revision support, fallback for unknown revisions, separate storage key if necessary, and preservation of older records. Keep stable lesson/anchor destinations until migration is verified.

## Actual checks and command log

Performed in this session:
1. GitHub repository metadata and main branch read; recursive pinned tree not truncated. Recent commits and two open PRs read. No writes to main.
2. Public web retrieval of course landing, six lesson pages, practice room, checkpoint and Study Desk. Content displayed; HTTP code, raw headers, redirect chain and byte parity not available in this retrieval.
3. Connector-backed static scan of ten pinned committed HTML files and sitemap: 10/10 exact self-canonical matches; 10/10 sitemap entries; no explicit meta robots in inspected heads; 222 distinct per-page same-scope href targets with fragment IDs checked, zero missing IDs. Inbound counts above are prefix matches, not whole-site graph. Regex-based scoped scan is not an HTML parser, whole-site link checker or live HTTP test.
4. Parsed the six JSON files above, progress generator and JS, manifest, key existing test source and documented review kits. Confirmed counts and schema structure, not full mechanical validation.
5. Local commands attempted: git ls-remote https://github.com/nolankido/nolankido.github.io.git HEAD -> DNS resolution failure (exit 128); curl -IL --max-time 12 https://nolankido.com/poker/free-poker-learning-path/ -> could not resolve host. No full checkout available. An attempted larger connector scan exceeded per-call tool budget; the smaller ten-page scan succeeded. Do not call missing network access a 404 or successful deployment.
6. Earlier GSC Wizard attempt in planning conversation failed due to inactive subscription. No retry, subscription change or paid API. Umami traffic access not established. Baseline analytics unavailable.

Existing local tests to run from a complete isolated checkout (not run this turn):
- python _scripts/build.py --check
- python _scripts/check_search.py --verify-snapshot _reports/search-audit.json
- python _tests/check_html5.py
- python -m unittest discover -s _tests -p 'test_poker_course.py' -v
- python -m unittest discover -s _tests -p 'test_poker_practice.py' -v
- python -m unittest discover -s _tests -p 'test_poker_progress.py' -v
- python -m unittest discover -s _tests -p 'test_poker_transfer.py' -v
- python _reports/poker-transfer/verify.py
- python _reports/poker-beginner-baseline/check_kit.py
- python _scripts/local_release_checks.py --full --browser (follow AGENTS.md and existing local requirements; no remote Actions).
- Existing browser scripts _tests/learning_path_browser.py, poker_course_browser.py, poker_practice_browser.py, poker_progress_browser.py, checkpoint_browser.py, hand_lab_browser.py, round_practice_browser.py; inspect their harness requirements before running.
- Run _scripts/check_live.py using explicit inventory and exact expected bytes; do not hand-edit search-audit.json if stale.
- Desktop and mobile 320/390/768/1440 widths, keyboard-only traversal, enlarged text, JS disabled, localStorage disabled, v1 import/export and storage event cases: not run. No performance timings, screenshots, accessibility scores, actual traffic or observed learner results.

T01A added no new test. T01B adds a narrow historical data checker under this report directory, independently executed against pinned JSON in a JavaScript runtime because the full checkout remains unavailable. It complements rather than replaces existing tests; see receipt below.

## Risks and next action

| Severity | Risk | Mitigation |
|---|---|---|
| High | Existing progress revision invalidated by curriculum edits | Preserve v1 and verify migration before changing bound material |
| High | Current main lacks complete local validation and two active SEO PRs may conflict | Obtain full checkout, compare active work and preserve historical regression evidence |
| High | Existing draft questions treated as validated or learner study treated as completed | Maintain review status and evidence ledger; deduplicate and review exact cases |
| High | Broken legacy anchors/search destinations after lesson split | Preserve canonicals, native fallback, metadata and all checked scoped anchors |
| High | Generated HTML diverges from source | Run deterministic builder and local gates; no manual snapshot counts |
| Medium | Current landing reading density discourages beginners | T02 concise first-screen CTA and release-aware modules; keep deeper references |
| Medium | New storage or measurement violates existing privacy | Opt-in progress; reuse approved analytics only after review |
| Medium | No actual human learning outcomes or desktop/mobile interaction evidence | Use existing reviewed study protocols and real local browser checks |

T01 exit gate (master specification section 14 T01): route inventory and next-turn edit locations confirmed; public retrieval and scoped static/data checks pass; storage schema documented; build/test baseline attempted with exact environment limitations recorded; no production change; no severe defect observed in the tested data. T01 is closed as a baseline audit, not a release. Desktop/mobile/keyboard, full local build and release suite, analytics and exact live bytes remain outstanding; T02 may proceed on an isolated branch but must not be merged/deployed before actual required release gates pass. See T01B closeout below.

T02 candidate edit locations: _source/poker/free-poker-learning-path.html, _source/poker/beginner-learning-path.html and narrowly scoped assets/poker-course.css; inspect _scripts/poker_course.py entry/overview and manifest before modification. Prefer changing only landing-specific source/style (outside existing progress hash inputs), retaining native lesson 1 CTA, old anchor destinations, no-JS fallback and clear six-module preview labels distinguishing current lessons from future ones. Do not edit the shared generator or progress-bound content casually. Rebuild via existing tooling, inspect output and metadata diff, rerun focused tests and full release gates. Do not promise all 30 lessons exist.

## Continuation protocol

Read master spec v1.0 plus this ledger before every turn. Recheck latest branch heads and working tree; reconcile interrupted work; record changed paths, exact test results, blockers and deployment evidence. Record actual counts separately from targets. Keep ledger in _reports/poker-foundations/ (non-public generated route); public GitHub still means never store private learner records here. Preserve original master plan; update ledger after each actual turn. No production deployment or merge without verified current release gates and owner-authorized workflow.


## T01B closeout, December 1, 2026 (Pacific date)

**Audit status: COMPLETE WITH DOCUMENTED VALIDATION LIMITATIONS.** This is the audit exit gate of the master specification, which requires attempted baseline build/test work and accurately logged results, not a production release. It does not waive the permanent repository release rules. T02 is the next development turn. Keep this branch isolated and carry forward the unexecuted release checks.

### Actual checks and new checker

- Starting branch HEAD 293dd1bc2a69496c81ea2087795a85dbae462bd4. Main remained b7a354a752da816b11ebf5771b25cd3417ca0f76. No production files or other branches changed.
- New read-only, dependency-free historical baseline checker: [check_t01_data.cjs](check_t01_data.cjs), commit 540ca4413da27da83b5d1072ee6c9b3224f4f215, Git blob e314b088d0b0a28ae2852fd3094935f0a15c37f6. Independent exhaustive enumeration of five-card subsets, not imported from the production hand evaluator. The exact audit and selfTest function bodies were executed in the connector-side JavaScript runtime against eight pinned repository JSON inputs, then serialized into the committed Node wrapper. The wrapper CLI itself has NOT been run in a full local checkout. Reproduce from the T01 branch using `node _reports/poker-foundations/check_t01_data.cjs --self-test`. Keep the baseline expectations pinned to the original data, not a gate that rejects intentionally expanded future content.
- Scope: 379 baseline assertions, all passed, zero reported errors; 12 isolated mutation controls, all rejected. These are assertion counts, not counts of questions, unique hands or individual unit-test methods. Counts by group: inventory 17; hand_cards 11, hand_solution 11, hand_category 10; practice_call 4, practice_choice 18, practice_order 4, practice_cards 11, practice_made 4, practice_rank 4, practice_blocker 2; guided_cards 1, guided_showdown 1, guided_contribution 1, guided_ledger 6, guided_choice 6, guided_board 6; checkpoint_cards 2, checkpoint_winner 2, checkpoint_payments 2, checkpoint_ledger 8, checkpoint_board 8, checkpoint_conservation 2; round_order 8, round_payment 8, round_finish 3; transfer_cards 72, transfer_rank 56, transfer_call 12, transfer_action 10, transfer_raise 1, transfer_suit 3, transfer_comparisons 36, transfer_river 12; observation_cards 6, observation_rank 5, observation_call 4, observation_comparisons 2.
- Initial diagnostic run: 377/379 passed. Two flags (S1-G, S1-K) resulted from an overly narrow checker assumption that a zero owed amount always implied check/raise. Both draft items correctly describe check/bet on an unwagered river. Corrected checker distinguishes unwagered bet from matched existing wager raise under the draft's ample-stack, non-all-in assumptions; added two mutation controls for the distinction. No instructional answers changed. Final result 379/379 and 12/12. This does not validate all draw completion ranks, all action order records, qualitative reasoning/prose, correspondence of every answer choice to its proof, learning outcomes, full engine logic, all-ins/short raises, or all HTML examples.
- The twelve independent mutation controls are duplicate card, invalid solution, wrong call, wrong draft rank, wrong river fraction, wrong winner, wrong round actor, wrong guided pot, premature review status, missing observation task, raise with no wager, bet instead of raise after matching a wager. All rejected. Synthetic corruption only, no production data modified.
- Input blobs: beginner-course.json 18b2ec9d3c33eeea87fbd163f9adb5e4c19027de; course-lessons.json ebf569dd4c727500aa28795a413eedf4b96a0ca6; beginner-practice.json 13f0d7339dfdf3be38f46ee8781e03f7a01c9b2f; hand-lab.json b83af211b45c4f07c8dfa0045f06f5193d681446; round-practice.json 5e7909af5b37a7e570481fbdf2a95ec3f9570955; final-hands.json f6f711b668a96a82b6a93f10162c0be5a7ad7a0d; draft transfer cases.json ee017273fdbe31e2f0dbd21f5e4854c9c44ec1cb; draft observation tasks.json 20a6e128bb11442fd2c0b53020b2e82b51d6cfb4. All read from the immutable baseline SHA, not an unpinned current branch.
- Carry forward T01A's 10 canonical checks, 10 sitemap checks, 222 scoped fragment-link checks (242/242); these were not rerun in T01B. Committed robots.txt inspected: User-agent * / Allow: / / sitemap https://nolankido.com/sitemap.xml. Live robots.txt retrieval via public web tool failed; do not infer deployed robots rules or an HTTP status from that failure.
- Rechecked public content for landing, all six lessons, practice, checkpoint and Study Desk on December 1 using public web retrieval. All ten returned content, with crawl labeled today. Landing remains six-stage, ~50-minute full-page reading estimate; practice remains 18 questions plus six models; checkpoint explicitly describes two connected hands and twelve situations; Study Desk explicitly describes self-reported six marks. Web retrieval does not provide exact HTTP status, headers, source bytes, screenshot, actual viewport dimensions or observed JS execution. No live exact-byte claim.
- Verified downloadable resource files from pinned tree: downloads/poker-beginner-study-card.txt (blob 22c9e96b0c3d56b0e132913f078186d8d817181c), downloads/poker-beginner-checkpoint.txt (blob a9889f9aadd75bbaa45b5cfdd32f8d372594e2fd). Study card contains six-stage lesson links, guided hand, optional notes and recall prompts; checkpoint workbook contains six main prompts and six retries with answer/repair routes. Source _source/poker/poker-books-and-courses.html includes existing beginner book companion and worksheet links; keep those routes and existing inventory. No new resources created or public question count increase.

### Active branch reconciliation

Main rechecked unchanged. GitHub compare result for PR #483, head e319934e4def688120695ad5f659898822078490, 27 commits ahead / 0 behind, 60 files returned: _source/poker/study.html and poker/study/index.html modified, plus _scripts/build.py, _source/pages.json and sitemap.xml. Study source modification is in #study-routes, not an observed rewrite of the progress config; inspect the full diff before T04. PR #484 head bfb33af18be20af751805ca3785e16b7242d2669, 12 ahead / 0 behind, 70 files returned: no directly matched core course source/output/progress assets in the returned compare list; shared _scripts/build.py, check_live.py, check_search.py, _source/pages.json and sitemap.xml modified. These are bounded comparisons, not merge simulations. Neither PR touched, merged, or rebased. Recheck latest heads and actual diffs at each future turn. Avoid shared generator changes when possible; regenerate rather than transplant generated files across branches.

### Remaining environment limits and decision

- Local `git ls-remote https://github.com/nolankido/nolankido.github.io.git HEAD` retried in T01B, exit 128: Could not resolve host: github.com. No repository checkout found in available workspace. Repository archive download attempt rejected because URL not previously viewed; subsequent web retrieval of pinned archive returned DisabledError. No complete archive acquired. Node 22 is available, but the local checkout and full data are not; do not misreport connector execution as local CLI/build or browser test. No Actions, external paid testing service, CI or scheduled job added.
- Full deterministic build, search snapshot audit, HTML5 checker, local Python/unit suites, local Node wrapper execution, Playwright viewport/keyboard/JS-disabled/storage-disabled checks and exact live bytes remain **not run**. No measured loading performance or accessibility score. Analytics unavailable (earlier inactive GSC Wizard subscription, no authorized Umami traffic export), no zero-traffic claim. Reviewer/learner study still pending. No production deployment attempted.
- Master T01 deliverables (inventory, route and asset migration map, risk register, storage schema, scoped static baseline, additional executable data check, test attempt log and persistent ledger) are present. T01 closed as audit with those disclosed limits. T02 can begin as isolated draft. First use the established two landing sources and course-specific stylesheet, preserve all existing IDs and native learning paths, distinguish six current lessons from planned 30, keep local progress off by default, and avoid changes to fingerprint-bound generators unless compatibility is designed first. Run required local gates on a complete checkout before any public release. No claim that the existing main branch is fully validated.


## T02A implementation (2026-12-01)

See [turn-02a-onboarding.md](turn-02a-onboarding.md). Authored landing, beginner-map partial, poker hub and course manifest updated; new scoped checker and report. Existing progress hash inputs and course content are unchanged. Six existing lessons available; six-module expansion explicitly unreleased. T02A source checks 220/220, controls 9/9. No generated output changed because the full local build cannot be run here. Do not merge or deploy until T02B completes regeneration, history compatibility, full browser and release checks. Continue from the actual branch head, not a stale receipt.

### T02A supplemental QA

Eight isolated Chromium viewport/JavaScript-mode checks passed (layout, minimum primary-link height, keyboard focus order and preview structure only). Five fixture fragment hashes matched the committed source. Actual navigation was blocked by browser policy; full generated-page/browser tests and release build remain pending. See the expanded T02A report for exact scope. T02 remains in progress; no production deployment.


## T02B integration validation (2026-12-01)

See [turn-02b-integration.md](turn-02b-integration.md) and [check_t02b_generated.cjs](check_t02b_generated.cjs). Actual committed output correctly fails freshness checks. Full-page diagnostic projection passes 388/388 assertions and 13/13 corruption controls; projection is not generated production HTML. All 20 protected inputs/outputs unchanged. Complete local regeneration, Finder verification, historical suite and browser navigation remain blocked. Next isolated development can prepare T03, but T02 release remains blocked. Main and generated public files unchanged.


## T03 lesson architecture (2026-12-02)

See [turn-03-lesson-architecture.md](turn-03-lesson-architecture.md). Recovered by rebuilding from the master plan after confirming no prior T03 files were committed. Six modules, 30 stable IDs, 225 minutes, 300 planned bank slots; 31 registered routes verified. L01 draft pilot with two draft questions, reusable Python validation/rendering, native feedback and legacy navigation. Five focused local Python methods passed, including 18 mutation controls. Shared source build/Finder hook added; first-lesson manifest revision updated. All 13 v1 fingerprint inputs and existing lesson source bodies unchanged by scope. No generated output changed. T03 source implementation and focused tests complete; full build, search, browser, historical checks and deployment remain blocked. T04 may begin isolated state implementation without waiving either T02 or T03 release gates.


Final T03 verification: source/test commit b5a88e3f9d474af6adc4a920428c3b74cfa269e7 is the verified branch commit. Complete pre/post Git trees confirm all 20 protected legacy lesson, progress and workbook source/output blobs unchanged, including all 13 progress fingerprint inputs. Main unchanged at b7a354a752da816b11ebf5771b25cd3417ca0f76. Four locally tested file blobs matched Git exactly. No generated public files changed. The next turn may proceed on this branch but must keep T02/T03 release gates open.


## T04 local progress and dashboard (2026-12-02)

See [turn-04-local-progress.md](turn-04-local-progress.md). Versioned expanded progress controller, shared landing dashboard/pilot panels, read-only v1 review, opt-in saving, reset, revision-aware review and native links. 1 authored pilot/29 planned; no mastery, account or remote tracking. Legacy data preserved and all fingerprint inputs untouched. Exact legacy fixture verified against committed Study Desk config. 17/17 Node scenarios, 10/10 focused Python methods, 8/8 responsive/JS fixture checks and 2/2 additional fixture UI flows passed. Full real site rebuild, native same-origin storage reload, complete browser, search and deployment checks not performed. T05 next; do not waive T02-T04 release gates.


## T05 shared rules and accessible components (2026-12-02)

See [turn-05-shared-components.md](turn-05-shared-components.md). New pure rules/math helpers and native component renderer, integrated into the existing expanded pilot source; no new question count, progress schema, or legacy input changes. Ten focused Python methods passed (1,200 seeded oracle card pools, 500 contribution cases and 25 invalid controls among other fixtures); ten isolated keyboard/reflow browser cases passed. No full betting/reopening or award engine. Full generated-site/Finder, historical suite, native storage navigation, live bytes and deployment gates remain open. Next isolated turn T06: Module 1 (L01-L05).


## T06 Module 1 learning content (2026-12-02)

Five authored draft expanded lessons (L01-L05), 25 estimated core minutes, 38 draft questions (36 new, two original unchanged), 14 core and 24 optional, 70 allocated question slots unchanged. Typed deck/card/ranking/best-five/street/net-award proofs added; independent oracle checks, replayed pot conservation, native feedback and invalid/ambiguous input rejection. Stable legacy and expanded routes retained; L01 contentVersion raised to 2 to trigger existing review behavior. Actual focused local Python: 16/16 methods passed, including all 10 T05 methods. Tested bank and four supporting files matched Git blobs. Renderer and current-catalogue/progress test source updated, but full checkout remains unavailable; those changed integration suites were not executed in this turn. See [turn-06-module1.md](turn-06-module1.md). All release gates T02-T06 remain open; no main or generated public HTML change. T07 next: Module 2, verify authoritative current rules before all-in/reopening content.


## T07 Module 2 table mechanics (2026-12-02)

See [turn-07-module2.md](turn-07-module2.md). L06-L10 authored: 35 estimated core minutes, 34 new draft questions (15 core, 19 optional), 60 allocated slots unchanged. Combined 10 lessons, 60 core minutes, 72 draft questions. 14 typed table-mechanics kinds, including player-relative short all-in reopening under Poker TDA 2026 v1.1 rules 45 and 49. Verified official rules page on Dec 2. 22/22 scoped Python methods passed, including 536 action-order and 420 reopening cases, independent pot ledger and rank oracle, and rejection of 20 invalid scenarios. All previously authored questions and versions unchanged; tested bank and rules/components/test blobs verified. Extended catalogue, landing, native navigation and progress expectations; updated integration tests not executed here. Full deterministic build, actual browser navigation, historical tests, teaching review, search and exact public bytes outstanding; production unchanged. Next T08: first strategic decisions with explicit assumptions, no universal advice.


## T08 Module 3 first strategic decisions (2026-12-02)

See [turn-08-module3.md](turn-08-module3.md). L11-L15 authored: 35 estimated core minutes, 30 new draft questions (15 core, 15 optional), 45 allocated slots unchanged. Combined 15 lessons, 95 estimated core minutes, 102 unique draft IDs. Ten typed preflop-context kinds, with mechanics and reasoning claims distinguished. Six new scoped Python methods passed: 30 authored answers, 1,326 card pairs, 1,484 relative-order comparisons, 781 action-prefix patterns, 1,000 stack/call-price checks, invalid input/escaping. Scoped local fixture used copied shared primitives rather than complete checkout. All prior 72 question records and lesson versions preserved; tested new bank payload, module and test blobs verified. Extended source dispatcher, renderer, route metadata, navigation and progress expectations, including ten-to-fifteen persistence; updated integration tests not executed here. Full deterministic build, actual browser navigation, historical tests, teaching review, search and exact public bytes outstanding; production unchanged. Next T09: Module 4, postflop hand reading and purpose under explicit assumptions.


## T09 Module 4 postflop learning (2026-12-02)

See [turn-09-module4.md](turn-09-module4.md). L16-L20 authored: 40 estimated core minutes, 32 new draft questions (15 core, 17 optional), 45 allocated slots unchanged. Combined 20 lessons, 135 estimated core minutes, 134 unique draft IDs. Fourteen distinct typed postflop scenario kinds distinguish visible mechanics, draw targets and stated betting intentions. Six new scoped Python methods passed, including all 22,100 physical flop suit and pairing classifications, 297 independent straight-target sets, 200 flush-target sets, 1,000 later-street comparisons and 20 invalid input controls. New tested module, test and addition bytes verified against Git blobs. Existing 102 questions and content versions unchanged. Renderer, metadata, native navigation and progress expectations updated for twenty lessons; changed integration tests not executed here. Full deterministic build, historical suite, actual navigation/storage, accessibility, teaching review, search and exact production bytes outstanding. No generated HTML change or production deployment. Next T10: Module 5, exact probability, equity and EV with stated assumptions.


## T10 Module 5 mathematics and reasoning (2026-12-03)

See [turn-10-module5.md](turn-10-module5.md). L21-L25 authored: 45 estimated core minutes, 35 new draft questions (15 core, 20 optional), 50 allocated slots unchanged. Combined 25 lessons, 180 estimated core minutes, 169 unique draft IDs. Twelve typed mathematics kinds with canonical rational answers, percentage rounding, known-opponent river outcome partitions, exact chip EV, blockers and range weights. Six scoped Python methods passed: 35 authored answers, 456 fixed-target cases, 1,056 river outcome comparisons, 169 unblocked classes, 250 blocked class cases, 500 EV checks, 26 invalid input controls. All 24 current progress scenarios executed in isolated JavaScript using pinned actual controller and staged catalog with mock storage/imports (270 assertion calls); not actual Node CLI or browser. Existing 134 questions and content versions unchanged by scope. Exact tested new module, test and addition blobs verified; dispatcher, source navigation, metadata and integration tests updated. Full checkout still blocked by DNS; prior Python suite and full current renderer/build/browser not run. Production unchanged. Next T11: final draft module on formats, etiquette, responsible play, simulated practice and assessment.

## T11 Module 6 Putting Everything Together (2026-12-03)

See [turn-11-module6.md](turn-11-module6.md). Recovered verified T10 parent ed05174acd561e3b96f33d44ab7982a7e220ff0f. All six modules and 30 expanded draft lessons authored, 225 estimated minutes, 199 unique draft questions of 300 allocated. Added 30 questions including 16 bounded judgment cases, three independent fictional hand exercises and eight-question self-assessment with manual review map. Prior 25 lesson records and 169 question records preserved. Connector-side reference checks for 14 mechanical answers and 16 judgment contracts passed; exact committed progress test bodies passed 25/25 scenarios (317 assertion calls) in an isolated V8 harness, including 25-to-30 migration and v2-only reset. Actual Node CLI, full checkout, Python suites, generated output and browser/release gates pending. No merge or deployment. Next T12 interactive-learning phase; preserve all pending release gates.

## T12 hand rankings and best-five trainers (2026-12-03)

See [turn-12-hand-trainers.md](turn-12-hand-trainers.md). Added 14 showdown comparisons and 12 best-five exercises with exact precomputed shared-rules scores, native feedback and L03/L04/practice-hub links. Legacy lab and 199-question bank unchanged. Independent legacy evaluator and scoped V8 checks passed (3766 assertions; 17 optimal and 235 nonoptimal selections). Exact new JS/CSS blobs also passed 8/8 isolated Chromium viewport/JS-mode checks with a two-exercise DOM projection (keyboard, equivalent selections, feedback, reset, native fallback, reflow). Full checkout, actual generated HTML, full-site browser and qualified teaching review pending. Source implementation complete; exit gate open. Next T13 position and action-order trainer.

## T13 position and action-order trainer (2026-12-03)

See [turn-13-position-trainer.md](turn-13-position-trainer.md). Added P04 with 18 fictional heads-up/six/nine-seat tables, native visual and text roster, labeled blind/order checks, skip folded/all-in seats, postflop runout boundary, and L06/L07/practice-hub links. Reuses shared T05 initial order and T07 positions. Connector checks: 18 authored reference states, 59400 complete answer combinations and 178362 assertions passed. Exact Node CLI passed 59,400 answer combinations. Scoped Python passed 29,648 table states, 18 fixed fixtures and 15 negative controls plus actual component markup checks with the projected shared dependencies. Exact rendered component passed 8/8 isolated Chromium viewport/JS-mode configurations and 32 case interactions. Full generated-site/build/browser/teaching/release validation pending; existing question bank and older trainers unchanged. Source implementation complete; T14 next.

## T14 betting and side-pot simulators (2026-12-03)

See [turn-14-betting-tools.md](turn-14-betting-tools.md). Added bounded P05 single-street simulator and P10 settled showdown exercises: ten fixtures each, legal action bounds, cumulative short all-in reopening, matched chips, folded eligibility, uncalled returns, separate pot splits and odd-counter policy. L08-L10 and practice-hub links. Existing 199-question bank and previous trainers unchanged. Exact JS test body and legacy evaluator in isolated V8: 1,010 completed rounds, 4,940 transitions, 2,010 settlements, 27 rejection controls, 26,832 assertions passed. Python and full-site/Node CLI/browser release checks pending. Source implementation staged; T15 next after readback.

## T15 guided poker table and simulated tournament (2026-12-03)

See [turn-15-guided-replays.md](turn-15-guided-replays.md). Four complete standalone hand replays and three linked tournament hands; 70 hand frames, 40 actions, deterministic legal reducer/settlement reuse, independent Python build validation and no-wager native replay navigation. Tournament conserves 180 counters across big blinds 2/4/8 with two eliminations and correct heads-up blind order. Exact connector V8 checks: seven full terminal ledgers, 309 navigation checks, 20 rejection controls, 611 assertions passed. Exact JS/CSS also passed 8/8 scoped Chromium viewport/JS-mode checks and 16 projected widget interactions. Actual Python renderer, full build/site browser/teaching/release gates pending; existing question bank unchanged. T16A next after verification.

## T16A starting-hand and board texture tools (2026-12-03)

See [turn-16a-context-tools.md](turn-16a-context-tools.md). P06: 12 contextual starting hands, card shapes, high-ace gaps, wheel compatibility, action history and pairwise effective stack. P07: 16 board examples with exact current best five, texture, distinct straight/flush targets, backdoors, blockers and river boundary. Shared rules reused; L11-L19 and practice links. Independent legacy five-card checks: 28 fixtures, 608 next-card candidates, 8,379 backdoor pairs, 181,501 five-card evaluations. Exact JS test body: 176 answer fields, 1,112 invalid answer controls, 28 mock DOM cases, 2,160 assertions. Full Python/build/Node CLI/real browser/teaching/release gates pending. Existing 199-question bank unchanged. T16A source complete; T16B and T16C pending.

## T16B pot odds and equity tools (2026-12-03)

See [turn-16b-equity-tools.md](turn-16b-equity-tools.md). P08 live bounded exact fraction calculator, eight worked examples, optional assumed equity, precise threshold and conditional chip EV; zero-call and invalid-input boundaries. P09 ten known-hand exact heads-up equity examples with win/tie/loss and pot-share fractions, native meters, predictions and feedback. Shared T05/T10 rules used for build validation; L22-L24 and practice links. Connector V8: 2,056 BigInt-reference pot checks, 2,203 board runouts, 92,526 independent five-card evaluations, 120 prediction combinations, 32 negative controls, 11 mock DOM cases, 6,587 assertions. Full Python/build/Node CLI/real browser/teaching/release gates pending. Existing 199-question bank unchanged. T16B source complete; T16C remaining.

## T16C range explorer (2026-12-03)

See [turn-16c-range-explorer.md](turn-16c-range-explorer.md). P11 live exact combination explorer: all 169 canonical classes, 1,326 full-deck holdings, up to seven known blockers, suit-specific remaining combinations, two selected classes with hypothetical per-combination weights, exact normalized shares and undefined zero-mass distribution. Twelve worked fixtures, L25 and practice links; existing question bank and earlier tools retained. Connector V8: 203 partitions, 34,307 class checks, 241,085 physical-combination comparisons, 2,012 weighted cases, 24 negative controls, 12 mock worked-example UI checks and 41,217 assertions. Python/full build/Node CLI/actual browser/teaching/release gates pending; local checkout DNS failure confirmed. T16A/T16B/T16C source implemented; 12/12 planned tools at source level, not release-ready. Next T17 question-bank expansion (199/300 currently).

## T17A question-bank expansion: Module 1 (2026-12-03)

See [turn-17a-question-bank.md](turn-17a-question-bank.md), [question-bank-coverage.json](question-bank-coverage.json), and [t17a-review-focus.json](t17a-review-focus.json). Added 32 distinct draft questions to L01-L04: folded losses, tied net change, returned excess, shared board tie, rank multiplicity, compact notation, thirteen standalone ranking comparisons and thirteen best-five/required-hole-card exercises. Module 1 now meets all 70 allocated items; bank 231/300. Existing 199 questions and content versions preserved. Added three typed mechanics contracts, duplicate scenario guard, deterministic audit command and regression updates. Staged readback: all 70 Module 1 answers matched the separate pinned legacy evaluator and direct rules/arithmetic; 959 five-card evaluations and 1,031 assertions across the 231-question structural inventory. Full Python/build/browser/teaching/release gates remain open. All new items remain draft. T17B next, Module 2 (26 missing items).

## T17B question-bank expansion: Module 2 (2026-12-03)

See [turn-17b-question-bank.md](turn-17b-question-bank.md), [question-bank-coverage.json](question-bank-coverage.json) and [t17b-review-focus.json](t17b-review-focus.json). Added 26 unique draft questions on forced posts, heads-up transition, original action order, all-in runout, legal completed actions and raise accounting, reopening thresholds, side-pot eligibility and odd-counter awards. Module 2 meets all 60 allocated items; bank 257/300. Preserved 231 previous question records and lesson versions. Nine bounded typed extensions with shared rules and expanded regression tests; coverage report updated. Scoped local execution of exact Git-hash-verified Python modules passed all 60 answers/choice sets, 169 canonical labels, 60 native view calls with mock card renderer, 13 negative tests and nine transition rotations. Independent connector oracle passed all 60 answers, 2,251 contribution levels, 343 unit awards, 18 hand rankings and 3,232 assertions; 231 prior records preserved. Full Python suite/build/browser/teaching/release gates pending. Next T17C, Module 3 (15 missing).

## T17A recovery and hardening (2026-12-03)

See [turn-17a-recovery.md](turn-17a-recovery.md). Recovered T17B head without resetting. M01-specific canonical permutation duplicate guard, 70/70 unique normalized M01 cases; two optional L04 questions reclassified intro (no answer or ID changes); bank remains 257/300, all draft. 4/4 isolated Python methods passed and connector verified 70 presentation permutations. Full integration/browser/teaching/release gates still open. T17C remains next.

## T17C question-bank expansion: Module 3 (2026-12-03)

See [turn-17c-question-bank.md](turn-17c-question-bank.md), [question-bank-coverage.json](question-bank-coverage.json) and [t17c-review-focus.json](t17c-review-focus.json). Added 15 optional draft items; M03 45/45, bank 272/300, all 257 prior questions preserved. Three typed ace-window, BB-unit and fractional-SPR contracts; independent 45-answer reference check and regression updates. Full checkout/build/browser/teaching/release checks pending. T17D next.

## T17D question-bank expansion: Module 4 (2026-12-03)

See [turn-17d-question-bank.md](turn-17d-question-bank.md), [question-bank-coverage.json](question-bank-coverage.json) and [t17d-review-focus.json](t17d-review-focus.json). Added 13 optional draft items; M04 45/45, bank 285/300, all 272 prior questions preserved. Four typed draw, texture, transition and reasoning contracts; independent 45-answer reference check and regression updates. Full checkout/build/browser/teaching/release checks pending. T17E next.

## T17E question-bank expansion: Module 5 (2026-12-03)

See [turn-17e-question-bank.md](turn-17e-question-bank.md), [question-bank-coverage.json](question-bank-coverage.json) and [t17e-review-focus.json](t17e-review-focus.json). Added 15 optional draft items; M05 50/50, bank 300/300, every lesson quota filled and all 285 earlier questions preserved. Three exact-math contracts, independent 50-answer reference checks and regression updates. All questions remain drafts; full checkout/build/browser/teaching/release checks pending. T17F next.

## T17F draft-bank presentation and structural review

See [turn-17f-question-bank-quality.md](turn-17f-question-bank-quality.md) and [question-bank-quality.json](question-bank-quality.json). All 300 draft records structurally reviewed; 74 option orders balanced (three-choice 59/103/88 to 83/83/84; no within-lesson run >2). 102 targeted feedback replacements across 51 questions. Legacy labels guarded; deterministic quality audit and tests added. 55 generic-feedback cases remain flagged, and full integration, learner difficulty and teaching review gates are open. No deployment.

## T17G complete individualized feedback

See [turn-17g-feedback-completion.md](turn-17g-feedback-completion.md). Replaced 115 generic wrong-choice responses across the remaining 55 flagged questions. All 300 draft questions now have distinct within-question feedback after normalization. Correct answers, correct feedback, question versions, routes and T17F option order remain unchanged. Quality audit now fails on repeated feedback and includes regression coverage. Connector checked all question and option records. Full integration/build/browser/teaching/release checks remain open.

## T18A integration release-test coverage

See [turn-18a-integration-gate.md](turn-18a-integration-gate.md). Registered seven previously uncovered standalone course Node suites and focused course Python discovery in the existing local release checklist, preserving the progress wrapper and full-unit deduplication. New gate tests passed 5/5 in scoped local Python/Node/Git fixtures. Exact committed position trainer source, test and fixture were recovered by verified Git blob hashes; real Node execution passed 59,400 answer combinations across 18 cases, also through the gate. Direct checkout remains DNS-blocked; other suites, complete build and real browser/teaching/release checks remain open. No workflows or public changes.

## T18B interactive regression evidence and receipt floors

See [turn-18b-interactive-regressions.md](turn-18b-interactive-regressions.md) and [turn-18b-js-receipt.json](turn-18b-js-receipt.json). All eight exact committed JavaScript test bodies completed in isolated V8 with 259918 assertion calls and 27 hash-verified source/fixture blobs. Not real Node CLI or browser. Extracted receipt validation and require reviewed minimum coverage, rejecting positive-but-truncated counts; 4/4 isolated Python evidence tests passed. No interactive logic or question changes. Direct checkout DNS blocked; full Python/build/browser/teaching/release gates remain open. T18C next.

## T18C native lesson-page integration and batch validation

See [turn-18c-native-page-integration.md](turn-18c-native-page-integration.md). Actual isolated Python execution of hash-verified existing evidence/gate modules passed 9/9; new page-batch helper passed 8/8 local fixture tests. Reused one validated curriculum and progress config per selected lesson page (36 to 6 pf.load calls, 30 to 6 progress configs across six pages, structural counts not measured build timing). Guard exact lesson/question roster, optional boundaries, anchor collisions and closed native feedback. Full six-page/300-question regression added but not executed in a complete checkout. Direct checkout DNS blocked; full build, browser, teaching and release checks pending. No question data changes or deployment.

## T18D safe cached-page progress continuity

See [turn-18d-progress-continuity.md](turn-18d-progress-continuity.md). Fixed stale clean saved progress on persisted-pageshow without replacing temporary marks, opt-outs or failed edits. Added eight continuity tests to the existing progress suite and a generated-site browser journey regression. Exact revised asset and new helper passed 8/8 actual local Node tests using the pinned configuration projection; complete 33/33 test bodies passed in isolated V8 (512 assertions). Chromium launch succeeded but loopback navigation was blocked by administrator policy; no browser pass claimed. Direct checkout DNS blocked. No public HTML, curriculum, question data or storage schema changes. Full release gates remain open.

## Turn 18E: Mobile lesson access and accessibility

See [turn-18e-lesson-access.md](turn-18e-lesson-access.md). Added native section jumps, focusable section targets and numbered question headings with distinguishable feedback accessible names. Scoped mobile reflow and focus styles to expanded lessons. Actual local tests: 5/5 isolated Python; 12/12 representative Chromium fixture cases, including JavaScript disabled and 200% root text with increased spacing. At 320px stressed optional question fixture, overflow reduced 61px to 0 and figure width increased 131px to 259px. Full-bank renderer test added but unexecuted; complete generated-site/browser and teaching/release validation remain blocked by checkout. No question data or public output changes.

## T18F instructional clarity and recall feedback

See [turn-18f-instructional-quality.md](turn-18f-instructional-quality.md). Added 30 optional native recall answer guides (89 comparison points), clarified terminology and calculation prerequisites, corrected L10 odd-counter scope and bumped only L10 contentVersion. All 300 question records preserved. Standalone recall helper tests passed 4/4 locally; full-bank render tests authored but unexecuted. Direct checkout DNS blocked; independent teaching review, whole-site validation and deployment pending. All 300 questions remain draft.

## T19A generated-course parity and release acceptance

See [turn-19a-release-preparation.md](turn-19a-release-preparation.md) and [release-acceptance.md](release-acceptance.md). Confirmed the committed map and six lesson pages still contain no expanded output. Added read-only nine-route parity gate and registered it with local release checks; eight isolated Python controls passed. Clarified original/expanded alternative study paths in the source menu. Full checkout, actual generated outputs, full technical/browser and independent teaching evidence remain outstanding. No merge, deployment or question changes.

## T19A recovery and hardening (2026-12-03 Pacific)

See [turn-19a-recovery.md](turn-19a-recovery.md). Recovered committed T19A without resetting. Independent pinned-source inventory confirms 30 lessons, 300 distinct questions, 30 recall guides and 89 comparison points. Seven committed expanded routes still lack their expanded output. Reproduced four false-pass unavailable-wrapper scenarios against the old parity helper; reject unexpected hidden/inert/template/noscript/aria-hidden target contexts and inactive asset declarations while preserving intended hidden controls and native disclosures. Original 8/8 and revised 12/12 isolated Python regression methods passed; exact Git blobs match the tested helper and tests. Direct checkout DNS remains blocked. Full rebuild, real nine-route parity, full regression/browser, independent teaching review and release approval pending. No content changes, generated HTML changes, merge or deployment. T19B remains the next integration/rebuild turn.

## T19B generated-site preview and cross-route navigation (2026-12-03 Pacific)

See [turn-19b-preview-integration.md](turn-19b-preview-integration.md). Fresh git checkout probe still DNS-blocked. Added read-only final-builder --preview option and same-snapshot course-anchor navigation checks to both preview and existing on-disk release audit. Scoped local Python tests 20/20 passed, including eight new preview, navigation and isolation tests; Git blobs match tested bytes. All six source module-entry links agree with the catalog; 384/384 source route references registered. Real full preview/rebuild, generated output verification, full browser/technical tests, independent teaching review and owner release decision still pending. No generated HTML or question changes, merge or deployment. Next T19C: actual full-checkout rebuild and correction of observed failures.

## T19C generated course inventory parity (2026-12-03 Pacific)

See [turn-19c-inventory-parity.md](turn-19c-inventory-parity.md). Verified an actual source defect: the overview advertised 199 rather than 300 draft questions, with five stale module counts. Replaced the static section with one generated from the validated curriculum and bank; shared the catalog with the dashboard and registered the exact generated overview in release parity. All 25 scoped local regression tests passed (20 existing plus five new); a local render using the pinned source field projection verified 30 lessons, 300 question IDs, all six module totals and correct start links. No lesson or question content, URL or storage schema changes. Full-checkout integration test authored but unexecuted. Checkout still DNS-blocked; generated public output, full preview/rebuild, browser tests and release approval remain pending. Next T19D: full-checkout release validation or correction of concrete learner-navigation defects.

## T19D original six-stage navigation isolation (2026-12-03 Pacific)

See [turn-19d-original-navigation.md](turn-19d-original-navigation.md). Confirmed 54 bare legacy navigation links across the original course map and six shared lesson pages. Added a native fragment adapter for the entry, map, next/previous and menu links plus exact destination validation in the release audit. All 32 scoped local regression tests passed (25 previous plus seven new); exact tested helper, test and audit blobs match committed files. Updated current six-stage test expectations; full-checkout tests not executed. Original instructional renderer and progress fingerprint inputs, 30 expanded lessons and 300 question records unchanged. Fresh direct checkout still DNS-blocked; generated output, full preview, browser, independent teaching review and publication remain pending. Next T19E: actual full-checkout build or resolve a concrete remaining release-preparation or usability defect.

## T19E shared-page learning-path chooser (2026-12-03 Pacific)

See [turn-19e-shared-page-index.md](turn-19e-shared-page-index.md). Added a native page-top chooser using the same validated curriculum snapshot as the expanded lesson renderer, distinguishing the original short lesson and full dashboard from each page's local expanded lessons. All six route indexes and 30 local expanded destinations verified from the pinned catalog projection (42 links total). Exact generated selector required in parity audit; scoped 44px link sizing, reflow and focus styling added. Scoped local Python tests 44/44 passed; isolated Chromium layout and native fragment activation with JS disabled passed 18/18 cases and 126 target-size checks. Actual generated website and full-browser suite not tested. Exact four tested blobs verified on GitHub. Direct checkout remains DNS-blocked. No question, lesson, original progress material, generated output, merge or deployment changes. Next T19F: actual complete-checkout validation and correction of observed integration failures.

## T19F two-path generated-site browser acceptance (2026-12-03 Pacific)

See [turn-19f-browser-acceptance.md](turn-19f-browser-acceptance.md). Added a committed browser suite for the original short-lesson sequence and expanded chooser, automatically required by the existing browser inventory. The exact new helper passed 24/24 isolated Chromium cases, 144 keyboard local arrivals, 168 chooser-link and target-size checks, 312 original-control href comparisons, and five adverse controls; previous scoped Python tests 44/44 passed again. Verified committed-suite discovery and missing-suite rejection in a temporary Git fixture. Complete site and cross-page browser journeys remain unexecuted: direct checkout still fails DNS and a fresh local HTTP Chromium probe is blocked by administrator policy. No lesson, question, generated output, production code, merge or deployment changes. T19G: execute the existing isolated rebuild in a complete checkout and correct actual release failures, rather than continue speculative feature work.

## T19G pinned local release handoff (2026-12-04 Pacific)

See [turn-19g-release-execution-handoff.md](turn-19g-release-execution-handoff.md). Standalone local release launcher pins substantive candidate 63f9cfbff9a7d996eb3b35668991d0838a747514, uses isolated checkout and real release receipt, and passed six synthetic Git fixture tests. Actual GitHub fetch remains DNS-blocked. Windows execution not tested. No production changes or deployment.

## T19H source-bound teaching-review handoff (2026-12-04 Pacific)

See [turn-19h-teaching-review-handoff.md](turn-19h-teaching-review-handoff.md) and [independent-teaching-review-worksheet.md](independent-teaching-review-worksheet.md). Created exact pinned source links and blank reviewer dispositions for all 30 lessons, 300 questions and 89 recall points. Verified 360 complete JSON record ranges and read back all 300 worksheet question links and versions. Independently recomputed complete coverage and quality reports with JavaScript against pinned source; both match committed reports, zero structural/normalized duplicate scenario/within-question repeated feedback issues, longest answer-position run two. These are structural source checks, not independent teaching approval or a full Python/site/browser run. Fresh git ls-remote still failed DNS. No lesson/question/rendered output changes; existing technical launcher pin unchanged. T19I: execute real release validation or incorporate documented independent-review corrections, not speculative new curriculum.

## T19I river action boundary correction (2026-12-04 Pacific)

See [turn-19i-river-action-correction.md](turn-19i-river-action-correction.md). Corrected L20's misleading implication that no future decisions matter on the river, with a fictional check/bet/raise/call sequence and aligned recall feedback. Only L20 content and version changed; all 300 question records, 29 other lesson records, and 89 recall-point allocations preserved. Independently checked eight existing L20 expected answers and the 40/50/70/80 pot sequence. All 34 progress test bodies passed in scoped V8 execution (557 assertion calls), including L20's saved-mark migration; not a native Node or browser run. Added a full-checkout rendered regression, repinned all 330 blank review dispositions and verified their source links, and updated the downloadable launcher to substantive candidate d14494c5a80074fb0dffd2876b554a9c7f2dbba3. DNS still blocks actual checkout/rebuild. No generated output, merge, teaching approval or deployment. T19J: address actual build failures or demonstrated instructional defects.

## T19J release receipt and worktree verification (2026-12-04 Pacific)

See [turn-19j-release-receipt-verification.md](turn-19j-release-receipt-verification.md). Reproduced a false technical pass in the T19I standalone launcher using a synthetic local Git fixture emitting only a terminal pass receipt, with no candidate directory. Corrected the launcher to require the full nine-event ordered v1 receipt, matching revision and worktree, detached HEAD, shared Git repository identity and recorded status. All 13 local Git regression methods passed using the exact pinned rebuild helper and synthetic build steps; tested launcher and test blobs verified on GitHub. Actual GitHub fetch still failed DNS and the new launcher correctly recorded blocked. The substantive candidate d14494c5a80074fb0dffd2876b554a9c7f2dbba3, all course data and review worksheet remain unchanged. No actual site build, teaching approval, merge or deployment. Next T19K: diagnose real release logs or demonstrated failures rather than add new curriculum.

## T19K expanded-course reverse navigation (2026-12-04 Pacific)

See [turn-19k-expanded-reverse-navigation.md](turn-19k-expanded-reverse-navigation.md). Corrected the actual source destination of L01's previous/course-map control from the original six-stage map to the expanded dashboard. All other previous links retain their exact lesson destinations with explicit lesson IDs/titles; original Study Desk handoff is clearly labeled. Eight local scoped Python tests passed (five prior and three new), exact tested blobs verified. All 30 previous destinations and labels verified with the pinned curriculum field projection; reverse traversal reaches the expanded dashboard after visiting all 30 once. Added full-catalog renderer and real no-JS reverse browser regressions, unexecuted in the complete site. Course source records, questions, recall points, lesson versions and original progress are unchanged. Updated hardened release launcher to substantive candidate 99e77a9d09460ccdbc6687830ff23d4deb6abb55; exact committed/downloadable bytes verified, actual fetch remains DNS-blocked. No generated output, full build, independent teaching approval, merge or deployment. Next T19L: address demonstrated release failures or reviewer findings.

## T19L native Node regression execution (2026-12-04 Pacific)

See [turn-19l-native-js-regressions.md](turn-19l-native-js-regressions.md). Recovered 11 exact code/test/data files and verified their Git blobs, plus independently verified the exact curriculum field projection consumed by progress. Actual Node v22.16.0 CLI runs exited 0: 34/34 progress tests, 59,400 position-answer combinations across 18 cases, 14 ranking comparisons and 12 builders. Separate Python computations agreed with all 18 authored position cases and 40 hand-score holdings (840 five-card selections, including builder multiplicities). This establishes native evidence for two of seven standalone suites and the progress suite, not a complete tracked-inventory/website/browser run. Fresh git ls-remote remained DNS-blocked. No defect in these runs warranted a substantive patch; candidate 99e77a9d09460ccdbc6687830ff23d4deb6abb55, course content and launcher pin unchanged. No merge, teaching approval or publication. T19M: execute remaining native suites or address actual full-checkout build failures.

## T19M complete scoped native JavaScript regressions (2026-12-04 Pacific)

See [turn-19m-complete-native-js-regressions.md](turn-19m-complete-native-js-regressions.md). Recovered 16 additional byte-exact dependencies plus both gate modules; all seven native Node standalone entry points passed the existing per-suite runner and exact receipt-floor checks, and all 34 progress tests passed natively using the verified curriculum projection. Actual test evidence recorded; no substantive patch warranted. Complete tracked inventory, full Python wrapper and site/browser validation remain blocked by unavailable checkout; fresh Git fetch still DNS-blocked. No course source, generated output, launcher pin (99e77a9d09460ccdbc6687830ff23d4deb6abb55), teaching approval, merge or deployment changes. T19N: pursue complete-checkout or actual Python validation and address demonstrated failures.

## T19N native Python mathematics and range checks (2026-12-04 Pacific)

See [turn-19n-native-python-math-validation.md](turn-19n-native-python-math-validation.md). Recovered four byte-exact Python modules/test files and reused verified tool fixtures. Three existing native range tests passed; a SHA256-verified 55-record math projection from the actual bank matched every expected answer, all 165 option labels and 15 scenario kinds under the production Python evaluator, with a second calculation agreeing on all answers. Range renderer emitted 12 matching native examples/presets and 14 unique IDs. All ten equity fixtures and 2,203 runouts matched both Python calculations; eight odds fixtures passed. These are scoped checks, not the full bank validator, complete tool renderer/integration suite, browser result or independent teaching review. Fresh GitHub access remains DNS-blocked. No reproducible discrepancy within scope, no application code or course data changes, candidate 99e77a9d09460ccdbc6687830ff23d4deb6abb55 and launcher unchanged. No merge/deployment. T19O: pursue full checkout or additional native Python validator and actual page-assembly recovery.

## T19O native table validation and exhaustive regressions (2026-12-04 Pacific)

See [turn-19o-native-table-validation.md](turn-19o-native-table-validation.md). Recovered exact table and extended table Python modules; SHA256-verified 63-record table projection passed every expected answer, 178 option labels, all 23 kinds, a separate calculation, fixture scenario rendering and 23 missing-correct-answer controls. Added three native passing regression methods covering 38,896 initial-action order cases, 3,045 short-all-in reopen checks and associated raise totals/rejections, 6,625 valid and 4,475 rejected small contribution/fold states. Existing Python discovery includes the new exact tested file. Course source, question data, application code and independent-review worksheet unchanged. Hardened launcher repinned to fd1c800777b87fbf03925165155f03aafdb65300. Fresh direct Git access remains DNS-blocked; no full bank, full page assembly, browser validation, independent teaching approval, merge or deployment. T19P: recover remaining basic/preflop/postflop/capstone validators or complete checkout and prioritize generated-course parity.

## T19P complete native scenario contract and shared rendering checks (2026-12-04 Pacific)

See [turn-19p-native-question-verification.md](turn-19p-native-question-verification.md). Recovered six additional byte-exact Python validator/render components. The remaining 182 question records passed; combined with prior verified projections, ran the real shared question contract and scenario dispatcher on all 300 unique records and 86 kinds with simplified fixture card faces. All 906 ordered option labels, complete scenario/answer/choice-ID projection and 300 catalog practice IDs matched pinned source SHA256. All 16 capstone judgment case fields agreed; separate computational/editorial answer comparisons are not independent teaching review. No discrepancy warranted a substantive patch. Complete bank schema/prose validation, full lesson/page assembly, tracked inventory, actual build and generated-site browser checks remain pending. Fresh direct GitHub access remains DNS-blocked. Source and application code unchanged, launcher pin fd1c800777b87fbf03925165155f03aafdb65300 remains current. No teaching approval, merge or deployment. T19Q: recover full lesson rendering/page assembly dependencies or complete checkout; prioritize rendered integration over more scenario-only checks.

## T19Q shared-page assembly parity hardening (2026-12-04 Pacific)

See [turn-19q-shared-page-assembly-parity.md](turn-19q-shared-page-assembly-parity.md). Reproduced 13 false passes in the original parity auditor with intact fragments in incorrect positions, primary targets wrapped in disclosures, or detached original heading. Hardened shared-page order, original heading/section and primary-anchor enclosure contracts. All 24 scoped native regression methods passed (20 existing, four new). Real batch assembler plus pinned roster and reconstructed original markup, using synthetic expanded lesson renderer: six route fixtures passed with 30 lesson IDs, 300 question IDs and 30 recall placeholders; 24 additional adverse route fixtures rejected. Verified 24 original markup excerpts by connector-derived checksums and six exact chooser fragments. Exact patched auditor and regression Git blobs verified; launcher logic unchanged and repinned to 5628ecdddbb146525834b785a237a514832b58e2. Curriculum, question data and independent-review worksheet unchanged. Fresh Git access remains DNS-blocked, so full lesson rendering, full native inventory, actual generated HTML parity, complete site build, browser checks and independent teaching approval remain pending. No merge or deployment. T19R: recover complete rendering dependencies or checkout and prioritize actual generated HTML and browser verification.

## T19R explicit two-path course entry (2026-12-04 Pacific)

See [turn-19r-two-path-entry.md](turn-19r-two-path-entry.md). Made expanded draft start the primary header action, with separate original six-stage start, expanded resume, original Study Desk and card basics controls. Kept existing entry relocation, legacy material fingerprint inputs and course content untouched. Updated exact five-link entry parity contract and added six adverse link cases; all 32 scoped native unittest methods passed. Actual relocated source-row fixture passed eight native Chromium reflow/script/size cases, 40 accessible link measurements, 40 Tab focus checks and 16 local Enter arrivals; no actual cross-page HTTP navigation. Updated generated-site and inherited header journey/assertions, unexecuted. Identified preexisting older course-route anchor-inventory and three-link-menu assertions incompatible with expanded source; historical hash and inventory protections remain intact and require reviewed reconciliation. Full checkout still DNS-blocked; full lesson rendering/site build, browser checks, independent review and publication outstanding. Launcher repinned to f156c3d2d435fcb9718bdba9ea1c3b9604b94276. No generated HTML, merge or deployment. T19S: resolve inherited test incompatibilities without weakening historical protections, and prioritize actual rendering/build recovery.

## T19S restored original review handoffs and strict current-home contracts (2026-12-04 Pacific)

See [turn-19s-original-review-handoffs.md](turn-19s-original-review-handoffs.md). Reproduced dangling #beginner-next-step in exact source and restored the original two study sections/four historical IDs with concise checkpoint and return-review guidance. Strict current-home Counter equality now requires all 181 baseline IDs and exactly 240 reviewed additions; exact 15-link optional menu, unique targets and useful descriptions. Independently matched the renderer/fixture-derived additional ID roster. Four new native unittest methods passed against the exact source and menu-builder bytes, including 19 negative controls; four Chromium source-fragment contexts passed eight local keyboard arrivals. Historical predecessor and exercise-byte methods, baseline and history adapter unchanged; no full historical module execution or full generated-site pass claimed. Added four required parity IDs and generated-site browser review handoffs (unexecuted). Curriculum, bank and original material fingerprints unchanged. Launcher repinned to 0f86971313c14a69125259a1e758731ad50162d0. Git checkout still DNS-blocked; full build, exact historical delta reconciliation, generated-site validation and independent review remain pending. No merge/deployment. T19T: prioritize actual complete checkout, full render and exact predecessor evidence, not further course expansion.

## T19T offline release execution (2026-12-05 Pacific)

See [turn-19t-offline-release-execution.md](turn-19t-offline-release-execution.md). Fresh native Git access still DNS-blocked (exit 128). Added a standalone, pin-preserving T19T launcher with an explicit full local-repository option, retaining exact receipt/worktree checks and the ordinary fetch path. All eight native Git integration tests passed using the exact existing rebuild helper and synthetic build scripts, including older pinned commit, history preservation, unchanged original checkout and dirty files, bare input, invalid inputs and failed build receipt. No actual full site build, generated parity, historical reconciliation, browser validation or teaching approval claimed. Substantive candidate 0f86971313c14a69125259a1e758731ad50162d0 unchanged; no application/course data, generated HTML, frozen historical contracts, merge or deployment changes. T19U: actual full pinned release validation and exact historical delta reconciliation from a complete checkout.

## T19U exact historical drift inventory (2026-12-05 Pacific)

See [turn-19u-history-inventory.md](turn-19u-history-inventory.md). Native GitHub checkout still DNS-blocked, exit 128. Retrieved three complete pinned Git trees and generated an exact per-path object delta. Before the course branch, 142 of 480 frozen source files and 121 of 221 frozen outputs had already changed; archived workflow is absent on main. Candidate changes 11 source paths and adds 55, while all 236 committed index.html paths and 221 frozen generated outputs match main. Added native read-only manifest verifier; eight local Git fixture tests passed. Real full-checkout verifier/build, exact historical adapter reconciliation and generated browser tests remain pending. Updated release checklist to T19T launcher and T19U evidence. Substantive candidate `0f86971313c14a69125259a1e758731ad50162d0` unchanged; no course code/data, generated output, historical baseline, merge, deployment or teaching approval. T19V: actual full checkout, verify pinned inventory, rebuild and reconcile observed failures.

## T19V original card-basics handoffs (2026-12-05 Pacific)

See [turn-19v-card-basics-handoffs.md](turn-19v-card-basics-handoffs.md). Exact legacy renderer still had three bare lesson-one links; older browser map/menu/no-script expectations were also stale after T19D/T19S. Added fail-closed three-anchor adapter at home composition, explicit original lesson labels and short-lesson targets, exact generated card-basics fragment parity, current-home and inherited browser corrections. Eight native scoped tests passed, including the exact hand-lab renderer and ten-case JSON with reconstructed fixture dependencies; reversing the three link edits reproduces every other rendered byte. Full site/browser/historical validation remains blocked by checkout DNS. Six substantive paths changed, no curriculum, original progress material, generated output, predecessor baseline or teaching review changes. Candidate 7d679d2bb09ffaa8e04552c6b93faa56e28ec78e; T19V launcher repinned. No merge or deployment. T19W: actual full-checkout rebuild and reconciliation of real failures.

## T19W active course asset declaration guard (2026-12-05 Pacific)

See [turn-19w-asset-contract.md](turn-19w-asset-contract.md). Native GitHub checkout still DNS-blocked. The exact old parity auditor falsely accepted 18 mutated course asset declarations, including inactive scripts, print-only stylesheets, duplicate attributes and misplaced/extra references. Require reviewed defer/src or rel/href attribute names, direct head placement and unambiguous raw attribute inventory; keep existing version, inventory, unavailable-context and fragment checks. Six new plus 20 existing native parity tests passed (26/26); exact tested source/test blobs verified. Two substantive files changed; no curriculum, assets, generated output, historical baseline, progress material or teaching review change. Candidate 2156921db64c4d0e422db1382026c7d1cc4d668d; T19W launcher repinned. No merge or deployment. T19X: actual full-checkout rebuild and observed failures remain the priority.

## T19X committed course test integrity (2026-12-05 Pacific)

See [turn-19x-committed-test-integrity.md](turn-19x-committed-test-integrity.md). Direct checkout still DNS-blocked. Exact old JavaScript gate falsely passed seven working-copy scripts containing only the expected receipts. Gate now compares registered JavaScript and course Python test bytes to their HEAD tree blob IDs and rechecks revision/inventory after each suite, while retaining receipt floors. Eleven native regression methods passed (six new), including real Node/Git mutation controls. Exact tested source/test blobs verified. Two substantive files changed, no course content, assets, generated output, frozen historical contracts or teaching review changed. Candidate dc57a236392ff774ed4cb0f62e50f7157a0ab4a7; T19X launcher repinned. No actual full-site or complete course-suite validation, merge or deployment. T19Y: actual full checkout/rebuild and observed failures remain priority.

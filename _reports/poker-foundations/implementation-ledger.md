# Poker Foundations implementation ledger and T01 baseline

Updated 2026-12-01 (Pacific date). Master specification: Poker_Foundations_Master_Implementation_Plan.md v1.0, supplied by owner in the project conversation. This is an audit of the existing site and repository, not a release of the new curriculum.

## Current implementation state

| Item | State |
|---|---|
| Repository | https://github.com/nolankido/nolankido.github.io |
| Audited default branch | main |
| Pinned source revision | b7a354a752da816b11ebf5771b25cd3417ca0f76 |
| T01 branch | poker-foundations-t01-baseline-2026-12-01 |
| Production revision | Unknown; public content retrieval is not byte-level deploy verification |
| T01 | In progress: inventory and scoped static checks completed; full checkout, local build, browser and live-byte checks blocked |
| T02 | Not started; source paths confirmed, begin after reconciling outstanding baseline checks and active branches |
| T03–T25 | Not started |
| Deployment | None for T01 |

The main HEAD commit is the November 26 SEO/GEO and book discovery release (Turns 108–141), which itself states that complete local build/browser and audit regeneration remained outstanding. Open PRs #483 (seo-geo-turn143-book-author-paths) and #484 (author-book-discovery-2026-11-29-turn1) were observed; overlap has not been exhaustively checked. Do not modify, merge, rebase or deploy those branches as part of this course work. Compare their actual diffs and current HEAD before editing shared build or metadata files.

The canonical website is nolankido.com. The repository README and AGENTS.md describe static Python-generated HTML and branch-based GitHub Pages publishing; actual hosting/CDN/provider configuration and live production SHA remain unverified. No assumption that Cloudflare Pages is the current origin. AGENTS.md prohibits GitHub Actions, new CI/CD, scheduled jobs and paid APIs without specific approval.

## Baseline counts and interpretation

- Six existing published core lessons, not 30 new-format lessons.
- Six worked practice models plus 18 changed questions (six units, three per unit).
- Six guided hand scenes in beginner-course.json; two complete checkpoint hands in final-hands.json.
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

No new duplicate baseline test added: extensive existing course, transfer, progress, browser, history and live checks already cover much of the scope. Reuse and run those first; add focused tests when T02 introduces its new contract.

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

T01 exit gate: route inventory and edit locations confirmed; public retrieval and limited static checks pass; storage schema documented; full build/test execution blocked by no local checkout/network; desktop/mobile/keyboard and live exact-byte checks not tested; analytics unavailable; no production change. Status remains in progress with these explicit blockers, not deployed-verified. Subturn T01B: complete local gates and reconcile active PRs in a full checkout. T02 can be prepared after route/anchor reconciliation but do not release changes without required local validation.

T02 candidate edit locations: _source/poker/free-poker-learning-path.html, _source/poker/beginner-learning-path.html and narrowly scoped assets/poker-course.css; inspect _scripts/poker_course.py entry/overview and manifest before modification. Prefer changing only landing-specific source/style (outside existing progress hash inputs), retaining native lesson 1 CTA, old anchor destinations, no-JS fallback and clear six-module preview labels distinguishing current lessons from future ones. Do not edit the shared generator or progress-bound content casually. Rebuild via existing tooling, inspect output and metadata diff, rerun focused tests and full release gates. Do not promise all 30 lessons exist.

## Continuation protocol

Read master spec v1.0 plus this ledger before every turn. Recheck latest branch heads and working tree; reconcile interrupted work; record changed paths, exact test results, blockers and deployment evidence. Record actual counts separately from targets. Keep ledger in _reports/poker-foundations/ (non-public generated route); public GitHub still means never store private learner records here. Preserve original master plan; update ledger after each actual turn. No production deployment or merge without verified current release gates and owner-authorized workflow.

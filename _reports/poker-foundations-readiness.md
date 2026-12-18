# Poker Foundations release decision · Turn 25

**Hold publication of [draft #518](https://github.com/nolankido/nolankido.github.io/pull/518).** The first decision, six lessons and Study Desk are ready for human review. The teaching review and full site verification are open. No production change or exception is recorded here.

This assessment covers code commit `0c465a56ea1124441d199abc7f5aa990d51d74c7` against main `2e18fb2715734d9f12e0802d2f252cd7f72d0958`. Checks ran locally during preparation. Live pages may differ.

## What changed for beginners

- At 320 × 568, the link after lesson 2 could leave “Choose as my next task” below the screen. The Study Desk now uses the site’s existing header clearance once. For visits 2–4 the browser test checks both the panel’s position below the header and the entire next action before scrolling. It covers 320 × 568, 390 × 568 without scripts, and desktop with saving enabled.
- The [observation protocol](poker-beginner-baseline/protocol.md) accepts a learner who identifies the five-minute check-or-call decision, card basics or lesson 1. Record the activity even if the learner spotted it without following a link. Resume serves returning learners.
- The build checks the three printable course files separately from tracked site pages. The lesson sheets, answer key and Hand A remain available offline, script-free and outside the sitemap.

## Evidence and limits

| Local check | Result |
| --- | --- |
| Course, learning path, progress, final hands and teaching packet | 69 tests passed |
| Entry protocol, contextual book links, lesson metadata, site, analytics and downloads | 47 tests passed on the committed changes |
| Build and search | 257 generated files matched and the search snapshot matched |
| HTML and navigation | 244 documents including eight downloads parsed, 17,115 internal links checked with no issues |
| Course browser | Keyboard, retry, progression, print, search, privacy and script-free paths passed. Automated axe scans reported no violations at 390 and 1440 pixels. |
| Study Desk browser | Passed with the new viewport checks, all nine visit plans, 55 navigation cases, saving, resume, import recovery and cross-tab changes. |
| Standard release checklist | 220 of 222 groups passed during preparation. PBG-04 and PBG-09 passed focused reruns after updating the source location and reading estimate. No single clean rerun of all 222 groups. |
| Teaching evidence | Packet checks passed for 18 criteria and 37 mechanics rows. Neither human approval nor beginner outcomes have been recorded. |

The historical run sampled the first 17 of 453 modules. The analytics and beginner baseline issues passed focused reruns after correction. Four issues also occurred on unchanged main in a comparison of modules 10–17.

| Historical module | Both revisions |
| --- | --- |
| `test_answer_review.py` | 90-second timeout |
| `test_author_archive.py` | 90-second timeout |
| `test_answer_review_growth.py` | Five failures |
| `test_best_five_history.py` | Seven failing subtests |

The comparison also timed out on the main branch’s beginner decisions module, which passed on the candidate. No result here covers the remaining 436 modules or the full browser inventory.

## Before publication

1. Have a qualified reviewer solve the [teaching packet](poker-teaching-review/README.md) before reading the key. Resolve any errors and record the decision for the reviewed fingerprint. Review the [follow-up problems](poker-beginner-baseline/README.md) separately before conducting beginner observations. Keep individual records private.
2. Investigate the historical failures and timeouts. The approval for #515 does not cover #518. Run `python _scripts/local_release_checks.py --full --browser` on the final revision and record any remaining blockers.
3. Recheck the launch decision against that evidence. After an approved deployment, verify the live course entrance, lesson 2 to Study Desk transition on a small screen, and the three printable files against the released build.

# Strategic growth sprint: Turn 16, audit and regression reconciliation

Date: December 4, 2026 (Pacific). Status: all planned source, audit and regression paths represented; generated outputs and release qualification remain outstanding.

## Scope and branch

Continue Turn 15 on strategic-integration-turn15-20261204, using the existing PR 484 base 195c2a44f444bed90461bf6256fb552455e2d62c and PR 483 reference e319934e4def688120695ad5f659898822078490. Integration head after this turn: 09db8705b52c86dec9cb9ad7d79209cdd9a140fe. The initial 25-file checkpoint was unchanged. Fifteen commits in this turn modify fourteen distinct paths, including a follow-up adjustment to the transferred decision-lab test.

## Audit contract

Merged the exact PR483 audit implementation with PR484's six book/catalog/collection routes and three AFRI research routes. The full priority-route union has 40 distinct routes, all present in the existing pinned PR484 sitemap. Verified that removing the two additions restores PR483's audit text exactly. Retained its shared sitemap/parser contract, normalized robots directives, global utility noindex requirement, homepage-reachable canonical HTML graph, and conservative robots.txt policy checks. These are source-level checks; neither a live crawl nor an index inclusion check was run.

## Reconciled files

All fourteen final files were read back after writing. Seven overlapping test modules preserve the union of 90 named test methods (one renamed to reflect the fourth dedicated page). Six additional tests unique to PR483 were transferred from a main-matching destination, with the decision-lab counts subsequently aligned to four books and the complete registered entity list.

| File | Final blob |
| --- | --- |
| _scripts/live_indexability_audit.py | b40813e14d35ab95f8d166bfe5ca17c7ab95f0ed |
| _tests/test_ai_in_real_life_portfolio.py | a65d6a37c633ea8dfa6378a1495682387ba30427 |
| _tests/test_public_project_portfolio.py | 3235e15d7461c72421ad796e44a89a018d8751d1 |
| _tests/test_sitemap_contract.py | 63bf4b3bb8626000d5dc2c53fdad139cba879b7f |
| _tests/test_turn49_book_catalog_handoff.py | b238e3224ec104898fd29282138da3575e163fe1 |
| _tests/test_turn49_topic_book_paths.py | 26d9ee0130823e8a4c6a48d6c57b0e5be60a6c21 |
| _tests/test_turn88_ai_human_decision_lab.py | f90dd6902971b40c94c8d89acc2249f6b6bbaf7e |
| _tests/test_book_pages.py | 0237631e4d12b7debbff773fcbaa650bffd08da9 |
| _tests/test_profile_public_fact_guide.py | 859556d825e3d76460377fa58a30ffca8588dbdd |
| _tests/test_published_accounting_research.py | fd9d958c80463362e34974b857748f85b949b8e9 |
| _tests/test_turn111_book_migration.py | e96394b4afe3b9538b4228317475852f90e09b94 |
| _tests/test_turn109_catalog_identity.py | f6979dfa992a74160dce12731b151adcb9f65274 |
| _tests/test_turn48_book_reader_journeys.py | 483c6ebf95ca2859c9ff7dffdb479e77956dcdfd |
| _tests/test_turn118_live_author_crawl.py | d256c4e0d7849ad98cb7f225ea1e2b7fb6db90a8 |

Decisions: retain four-book identity and the legacy ICM publication notice/anchor, use the actual dedicated ICM section heading for Find, preserve the catalog interests and current registry description, enforce source/public metadata parity rather than obsolete three-title copy, retain the version-of-record date and citation order established in Turn 15, keep November 29 reviewed profile/catalog revision dates until actual release review, and add missing-research-route failure cases. Existing tests were not disabled. Twelve of the thirteen changed test modules are named explicitly in the local release runner; test_ai_in_real_life_portfolio.py is not explicitly named and needs full historical test discovery (--full), as provided by the existing runner. No runner or workflow change was made.

## Verification and limitations

Connector checks: all 14 intended files matched readback; the seven overlapping modules have no duplicate test method names and preserve all 90 union methods (one renamed). Audit route set is the exact union of both prior versions, no duplicate priority routes, all 40 present in existing sitemap. Targeted catalog inspection confirms legacy bookmark and new heading coexist in the correct order. GitHub compare against PR484 reports 40 commits ahead, zero behind, 39 changed paths, all PR483 authored/source/script/test/download paths represented. These are structural checks and method-inventory checks, NOT executed Python regression results. Full execution may reveal further conflicts with older tests and generated files. Fresh local Git ls-remote again failed because github.com could not be resolved; html5lib is not installed. No complete local checkout, Python regression execution, deterministic build, regenerated search snapshot, browser validation, actual live crawl or deployment verification completed.

## Remaining work

Exactly 21 PR483 paths remain outside the integration diff, all public/generated files: about/accounting-research/index.html, about/index.html, ai-in-real-life/index.html, assets/nolan-kido-identity.jsonld, bio/index.html, books/ai-works-human-decides/index.html, books/how-to-play-no-limit-texas-holdem/index.html, books/index.html, books/one-workflow-at-a-time/index.html, creative/index.html, find/index.html, index.html, notes/keep-the-judgment/index.html, poker/index.html, poker/poker-books-and-courses/index.html, poker/study/index.html, poker/tournament-equity/index.html, projects/index.html, sitemap.xml, technology/check-ai-answers/index.html, technology/index.html. Regeneration may touch additional paths; do not assume exactly 21 output changes. Do not copy stale generated pages or edit audit counts. Obtain a complete checkout, verify the integration head, use existing local builders and actual search-audit regeneration, then run focused and full registered/historical/browser checks. Verify changes and address genuine failures without weakening evidence contracts. Reconcile the prior strategic redesign after the baseline passes. Original draft PRs and main were verified unchanged before logging this turn to PR485. No production, tracking, research results, paid service, or workflow changes. No measured SEO, engagement or conversion gains claimed.

Recommended Turn 17: deterministic generation and release qualification, beginning with obtaining a working complete checkout and required dependencies. Until then, the integrated source tree is not a qualified release.

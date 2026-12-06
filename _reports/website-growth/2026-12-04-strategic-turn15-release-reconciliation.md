# Strategic growth sprint: Turn 15, nonproduction release reconciliation

Date: December 4, 2026 (Pacific). Status: partial source reconciliation, not a merged or qualified release.

## Branch and scope

Created isolated branch strategic-integration-turn15-20261204 from the exact PR 484 head 195c2a44f444bed90461bf6256fb552455e2d62c. PR 483 head e319934e4def688120695ad5f659898822078490 and main b7a354a752da816b11ebf5771b25cd3417ca0f76 remain unchanged. The original PR 483/484/485 drafts remain open. Do not deploy the integration branch: it intentionally has not regenerated public output or reconciled all tests and audits.

Integration head: e212f0d306a39760adaf01e71d2bb6abe2b3296d. GitHub compare against pinned PR 484: ahead 25, behind 0, 25 modified paths. This is a sequence of source reconciliation commits, not a Git merge of PR 483. The previous strategic full-source candidates remain staged in PR 485; several now require fresh additive reapplication against changed source blobs.

## Reconciled files and exact readback receipts

All 25 files matched the intended committed content on readback. Eleven shared authored paths, two overlapping builder/registry paths, nine PR483-only authored paths, two PR483-only supporting scripts and one worksheet.

| Path | Committed blob | Approach |
| --- | --- | --- |
| _source/books/index.html | ee3e85c3b699da3adc5f4df3564fec32dd6fb432 | Preserve four-title registry, ICM publication notice and worked example with all legacy IDs, AI-book choice, and purchase-approval link |
| _source/home.html | e5f6e3b70192737cfe733b386c99a2b3ea642da0 | Preserve four-book and AFRI paths plus legacy notice |
| _source/about.html | 24e11fefc3f1c985a401ee41328fbbd10f137594 | Preserve scholarly/SSRN citation trail, AFRI links and ICM notice |
| _source/bio.html | 44208b9169c0641e588e70fafc4ab6855a6b4208 | Preserve four titles, research and case-source links |
| _source/about/accounting-research.html | 42e61d3b3abde35faba55316cc06e62a17dfeec2 | Combine publication history, two independent literature records and AFRI boundary |
| _source/books/ai-works-human-decides.html | e2f2e6f63ff1fb6d6ec21d496ca9c3346f2ce603 | Three exact PR483 reader-link edits on PR484 source |
| _source/notes/keep-the-judgment.html | 81bff2401fcbdcae594306f8d6da23f53932184f | Exact exercise link edit while preserving framework |
| _source/creative/home.html | 0889697999364798907af0167ee69e0324c46c3c | Keep four-title content and add edition notice link |
| _source/technology/home.html | 2655bf86c090e7b87ce6db3ea7e09f43d992da93 | Retain AI collection and two direct companion paths |
| _source/pages.json | 1c80bc93d86444ea5399e57b5c921f676bba5907 | PR483 home and bio descriptions, otherwise exact PR484 registry |
| _source/person-schema.jsonld | 7cd897e535fb183a81df634a47770eed5a09ba3a | Adopt version-of-record date from PR483, preserve four Book records |
| _scripts/build.py | 3f1e7ca0282a2b06081df7bca71fd84c5d1994d6 | Version-of-record date and three citations from PR483 |
| _scripts/book_pages.py | 62be5b95793f7131da89ce007185d33462bb161c | Catalog Find interests in creative, technology and poker; preserve PR484 four-title registry/description/date |
| _source/ai-in-real-life.html | 7da2b8fb4d70b2cbdd39ba5b0e4d7746c8b7c1c9 | Exact PR483 |
| _source/books/how-to-play-no-limit-texas-holdem.html | f064b40c0c0ba091ab37bec35f733c68d5fd73ba | Exact PR483 |
| _source/books/one-workflow-at-a-time.html | 693a4a1e236a6635dace11eba1aa9a821592b7ed | Exact PR483 |
| _source/poker/home.html | c9c91f755cfe1a57f8d5965e3e047361b5f75003 | Exact PR483 |
| _source/poker/poker-books-and-courses.html | f94372c262990ada092f6f884d8f03b1aa5b1f8a | Exact PR483 |
| _source/poker/study.html | 34aeade2ca0f0bd52a573c6e258bb02720a699cc | Exact PR483 |
| _source/poker/tournament-equity.html | daba2bac0d93e7660a57088e0ce4fcfd02a14001 | Exact PR483 |
| _source/projects.html | 3c5b4be03d7328c9b873dbcdd22aa0dea717a6b5 | Exact PR483 |
| _source/technology/check-ai-answers.html | c4b178d434029ab53aba25ffc907eb1816662a7f | Exact PR483 |
| downloads/ai-human-decision-review-worksheet.md | 895e4ca0e655b5116e232b87cb29fcccee05c133 | Exact PR483 |
| _scripts/sitemap_contract.py | 3135322d733e7c691b60866b0be271a9cde37385 | Exact PR483 |
| _scripts/visibility_projects.py | 78bc269fc21c5f58096fe461203c746a0b598adb | Exact PR483 |

## Editorial decisions

Use PR484 as starting tree because it contains the fourth dedicated book page, AI book collection and AFRI research routes. Keep the ICM notice's earlier IDs icm-book-discovery, icm-book-publication and icm-book-study-example, the exact two-player example, unverified subtitle/imprint and retail limitations. Update the sentence describing the fourth title as separate from the three pages to reflect that the fourth author page now exists. Preserve PR484 catalog metadata, four-title graph and exact three Amazon anchor elements; do not add an Amazon listing for ICM. Preserve existing research status and all original references; do not imply independent review or updated empirical results. Use the PR483 date for the journal version of record (March 23, 2012) in both schema sources, retaining the earlier accepted-manuscript date in the authored explanation. Adopt PR483 home/bio search descriptions and PR484 registry revision dates; actual release dates require review when integrating. No new external evidence was retrieved in this source reconciliation turn.

## Validation

All nine overlapping authored HTML sources passed union-of-existing-ID and href-preservation checks and unique-ID checks; targeted checks covered unchanged catalog JSON-LD, three exact retailer anchors, four-title catalog and research links. AI book and framework note changes reverse exactly to PR484, and the existing HTML heads are unchanged. Page registry retained all 141 records, their paths and fields other than the two reviewed descriptions; paths are unique and all three research records remain. Person graph and builder date/citation edits reverse exactly to PR484; four Book records retained. Book registry interests edit reverses exactly. Twelve single-branch transfers used a main-matching destination guard and exact PR483 readback. The first AI-book check incorrectly assumed the exact framework fragment string was present in its original source and blocked the write; corrected the check to require exact preservation of the prior HTML head, links/IDs and reversible changes, then passed. This was a check-design error, not a source regression.

Eighteen selected fragment targets found exactly once across nine source files: six catalog targets (including the three old ICM IDs), beginner study sequence, workflow exercise and free method, human decision method and exercise, real-life case index, accounting sources, framework ID, two AFRI report anchors and two tournament equity examples. The checks are structural/source-level, not an exhaustive generated-site link audit or HTML5 validation. Compare confirms that all 20 PR483 authored source paths are represented in the integration diff. No unrelated files were changed relative to PR484.

Fresh local git ls-remote failed DNS resolution (exit 128); html5lib is not installed. No full local checkout, Python test execution, real merge, generated build, search audit regeneration, browser or live site verification completed. Do not infer deployment readiness.

## Remaining reconciliation

35 PR483 paths remain outside the integration diff: one overlapping audit script, 13 test paths (7 overlapping and 6 unique), and 21 generated/public output paths. Reconcile _scripts/live_indexability_audit.py using both branches' intended route and evidence contracts. Reconcile seven shared tests (book_pages, profile_public_fact_guide, published_accounting_research, turn109_catalog_identity, turn111_book_migration, turn118_live_author_crawl, turn48_book_reader_journeys). Transfer six unique PR483 test changes with main-matching guard (ai_in_real_life_portfolio, public_project_portfolio, sitemap_contract, turn49_book_catalog_handoff, turn49_topic_book_paths, turn88_ai_human_decision_lab). Inspect older tests for exact text/count requirements: the combined catalog preserves old ICM anchors but now has a dedicated fourth page; retain semantic coverage rather than weaken assertions to obtain a pass. Review both draft reports/history and retain the original PRs as provenance. Regenerate public HTML, JSON-LD, Find, sitemap and search audit with the existing build tools instead of choosing arbitrary generated files. Verify the full changed paths and all registered tests, including HTML5 and browser, before making any release decision. Then revisit Turn14 manifest and reapply strategic changes to the actual reconciled source. Main, prior draft refs, production, workflows, tracking and research records unchanged; no measured growth claimed.

Recommended Turn 16: reconcile audit and regression contracts and qualify the combined candidate; do not deploy until the actual full-build gates pass.

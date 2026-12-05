# Strategic growth sprint: Turn 17, partial deterministic regeneration and offline qualification

Date: December 4, 2026 (Pacific). Status: partial generated-output synchronization and focused offline tests; not a qualified full release.

## Preconditions and scope

Continued isolated integration branch strategic-integration-turn15-20261204 at 09db8705b52c86dec9cb9ad7d79209cdd9a140fe, using PR484 head 195c2a44f444bed90461bf6256fb552455e2d62c as its original base. Fresh local git ls-remote exited 128 because github.com could not be resolved. Python 3.13.5, Git 2.47.3 and Playwright were present; html5lib was absent. A complete checkout and full builder execution remained unavailable. Therefore performed a bounded exact-byte projection of the standalone book outputs and the identity JSON-LD serialization, plus local offline execution of selected audit tests using fingerprint-matched source excerpts. No attempt to substitute a partial fixture for the complete release gates.

## Regenerated outputs

Inspected the existing standalone builder, book registry and metadata contracts. The standalone builder copies each reviewed HTML source byte-for-byte to its public destination after registry validation. For six standalone pages, verified 14 structural/consistency assertions per page (84 total), covering canonical and OG URL, one heading and main landmark, unique IDs, one schema record, schema URL, WebPage and publisher identities, unchanged head/schema/retailer anchors, indexability and retained old IDs. Twelve further connector-side checks verified the four catalog Book identities, two AI-collection Book identities, four graph Book identities, exact catalog links, reciprocal and inbound links, retailer evidence limits, absent ICM retailer link and legacy ICM bookmarks. The secondary check's initial invocation stopped on an unavailable JavaScript URL constructor; rerun with the known canonical origin succeeded. Total 96/96 connector-side checks; these are not execution of the complete Python book registry or HTML5 parser.

The first proposed Git tree/commit was restricted to four existing output paths with their existing mode, reusing the exact reviewed source blobs. Checked that the diff had exactly four modifications, and fetched each candidate output by commit SHA to verify its blob before advancing only the isolated branch with a non-forced expected-head update.

| Output | Exact source/output blob |
| --- | --- |
| books/index.html | ee3e85c3b699da3adc5f4df3564fec32dd6fb432 |
| books/one-workflow-at-a-time/index.html | 693a4a1e236a6635dace11eba1aa9a821592b7ed |
| books/how-to-play-no-limit-texas-holdem/index.html | f064b40c0c0ba091ab37bec35f733c68d5fd73ba |
| books/ai-works-human-decides/index.html | e2f2e6f63ff1fb6d6ec21d496ca9c3346f2ce603 |
| books/the-definitive-guide-to-icm/index.html (unchanged) | 7519aa60c269183e6835cc5d9aab08224c2c4310 |
| books/ai/index.html (unchanged) | a6dbc4690cbf671ce150a15fb73586c82cec3191 |
| assets/nolan-kido-identity.jsonld | 7cd897e535fb183a81df634a47770eed5a09ba3a |

First integration commit 39c73b76224983f2a02565f84be9c89ad88ebdf4. For the identity graph, inspected build.py lines 631-633: parse the source, validate the Book identities and serialize with indent=2 and ensure_ascii=False plus final newline. The equivalent JSON serialization reproduced the previous public graph exactly and the new authored graph exactly. The only changed graph field is the journal version-of-record date, from the year 2012 to 2012-03-23, already reconciled in Turn 15. Retained seven entities, including four Book nodes. The second proposed commit changed only the identity output with its existing mode and exact reviewed source blob. Verified before non-forced branch update. Integration head 6619d78b155339c135688d5f42fd40821c1f6ca9. Final readback: all seven listed output blobs equal their reviewed expectations. This bounded regeneration is not a run of build_books.py or build.py. Both builders and complete registry validation must still run on a full checkout.

## Offline audit regression subset

Executed 19 of the 23 existing test methods in _tests/test_turn118_live_author_crawl.py against a temporary Python fixture reconstructed from exact selected core code and original test method bodies. No network requests, credentials or actual crawl. The fixture contains the route definitions, sitemap_inventory, PageParser, blocks_indexing, has_global_noindex, assess, robots_policy_issues, two shared metadata helpers, sitemap_contract.py, test helpers and actual robots.txt. The four tests of fetch/main transport and mocked orchestration were omitted. Only import/class scaffolding differs; selected method texts and their ordering match the pinned excerpts. The source and tests were compared before execution using length and FNV-1a 32-bit consistency fingerprints (not cryptographic integrity proof). The sitemap module and robots content also matched their extracted text.

| Excerpt | ASCII character length | FNV-1a |
| --- | ---: | --- |
| Route definitions | 1480 | a8cf94b7 |
| Sitemap inventory | 1038 | 0f395b4f |
| PageParser | 1565 | 9ed24b59 |
| Audit core logic | 6168 | eeef2852 |
| Shared metadata helpers | 289 | 058d236e |
| Sitemap module | 2370 | aa050099 |
| Test helpers | 570 | 99e7e5e4 |
| Selected test bodies | 15067 | 1f143905 |
| robots.txt | 67 | 2e7e2565 |

Python unittest result: Ran 19 tests in 0.004s; OK (19 passed, no skips or failures). Includes all 40 required route coverage, missing research/portfolio paths, malformed and noncanonical sitemap entries, normalized and conflicting crawler directives, global utility noindex, invalid bridges, connected and detached graph cases, missing homepage, and reviewed robots policy drift. No full repository test module, browser suite, generated-site link audit, live crawl or actual index inclusion check was executed. The existing 23-method module is retained without modification, and must execute in the full acceptance run. No tests were weakened or disabled.

## Progress and remaining gate

Compare against pinned PR484 reports 42 commits ahead, zero behind, 44 modified paths. Of the 60 original PR483 changed paths, 44 are represented in the integration diff (73.3 percent of path inventory, not a deployment readiness score). Sixteen original generated/public paths remain outside the diff: about/accounting-research/index.html, about/index.html, ai-in-real-life/index.html, bio/index.html, creative/index.html, find/index.html, index.html, notes/keep-the-judgment/index.html, poker/index.html, poker/poker-books-and-courses/index.html, poker/study/index.html, poker/tournament-equity/index.html, projects/index.html, sitemap.xml, technology/check-ai-answers/index.html, technology/index.html. Some may need no byte changes after rebuilding; additional generated files may change. Do not hand-edit the shared generated documents or the audit snapshot.

The next required release step is a complete local checkout at the new integration head and the repository's existing release rebuild/acceptance tooling with a new detached worktree and receipt outside the checkout. Ensure the existing HTML5 and browser dependencies are available. Use the existing _scripts/rebuild_release_candidate.py --expected-head 6619d78b155339c135688d5f42fd40821c1f6ca9 --worktree <new-path> --receipt <new-receipt-path> from the pinned checkout; this runs the actual standalone and shared builders and prepares the real search audit and full acceptance. Verify generated diffs, registered and historical tests, and HTML5/browser results. Keep historical and strategic draft work intact. Only consider release after the combined baseline passes, then reapply the strategic candidates to the reconciled source with Turn14 preflight.

Verified original PR483/484/485 heads and main unchanged before logging Turn17 to PR485. No production merge, publication, Actions/workflow, tracking, paid services or research findings changed. No traffic, ranking or conversion gain claimed. The integration branch remains unqualified.

# Strategic growth sprint: Turn 18, live structured-data audit parity

Date: December 4, 2026 (Pacific). Status: focused audit repair and full audit-module regression, committed to the isolated integration branch. The complete site is not qualified for release.

## Scope and blocker

Started from Turn 17 integration head 6619d78b155339c135688d5f42fd40821c1f6ca9. Fresh local Git ls-remote returned exit 128, Could not resolve host: github.com. Python 3.13.5 and Playwright were available, html5lib was absent. A complete site checkout/build was unavailable. Chose a bounded audit-qualification improvement rather than hand-editing shared generated output. No live crawl, actual indexing measurement or deployment was performed.

## Defect and correction

The live indexability audit previously used its own script collector and ordinary json.loads, whereas the local release metadata contract uses SchemaDocument and parse_schema_object. The live implementation silently accepted duplicate JSON members, non-finite numbers, unsupported root arrays, and some malformed script elements; it missed otherwise valid normalized media-type spellings. This is a validation inconsistency, not a claim that such errors were observed on the production site.

Reused the existing strict SchemaDocument parser in fetch(), separating ordinary HTTP/page metadata collection from structured-data validation. Removed the redundant internal JSON-LD collector in PageParser. Preserve response status, canonical, heading, crawl directives and link collection when schema parsing fails. A malformed script produces schema_errors; the existing assess() invalid-schema gate remains intact. Retained type, Person ID and date reporting for valid objects, and report recursive parse/traversal failure instead of propagating RecursionError. No sitemap route, robots policy, thresholds, fetch limits, graph rules, dependencies or workflow changed.

Extended the existing registered _tests/test_turn118_live_author_crawl.py with five methods: invalid JSON and root types, malformed script forms following a valid schema, valid normalized media-type and nested identity, missing/comment-only schema, and retained invalid-date checking. All original 23 methods remain unchanged.

## Exact-file offline verification

Reconstructed the complete audit module and complete original 23-method test module in a temporary directory, along with the actual two shared dependencies and robots.txt. Each original file matched the pinned Git blob exactly using git hash-object, not only an excerpt fingerprint:

| File | Original blob |
| --- | --- |
| _scripts/live_indexability_audit.py | b40813e14d35ab95f8d166bfe5ca17c7ab95f0ed |
| _tests/test_turn118_live_author_crawl.py | d256c4e0d7849ad98cb7f225ea1e2b7fb6db90a8 |
| _scripts/search_metadata_contract.py | f0af5b70aa430b3da45a92189a4e4a6a50dc3bcc |
| _scripts/sitemap_contract.py | 3135322d733e7c691b60866b0be271a9cde37385 |
| robots.txt | c395de6faaa2a45a9159070b8871608ef6c78e48 |

Ran python -m unittest discover -s _tests -p test_turn118_live_author_crawl.py -v from the fixture root. Original 23/23 passed, including all four HTTP transport/main orchestration tests previously omitted in Turn 17. Added the new tests before applying the fix: Ran 28 tests, FAILED (failures=11). The failures were eleven individual cases/subtests, not eleven separate methods: six malformed JSON cases, four malformed script forms and one valid normalized media-type case. After the repair, Ran 28 tests, OK (28 passed; no skips or expected failures). HTTP responses were mocked; no network crawl was executed. Test scope is this complete module and its exact dependencies, not the full repository.

## Committed files and release boundary

Atomically committed both changed files to the integration branch, preserving modes, with a non-forced expected-head update. Verified the proposed commit changed exactly these two paths and both committed blobs matched locally executed files:

| File | Tested and committed blob |
| --- | --- |
| _scripts/live_indexability_audit.py | 54efc95560a9c1544b8ae51e68f2c1f2fd0ba236 |
| _tests/test_turn118_live_author_crawl.py | c49a59c30fec7869da88faef347ea56f3815b279 |

Integration commit 487dc7a926c68dc1441e7d16fc8d20df1da58dac. Compare against PR484: 43 commits ahead, zero behind, 44 modified paths. Original 44 of 60 PR483 paths represented; 16 shared generated output paths remain outside the integration diff. No new generated HTML or assets in Turn 18. Original PR483, PR484 and main unchanged; PR485 remains draft and contains this checkpoint. No paid services, Actions, tracking, production content or research findings changed. Full deterministic generation, regenerated search snapshot, full tests, HTML5 and browser qualification and served-byte verification are still outstanding.

## Next release step

A working complete checkout at the exact new integration head is required for meaningful full-build progress. Run the existing isolated release rebuild from that checkout, after ensuring the project's existing HTML5/browser prerequisites:

```sh
python _scripts/rebuild_release_candidate.py --expected-head 487dc7a926c68dc1441e7d16fc8d20df1da58dac --worktree /path/to/new-review-worktree --receipt /path/to/new-release-receipt.jsonl
```

Use new paths outside the checkout, with existing parent directories. Review actual generated diffs and complete acceptance output. Do not treat this focused audit success as a release receipt. A network-capable owner checkout (or a complete authorized checkout provided to the working environment) would allow that step. Retain all earlier strategic source variants and do not deploy the integration branch until qualified.

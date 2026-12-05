# Strategic growth sprint: Turn 09, reader-first Books catalog

Date: December 4, 2026 (Pacific). Status: three staged catalog source variants and tested standalone layout preview, not deployed.

## Implementation

Use the existing [Turn 08 inventory](2026-12-04-strategic-turn08-book-inventory.json) without changing its edition-verification conclusions. Retain the canonical /books/ URL, first-party author pages, all existing reading material and exact native retail anchor attributes. The redesigned opening adds four keyboard-native jumps: Practical AI, Poker education, Free exercises, Edition evidence.

The comparison section now presents two visually distinct reader collections. Practical AI starts with AI Works, Human Decides (human review and responsibility), then One Workflow at a Time (small-business workflow evaluation). Poker education starts with How to Play No-Limit Texas Hold’em. The main variant does not introduce an unpublished ICM title; the PR 483 variant adds a shortcut to its existing ICM publication notice; the PR 484 variant adds a shortcut to its existing ICM book section. Both draft shortcuts describe author-reported Kindle publication, with no established retailer link or ASIN, and link to the existing free tournament equity workshop. The original full ICM material remains unchanged in each applicable variant.

The three original book articles are moved as exact byte sequences into two grouped card grids. Native retail links have clearer visual priority through scoped CSS; no duplicate purchase buttons or new analytics events. Each original exercise, evidence disclosure, source link, title, identifier, metadata block and script is retained. Do not present decorative graphics as official covers. The preview is intentionally text-led until exact edition covers have been approved.

## Staged files and verification

- [Scoped CSS](strategic-turn09-book-catalog.css), Git blob 22c59cfecddba1728ff4bec5d49a28965ffe6a21, SHA-256 1336d0675be20ca51b4859cbf0c2cd104c17badfd3bac55e656a8c1acb7884fb.
- [Main catalog candidate](strategic-turn09-books-main-candidate.html), original blob 7cca05ac07cf764c92fe117b6f305a3f03584e8a, staged blob 625f1b2f7377ef639605e6dba7ce82e17ad8fe2e.
- [PR 483 catalog candidate](strategic-turn09-books-pr483-candidate.html), original blob 407772dc5c19dbfeb5396da0478c5aa4efb74c87, staged blob 7b0c18f9d31b10ce6fcfb00e6bc38594218c4ce6.
- [PR 484 catalog candidate](strategic-turn09-books-pr484-candidate.html), original blob 2237d37755f3a5f598c708d2cbc3de2b4287a71c, staged blob ed9e044c4fdb2c94fc38b64b26b15f5b8a94926b.

| Variant | Existing DOM IDs | New DOM IDs | Original anchor occurrences | New anchor occurrences | Retail anchors |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 9 | 11 | 50 | 54 | 3 |
| PR 483 | 13 | 15 | 57 | 63 | 3 |
| PR 484 | 10 | 12 | 54 | 60 | 3 |

42 connector-side assertions passed (14 per variant). They cover exact original article preservation and uniqueness, ID preservation/uniqueness, original href multiplicity, exact Amazon anchor attributes and count, unchanged scripts and head except the stylesheet link, local fragment targets, ability to restore the exact original source by undoing the scoped changes, correct ICM release gating and early reader navigation. All four committed files read back byte-for-byte; the committed CSS Git blob matches the locally rendered stylesheet. Counts above describe anchor occurrences, not distinct destinations.

A separate downloadable HTML preview demonstrates the four-title PR 484 layout with the same stylesheet, original three card text records and shortened surrounding content. The ICM detail links to the pinned draft source on GitHub, not an unqualified live author page. Chromium via Playwright, using set_content and page JavaScript disabled, passed at 320, 390, 768 and 1280 CSS px: two groups, three native Amazon links, one ICM shortcut, four local jumps activated successfully, one H1, unique IDs, resolvable local anchors, 44px-or-larger category/title/retail actions, working keyboard skip link, no horizontal overflow at default or 125% root text size, no page errors or automatic external requests. The first browser attempt timed out; a bounded rerun completed all four widths. Desktop screenshot inspected. The preview test does not establish full site rendering, accessibility compliance, retail availability, click-event ingestion, sales or conversion lift.

## Release integration and limitations

Pinned main b7a354a752da816b11ebf5771b25cd3417ca0f76; PR 483 e319934e4def688120695ad5f659898822078490; PR 484 195c2a44f444bed90461bf6256fb552455e2d62c. Both existing release candidates remained draft and unmerged. Fresh local Git preflight failed DNS (exit 128). Do not use the report candidates as independent publishable pages. Select a reconciled base first; if source blobs changed, reapply the group and jump transformations while preserving all subsequent work. Copy the staged stylesheet to assets/strategic-book-catalog.css, using the exact versioned link already included in the candidate. Integrate the corresponding full catalog source into _source/books/index.html and use the existing book build pipeline to generate the public copy. Reconcile Turn 04 navigation and breadcrumbs without changing established canonicals. Run actual source/output parity, book entity and tracked-link contract tests, search audit regeneration, deterministic build, full regression and browser checks, and deployed-byte verification. No GitHub Actions or new paid service. No production source, generated page, retailer event, existing asset, metadata, canonical, sitemap or main branch changed in this turn.

Exact approved cover files and independently verified edition facts are still missing. No retailer verification was attempted anew in this layout turn; prior Turn 08 limitations remain. Measure actual catalog engagement and outbound link events only with the existing privacy-respecting measurement plan.

Next: Turn 10, improve the individual book landing pages, retaining existing author bylines, exact edition evidence, native retailer links and relevant free exercises.

# Strategic growth sprint: Turn 10, individual book landing pages

Date: December 4, 2026 (Pacific). Status: complete staged source variants and a targeted browser preview, not integrated or deployed.

## Implementation

Use the [Turn 08 inventory](2026-12-04-strategic-turn08-book-inventory.json) and [Turn 09 catalog](2026-12-04-strategic-turn09-book-catalog-redesign.md) without changing their edition evidence or retail links. Give each opening a consistent reader-first presentation: exact title and existing description, author link, concise best-fit statement, existing retailer or free-study primary action, and visible native links to the original companion exercises and edition information. Scope the shared CSS to the new hero class. No invented covers, unsupported formats or retail metadata, added tracker or purchase buttons.

- One Workflow at a Time: small-business and independent-creator audience; whole-task evaluation, free example and tools. Adds an author byline only where absent.
- How to Play No-Limit Texas Hold’em: new and returning players; retain existing beginner learning outcomes and free example, add a clear study-sequence route. Preserve the author-described 2027 edition label without promoting it to retailer verification.
- AI Works, Human Decides: readers deciding whether an AI output is ready to use, needs revision or should be rejected; native routes to the six checks and free decision exercise. Retain existing author byline and exact untracked hero retailer link.
- The Definitive Guide to ICM: draft-only author page in PR 484; prerequisite knowledge, payout effects, original worked example and workshop. Retain author-reported Kindle publication and the missing exact retailer URL/ASIN disclosure; no purchase link added.

All original lower sections, examples, bookmarks, anchor occurrences, retail attributes, scripts and head metadata remain intact, with additions limited to the opening and a stylesheet link. Do not duplicate existing book pages or change Book IDs, Person ID, canonicals or source dates at this stage.

## Reproducible source matrix

[Variant matrix](turn10-book-landings/variant-matrix.json) identifies ten applicable book/base combinations across main, PR 483 and PR 484. Eight distinct complete candidate files avoid duplication where original blobs coincide. [Shared stylesheet](turn10-book-landings/strategic-book-landing.css) uses version bdb97a0654fa; SHA-256 bdb97a0654fad43ff9a420c1afdb82467104e74fa86e0e3034852c8d5a746f89, Git blob 8ff7aaa1f1b109735b0356ce7bfe2920401dbabb.

| Candidate file (under turn10-book-landings/) | Git blob |
| --- | --- |
| one-workflow-at-a-time-main-candidate.html | d8bc1758f9504e18aa0b4c2e201e674bce3b94ae |
| how-to-play-no-limit-texas-holdem-main-candidate.html | 79f464f04e950be8d083339e50fcebda71cbb636 |
| ai-works-human-decides-main-candidate.html | 0ec26c5d3e7adcd6316541794b9f7ca522033ccb |
| one-workflow-at-a-time-pr483-candidate.html | f0295383a2c7600f3e5c5abe76465fbb2068b018 |
| how-to-play-no-limit-texas-holdem-pr483-candidate.html | 60fac9012b2fbec440e4ca69ba6ba0addadcf18f |
| ai-works-human-decides-pr483-candidate.html | bf8fcc27b65d5037180e7b901c1eb4f754a5d2d9 |
| ai-works-human-decides-pr484-candidate.html | d13cbffd45243fa1fbe8da78b47370d8306e76e5 |
| the-definitive-guide-to-icm-pr484-candidate.html | 8e32fe561e6124a40aaf0ff6c845e6430b1ec85c |

## Verification receipt

150 structural assertions passed across the ten combinations (15 each), including reversibility, exact preservation of old IDs, links and complete retailer anchors, retailer count, script and head preservation, existing destination IDs, author link, single hero H1 and no new image. Independently read back all eight distinct committed candidates and reverted their additions to confirm exact original source equality. CSS Git blob matches locally tested CSS. The four copied hero excerpts used for the standalone preview match their committed counterparts by lengths and FNV-1a fingerprints (workflow 309e414e, Hold'em a25e9451, judgment fce5d8e3, ICM 665a39d6). These fingerprints are consistency checks, not cryptographic authentication.

The downloadable preview collects the four heroes on one HTML page; heading levels and root-relative links are adjusted for the combined review and companion destination text is abbreviated. The ICM detail destination points to the pinned GitHub draft, not an unverified live page. The first browser run timed out. A bounded rerun using system Chromium via Playwright set_content with JavaScript disabled completed all four widths (320, 390, 768, 1280 CSS pixels): four heroes and fit statements, three retailer links, no ICM retailer link, four linked bylines, one document H1, unique IDs, 18 resolvable local link occurrences, tested action heights at least 44px, no horizontal overflow at default and 125% root text. At desktop width the keyboard skip link and one native companion jump per title (four) passed. No automatic HTTP requests or page errors were observed in the completed run. No external retail links were activated. These are isolated component tests, not a full production page render or accessibility compliance audit.

## Release limitations

Pinned main b7a354a752da816b11ebf5771b25cd3417ca0f76; PR 483 e319934e4def688120695ad5f659898822078490; PR 484 195c2a44f444bed90461bf6256fb552455e2d62c. Both competing releases remain open drafts. Fresh local git ls-remote failed DNS resolution (exit 128); html5lib unavailable. No full checkout, deterministic build, full-source HTML5 parsing, full site browser testing, search audit regeneration or deployed-byte verification performed.

Choose a reconciled release base; compare source hashes and retain any newer edits before applying the corresponding variant. Copy the stylesheet into assets/strategic-book-landing.css and use the existing standalone book builder and established source/output, Book identity and retail-anchor checks. Review compatibility with actual shared CSS and sticky navigation at small widths. Keep ICM gated until its release is qualified and serving. Apply the true revision metadata only when integrating. Do not restore Actions or add a new paid service. No production sources, existing assets, metadata, analytics, sitemap or main branch changed. No independently verified retailer listing or cover added, and no measured conversion gain claimed.

Next: Turn 11, strengthen the AI research and financial-analysis hub by evaluating the existing AFRI candidate and its documented evidence before staging any additional research navigation.

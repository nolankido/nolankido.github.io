# Strategic growth sprint: Turn 03, evidence-backed brand positioning

Date: 2026-12-03 (Pacific). Status: review-ready messaging, not deployed. Use the [brand copy specification](2026-12-03-strategic-turn03-brand-copy.json) as the implementation input for Turns 04–06. Keep the [Turn 02 route inventory](2026-12-03-strategic-turn02-content-inventory.csv) as the release boundary.

## Decision

Retain Nolan Kido and the exact established tagline **AI Works, Human Decides**. Proposed supporting descriptor: **Practical AI, financial analysis and human judgment.** Prioritize the intersection of AI and finance as an editorial direction, not as a new credential or claim of independently validated AI research. Distinguish the author's actual coauthored accounting scholarship from the first-party AI cases and provisional AFRI report.

Four reader pathways: (1) AI and finance, (2) practical AI, (3) books and education, (4) decisions under uncertainty. Keep Living Well and creative work accessible as personal interests rather than making them the primary professional introduction. No new logo or author image; use a genuine owner-approved portrait in a later turn.

The copy specification supplies a proposed homepage introduction, short/long biographies, homepage title and description, primary/secondary actions, seven page introductions and evidence/claim limits. It is not an override file consumed by the site builder. Integrate only after review.

## Source evidence and release boundaries

The existing _source/site.json is byte-identical (blob 9a0347cdaeb4525c963a2bc5a277f0acb999d680) in pinned main b7a354a7, PR 483 e319934e and PR 484 195c2a44. It is the existing single source for intro, short bio and long bio. The current home template appends a software/poker sentence after intro; check for repetition. The shared short bio also feeds generated Home/About Person data, downloadable bios and profile kit. The fuller separate Person graph retains independently supported historical details. Do not add a job title or rewrite sameAs links.

[Accounting research](https://nolankido.com/about/accounting-research/): linked DOI and MIT manuscript identify the 2012 Journal of Accounting Research publication. [Practical AI projects](https://nolankido.com/ai-in-real-life/): bounded evidence and documented cases. [Books](https://nolankido.com/books/): author descriptions and edition evidence, not independent reviews. [Poker player record](https://nolankido.com/poker/nolan-kido/): selected results and first-person NolanPoker videos, not net profitability.

PR 483 already proposes a revised homepage description with the tagline, books and accounting evidence. PR 484 already adds the research hub, AFRI series and working Costco study, plus four-book catalog and AI collection changes. Both remain drafts and touch identity pages; do not duplicate or silently overwrite that work. The AFRI-001 report's reference arithmetic is distinct from the transcribed AI response observations; the original response archive is not published with the working report, observations were not independently rescored and the study is not peer reviewed. Do not publish draft-only canonical links until verified serving.

## Implementation checklist after release reconciliation

1. Review actual candidate patches and select one reconciled release base. Compare the proposed intro, biographies and search description with the existing copy. Edit the three shared copy fields in _source/site.json without changing its key set. Preserve the exact Person ID and tagline.
2. Align Home/About/Bio and the downloadable bio texts, primary schema description, separate full Person graph, social metadata and applicable profile links. Preserve original research and publication dates; revise only truthful changed content dates. Do not alter independently supported facts to force literal equality across different-scope descriptions.
3. Implement the navigation hierarchy in Turn 04; use main-safe routes until qualified research pages are live. Primary CTA is Explore my AI projects now; switch to Explore my AI research only after the research hub qualifies and serves.
4. Turn 05 can use the prototype's hierarchy, not necessarily its visual design. Preserve existing canonical URLs, evidence links and skip/navigation behavior. Test readers' ability to identify the author, locate research, find a book and start Poker Foundations.
5. Use the existing local release checks, full deterministic build, actual search-audit regeneration, browser checks and public byte verification. No Actions, new tracking or paid services. Measure audience response separately.

## Verification

- 28 route membership assertions passed against the pinned sitemap sets (23 main references, five candidate references, including repeated references to the same routes). Main and candidate routes remain distinct. Proposed home description 139 characters; proposed short bio 213 characters. These are editorial choices, not search engine thresholds or ranking guarantees.
- A separate downloadable HTML brand preview was generated for owner review. System Chromium via Playwright successfully exercised both release-state controls and reset behavior at 320, 390 and 1280 px with no horizontal overflow, page errors or automatic network requests. Draft-state links point to pinned GitHub source files, not unverified public research URLs. This validates the standalone preview only, not the site, actual external links, accessibility compliance or audience comprehension.
- Fresh Git preflight failed DNS resolution; no complete local checkout, deterministic website build, full suite, search snapshot update or deployment. No source, generated HTML, existing schema, tracking or site settings edited. No claim of improved rankings or engagement. Next: Turn 04, proposed navigation and reader hierarchy, using the pinned inventory and the brand specification.

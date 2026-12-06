# Strategic growth sprint: Turn 05, homepage redesign

Date: December 4, 2026 (Pacific). Status: staged source candidates and tested standalone preview; not integrated into production.

## Design and implementation

Retain the existing brand and the Turn 03 proposed introduction. Give the first screen a clear identity, two primary actions, and visible links to published accounting research and the About page. Introduce four reader pathways (AI and finance, practical AI, books and education, decisions under uncertainty), a free-tool route, and a direct follow-writing link. The current-site primary action is Explore my AI projects; the research-qualified alternative is Explore my AI research.

The shared [front fragment](strategic-turn05-home-front.html) and [scoped CSS](strategic-turn05-home-front.css) implement the redesigned opening. The source preserves the existing ${intro} template field. The standalone preview substitutes the proposed Turn 03 introduction; the actual shared site.json has not changed. The prototype uses typography and existing content instead of inventing an author photograph or book covers.

Three complete staged source variants:
- [Current main candidate](strategic-turn05-home-main-candidate.html), based on main source blob 1e7d3287616117fd1ed3a628526e1f991309c66a.
- [PR 483 candidate](strategic-turn05-home-pr483-candidate.html), based on source blob 00340c5d49d680c750956ab12df1f62894cb1d1a.
- [PR 484 candidate](strategic-turn05-home-pr484-candidate.html), based on source blob b1511ef8d0f88cfb1c9051010e43916e788c1f1c. This variant links to the pending research hub and AFRI only after that release is qualified and serving.

In each variant, the redesigned opening replaces the old hero. The original seven remaining sections are retained verbatim, reordered as evidence, books, useful tools, AI case records, projects, personal interests, connection. Every existing ID and distinct href is preserved. No invented research results, retailer facts, traffic results or additional credentials. No new tracking, external assets, dependency or JavaScript.

## Verification

| Source | Original IDs | Candidate IDs | Original distinct hrefs | Candidate distinct hrefs | Unchanged original sections |
| --- | ---: | ---: | ---: | ---: | ---: |
| Main | 23 | 24 | 54 | 56 | 7 |
| PR 483 | 23 | 24 | 55 | 57 | 7 |
| PR 484 | 23 | 24 | 62 | 64 | 7 |

All 21 committed-candidate readback assertions passed (seven per variant: ID and href preservation, ID uniqueness, unchanged seven sections, one H1, no unresolved variant placeholders, one intro template token). Newly introduced internal routes checked against their respective pinned sitemap sets; original link presence does not establish target availability. Front fragment and stylesheet Git blob hashes match the locally rendered files (c18d773666bfe73c7a5fffe6e0266e05bcfa81fe and 947b131a003414ad14b899ca1b2ca2084d2464aa). Candidate blobs: main 0570c9cdda3c437225cccd55c14ad27e7cab10c6, PR 483 5defb2954f33e0e6546d05ff567b220dac90b962, PR 484 9e61ae235a546666e9a0b5ca2a2aa8e5da3c2337.

Separate standalone HTML preview passed targeted Chromium checks at 320, 390, 768 and 1280 px with JavaScript disabled: no horizontal overflow, primary and pathway targets at least 44 px tall, skip-link keyboard focus/activation, four pathways, no external requests or page errors. Local file navigation was blocked by the browser environment, so the exact HTML was loaded using set_content. The preview uses abbreviated lower sections, not the complete staged source, and visualizes proposed navigation. It is not a full-site CSS integration test, real-user test, external link audit or accessibility certification.

## Integration and remaining gates

Both PR 483 and PR 484 were still unmerged at inspection. Local Git preflight failed with Could not resolve host: github.com (exit 128). The drafts overlap homepage and site metadata. Select a reconciled release base before using any staged source; if it differs from the pinned source blob, manually reapply the opening and ordering while preserving later substantive changes. Keep the Turn 03 shared copy and Turn 04 navigation changes coordinated. Move scoped CSS into assets through the existing build with versioned inclusion; review current site-core and home-specific CSS, exact legacy classes and existing homepage tests. Preserve canonical paths and original evidence, verify actual rendered home at mobile and desktop, test the old bookmarks and new CTA journeys, regenerate the search audit through the official local tool, run full regression/build checks, and verify the served production bytes. Research-qualified routes may be released only after the relevant pages are qualified and verified serving. Use the main-safe variant otherwise. No changes to production source, sitemap, metadata, main ref, or trackers in this turn.

Next: Turn 06, strengthen the About page and verifiable author credibility, without duplicating the existing author discovery release.

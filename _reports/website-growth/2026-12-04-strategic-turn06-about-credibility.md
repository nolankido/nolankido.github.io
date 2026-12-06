# Strategic growth sprint: Turn 06, About page and author credibility

Date: December 4, 2026 (Pacific). Status: staged source candidates and tested standalone preview, not deployed.

## Objective and changes

Move evidence-based author discovery closer to the first screen without inventing credentials or discarding substantive content. Preserve the current introduction and exact brand phrase AI Works, Human Decides. Insert a four-card author evidence overview immediately after that introduction, with distinct labels for scholarly records, first-party projects, author catalog and event records/personal accounts. The introductory sentence identifies business operations as the author's perspective, not an independently verified current title. Provide direct routes to the scholarly publication, source-linked explanation, applied AI cases, books, poker profile, course, reusable biography, fact guide and contact.

Move the existing eight-link About section navigation earlier, ahead of the lengthy identity/evidence sections. Retain its exact markup and all original prose, references, evidence qualifications, headings and identifiers. No new credentials, dates of employment, affiliations, bestseller claims, publication editions or claims about business outcomes. No portrait until authentic owner-approved media is available. No new AI research destination in the shared panel; the PR 484 variant retains the existing candidate-only research references in its original body.

## Bibliographic recheck

On December 4, checked the [publisher citation](https://onlinelibrary.wiley.com/doi/abs/10.1111/j.1475-679X.2012.00447.x) and [MIT manuscript record](https://dspace.mit.edu/entities/publication/9e5c8e82-34b0-4931-a8cc-6ea0ae938829). Both identify Nolan Kido, Reining Petacchi and Joseph Weber as coauthors of The Influence of Elections on the Accounting Choices of Governmental Entities, Journal of Accounting Research, 50(2), 443–476 (2012), DOI 10.1111/j.1475-679X.2012.00447.x. The new overview uses the year only, without conflating different manuscript/version/issue publication dates. This supports authorship of accounting scholarship, not a peer-reviewed AI result, current faculty role or separately verified full resume. Business background, author descriptions and project evidence are kept distinct from scholarly verification.

## Implemented files

- [Reusable evidence overview](strategic-turn06-about-overview.html) and [scoped CSS](strategic-turn06-about-overview.css).
- [Main source candidate](strategic-turn06-about-main-candidate.html), original About blob 38ba04744462370df5ee28e6af6c976a37d6dd1a.
- [PR 483 source candidate](strategic-turn06-about-pr483-candidate.html), original blob ecf3768c2568917df0f6804d42db9cd597be4083.
- [PR 484 source candidate](strategic-turn06-about-pr484-candidate.html), original blob dbfd35418190cb974420060556ed2751e340bee3.

## Verification

| Base | Existing IDs retained | Candidate IDs | Distinct original hrefs | Candidate hrefs |
| --- | ---: | ---: | ---: | ---: |
| Main b7a354a7 | 10/10 | 11 | 63 | 64 |
| PR 483 e319934e | 10/10 | 11 | 65 | 66 |
| PR 484 195c2a44 | 10/10 | 11 | 69 | 70 |

36 connector-side assertions passed (12 per variant), covering exact original content restoration when the panel and relocated navigation are removed, existing IDs and href preservation, uniqueness, panel route membership, Bio fact-guide anchor presence, early jump-nav placement, one original jump nav, four cards, valid local fragment targets, no candidate-only research link in the common panel and evidence panel placement. The only new distinct href in each variant is /ai-in-real-life/. All five committed files were read back and matched the intended content byte-for-byte. The overview and CSS Git blob hashes match locally tested source: a36cb4a943f9323ba7808660a3e4494b1c986447 and 32ad35ca366e49ed221373767600119bcf5cd109. Full staged candidate blobs: d1c5866d7d68f46e86d3158e54eb78280e0f94e1, 5447b396276b121fc5ac5b9412ab7112e482e0e4, 4ed1f6e7a5e8977a7fdde0410f56fefcad1d3f11.

A separately delivered current-site HTML preview passed four Chromium/Playwright checks at 320, 390, 768 and 1280 pixels with page JavaScript disabled. Checks included no horizontal overflow, four evidence cards, one H1, unique local IDs and resolvable local anchors, card and follow links at least 44 CSS px tall, skip link keyboard focus and activation, no page errors or automatic network requests. Preview was rendered via set_content, uses the exact panel/CSS and abbreviates the remaining detailed body. Desktop capture inspected. These are standalone component checks, not a full-page accessibility or user-comprehension study. External link targets other than the bibliographic records were not independently browsed in this turn.

## Integration

Both overlapping release PRs 483 and 484 remain draft and unmerged. Local git ls-remote failed DNS resolution (exit 128). Choose a reconciled release base, compare the actual About source blob and reapply the additive changes if the base has moved. Integrate scoped CSS through the existing page-specific asset pipeline; review interactions with current About and shared styles. Retain source-backed biography/schema alignment from Turn 03 and truthful page revisions. Run the full deterministic builder, search audit regeneration, existing tests, accessibility and browser checks, including early navigation at enlarged text and actual sticky header offsets. Then qualify deployment and check production bytes. No source files consumed by the production build, structured metadata, canonical routes, existing analytics or main branch changed; no new tracking or external dependencies. No measured SEO/GEO or audience lift claimed.

Next: Turn 07, authentic photography and visual identity. Inventory only images already present in the repository and rights-approved owner assets, establish image placement/alt-text/optimization requirements, and avoid fabricated author portraits or book covers.

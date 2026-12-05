# Strategic growth sprint: Turn 11, AFRI research discovery

Date: December 4, 2026 (Pacific). Status: two staged source candidates and a tested standalone preview; not deployed.

## Scope and decisions

Reviewed the existing AI research hub, AFRI series, working report AFRI-001 v0.1, study register, financial reference JSON, proposed benchmark protocol, and citation/reproduction guide at PR 484 head 195c2a44f444bed90461bf6256fb552455e2d62c. The existing research program already separates Division A controlled analysis, Division B independent research, and Division C modeling. The register records one Division A working report; Divisions B and C have no reported comparative findings. No new research results or studies were created.

Preserve the three existing research canonicals, original research prose and source claims. Add a compact featured AFRI entry to the research hub immediately after its existing jumps and before the evidence matrix. Add a four-card evidence navigator after the series introduction and existing jumps. Visitors can read the working report, inspect the eleven reference calculations, find the reproduction guide/JSON/checker, or review the response-evidence limitations. Preserve the distinction between arithmetic that can be reproduced and provisional transcribed AI-response observations. The report has not been independently rescored or peer reviewed; the original response archive is absent from the package. AFRI is a research series, not a market index, investment product or product leaderboard.

## Staged implementation

| File in turn11-afri-entry/ | Git blob |
| --- | --- |
| research-feature.html | e92c40250639aa8896b123a7447a8d29042155bd |
| series-navigator.html | 7ad4bec979381fbc6c3f769f2e41b34e88cf781a |
| strategic-afri-entry.css | eaab376c02853a2283a416f394dd79a8add1a838 |
| ai-research-pr484-candidate.html | e9ffba8ba465215ceae54e4359a563676e20f329 |
| afri-series-pr484-candidate.html | 7ed86933681d934d86293f15aefab7cd3072b174 |

The two full staged source fragments are based on _source/technology/ai-research.html (04dfe136563fff6283dd61dd3d589754a3cef5d9) and _source/technology/afri-series.html (dc42ff34251572d53f90ae1e7bc056cf9ae73f64). The two insertions add one ID each and ten anchor occurrences in total, preserve every original ID and link occurrence, and are reversible to the exact original source bytes. The new scoped stylesheet is an integration asset, not yet referenced by the production builder. CSS SHA-256: 4627421fa3bb2d1974c8aff8b22a9a63d0f490c1f88bcd7ead48c7446f00de1a.

## Verification

45 connector-side checks passed, including register identity/version/status, three divisions, reference calculation count, original source reversibility, retained and unique IDs, existing links, target source/fragment presence, pinned sitemap membership, absence of new scripts/iframes/images, and exact committed readback. The three local component/CSS Git blob hashes match the committed files. The underlying checker, source disclosures and raw AI responses were not independently re-executed, retrieved or adjudicated in this layout turn.

Separate standalone HTML preview uses the exact component/CSS inputs with links adapted for offline review: the series jump opens the preview section and draft report links open the pinned GitHub source rather than an unreleased public URL; download links point to the corresponding pinned source files. The standards and roadmap sections are abbreviated review summaries, not full original page content. Browser tests with system Chromium and page JavaScript disabled passed at 320, 390, 768 and 1280 CSS pixels at default and 125% root text size. Both panels, four evidence cards, all ten actions at least 44 CSS pixels tall, unique IDs, resolvable local targets, no horizontal overflow, keyboard skip link and three native local jumps passed; zero automatic network requests or page errors observed. External links were not activated. This is an isolated preview, not full-site integration, an accessibility compliance audit, or independent financial research validation.

## Release integration and next turn

The existing research release remains in draft PR 484; PR 483 also remains draft. Main and PR 483 do not contain the AFRI research canonicals, so do not introduce dangling research links into either. Fresh local git ls-remote failed with GitHub DNS resolution error; html5lib unavailable. The staged candidates are only for PR 484's research-bearing base. Reconcile existing releases, check the current source blob hashes, apply insertions while retaining any newer research changes, include the scoped CSS in the existing versioned asset pipeline on the two pages, and run the existing deterministic build, metadata, search audit, HTML and browser checks. Keep all report versions, numerical data, register and source provenance unchanged unless a separate evidence-based research revision requires a correction. Verify the served destinations and bytes before publishing the new pathways. No production source, main branch, research records, sitemap, metadata, tracking, Actions or paid service changed. No measured search or engagement increase claimed.

Next: Turn 12, review and strengthen research methodology and reproducibility, focusing on prospective evaluation controls and evidence needed for an independently reviewable future AFRI study. Do not create another study report until its data and methods are documented.

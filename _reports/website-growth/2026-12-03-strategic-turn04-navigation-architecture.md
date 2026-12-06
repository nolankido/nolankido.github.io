# Strategic growth sprint: Turn 04, information architecture and navigation

Date: December 3, 2026 (Pacific). Status: executable reference and review preview, not integrated or deployed. See [Turn 03 positioning](2026-12-03-strategic-turn03-brand-positioning.md), [content inventory](2026-12-03-strategic-turn02-content-inventory.csv), and [navigation reference](strategic-turn04-navigation-reference.py).

## Decisions and reader pathways

Keep six primary choices, in this order: Research, Practical AI, Books, Poker, Living Well, About. Move Contact to utility navigation, retain Search, Writing and Start here there, and retain Creative Work in the footer. Retain all current footer destinations; add Research and Books. Preserve the site brand home link and skip link in the existing layout. Keep Poker and Living Well subsection navigation exactly as it is. Do not change canonical routes, delete content, alter the sitemap or install a tracking system.

Research must initially link to /about/accounting-research/, the existing published accounting research record. The AI research hub /technology/ai-research/ exists in draft PR 484 but is absent from the main sitemap. Switch the navigation target only after release qualification, merge and live verification. The accounting research record remains directly accessible from the research hub and its existing links. Draft-mode preview links point to the pinned candidate HTML on GitHub, not an unverified production URL. The explicit research_verified flag is a caller-supplied release decision, not an automated live check.

Give Books its own current section; all /books/ descendants map to Books, not Creative Work. Research owns the accounting research page and the AI research subtree; Practical AI owns the remaining Technology routes and /ai-in-real-life/. About includes /bio/. Home, utilities and Creative Work can have no selected primary item. Use aria-current=page for an exact match and location for a section match. Utility links have their own current state. Do not add role=menu to ordinary website navigation.

| Reader task | Existing destination |
| --- | --- |
| Verify published scholarship | /about/accounting-research/ |
| Explore applied AI projects | /technology/ and /ai-in-real-life/ |
| Find a book | /books/ |
| Start learning poker | /poker/ then its existing Free course link |
| Read everyday-life writing | /living-well/ |
| Identify the author | /about/ and /bio/ |
| Search across the site | /find/ |
| Follow updates | /follow/ |
| Find creative projects | /creative/ from footer |
| Explore AI finance studies (after release) | /technology/ai-research/ and AFRI from the hub |

## Executable deliverable

The standard-library Python reference renders native primary, utility and footer navigation, checks supplied route inventories, and generates a standalone browser preview. Run:

```sh
python _reports/website-growth/strategic-turn04-navigation-reference.py --preview navigation-preview.html
```

The reference is intentionally not imported by the website build. Its CSS uses scoped classes, visible keyboard focus and a responsive grid, with six columns on wide displays, three at intermediate widths and two at 360 px and below. All links work without JavaScript; no tracker or automatic request is added. The preview is a review artifact, not a pixel-exact simulation of the actual site or a test of the existing subsection menu.

## Integration requirements

1. Reconcile PRs 483 and 484 before any shared build edits. The current shared layout uses primary_nav and section_nav slots; the existing footer and utility nav are authored in _source/layout.html. Inspect all specialized generators and standalone pages that create or reuse the shell. Convert shared nav generation to one authoritative model, not duplicate strings.
2. Use the current production route set and default accounting research target until the research hub serves. Confirm the post-release target manually; the reference route checker alone does not prove serving.
3. Retain the existing home brand, skip link, subsections, breadcrumbs, utility search behavior, footer legal links, and site-wide semantics. Replace old nth-child and last-child nav styling only for the affected navigation; verify actual full-header height and wrap at mobile sizes and enlarged text.
4. Regenerate all pages through the existing deterministic builder and specialized build pipeline. Run the actual search audit regeneration, complete regression suite, browser validation, internal link checks and post-deployment byte verification. Do not hand-edit generated outputs, enable Actions, or override release gates. Confirm the site-wide no-JS, keyboard and mobile journeys, not just the isolated preview.
5. Measure navigation success through a later real reader test: from home, ask users to locate accounting research, a book, an AI tool, and the free poker course. Record completion, first-click destination, elapsed time and wrong turns; compare baseline against redesigned site. Do not present proposed hierarchy as demonstrated user preference.

## Verification receipt

- Compared pinned main b7a354a752da816b11ebf5771b25cd3417ca0f76 and PR 484 head 195c2a44f444bed90461bf6256fb552455e2d62c. All 14 main sitemap route targets and all 15 candidate sitemap route targets exist in their respective pinned inventories. Separately checked the intentionally non-sitemap Find page canonical in main. The candidate research route is absent from main.
- Local renderer: 30 active-section and release-state cases passed; synthetic missing-research and missing-Find cases rejected. Preview candidate target points to the pinned GitHub source, not the live research URL.
- Local Chromium via Playwright, JavaScript disabled: at 320, 390, 768 and 1280 pixels, all 18 primary anchors visible across three samples, active states consistent, no horizontal overflow, primary target heights at least 44 CSS pixels, skip link keyboard focus and activation passed, no automatic network requests or page errors. This is a targeted standalone test, not an accessibility audit.
- Committed renderer read-back blob 0ca569de333130d6e8cca0cdeb0e27960d72220e matches the locally tested Git blob. Downloadable preview SHA-1 2e8228e240529298893eee2ca1375cf6456e7944.
- Fresh git ls-remote failed DNS resolution, so full checkout/build, live deployment, and production validation were not performed. No existing production source, HTML, metadata, canonicals, scripts or analytics changed. Both candidate PRs remain draft.

Next: Turn 05, homepage redesign using the evidence-backed brand hierarchy and the tested navigation reference. Reuse existing draft research and book assets rather than inventing replacements.

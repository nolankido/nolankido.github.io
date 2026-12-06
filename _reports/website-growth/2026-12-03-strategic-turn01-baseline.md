# Strategic growth sprint: Turn 01, measurement baseline

Date: 2026-12-03 (Pacific time). Scope: public structural observations and a reusable owner-private measurement plan. This is not an authenticated analytics report, a release receipt, or a new visitor-facing page. No new tracking, service, paid API, scheduled workflow, or GitHub Actions.

## Evidence ledger

| Observation | Value | Evidence / boundary |
| --- | ---: | --- |
| Unique sitemap URLs | 231 | main sitemap blob 8b574901426b33e507fe102a0377ed3185fcb99e; counted loc elements, unique count equals total |
| Poker URLs | 111 | First path segment poker |
| Living Well URLs | 76 | First path segment living-well |
| Technology URLs | 19 | First path segment technology |
| Books URLs | 4 | First path segment books, including catalog |
| Other URLs | 21 | Remaining first path segments, including root |
| Homepage anchors / distinct literal hrefs | 88 / 60 | main index.html; includes navigation, fragments, external and repeated destinations |
| Technology hub anchors / distinct literal hrefs | 188 / 125 | main technology/index.html |
| Poker hub anchors / distinct literal hrefs | 203 / 141 | main poker/index.html |
| Beginner course anchors / distinct literal hrefs | 175 / 104 | main poker/free-poker-learning-path/index.html |
| Public catalog titles | 3 | Public /books/ retrieved Dec 3; author-supplied links, not independently verified edition metadata |
| Committed static search audit sitemap count | 230 | _reports/search-audit.json blob 18468ac4b42a3c3c50971f02628f60ab9f942895; discrepancy with actual main sitemap, not a new indexing diagnosis |

Public retrieval of the homepage, Technology, Poker and Books pages confirmed that their reader-facing content is accessible through a web retrieval service. Direct production byte equality, status headers, full sitemap crawl, rendering and field performance were not checked. The public retrieval service could not read robots.txt or sitemap.xml; repository evidence is not live verification. Counts describe content inventory, not quality, readership, indexation or ranking. Anchors are literal occurrences, not independently validated link targets.

Reproduce the sitemap count in a complete checkout with a standard-library command:

```powershell
python -c "import xml.etree.ElementTree as E; from collections import Counter; from urllib.parse import urlsplit; u=[e.text for e in E.parse('sitemap.xml').getroot().iter('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')]; print(len(u),len(set(u)),Counter(urlsplit(x).path.strip('/').split('/')[0] or '(home)' for x in u))"
```

This counts inventory only. Regenerate the static search snapshot with the established command only after a complete local checkout and successful build; do not edit the JSON counts manually. Direct git ls-remote in this session failed DNS resolution before checkout.

## Reuse, do not duplicate

- [Existing measurement protocol](../visibility-sprint/seo-geo-measurement-v1.md), including monthly review on day 5, four distinct primary visibility series, fixed assistant panel, and strict Google AI zero rules.
- [Analytics policy and event definitions](../../ANALYTICS.md): Umami Cloud pageview instrumentation, three named book-link events, privacy flags, unverified ingestion, and limits of attribution.
- [Private local scorecard](../../downloads/visibility-private-scorecard.py), [GSC local audit](../../downloads/gsc-monthly-local-audit.py), [GSC month comparator](../../downloads/gsc-period-compare.py), [25-question frozen panel](../../downloads/ai-answer-sprint-25-prompts.csv), [panel auditor](../../downloads/ai-answer-sprint-25-audit.py), [book growth scorecard](../../_scripts/poker_book_growth_scorecard.py).
- Maintain the existing eight-question monthly panel and 25-question sprint panel as separate series. Do not replace either set of prompts or merge denominators.

## Owner-private dashboard specification

All actual performance cells are **not collected / null** for this run. The connected GSC Wizard service previously returned subscription_required during the Dec 3 audit; do not subscribe or retry it until access changes. The free native Search Console export remains an alternative. No authenticated Umami, Bing, KDP, Substack, YouTube, CrUX, or completed prompt panel was inspected in this run.

Compare complete calendar months October 2026 (historical reference), November 2026 (mixed transition, review after settlement on December 5), and December 2026 (first full month after November changes, review January 5, 2027, subject to actual deployment dates). November is not a verified baseline yet. Keep raw reports and completed dashboards outside this public repository. Each monthly observation needs reporting property/account, exact month, collection date, filter/metric definition, evidence location privately held, maturity confirmation, and status. Unknown is never zero. When two observed values are comparable, report absolute change, percentage change only when the prior count is positive, and optionally per-day rates to contextualize differing calendar lengths.

| Metric | Source / exact interpretation | Decision enabled |
| --- | --- | --- |
| Web clicks, impressions, CTR | GSC property Web chart; CTR = clicks / impressions only if impressions > 0 | Search demand and acquisition |
| Technology exported page clicks | GSC Pages export; observed rows, not complete property totals | AI discovery |
| Visible nonbrand Technology query clicks | True Query + Page rows only; privacy-limited lower bound | New audience discovery |
| Google AI Search impressions | GSC Generative AI Search report, separate from Discover | Google AI visibility |
| Google AI Discover impressions | Separate GSC Discover report | Discover exposure |
| Bing AI citations | Bing AI Performance report | Microsoft AI visibility, not clicks |
| Known assistant referral pageviews | Umami, fixed domains from existing protocol | Attributable pageviews, not users |
| Frozen nonbrand and branded AI-panel citations | 20 nonbrand / 5 brand prompts per declared assistant mode; valid completed trials and cited counts per group/mode; no invented scores | Citation coverage and identity accuracy |
| Total site pageviews | Umami website property | Audience volume |
| Three title-specific Amazon outbound clicks | Umami Events by exact event name and fixed source; verify ingestion | Book discovery, not sales |
| KDP orders / royalties | Private KDP reports, per edition, independently of Umami | Commercial context, not website attribution |
| Newsletter attributable subscriptions | Substack source report where available; do not substitute total net subscribers | Retention |
| YouTube outbound clicks | Not currently instrumented by original tracker; later authorized privacy-reviewed implementation | Website-to-video journey |
| Course starts / completions | Not currently instrumented; define voluntary aggregate signals before implementation | Learning journey, not proof of mastery |
| Mobile LCP / INP / CLS | CrUX field data, separately scoped page/origin; lab tests distinct | Real visitor experience |

The existing GSC scorecard is authoritative for its strict input rules, including false zeros in Google AI exports. Do not count missing events, unavailable reports, suppression, or unobserved trials as zeros. Verify collection independently from public tracker presence. No private exports, account identifiers, or complete observation tables in GitHub.

## Release and prioritization gates

- PR #484 is a draft cumulative author catalog / AI framework / AFRI research candidate. Its recorded local DNS blocker and full validation gate remain outstanding. PR #483 is a separate draft candidate with related improvements. Inspect overlap and latest heads before changing those paths or merging; neither candidate is production.
- **No duplicate author catalog or research hub work** until the existing candidates are reconciled. Do not advance the source dates or change the live site for a dashboard-only turn.
- Use the current source sitemap inventory to prioritize Turn 02: map each existing canonical to its purpose, identify potential overlaps for human review, and distinguish current production from candidate-only assets. Preserve canonical URLs; do not delete or redirect based on counts alone.
- After actual performance data becomes available, prioritize existing pages with substantive search impressions, low observed CTR at comparable position, and clear reader intent; low-volume samples require caution.
- Review the original 25-turn sprint targets as hypotheses, not forecasts. Do not claim a lift until matched periods and evidence support it.

## Acceptance and remaining gates

Completed: structural inventory, discrepancy discovery, live content retrieval sample, source-specific dashboard definitions, privacy boundaries, release dependency review. No authenticated baseline, prompt-panel result, production byte verification, full checkout, deterministic site build, mobile testing or actual search audit regeneration was completed. Report-only change; no public HTML, sitemap, metadata, trackers, existing scripts or historical snapshots changed. Next: Turn 02 inventory and overlap analysis, with release qualification and owner-authorized analytics collection tracked as separate open gates.

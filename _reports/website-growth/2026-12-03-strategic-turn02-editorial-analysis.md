# Strategic growth sprint: Turn 02, content inventory and overlap analysis

Date: 2026-12-03 (Pacific). Scope: repository inventory and editorial review, not a live crawl, body-text duplication study, indexing report, or authenticated search analysis. Read alongside [Turn 01](2026-12-03-strategic-turn01-baseline.md) and the [236-route inventory](2026-12-03-strategic-turn02-content-inventory.csv).

## Reproducible evidence

Pinned inputs:
- [main b7a354a7](https://github.com/nolankido/nolankido.github.io/tree/b7a354a752da816b11ebf5771b25cd3417ca0f76): sitemap 231 unique URLs; Find 218 unique cards, all listed in sitemap; _source/pages.json has 138 rows, of which 134 appear in the sitemap. Find supplies title/description/kind/tags for 218 routes, manifest supplies seven remaining routes, generated HTML metadata supplies the last six.
- [PR 483 e319934e](https://github.com/nolankido/nolankido.github.io/tree/e319934e4def688120695ad5f659898822078490): sitemap 231 unique URLs, same membership as main, 218 Find cards. Draft, not production.
- [PR 484 195c2a44](https://github.com/nolankido/nolankido.github.io/tree/195c2a44f444bed90461bf6256fb552455e2d62c): sitemap 236 unique URLs, 223 Find cards; five additions and zero removals relative to main. Draft, not production.
- Sitemap and Find blobs were parsed from pinned commits. CSV includes each unique union route once, all titles/descriptions populated, the three sitemap memberships and lastmod dates, exact displayed Find metadata where available, and public HTML changed flags from both PR file lists. Titles are visible card titles, manifest titles or H1s, not necessarily SEO title tags. A shared route uses main metadata; flags do not prove conflicts or describe candidate text changes. The three proposed experiments remain proposals.

Coverage:
| Type | Main routes |
| --- | ---: |
| Guides | 110 |
| Find collections | 78 |
| Supporting collections outside Find | 3 |
| Essays | 21 |
| Utility/gateway | 7 |
| Identity | 2 |
| Profile | 1 |
| Proposed experiments | 3 |
| Books | 3 |
| Episode companions | 3 |
| Total | 231 |

Of 218 Find cards, 45 have the Technology interest tag, including 26 outside /technology/. This corrects the impression that directory counts alone measure AI content. Tags are editorial associations, not independent original AI studies. PR 483 has 46 Technology-tagged cards; PR 484 has 49. The existing Find generator explicitly excludes the seven gateway/utility routes, three Living Well support collections, and three proposed experiments missing from the 231-route sitemap subset. That explains all 13 absences; no missing Find entries are diagnosed. The four manifest entries outside sitemap (/find/, /card/, /404.html, /poker/find/) are outside this canonical inventory; absence from sitemap alone is not proof of noindex.

## Overlap decisions

Each proposed lead route addresses a specific reader intent. The companion pages remain canonical. These are editorial routing recommendations from titles, descriptions, sampled source/page content and existing taxonomy, not measured keyword cannibalization or evidence of duplicated prose.

| Cluster | Proposed lead route | Distinct companion roles | Action |
| --- | --- | --- | --- |
| Learn to play Hold'em | /poker/free-poker-learning-path/ | /poker/start-here/ = viewer following one hand; /poker/getting-started/ = first session; /poker/no-limit-holdem-guide/ = comprehensive reference; /poker/holdem-basics/ = counted example; /poker/beginner-practice/ = practice; /poker/school/ = proposed product | Keep current URLs; make course the default learner choice and keep viewer/proposed school separate |
| Poker math | /poker/poker-math-reference/ for lookup | /poker/poker-math/ = intuitive interpretation; /poker/pot-odds-workshop/ = practice; /poker/study-calculators/ = interactive tools | Link for specific questions rather than duplicate formulas |
| Short-stack decision study | /poker/10bb/ | /poker/three-to-five-bb-tournament-decisions/ and /poker/six-to-ten-bb-tournament-decisions/ = narrower stack examples; /poker/short-stack-decisions/ = 10–20 BB; /poker/tournament-equity/ = ICM | Keep 10 BB page as study gateway, not a verified retail edition; link the ICM book only after candidate qualification |
| Visual poker study | /poker/decision-labs/ | /poker/decision-lab/ = single worked river case; /poker/side-pot-lab/ = specialized exercise; /poker/practice-room/ = wider practice | Label collection vs exercise; do not flatten |
| Poker resource navigation | /poker/topics/ | /poker/library/ = guide catalog; /poker/resources/ = external sources; /poker/resource-collections/ = curated routes; /poker/study/ = task-led desk | Preserve existing deliberate views and primary-topic taxonomy; no wholesale reorganization |
| AI workflow evaluation | /technology/ai-workflow-pilot/ | /technology/ai-time-savings/ = whole-job calculator; /technology/should-i-use-ai/ = suitability gate; /technology/task-brief/ = prepare work; /technology/check-ai-answers/ = independent checks; /living-well/ai-and-personal-productivity/ = personal context; /living-well/did-the-tool-actually-help/ = keep/stop reflection | Strengthen task-specific routes; do not make another general AI productivity guide |
| Weekly planning | /living-well/weekly-reset/ | /technology/ai-weekly-reset/ = recorded AI-assisted editing; /living-well/notebook-or-ai/ = uncompleted experiment | Separate reader guide, case record and proposed test |
| Notes and documents | /living-well/scattered-notes-to-next-step/ | /living-well/tasks/organize-notes/ = route to suitable tools; /living-well/free-resources/notes-documents/ = curated shelf; /technology/organize-public-notes/ = actual case | Use existing task-to-guide-to-evidence route; no new generic notes article |
| Author identity and scholarly evidence | /about/ | /bio/ = reusable biography; /about/accounting-research/ = scholarly citation and evidence; /ai-in-real-life/ = public practical cases; /projects/ = project portfolio | Lead with people and verifiable work; avoid repeated biographical claims across every hub |
| AI and poker books | /books/ | Individual canonical book pages = verified editions and companion resources; /poker/poker-books-and-courses/ = selection guidance | Release existing ICM and AI book collection work first; verify new books and actual covers before adding them |

No delete, no redirect, no noindex change, no new canonical. Existing [Poker information architecture](../poker-information-architecture.md) and [coverage matrix](../poker-authority/turn-01-coverage-matrix.md) remain authoritative for the distinction between original guides and curated memberships.

## Release dependencies and overlap

PR 483 and PR 484 change 33 identical repository paths, including 10 public HTML paths: home, About, accounting research, Bio, Books catalog, AI Works Human Decides book, Creative, Find, Keep the Judgment and Technology. Both also touch _source/pages.json and shared builders/tests. A shared filename is a potential integration dependency, not a confirmed merge conflict. Review actual patches, source ownership and test contracts before reconciling them. Avoid merging the two separately without checking combined generated output and release evidence.

PR 484 already provides these five candidate-only pages: /technology/ai-research/, /technology/ai-research/afri/, /technology/ai-research/afri-001-costco/, /books/the-definitive-guide-to-icm/, /books/ai/. Do not recreate these pages or publish the AFRI draft as completed production research. Qualify existing release candidates, retain original evidence boundaries and resolve the stale main search audit using the established local release procedure. Both draft PRs are blocked on full validation. Do not restore Actions or hand-edit the audit snapshot.

## Highest-value editorial gaps and gates

1. **Release qualification / integration**: existing prepared author/research/catalog assets are the immediate dependency. Compare patches on current main; use the established deterministic build, actual search audit generation, full tests and browser checks in a complete checkout, then public byte checks.
2. **Personal positioning and task navigation (Turns 03–05)**: lead with research, practical AI and human decision-making, plus routes into Books and Poker. Use the existing source-backed identity, not unverified professional claims. Prototype on paper before touching overlap-heavy source paths.
3. **Research evidence**: prioritize original, reproducible studies and documented model/version/date/source limitations. The existing AFRI working report is a candidate, not an excuse to invent new data. No need for another AI overview.
4. **Book conversion**: exact title/format, cover rights, retailer URL and status gates for each edition. Keep written companion pages distinct from published books; no tracking changes in this turn.
5. **Retention and audience distribution**: use the existing /follow/ and verified external publication links, subject to owner preference and privacy review. Build an outcome measurement baseline before major conversion changes.
6. **Poker learning**: route students into the existing course and task-specific exercises; strengthen orientation and actual learning outcomes rather than multiply beginner pages.
7. **Living Well**: retain existing guides and collections; convert proposed experiments to genuine evidence only with completed observations. Lower priority for new general articles until discovery/engagement evidence warrants investment.

## Completion boundary

Validated inventory cardinality: 236 unique routes, 231 main, five candidate-only, no missing titles/descriptions. The parsed Find card counts and explicit exclusion rules account for the 13 main sitemap entries not represented in Find. The inventory is a fixed snapshot of reviewed sources, not a dynamically generated or production-verified report. No body-text similarity calculation, exhaustive link crawl, authenticated query data, actual search cannibalization, rendered browser testing, complete local checkout, or live production deployment was performed. Keep Turn 01's first-party analytics and stale-search-audit gates open. Report-only additions; no reader-facing file, script, tracker, canonical or previous report modified. Next Turn 03: source-backed brand positioning and reader hierarchy, with review of both existing drafts before overlapping implementation.

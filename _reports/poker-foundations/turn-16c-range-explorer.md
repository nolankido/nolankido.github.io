# T16C: Range explorer (P11)

Date: 2026-12-03 Pacific. Parent 69aa4fe6e53fb12fcfa13f0f9a21719af05d20cd. Isolated source implementation, not production release.

P11 provides a live exact combination explorer and 12 worked fixtures. All 169 canonical class labels (13 pairs, 78 suited, 78 offsuit) are available in native grouped select controls. The browser partitions every legal unordered two-card holding from the remaining standard deck into exactly one class. It shows total feasible combinations, pair/suited/offsuit counts, two selected class counts, and explicit remaining physical suit-specific combinations. Before removal the totals are 78/312/936 = 1,326. Up to seven distinct genuinely known cards can be removed. Duplicate or malformed cards, reversed/noncanonical classes, duplicate selections, too many blockers, malformed weights and weights outside 0-100% are rejected. No guessed opponent cards are removed.

The deliberately bounded two-class model uses a hypothetical weight per surviving physical combination, from 0 to 100 percent with up to two decimals. Weighted masses and normalized shares are reduced exact fractions. Zero mass has undefined normalized shares; zero weight does not change physical availability. No inference of a hidden range, recommended strategy, equity or observed frequency is made. Other classes are omitted from normalization. Native worked explanations work without JS; no wagering, account, scoring, saved inputs, external requests or live assistance. L25, course menu and mixed practice hub link to P11; original range combinations workshop is retained. No new canonical route. The 12 fixtures are separate from the 199-question bank.

The Python build recomputes fixture combination sets with existing T10 maths.combo_set and exact Fraction arithmetic. The browser uses a separate bounded physical-deck partition plus integer weight arithmetic and performs no hand equity solve.

## Actual scoped verification

- All 12 independently authored examples match the new engine, including same-suit vs different-suit blockers, seven-card removal, fractional weights, unavailable classes, and zero mass.
- Exact client JS and committed Node test body executed in connector V8 with mock require/assert/console. An independent suit-product reference checked all 169 labels for 203 blocker configurations (including no blockers, every single card, and 150 deterministic seeded sets of zero to seven cards): 34,307 class checks and 241,085 physical-combination comparisons, with no gaps or overlaps. BigInt rational reference checked 2,012 weighted cases. All 24 negative controls, 12 worked-example mock UI checks, and 41,217 assertion calls passed. An initial mock test accessed the wrong mock key; corrected before staging. This is not actual Node CLI or browser execution.
- Python regression tests authored for shared-rule partitions, exact weights, corruption, native markup and integration. A fresh local git ls-remote attempt failed DNS (Could not resolve host: github.com), so full checkout, Python integration, Node CLI, generated HTML, actual browser/mobile/accessibility, qualified teaching review and production-byte gates remain open. No merge or deployment.

## Turn 16 source milestone

T16A (P06/P07), T16B (P08/P09), T16C (P11) are source implemented. All twelve planned capabilities P01–P12 have a source implementation, including the 30 draft lessons and 199 bank questions. This is not the complete T16 release acceptance gate. Prior scoped checks are documented separately. The next improvement is T17: extend and validate the question bank to 300 substantive unique items meeting lesson quotas. Preserve earlier question IDs and records, keep release gates open, and use subturns if necessary.

# T13: Position and action-order trainer (P04)

Date: 2026-12-03 Pacific. Parent 95513ceef2a821dcb0d1da855d2378a38d881ce8. Isolated source implementation; not a production release.

- Six heads-up, six six-handed and six nine-handed fixed table states; four streets, rotated button, original positions and blinds, folded players, forced all-in blinds, all-in players on later streets and no-new-betting-round cases.
- Shared Python helper uses the existing T05 initial_order and T07 POSITION convention; validates roster, button, street, state and terminal/fold-out boundaries. Preflop snapshots precede voluntary action; only forced all-in blinds are supported and at least two active seats are required. Postflop assumes prior action settled; fewer than two active players cannot start a new betting round. It is not a live action, reopening, outstanding wager or showdown engine.
- Native seat diagram and clockwise text roster; labeled selects for small blind, big blind, first and last eligible turn; field-specific feedback, complete order and original position explanation, clear/reset and native no-JS disclosures. No account, storage, timer, score or wagering. Links from L06/L07, course practice menu and mixed practice hub. No new canonical routes; existing 199-question bank and 26 T12 exercises unchanged.
- All 18 hand-authored expected roles and orders independently cross-checked with a separate clockwise-slice reference in connector V8. Exact new JS and test body exercised there with mock require/assert/console, 59400 complete answer combinations, 178362 assertions. All passed. Added Python fixture, exhaustive binary active-mask, forced-blind rotation, malformed-input and markup tests; actual Python and Node CLI not yet executed.
- Full local repository checkout remains blocked by github.com DNS. Deterministic build, historical suites, generated route/search checks, real browser/mobile/accessibility, qualified teaching review and production-byte gate remain open. Do not infer release from source implementation.

T14 is betting simulator and side pots (P05/P10), with a real bounded wager/commitment model; do not repurpose P04 initial order as a full betting engine.

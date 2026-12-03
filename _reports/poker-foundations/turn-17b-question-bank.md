# T17B: Module 2 question-bank expansion

Date: 2026-12-03 Pacific. Parent a00f795cfbcb1bf13b7586e34ebc6c715a791981. Isolated source batch, not publication.

Added 26 distinct draft questions to Module 2, filling every allocated lesson: L06 10/10, L07 12/12, L08 12/12, L09 13/13, L10 13/13. Bank inventory 257/300; 43 remaining. All 231 earlier records, lesson text, content versions, skill assignments, canonical routes and timed core question counts preserved. Added optional extra practice with distinct focus tags, option-specific feedback, explanation, assumptions, canonical options and a public reference per item. New difficulty distribution: 3 intro, 11 standard, 12 challenge.

Topics: single big-blind ante versus individual ante and live blind credit; three-to-two-player transition; heads-up preflop order, rotated nine-handed positions, fully posted all-in big blind, two live players from an originally multiway deal, initial big-blind last action, settled all-in runout; stack-sized call, short all-in call, invalid non-all-in undercall, opening bet, raise-to versus added chips, no responder; legal short raise, illegal stated below-minimum non-all-in raise, full raise increment updates, cumulative short raises just below and above reopening; second side pot, folded middle layer, folded best hand, indivisible odd chip, and multi-pot awards exclusive of a refund.

Nine additional typed contracts are routed through poker_foundations_table_extra.py. They reuse shared r.initial_order or pot_layers/hand ranks as appropriate; explicit completed-action and settled-round assumptions avoid interpreting live verbal/chip-motion disputes. The new move-kind contract excludes incomplete opening all-ins and requires a valid starting wager, open action and a responder. The odd-counter policy applies to indivisible smallest-denomination counters among tied eligible winners clockwise after button, separately for each pot; venue-specific alternatives are excluded. The existing T13/T14 tools remain unchanged.

Updated module regression tests for 60 questions, per-counter independent pot-award oracle, extended negative controls, roster rotations, whole-bank allocation/report expectations and a stale Module 6 total from the prior batch. The existing versioned coverage report is regenerated. All questions remain draft; no release selection or approval is implied.

## Verification boundary
The exact source bank and catalog were checked for append-only changes, unique IDs and exact scenario signatures before staging. Full local git ls-remote failed DNS (Could not resolve host: github.com). Python regression, full site build, generated-route and browser/mobile accessibility, qualified teaching review and production release gates remain open unless separately documented. No merge or deployment. Final staged readback verification will be recorded separately.

Next T17C: Module 3, 15 questions (target bank 272); T17D: 13; T17E: 15; T17F: comprehensive review of all 300.

# T17G: Complete individualized wrong-choice feedback

Date: 2026-12-03 Pacific. Parent 5b8d61ea110d66df83e889aeffe6d27d9baa70b3. Draft source development only.

## Changes

Rewrote 115 wrong-choice feedback responses in the remaining 55 flagged questions. All 300 questions now have distinct feedback within each option set, even after normalizing case and whitespace. This is a measurable structural property, not proof of perfect instructional quality.

- M01: 3 hand-selection questions; zero, one and two private cards.
- M02: 28 table mechanics questions; blinds, action order, position, legal moves, call amounts, minimum full raises, side pots, uncalled excess and folded-player eligibility.
- M04: 11 postflop questions; suits, category versus kicker change, and stated betting purpose.
- M06: 13 simulated-hand and final-assessment questions; matched contributions, hand ranking, pot share, effective stack, straight targets, blockers and modeled chip EV.

All question IDs, answer keys, prompts, scenarios, difficulty classifications, lesson content versions, correct-choice feedback and option labels/order remain unchanged. No additional questions or lessons; 300/300 allocation retained. The T17F position balance is preserved.

The draft quality utility now detects repeated feedback after case and whitespace normalization. The check command fails when any within-question feedback repetition remains. Added positive and negative tests for this gate and the full-bank report.

## Verification

Connector-side inspection passed 5187 assertions on all 300 question records, 906 option records, preserved metadata and order, reference routes, answer verdict markers and lesson inventories. The normalized repeated-feedback count is zero, down from 55 after T17F (106 before T17F). All 300 questions remain draft. This is not a full Python regression run or a new independent hand-evaluation proof; source checkout, full generated-site validation, browser/mobile testing and qualified teaching review remain separate release gates.

Next: prioritize actual execution of the complete source/build and browser test suites, repair any failures, and review difficulty and instructional wording before production.

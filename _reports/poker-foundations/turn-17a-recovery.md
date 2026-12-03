# T17A recovery and hardening: Module 1 (2026-12-03 Pacific)

Recovered the actual branch head a6d8d3beaab791f4fa955f6e20b761256f0befdc, which already includes committed T17A and T17B. No reset, duplication, or rollback. M01 remains 70/70, M02 60/60, complete bank 257/300.

## Improvements

- Added a Module 1-specific canonical duplicate guard after typed scenario validation. The existing global exact-scenario guard is retained. Equivalent physical card permutations, symmetric comparison roles, and reordering candidate sets no longer evade the M01 guard. Private versus shared card roles, different candidate sets, and distinct scenario kinds remain distinct. This does not detect every pedagogically similar exercise.
- Reclassified two previously authored optional L04 questions (q.l04.019 and q.l04.020) from standard to intro: recognizing a complete board full house that cannot be improved and counting the two private spades required for a flush. Both prompts already identify the hand category, so these are suitable first-pass reinforcement. L04 moves from 0/18/4 to 2/16/4 intro/standard/challenge. No changed IDs, versions, routes, scenarios, answer keys, explanation, feedback, or core allocations. The other 255 question objects and all lesson metadata remain unchanged.
- Regenerated difficulty counts in the versioned bank inventory. No release approval.

## Verification

Local isolated Python ran the exact new helper and standalone test file: 4/4 test methods passed, including 720 card/choice permutations, symmetric comparison cases, role-preserving candidate permutations, and distinct-case negative controls. The connector read the pinned source bank, checked all 70 M01 canonical keys for uniqueness and 70 reversed presentation permutations, verified exactly two difficulty-only changes and recomputed the difficulty inventory. Added an integration regression for a role-swapped duplicate and L04 intro inventory; this integration test is not executed because full checkout DNS still fails. Existing T17A and T17B verified answers remain unchanged. Full Python regression, complete generated-site build, mobile/browser, teaching review, and release remain open. No main or production deployment.

Next: T17C, Module 3, 15 missing items. Do not duplicate T17A or T17B.

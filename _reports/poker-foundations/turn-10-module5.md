# T10: Module 5, Poker Mathematics and Reasoning

Date: 2026-12-03 (Pacific). Parent 77e317c42d134c2dec90854e02de629647287362. Isolated course source implementation, not a verified production release.

## Curriculum and navigation

| Lesson | Existing canonical path and new anchor | Est. core minutes | Core questions | Draft questions / quota |
|---|---|---:|---:|---:|
| L21 counting outs | /poker/first-flop-decisions/#pf-l21 | 8 | 3 | 7/12 |
| L22 poker probabilities | /poker/turn-and-river-decisions/#pf-l22 | 8 | 3 | 7/10 |
| L23 pot odds | /poker/betting-with-a-purpose/#pf-l23 | 10 | 3 | 7/12 |
| L24 equity and expected value | /poker/betting-with-a-purpose/#pf-l24 | 10 | 3 | 7/9 |
| L25 opponent ranges | /poker/ranges-for-beginners/#pf-l25 | 9 | 3 | 7/7 |
| Total | four existing routes | 45 | 15 | 35/50 |

Five new draft lessons contain explanations, worked examples, misconceptions, recall, native feedback, 15 core questions and 20 optional drills. L25 contains a cumulative reasoning checkpoint. The earlier 134 question records and content versions are preserved. Combined 25 authored draft lessons, 180 estimated core minutes of 225, 169 unique authored draft question IDs of 300 allocated slots; 15 M05 slots and 131 overall remain unfilled. No human teaching review, measured timings or exhaustive semantic deduplication against historic question banks. The original six-stage path remains separate. L20 points to L21; L25 returns to dashboard until L26 is authored. No new canonical routes.

## Mathematics contract and limits

New poker_foundations_math.py adds 12 typed kinds with exact rational inputs and outputs, distinct canonical choices, percent display rounded to two decimal places using round-half-even, and native scenario views. Exact fractions, not rounded strings, determine the correct answer. The range and equity exercises assume uniform physical combinations or explicitly supplied per-combination weights; no opponent frequency estimation or solver optimality. The union exercises use explicitly supplied target sets and remove known cards; set membership in target lists is supplied as part of the exercise, not a generalized draw-discovery algorithm. Known-opponent turn-to-river exercise enumerates all 44 unseen physical rivers using shared best-five comparison and retains ties separately. General fixed-target chance reuses exact shared hypergeometric helper. Rule-of-2/4 examples are expressly approximate and limited to specified flop/turn denominators and bounded target counts. Pot odds use current eligible pot including the matched opponent wager, with additional call cost and no further action. Equity equals expected pot share (half on heads-up ties); EV uses that share times final pot less call cost. No rake, side-pot, future action, odd-chip, ICM or money EV claims. Fractional expected counters are allowed. Range classes partition the unblocked deck into 169 standard classes, with known-card removal and weighted normalization; only canonical class notation accepted. All examples fictional, for study away from play.

## Tests actually performed

Git ls-remote retry failed DNS. Local scoped directory /mnt/data/pf_t10 contains exact new module, exact new addition and tests plus copied relevant shared rule primitive bodies from pinned repository (not an exact full checkout). Ran python -m unittest discover -s _tests -p test_poker_foundations_module5.py -v: six methods passed. Independent reference checks for all 35 answers and labels, native markup, 456 fixed-target probability cases (enumerating sampled combinations), 24 known-opponent turn deals x 44 rivers = 1,056 outcomes compared via independent five-card oracle, all 169 unblocked hand classes partitioning 1,326 physical holdings, 250 seeded blocked-combo cases, 500 seeded chip EV/threshold comparisons, 26 invalid or ambiguous scenarios rejected. Verified canonical 9/46 and 378/1081; pot 150 + 50 call gives 1/4; 30% equity gives +10 counters. Exact tested blobs: math 5ccd283628a61284003c978845cdf10743843c11; tests 34e4ea1cdc02d63ffb1ecdd94006647faede8b82; new addition 1af8304885d0f9f3761d33d79cedd21a02bbfb89 (verified unreferenced blob); merged bank b5376e06da742e2ad80c2c0d2fb561cebdcb5c3a. Distinct kinds checked against existing Module 1-4 declarations.

Executed current progress test bodies (24 scenarios, 270 assertion calls) in isolated V8 JavaScript harness with exact pinned controller d7fd5848fcb65b1ee36aa15c2a1e9ab60fb10b64, staged 25-lesson catalogue 34817f37f29f7b68308cc0e0ce26dad1fad9d4f8, exact updated test blob 66b0098055a2cc96881e27cff2761a6f16d345ef and actual legacy fixture. All passed, including 20-to-25 migration without writes, historical one-pilot cases, all 25 completion marks and v2-only reset. Harness substitutes only in-memory fs, path, assert, console, JSON clone and test's own mock storage. Not execution of actual Node CLI wrapper, real browser, or native localStorage. Updated test source committed for later full checkout runs. Prior Python tests and updated full renderer tests not rerun in this turn. No new browser checks. Connector-side checks confirmed all 30 IDs, 225 minutes, 300 slots, 169 distinct question IDs and registered reference/placement routes. Actual generated output unchanged. Historical release guards and frozen evidence not rewritten.

## Remaining gates

Full deterministic builder, search snapshot, generated route and anchor checks, historical and full test suites, real browser and native storage accessibility, teaching review and public byte verification remain outstanding. No GitHub Actions, new CI, paid APIs or deployment. T11 will develop Module 6, Putting Everything Together. Carry forward all pending release gates.

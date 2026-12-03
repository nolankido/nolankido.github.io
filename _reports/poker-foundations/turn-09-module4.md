# T09: Module 4, Playing After the Flop

Date: 2026-12-02. Parent 8edfa208ed12ad3fad79e661a3558fbab637303e. Isolated course source implementation, not a verified production release.

## Curriculum and navigation

| Lesson | Existing canonical path and new anchor | Est. core minutes | Core questions | Draft questions / quota |
|---|---|---:|---:|---:|
| L16 reading the flop | /poker/first-flop-decisions/#pf-l16 | 8 | 3 | 6/9 |
| L17 made hands and draws | /poker/first-flop-decisions/#pf-l17 | 8 | 3 | 8/12 |
| L18 reading board texture | /poker/first-flop-decisions/#pf-l18 | 8 | 3 | 6/8 |
| L19 the turn and river | /poker/turn-and-river-decisions/#pf-l19 | 8 | 3 | 6/8 |
| L20 value, bluffing and checking | /poker/betting-with-a-purpose/#pf-l20 | 8 | 3 | 6/8 |
| Total | three existing routes | 40 | 15 | 32/45 |

Five new draft lessons contain explanations, worked examples, misconceptions, recall, native feedback, 15 core questions and 17 optional drills. L20 includes a reasoning checkpoint asking learners to explain a hand that improved but lost and the evidence required to evaluate a betting purpose. The earlier 102 question records and all earlier content versions are preserved. Combined 20 authored draft lessons, 135 estimated core minutes of 225, 134 unique authored draft question IDs of 300 allocated slots; 13 M04 slots and 166 overall remain unfilled. Estimates not measured; no independent teaching review or claim of semantic deduplication against all historical banks. The original six-stage path remains separate. L15 now points to L16; L20 returns to dashboard until L21 is authored. No new canonical routes.

## Technical implementation and boundaries

New poker_foundations_postflop.py introduces 14 distinct typed kinds: current category, overcard count, possible holding, named-suit flush target, next-card straight target count, combined target count, suit texture, paired texture, narrow straight-window texture, later rank improvement, visible leader, remaining board count, stated betting purpose and betting evidence. Uses shared physical card identity and best-five ranking; exact set union for overlapping targets. Known cards are the visible exercise cards, not inferred opponent cards; a card that creates any specified five-rank straight or flush is a target, not necessarily a clean winning out. Straight targets require an unachieved straight and a flop or turn, not a river. Four named-suit cards required for the one-card flush target set; named-suit lesson cases distinguish made, one-card, backdoor and impossible by river. Ace-low only in wheel; no wraparound. The board window label is a narrow explicit definition, not a wet/dry or range-advantage solver. Added cards cannot reduce absolute best-five rank but can reduce relative strength. The full hand example distinguishes a completed straight from a stronger opposing flush. Betting-purpose questions classify supplied intentions or insufficient evidence; they do not grade optimal actions, estimate opponent frequencies, or imply profitability. New canonical labels and mechanics/reasoning claim types validated in shared renderer. No live assistance or wagering required.

## Tests actually performed

Git ls-remote retry failed DNS. Local scoped directory /mnt/data/pf_t09 contains exact new module, new bank addition and new tests, with copied shared rule primitives and rank functions from the pinned source, not a full repository checkout. Ran python -m unittest discover -s _tests -p test_poker_foundations_module4.py -v there: six methods passed. Checks: 32 authored answers, labels and scenario markup; all 22,100 physical flops for both suit and repeated-rank classifications (44,200 classification assertions); 297 seeded straight-target sets checked against independent physical five-card enumeration, 200 four-suit-card flush sets and applicable unions; fixed overlap and wheel boundary cases; 1,000 later-street rank changes against independent five-card oracle; 20 invalid or unsupported scenarios rejected. No whole-repository suite, prior-suite rerun, real browser or generated-site test claimed.

Verified tested Git blobs: new module be05e717399968ca8ef64b366b588fcc9fdd6996; new test 2c108ca585495cc9e50208afa1f4c55edb258f46; module addition a2d4abb6f9774b9fff950e09174156650fa0a800 (verified temporary unreferenced tree before appending). Merged bank 26eaeac99902db53025c8fe717889ae9e5a17e8b. Checked the 14 scenario kind names do not collide with existing Module 1-3 kind names. Connector-side route and inventory validation confirmed all 30 IDs, 225-minute and 300-slot totals, all new registered source/reference routes, 134 distinct question IDs. Shared dispatcher, component renderer, manifest revisions, module entry/navigation and current-catalogue regression test sources updated. New 15-to-20 progress transition test prepared; updated full catalogue and Node/browser test expectations have not been run in this turn. Existing progress implementation and fingerprint inputs unchanged. Do not rewrite historical T02 checks or claim actual generated output freshness.

## Remaining gates

Full deterministic build, search snapshot, generated links, historical regressions, actual browser navigation/native storage/accessibility, human teaching review and public-byte verification remain outstanding. No GitHub Actions, new CI, paid APIs or deployment. T10 will develop Module 5, Poker Mathematics and Reasoning, with exact probability, equity and expected value, and a clear difference between target completion and winning equity. Carry all pending release gates forward.

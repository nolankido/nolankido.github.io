# T08: Module 3, Your First Strategic Decisions

Date: 2026-12-02. Parent 043869ca7542c232d9546f53a29463294e754dc8. Isolated course source implementation, not a verified production release.

## Curriculum and navigation

| Lesson | Existing canonical path and new anchor | Est. core minutes | Core questions | Draft questions / quota |
|---|---|---:|---:|---:|
| L11 starting-hand strength | /poker/starting-hand-decisions/#pf-l11 | 7 | 3 | 6/10 |
| L12 why position matters | /poker/starting-hand-decisions/#pf-l12 | 6 | 3 | 6/8 |
| L13 previous action | /poker/ranges-for-beginners/#pf-l13 | 7 | 3 | 6/9 |
| L14 effective stacks | /poker/starting-hand-decisions/#pf-l14 | 7 | 3 | 6/8 |
| L15 complete preflop decision | /poker/betting-with-a-purpose/#pf-l15 | 8 | 3 | 6/10 |
| Total | three existing routes | 35 | 15 | 30/45 |

All five include explanations, worked examples, misconceptions, recall and native closed feedback. Fifteen optional drills. Combined 15 draft lessons, 95 estimated core minutes of 225, 102 unique authored draft question IDs of 300 slots. Existing 72 records preserved. Module 3 quota remains 45; 15 of its slots and 198 overall remain unfilled. No claim that draft IDs have been semantically deduplicated against every historical practice bank or human reviewed. Existing lesson estimates not measured. Module 2 now links to L11 and Module 3 returns to dashboard until L16 exists. Original course, Study Desk and references preserved. No new canonical paths.

## Technical implementation

New `poker_foundations_preflop.py`: ten bounded scenario kinds for hand shape, non-ace rank gaps, shared-high-rank comparison, relative order, prior voluntary action, action evidence, pairwise effective stack, integer stack-to-pot ratio, incremental call price and missing checklist context. Reuses common card, chip, call-cost and initial-order primitives. Derives canonical option labels and validates answer IDs. New question claim types mechanics and reasoning are tied to scenario kind; no optimal betting decision claimed. First-pass prefixes are descriptive, not a complete legality engine; postflop position is initial relative order, not guarantee of future order. Effective remaining stack questions assume same instant and no outstanding unmatched wager. SPR is exact integer examples only. Checklist grades the named omitted field, not all strategic inputs. All scenarios fictional; no real-money play required, frequency predictions or solver prescriptions. Official rules scope from T07 unchanged.

## Tests actually performed

Local full checkout remains blocked by DNS (git ls-remote exit 128). Ran `python -m unittest discover -s _tests -p 'test_poker_foundations_module3.py' -v` in /mnt/data/pf_t08 against the exact new module, exact authored Module 3 addition and locally copied subset of the shared rule primitives. This is a scoped fixture, not actual integrated repository execution. Six of six methods passed: 30 authored answers and labels checked against independently specified expected values; all 1,326 physical starting pairs (78 pair, 312 suited, 936 offsuit); 1,484 initial relative-order comparisons against separate clockwise walk; 781 short action-prefix patterns; 500 randomized pairwise stack and 500 incremental call checks; 21 invalid inputs rejected and escaping verified. Prior module suites not rerun in this turn. No new browser run.

New module Git blob 8f94b63f9bb03321406312e6e1de25edf3f69643 and test blob acde8bddf73e5cdafc53b55e1e36f21bf35dda46 matched exact tested bytes. Module 3 addition payload blob 0a7c95191f7a444b1f9dc35c2082369643899f77 verified in an unreferenced temporary tree before appending to bank; merged bank blob 424f19b97f547aa043925c261c1e3eef4963b596. Connector-side catalogue and public manifest checks confirm existing 30 IDs, 225 minutes, 300 slots, 15 authored lessons and 102 unique question IDs. Rules dispatcher, components, renderer, metadata, lesson sequence tests and progress tests were updated at source level. Current-catalogue regression and 22 Node cases, including ten-to-fifteen persistence, are prepared but NOT executed in this turn. Browser expectations updated but not run. Actual generated output untouched. No invented release receipt.

## Remaining gates

Full deterministic builder, search snapshot, generated route and anchor checks, historical/full test suites, browser navigation/storage and accessibility, independent human teaching review and public byte verification remain outstanding. No GitHub Actions, paid APIs, CI, new schedules, or production deployment. T09 will author Module 4, Playing After the Flop, distinguishing hand categories, drawing possibilities, board texture and value/bluff/check purposes without asserting universal optimal actions. Carry forward T02-T08 release gates.

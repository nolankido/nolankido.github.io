# T07: Module 2, Understanding the Poker Table

Date: 2026-12-02. Parent 848d11fcd91d2e17f87954b0f82080c95f4919b5. Source implementation on the isolated course branch. Not a verified release.

## Curriculum and navigation

| Lesson | Existing canonical path and new anchor | Est. core minutes | Core questions | Draft questions / quota |
|---|---|---:|---:|---:|
| L06 button and blinds | /poker/starting-hand-decisions/#pf-l06 | 6 | 2 | 6/10 |
| L07 positions and action order | /poker/starting-hand-decisions/#pf-l07 | 6 | 2 | 6/12 |
| L08 betting actions | /poker/first-decisions/#pf-l08 | 7 | 3 | 6/12 |
| L09 minimum raises and all-ins | /poker/starting-hand-decisions/#pf-l09 | 8 | 4 | 8/13 |
| L10 pots and showdown | /poker/turn-and-river-decisions/#pf-l10 | 8 | 4 | 8/13 |
| Total | three existing routes | 35 | 15 | 34/60 |

Each lesson contains explanation, worked example, misconceptions, recall and closed native feedback. Extra drills optional; L10 side-pot tasks cover independent eligibility and showdown winners, including folded contributions, uncalled refunds and even split. Combined 10 authored lessons of 30, 60 planned core minutes of 225, 72 draft questions of 300. All prior 38 authored records unchanged; no old content version bumped. Remaining 26 M02 slots and 228 overall remain planned, not validated. No human teaching review or real learner timing. Legacy six-stage content, progress fingerprint inputs and schema unchanged. New pilots use existing route IDs and dashboard. Module 1's last lesson now links to L06. Module 2's last lesson returns to dashboard until L11 is authored.

## Rules source and boundaries

Official [Poker TDA English rules](https://www.pokertda.com/view-poker-tda-rules/), 2026 version 1.1 (September 21, 2026), retrieved 2026-12-02. Rule 36(C) heads-up button/blinds; rules 45(A,B) and 49(A) minimum full increment and player-relative reopening after short all-ins; rule 23 separate side pots; rule 60 free-fold procedure caveat. Rules are paraphrased and limited to explicitly stated standard tournament exercises, not venue adjudication. Link provided in Module 2 native references. The short-history model requires a full opening bet then positive short increments each smaller than that full opening. The last action must precede the final wager and be an earlier total or null for an unacted player. Questions assume sufficient stack and another eligible opponent able to respond. Does not determine all legal actions from an arbitrary betting history. Dead buttons, short/incomplete opening bets, forced blind/ante variations, straddles, chip declarations, table changes, odd-chip awards and house differences remain outside model.

## Technical implementation

New `poker_foundations_table.py` has 14 typed question kinds, reuses the existing initial-order, safe integer, call cost, full raise, side-pot and hand ranking primitives. Adds validated scenario text and canonical option labels; old and new rendering share the same component boundary. Rule 49 checks explicitly distinguish a player who acted before cumulative increments from one who acted at a later total, and an unacted player. Minimum full raise-to amount uses unchanged full increment. Pot winner checks rank only eligible seats, with complete distinct physical cards. Corrected the proposed side-pot board after first authoring check found an unintended equal kicker (board king); final board uses eight of diamonds, creating the intended queen/jack kicker distinction. No changes to prior questions.

## Tests actually performed

Local DNS retry failed (git ls-remote exit 128); no full repository checkout. Reused exact T06 scoped files from /mnt/data/pf_t06, verified Git hashes for original bank, basics, rules and components, copied into an isolated directory. Ran `python -m unittest discover -s _tests -p 'test_poker_foundations*.py' -v` there. 22/22 methods passed (10 T05, 6 T06, 6 new T07); 34 new answers and native closed feedback/labels, 536 initial seat order comparisons, 420 exhaustive small-increment player-relative reopening cases, independent per-counter contribution and ranking oracle, 20 invalid state controls, reran prior rank and pot fixtures. This is a scoped suite; not full repository test discovery. No browser test run this turn.

Exact tested blobs: new bank 70b604662f94939e2cc560fe1b768c914358c0e2; table 60adab2b25a81305c835a29bd960e09465aef248; rules 4133fe0f950c59c0afab9a6bb17a7c86a3588ded; components 1bf47d0cdca9af87b25e456936771152bf2bd92e; module2 tests d3a2a1a743ccf8bae8497d4b811b66f7f8944556. All matched Git staged blobs before commit. Catalogue/path checks against actual manifest confirmed 30 IDs, 225 minutes, 300 slots and 72 unique authored IDs. The source renderer and current roster/navigation/progress test expectations have been updated to ten draft lessons; those newly changed integration, Node and browser tests have not been executed in this turn. Old T04 synthetic tests retained. Added explicit T06-to-T07 persistence/resume test. All canonical paths retained; generated HTML, sitemap and search-audit outputs not hand-edited. No claim of full production readiness.

## Next work

T08: Module 3, Your First Strategic Decisions. Teach relative starting hand strength, position, earlier actions, opponent-specific effective stacks and a decision checklist; separate deterministic rules from strategy assumptions. Keep T02-T07 actual build, historical suite, actual browser/storage, search, accessibility, human teaching review and exact live-byte gates open. Do not merge or deploy without satisfying existing release policy. No GitHub Actions, new CI, paid services or deployment performed.

# T06: Module 1, Learning the Game

Date: 2026-12-02. Parent e2ff97998e5dd420eeb4620944d29290e8323574. Implemented in isolated source branch; not a verified production release.

## Deliverables and curriculum

| Lesson | Existing route plus new fragment | Est. core min | Core questions | Total draft questions / quota |
|---|---|---:|---:|---:|
| L01 objective | /poker/first-decisions/#pf-l01 | 4 | 2 | 4/8 |
| L02 cards | /poker/first-decisions/#pf-l02 | 4 | 2 | 6/8 |
| L03 rankings | /poker/first-flop-decisions/#pf-l03 | 6 | 3 | 11/24 |
| L04 best five | /poker/first-flop-decisions/#pf-l04 | 6 | 2 | 9/22 |
| L05 complete hand | /poker/turn-and-river-decisions/#pf-l05 | 5 | 5 | 8/8 |
| Total | three existing canonical paths | 25 | 14 | 38/70 |

36 new substantive draft question records; two original L01 records preserved exactly (semantic JSON match). All lessons have teach text, worked example, misconceptions, recall and native answer feedback; L05 includes replay stages, changed-hand checkpoint and optional alternate ending/board/winner tasks. No additional lesson, video or completion credential advertised. The 32 remaining M01 question slots and 262 remaining overall are still planned; do not treat drafts as human-approved, count existing practice or transfer bank toward these totals without deduplication, or claim measured completion time. L01 contentVersion advanced to 2 because teaching and practice changed. Old expanded v1 marks require review under the existing v2 controller, not mastery or deletion. Other IDs and quotas unchanged. Core durations are plan estimates; optional practice takes extra time.

New `poker_foundations_basics.py` adds ten typed scenario kinds for gross/net, deck count, suit/rank recognition, intentional invalid-deal detection, hand category, optimal five-card candidates, hole count, street order and board stage. Option labels are derived from scenario IDs and checked in renderer validation. Standard-deck physical-card invalidity is explicit only for the deliberate duplicate-card exercise. Best-five single-choice rejects ambiguous multiple optimal candidates; hole-count rejects situations with multiple optimal counts. Underlying evaluator still accepts every equally strong physical subset. All nine categories, royal/wheel, flush over straight, full house over trips, zero/one/two hole cards, kicker tie break, board play tie and complete hand chip accounting are covered. No new wagering or all-in reopening engine.

Renderer uses native closed details for optional drills and all answer feedback. L04 reuses existing card-building route; L05 links existing guided hand and checkpoint. New learning path uses only registered existing canonical routes, stable anchors and native links. Landing start choice explicitly points to L01, and original short lesson and Study Desk remain reachable. Source manifest revisions updated on four existing records, no URL change. Existing full-site generator must regenerate public HTML and search; no generated public output hand-edited. Old progress config inputs and all legacy lesson source bodies unchanged. Existing short-lesson editorial revision labels can change when generated from manifest metadata.

## Verification actually performed

- Local Git clone retry exit 128 (DNS could not resolve github.com); no full checkout. Scoped directory copied exact T05 rules/components/test source (Git blob identity verified), then extended. Local bank assembled from actual original two L01 questions and new records; both old records verified equal to repository on staging.
- `python -m unittest discover -s _tests -p 'test_poker_foundations*.py' -v` within that scoped directory: 16/16 methods passed (10 previous T05, six new M01). Covered 38 typed answers and option labels, all nine categories, independent oracle for all ranking/best-five/showdown scenarios, native closed disclosures and card labels for all 38, 16 invalid/ambiguous input cases, chip conservation and winner of replay hand (20 each -> 25 and 15). Previous T05 oracle and contribution tests reran. Not the full repository suite or browser release test.
- Exact tested Git blobs: bank df4acfa5b332960bf3993276cb5f7ff4baebfd18; basics 7063597a607f582692fb8ea7af91075e14ab0a6d; rules 6eed8e5b0c9fd2a4e67d95e4d0e3c66a748154e2; components 5729287a04ab80128bad0535505c819d0f855dd1; module1 tests 1dfe19da0aca6c8ee7586b34780ca71cba1d7af2. The unchanged T05 test source blob 0a8f6755257061d301c4271ae91ca25a0203ffc0 was rerun.
- Connector-side validation verified all 5 destination paths and all authored question reference paths against the actual manifest, 30 IDs, 225 minutes, 300 quotas, 38 draft records, and old two question records. First five pilot mapping uses current existing supported legacy lesson routes. Four manifest revision changes preserve route list.
- Updated original T03 focused tests to reflect five pilots rather than one; added module route/next/checkpoint/optional-practice contract and canonical-label mutation. Kept T04's 17 synthetic one-pilot tests as explicit historical fixture; added three current-module state scenarios and updated Python/browser expectations for the 5 available lessons. These changed integration tests and renderer have NOT been run on a full checkout; no claim of 20/20 Node or full T03/T04/browser success. Historical exact-byte and T02 snapshot checks need reviewed transitions on real regeneration, not fabricated receipts. No human teaching review or beginner observation completed.

## Release gate and next work

Full deterministic builder, search snapshot, real generated page/anchor/finder verification, historical regression suite, native browser storage/navigation and accessibility, teaching review and exact deployed bytes remain outstanding. No GitHub Actions, new CI, paid API, or deployment. Continue T07 on isolated branch to teach L06-L10 and verify current authoritative rule sources, especially short all-in reopening and venue variations. Carry all pending release gates forward. Never represent source work as live.

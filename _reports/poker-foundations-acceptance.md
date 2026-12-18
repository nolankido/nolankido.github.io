# Poker Foundations · Turn 26 acceptance

**Hold publication. The course checks passed. Site-wide verification and the human teaching review remain open.** [Draft #518](https://github.com/nolankido/nolankido.github.io/pull/518) combines the course with the NolanPoker profile from #519. The generated Find index was rebuilt from both sources after a merge conflict. This review covers `a38a1fef8629c9eaac97adf137a9793ab2f67b48` against main `b7f6cff9e66998cd310d8441120ce79231884d41`. Nothing was deployed.

## What a beginner can do

I checked the opening activity, the explanations and changed scenarios in the six lessons, the guided hand and the two final hands against the [review exhibits](poker-teaching-review/packet.md) and source data. The following are AI checks. A qualified human review and observations of beginners remain pending.

| Decision | Independent check |
| --- | --- |
| Opening and lesson 1 | Check for free, call 4 from zero, or call 4 after contributing 2 toward 6. The 6 from a previous street cannot reduce a new flop bet. When both players check the flop, the turn follows. |
| Lesson 2 | Calling to 8 from the small blind costs 7 after posting 1. The big blind still has a turn. |
| Lesson 3 | Switching 8♠ to 8♥ leaves a pair of kings and three spades. One more spade cannot complete a flush. |
| Lesson 4 | With 36 before a bet of 18, calling makes 72. The price is 25%. Nothing in that arithmetic establishes equity. |
| Lesson 5 | Changing K♠ to K♣ frees candidate A, blocks B and leaves C possible. Possibility supplies no frequency. |
| Lesson 6 | Nines beat the eights. If the eights fold, betting earns the same pot as checking against that holding. The jacks still beat the nines. |
| Guided hand | The raise to 12 requires 8 more after betting 4. The pot grows from 29 to 37, then to 57 after the river bet and call. The ace kicker beats the queen. |
| Hand A | 7 more into 28 makes 35. Three nines beat the pair of tens. The learner loses 17 total. |
| Hand B | 14 more into 42 makes 56. The king-high flush beats the jack-high flush. The learner gains 29 after contributing 27. |

The equal-call exercise changes B’s bet to 7. Its final pot becomes 42, so the price falls from 25% to 1/6. At an assumed 18% share, calling is worth 0.18 × 42 − 7 = +0.56 chips in B and 0.18 × 35 − 7 = −0.70 in A. In the separate split-pot exercise, four wins and two half pots return five pots in 20 trials, exactly the original B price.

Six new [retry checks](../_tests/test_poker_course.py) verify the changed facts and the resulting feedback. I found no teaching error requiring a rewrite in the decisions above.

## Local verification

- The build matched 257 files and the search snapshot matched. All 244 HTML documents parsed. All 17,119 internal links passed.
- Chromium passed the learning path, course and checkpoint suites, including 54 starter choices, 24 short-lesson checks, 40 connected hand stops, keyboard, print and script-free paths. Automated axe scans in those suites reported no violations at 390 and 1440 pixels. These were simulated viewports.
- Study Desk passed 55 navigation checks, all nine visit plans, saving, resuming, import and recovery, keyboard, print and script-free checks.
- 96 focused tests passed across the course, progress, teaching exhibits, learner observation kit and the merged profile. The test counts in this report overlap.
- The [Turn 25](poker-foundations-readiness.md) historical failures and timeouts were addressed in commit `3e5b1b89`. Historical assertions now read original Git snapshots while retaining the original hashes and checks for unrecognized edits. Modules 10–17 passed all 60 tests within the existing 90-second limit per module. No exception was applied.
- The betting lesson history check timed out while processing changes from later releases. With the pinned release isolated, all nine tests passed in under 13 seconds. No time limit or historical hash changed.

## Release decision

### Remaining site checks

The local full release command was attempted during preparation. Its first 25 modules passed on the second run. I stopped the run after module 26 exceeded its 90-second limit. Separate runs covered modules 26–31. Three problems also appeared on unchanged main.

| Module | Finding |
| --- | --- |
| `test_case_evidence.py` | Exceeded 90 seconds on both trees. The timeout leaves its assertions unresolved. |
| `test_comics.py` | The historical search audit digest differs from the archived value. |
| `test_content.py` | Three assertions about homepage copy, the reply pilot script and visible revision text failed on both trees. |

The course route, checkpoint and cash selection passed on the draft. The remaining 422 unit modules were outside this sequential sample. Four course browser suites were run directly. Full coverage of the 87 browser scripts is unverified.

### Publication criteria

1. Resolve the site checks above and run `python _scripts/local_release_checks.py --full --browser` on the final revision. Keep any request for a release-specific exception separate from the prior #515 decision.
2. Obtain a [qualified reviewer’s decision](poker-teaching-review/README.md) for the matching teaching fingerprint and resolve any corrections. The [observation protocol](poker-beginner-baseline/README.md) requires separate review before sessions. No learning outcome claim is supported yet.
3. After approval and deployment, verify the live entrance, the lesson 2 transition to Study Desk at 320 × 568 and all three offline downloads against the deployed revision.

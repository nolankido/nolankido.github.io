# T12: P01/P02 hand rankings and best-five trainers

Date: 2026-12-03 Pacific. Parent 5ab1aaa73ab8ea0b476f594dd0c831f9c26d3c1d. Source implementation; not deployed.

P01 adds 14 legal heads-up showdowns, both category choices and exact winner/tie, kicker explanation and actual best fives. P02 adds 12 seven-card deals, every one of 21 possible five-card selections scored at build time by the existing T05 Python rules helper. No second browser poker evaluator. All nine categories, wheel, invalid wrap, royal, shared-board ties, kickers, double trips and four multi-optimal deals. Native selects and checkboxes, no timers, accounts, scores, wager or storage. Native answer disclosures remain accessible without scripts. L03/L04 and mixed practice links; existing ten-hand lab and original course retained. Fixed fixtures are separate from the unchanged 199-question bank.

## Checks
- All 28 comparison hand ranks, 12 best-five ranks/counts and 252 subset scores checked using the exact pinned legacy JavaScript evaluator.
- New browser pure functions executed in isolated V8: 3766 assertions passed, 17 optimal physical selections accepted, 235 nonoptimal selections rejected; all 3,402 category/winner combinations checked; invalid selection and payload controls passed.
- Added reproducible Python and Node tests. No complete checkout available (Git DNS failure); Python/Node CLI, full generated-site browser and accessibility checks, full build and Finder/search release gates pending. No qualified teaching review or production deployment. Generated outputs not rebuilt.
- Fixed stale 25-lesson introduction and T10 revision text after T11.

## Scoped Chromium verification
Copied the exact new JS and CSS to a local isolated fixture; git hash-object matched staged blobs 9d6a6b9486c8a5741c1afa303615f5936dbcc68d and 230317d9b65d7926e1807a26bdb6a8a46e5634e4. Independently assembled a two-exercise DOM projection from the renderer's control contract (one kicker comparison and one seven-card builder with two optimal selections). Chromium passed 8/8 viewport/mode combinations (320, 390, 768 and 1440 CSS px, JavaScript enabled and disabled). Keyboard Enter/Space, correct ranking/kicker feedback, both equally optimal physical selections, weaker kicker feedback, clear/reset and focus restoration, native fallback disclosures, no horizontal overflow, minimum 44px button/card-label height and no uncaught page errors verified in that fixture. This does not verify actual Python-generated markup, global site CSS, full navigation, screen-reader behavior, search or production. Full-site browser gate remains open.

T13 may continue isolated development while T12 full integration/release gates remain open.

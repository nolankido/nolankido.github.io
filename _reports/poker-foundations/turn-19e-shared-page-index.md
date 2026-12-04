# T19E: Visible learning-path chooser on every shared lesson page

Date: 2026-12-03 Pacific. Parent 1246690452d7acc3aa4b91dbed6cf4ea2ed59349.

## Problem and implementation

The original course and expanded draft lessons share six routes. Even with the original navigation now pointing to exact short-lesson fragments, a visitor arriving at an unfragmented URL would need to find the appropriate lesson among as many as six expanded blocks.

- Render a visible, native navigation panel before the expanded lessons. It offers a direct original short-lesson link, a full expanded-course dashboard link, and the exact lesson titles, IDs and module names for every expanded lesson on the current page.
- Use the same validated curriculum snapshot and ordered selected lesson records as the lesson renderer, with no additional source load or progress schema change. Reject empty, duplicate, cross-route, unknown-module and planned selections. Escape labels and attributes.
- Require the exact generated chooser in the existing release parity audit. The existing ID collision check includes its two anchors.
- Apply scoped reflow and keyboard-focus styling to the chooser, with 44px minimum-height links and native fragment destinations. No new JavaScript or third-party dependency.

## Verified route coverage

Pinned catalog blob dd202b3295b8074a877eac9ce5db2e1f47cd9d9d.

| Shared route | Expanded destinations |
|---|---:|
| first-decisions | 5 |
| starting-hand-decisions | 6 |
| first-flop-decisions | 6 |
| turn-and-river-decisions | 5 |
| ranges-for-beginners | 3 |
| betting-with-a-purpose | 5 |
| Total | 30 |

A local projection of the pinned curriculum's module and lesson fields rendered all six selectors. Their local lesson links exactly matched the ordered selected records. All 30 expanded lesson anchors appeared once across the six indexes; the 12 additional original-course/dashboard links yield 42 navigation links.

## Tests actually performed

Local Python 3.13.5, using the scoped files recovered from the pinned branch:

    PYTHONPATH=_scripts:_tests python -m unittest test_poker_foundations_release_audit test_poker_foundations_overview.OverviewTests test_poker_foundations_legacy_nav test_poker_foundations_page_batch -q

44/44 passed: 32 previously exercised tests, eight existing page-batch tests, four new index tests. The new checks cover exact native links and order, insertion before lessons, route/module/status boundaries, escaped labels, ID collisions, and release parity rejection of missing, wrong-target or hidden indexes.

Isolated Chromium fixtures used the actual newly rendered selectors and committed CSS, with simplified fixture styling and placeholder target sections, not the actual generated website. All six routes passed at 320px/16px, 390px/32px and 768px/16px: 18/18 cases, 126 link-size measurements, no chooser horizontal overflow. All original short-lesson and local expanded-lesson fragment links were activated with Enter while JavaScript was disabled. The dashboard destination was checked structurally, not navigated to a live site.

Exact locally tested/committed blobs:
- page-batch renderer 7520888fe47dcb8c15061aa9b3315c6a158681fb
- release audit bfdd299355d6e12a77fc649aceb6f22453428803
- page-batch tests abde2883e7ef23eb1a573e3754836e80e2f15ce6
- progress CSS 36a8552bcde4064d24d53e13503f05a6d9ec0db9

## Release boundary

Fresh git ls-remote failed with Could not resolve host: github.com. Full checkout, generated-site rebuild, whole-site audit, full historical/real browser suites, independent teaching review and publication decision remain pending. No question or lesson content, original-course saved-progress material, generated public HTML, search snapshot, merge or deployment changed. Next T19F: prioritize actual complete-checkout validation and correction of concrete observed integration failures; do not keep expanding the curriculum merely because the build environment is blocked.

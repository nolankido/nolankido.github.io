# T19K: Keep reverse navigation in the expanded course

Date: 2026-12-04 Pacific. Previous checkpoint a06a6d0b25cd03040f8495cc5e73165cc32cc630. New substantive candidate 99e77a9d09460ccdbc6687830ff23d4deb6abb55.

## Observed defect and correction

The expanded lesson renderer used the original six-stage map (#beginner-practice) when no previous pilot was available. Consequently the generic "Previous lesson or course map" control in L01 would leave the expanded path after generation. The explicit original short-lesson handoff and original Study Desk remain available separately.

Added a small native previous-destination helper. The first expanded lesson (or a lesson with no available previous pilot) returns to #pf-dashboard. All other previous destinations retain their exact earlier-lesson fragments and now name the previous lesson ID and title. The original six-stage Study Desk is explicitly labeled as such. Existing next-lesson links and the original-course controls are unchanged. No JavaScript, storage schema, lesson version, teaching content or question data changes.

## Actual verification

- Reconstructed the exact pinned standalone lesson-access helper and tests in a local Python directory; old Git blob hashes matched d4ad2cd9eee84c9faf9f759b6e979861fb5af5f0 and b0a590de3d21cf9890a245adb9da9f44dc8587a1. All five baseline tests passed. After the change all eight scoped tests passed, including three new cases for the dashboard fallback, unavailable previous pilot and precise previous label/fragment. Tested and committed blobs match: helper ccaf8b6e7271b6f09dd9edf9a85c1da6cbb66d55, tests b56630fe8012d7bd5feb17d16a64c47b8e26e800.
- Executed the actual revised helper locally with the 30-record ID/title/path/anchor/status field projection read from pinned curriculum blob 49029b10cffe2e40972b9572342bfffdd25fcf15. All 30 previous destinations and labels matched the sequence; reverse traversal visited L30 through L01 exactly once and ended at the expanded dashboard. This was a source-field projection, not the full site renderer or browser.
- Added a full-catalog renderer regression checking both forward and reverse destinations, explicit Study Desk label and original short-lesson handoff. Extended the existing real generated-site continuity browser suite to traverse all 30 reverse links using Enter with scripts disabled and verify that no expanded storage record is written. Both complete-checkout tests remain unexecuted.
- Confirmed curriculum and question-bank blobs are unchanged (bank b19d4ed1f12ae181c96fb6d469f07e0d617d3341). The 30 lessons, 300 questions, 89 recall points and saved progress versions are preserved. The blank independent-review worksheet still links to the unchanged exact source blobs at its previous revision; no independent-review disposition was changed.
- Repinned the T19J hardened launcher without altering its logic. The T19K launcher matches local Git blob 61440fad99074829811d2bddab266ec617e19072 and SHA-256 f3462e586f5f9b8901bc105d0da3d9a710d04a7d873e0ee78af329795412619b. Syntax and CLI help checked. Actual launcher invocation returned 1 and recorded blocked at fetch (Git exit 128: Could not resolve host: github.com). No actual rebuild took place. Windows execution remains untested.

## Release boundary

No complete checkout, generated public output, full integration or browser result, independent teaching review, merge or publication. Use the [T19K launcher](poker_foundations_release_launcher_t19k.py) with a new local workspace and return its actual logs and receipt. The prior T19J receipt regression results apply to unchanged launcher logic; they are not site validation. T19L should address actual build failures or documented teaching-review findings. Further speculative features are lower priority than resolving access to the complete build.

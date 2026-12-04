# Turn 8 release reconciliation

Date: November 29, 2026. Review scope: accumulated seven-turn author, book and AI research candidate. Initial head 1554d3c6677f0570ae134c509c4c99ac76f7cc19; repaired candidate 064f977543eaa69eafd2ffc0adf1a95fc3f30970. Main was b7a354a752da816b11ebf5771b25cd3417ca0f76. Initial comparison was nine commits ahead, zero behind, 58 changed files. GitHub REST reported the draft mergeable; mergeability is not validation.

## Executed checks

- Local git ls-remote failed with "Could not resolve host: github.com"; direct archive retrieval also failed. No full local checkout.
- Reconstructed the committed AFRI verifier and reference JSON locally and verified their exact Git blob hashes: 47ce1d6bd823cf35b04e870c6d4c481579bb8daa and 110dd9dc14fe820ef3d0bf0522ce4808fa5a43f8. Executed the original Python verifier, exit 0. All eleven financial reference calculations, -27.35 basis point Q4 SG&A ratio change, 50.55% membership revenue to operating income ratio and provisional aggregate tuple (144, 165, 12, 15, 14, 15) reconciled. This does not verify raw AI response coding or investment conclusions.
- Bounded connector audit of 13 committed public pages checked unique canonical, title/description parity with JSON-LD and share tags, duplicate HTML ID attributes, sitemap entries, 1,108 internal href occurrences against the complete Git tree, and 111 fragment occurrences targeting sampled pages. No findings in this scope; another 25 fragment-target routes were not inspected. Seven exact source/public blob pairs (six book/collection pages and the author identity JSON-LD) match. Sitemap has 236 locations, all unique. This is a committed-file/regex audit, not HTML5 validation, a full internal-link check, browser testing or evidence of live crawling.

## Committed repairs

- fd7aacf8: migrate outdated book counts and collection inventory in existing tests, distinguish ICM author-confirmed publication from the three earlier exact retailer destinations, and include the new book and research routes in the live indexability sample.
- 064f9775: extend the existing book-click aggregate allowlist and read-only audit to the two existing AI collection placements (eight expected link contracts, seven tracked and one deliberately untracked). Preserve privacy boundaries and negative controls; expand priority receipt coverage to the research pages, reproducibility assets and AI topic image. No analytics events were sent and no click or sales metrics are claimed.

## Release status: blocked

The existing deterministic local release procedure must run from a complete checkout. Rebuild standalone books and main generated outputs; use prepare_local_release to derive the real search audit and run the full unit and browser suite. The stale search snapshot has not been hand-edited. Reconcile any additional historical test or generated output drift. The modified repository tests have not been executed here. No production merge/deployment or actual indexing/search visibility is claimed. No GitHub Actions, new CI service or paid API.

For an existing Windows clone, use git fetch and a detached worktree at the exact current candidate head, then run python _scripts/build_books.py, python _scripts/build.py, and python _scripts/prepare_local_release.py --apply from that worktree. Inspect generated diffs, commit the validated outputs to the candidate branch, and verify the actual public responses after merging. If any check fails, retain its diagnostic and do not treat the receipt as a pass.

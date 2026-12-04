# T19F: Browser acceptance of the original and expanded learning paths

Date: 2026-12-03 Pacific. Parent: 9372b4629bb2522800110dcb814ef820d03f5b73.

## Implemented

Add _tests/poker_foundations_paths_browser.py as a generated-site browser suite. It verifies the native page chooser and the original six-stage course controls independently of the expanded-course progress tests.

The suite is automatically included by the existing committed browser inventory. It requires real generated pages served locally, and does not offer fixture mode or claim release approval. Its planned full-site coverage is six shared routes at 320px and 768px with JavaScript enabled and disabled, 144 local keyboard fragment arrivals, 168 chooser link/target-size checks, 312 original-control href checks, 24 dashboard arrivals and 30 cross-page original-course journey steps. These are intended coverage counts, not observed full-site results.

It verifies exact hrefs, unique visible targets, actual viewport intersection (not merely DOM visibility), lesson identity, visible title, chooser reflow, 44px minimum link height, original start controls, forward/backward route sequences, a menu destination, and absence of page errors.

## Observed results

- Fresh git ls-remote failed with Could not resolve host: github.com. No complete checkout or generated-site rebuild was available.
- Chromium 144.0.7559.96 launched with the installed system executable. A fresh loopback HTTP navigation probe failed with net::ERR_BLOCKED_BY_ADMINISTRATOR. No cross-page generated-site journey was executed.
- The exact new browser helper was exercised in in-memory Chromium fixtures using the six existing T19E rendered chooser fragments and CSS, with synthetic lesson targets and original navigation controls. Both script modes and both viewport widths passed: 24/24 shared-page cases, 144/144 local Enter-activated arrivals, 168/168 chooser links and size checks, and 312/312 original-control href comparisons.
- Five deliberately corrupted fixtures were rejected: wrong chooser href, undersized link, missing target, off-screen lesson heading, and wrong original short-lesson continuation.
- Re-ran the prior scoped Python test selection: 44/44 passed.
- Reconstructed the exact existing release_test_inventory.py (blob 8f3b26ab27886893ddad3c41d0c7789001083c2d). A temporary committed Git fixture confirmed that the new suite is automatically selected and deletion of the committed test is rejected.
- Verified the new committed browser script matches the locally exercised file: blob 06b8da1ebfb00155158c6b571f848f1d82efad64.

## Release boundary and next action

No question, curriculum, generated HTML, production code, or deployment was modified. The new browser suite strengthens release acceptance coverage but does not clear the actual release gates. The release-acceptance checklist now explicitly requires the two-path journey on real generated pages.

Further speculative features are lower priority than executing the existing commit-pinned rebuild on a complete repository in an environment with working GitHub and loopback access. T19G should run that rebuild and address concrete failures, preserving the actual receipt and distinguishing mechanical validation from teaching review and owner release approval.

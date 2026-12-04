# Turn 19B: Generated-site preview and navigation integration

Date: 2026-12-03 Pacific. Parent: cedc65839510a6ff67d16d0fbf2e7684552c6767.

## Goal and blocker

Turn 19B was intended to regenerate the entire site and validate the expanded course. A fresh git ls-remote attempt from the execution environment returned "Could not resolve host: github.com". The complete checkout was not obtained. No full build, generated-output commit, browser suite, teaching approval or publication is claimed.

## Implemented

- Add a read-only --preview option to the existing Poker Foundations release auditor. It uses build.build_outputs(), including the real site's final post-processing, as a single in-memory snapshot. It does not invoke the builder's file-writing main function.
- Preserve the default on-disk audit. Label the input explicitly. Preview never falls back to stale disk HTML, including when a route is missing. Both modes retain exact fragment, roster, asset, and legacy-isolation checks and publicationApproved=false.
- Parse local course links in the complete nine audited route documents, including the course map's manually authored navigation outside the expected lesson fragments. Verify expanded pf-/pfht- anchors and links to required legacy targets against the same snapshot. Reject missing routes, wrong-page anchors, duplicate IDs and explicitly unavailable target IDs. Accept closed native disclosures and percent-encoded fragments. External links and other sitewide link checks are outside this scope.
- Reuse each parsed actual page for its parity and navigation checks. The default release check already invokes this auditor, so the new cross-route validation is included without a new CI service.

## Verified source inventory

At the parent revision, independently read the curriculum, bank, public page registry and course-map source. All six manually authored module-start links exactly match the first lesson of their module. All 384 route references (30 lesson canonical locations, 54 lesson reference entries, 300 question source/derivation entries) exist in the public page registry, spanning 31 distinct routes. This checks registry presence, not served-page availability or teaching correctness. No curriculum or question changes.

Source blobs: curriculum dd202b3295b8074a877eac9ce5db2e1f47cd9d9d; bank 670b90a4ad05e0fce8a9643791a1ce2634152e07; page registry 8fc5cd14ee6542800af15b3f123a75c3639f07d2; map source 84a29913539b59a538483096e94f6d4309071cac.

## Actual test evidence

Reused exact recovered Git blobs and ran the expanded suite in isolated local Python 3.13.5:

    python -m unittest discover -s _tests -p 'test_poker_foundations_release_audit.py' -v

20/20 passed (12 previous, 8 new). New cases cover preview versus stale disk, missing preview route without fallback, wrong anchor outside the expected fragment, wrong route, local/relative/encoded and legacy links, external scope, unavailable/duplicate targets, final-builder adapter and mismatched-root rejection, and non-text output. The preview adapter uses a mock builder in these tests, not the complete production build.

Exact tested Git blobs: helper 588eb17bc5af34db552501d19d355d8202e80d69 (c13d8c8629291505e5c30d65228875d9aa5d8235); tests 9e887e972b228c3aca397413825b4b797a8be0bb (092f876181e1e04a5168e55998952c67615ecae2).

## Next gate

In a complete isolated checkout of the current reviewed head, run:

    python _scripts/poker_foundations_release_audit.py --preview

This uses the real builder. If it fails, retain stdout/stderr and correct the actual errors rather than waiving the gate. If book-generated prerequisites are absent, prepare them using the existing isolated rebuild process. A passing preview must still be followed by the pinned rebuild_release_candidate.py process in release-acceptance.md, default on-disk auditor, full technical and browser tests, independent teaching review, and owner release decision. T19C should be the actual rebuilt-output validation and defect correction turn, not more speculative curriculum expansion.

Current status: T19B scoped integration improvement implemented and tested; full rebuild remains blocked. No generated HTML, question records, merge or deployment changes.

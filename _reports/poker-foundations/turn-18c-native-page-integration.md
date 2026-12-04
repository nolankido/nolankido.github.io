# T18C: Native lesson-page integration and one validated snapshot per page

Date: 2026-12-03 Pacific. Reviewed parent c0f0149c7e763ceb221a8d7f960040faed3902c3. Development branch only.

## Actual verification

Direct git ls-remote failed with "Could not resolve host: github.com"; public archive/raw retrieval also failed. Reconstructed the four exact committed Python files for the JavaScript evidence and gate modules in a local isolated directory. Verified Git blob hashes against the pinned tree: evidence d134476095b5b274ea58dbe4e7a78545f2a59cd2, gate c6f008f7efc59919558a77adef622bca287dc092, evidence tests 2eec7c80ffb86b96f4368256db61f580a68c5d05, gate tests 19df004f913a869cf36baf770c8b2895ddb08588. Executed actual Python 3.13.5 unittest discovery for these two modules: 9/9 passed, including the real Node subprocess tests, in 0.457 seconds.

## Improvements

Before: the lesson decorator loaded and validated the full bank once per page, then every progress panel independently called configuration(), which loaded the same bank again and recomputed the legacy progress revision. The catalog maps the 30 lessons across six existing pages (5, 6, 5, 6, 3, 5 lessons). This yields 36 calls to pf.load in the six-page decoration path, plus 30 calls to legacy progress configuration. After: one load and one progress configuration per page, or six of each, without caching across pages. Theoretical call-count reduction is 83.3% and 80% respectively in this specific path; no full build wall-clock benchmark is claimed. Homepage and separate stylesheet/head checks are not included in these counts.

Extracted the page-batch decorator into a standalone standard-library helper and integrated it into the actual v2 decorator. The helper verifies the exact expected lesson and question anchor roster and order, core versus optional placement, unique generated IDs, no collisions with original-page IDs (including single quotes), exactly one native closed answer disclosure per question, no initially open disclosures, no injected scripts/iframes, and a single unambiguous original insertion point. Original body bytes and normal rendering output are preserved when checks pass. The checks do not replace HTML5 parsing or accessibility/browser tests. Existing callback API remains supported; the progress factory receives the same validated catalog and builds its configuration once per selected page.

New helper and standalone regression tests executed locally against deterministic in-memory lesson fixtures: 8/8 passed in 0.005 seconds. Tested helper blob 6922d0dba2bf9273f6acfc8dde436221770609b5; test blob 737d3bfc6ba4ec52d6f4c18569c27d92f76f7af0. Controls include missing/duplicate insertion markers, anchor collision, reordered/missing attempts, optional boundary, open/missing/repeated/misplaced feedback and injected script. The new full-checkout regression covers all six pages, asserts one validated snapshot and one config per page, compares all 30 progress panels and verifies 300 question disclosures. That full-checkout test is authored but has not been executed.

Combined actual local tests: 17/17 (two recovered existing modules and new page-batch test module). No claim of running the remaining full Python course modules, generated public pages or browsers. No edits to the 300 draft question records, source curriculum, tools or deployment policy. No Actions or public deployment.

Next: execute the remaining complete-checkout course Python tests and real generated-site/browser verification, then independent teaching review. All 300 items remain draft.

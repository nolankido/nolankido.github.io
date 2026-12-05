# Strategic growth sprint: Turn 19, generated-page parity release gate

Date: December 4, 2026 (Pacific). Status: committed read-only early release check, new tests executed locally, real combined branch still blocked from release.

## Checkpoint and objective

Turn 18 already completed the live JSON-LD audit repair, with 28/28 isolated audit-module tests passing and a preserved draft-release status. This turn does not repeat that repair. The original upstream draft heads were rechecked: PR483 e319934e4def688120695ad5f659898822078490, PR484 195c2a44f444bed90461bf6256fb552455e2d62c, PR485 adfd78ad3e306c71d1b1d718141b397d051d1250, all open drafts based on main b7a354a752da816b11ebf5771b25cd3417ca0f76. Current isolated integration branch strategic-integration-turn15-20261204 is 49 commits ahead of PR484, zero behind, 47 modified or added paths.

Fresh local Git preflight still returned "Could not resolve host: github.com", exit 128. Python is available, but html5lib is not installed. Consequently there is no complete local checkout and no basis for declaring the website built or released. Instead of hand-editing generated documents, added a narrowly scoped, fail-closed generated-output parity check to the integration branch.

## Actual committed source and output discrepancies

Read source, generated pages and registered page metadata directly at the isolated integration branch. Fourteen specifically reviewed native links exist once in their authored sources but zero times in the corresponding generated pages. The missing links affect homepage, About, biography, Creative Work, published accounting research, AI in real life, human-judgment note, four poker pages, Projects, AI answer checking and Technology. For example, the published homepage and About page do not yet include the new /books/#icm-book-publication link; the published accounting research page lacks the SSRN source link; the Technology output lacks the new free book-method link.

The home and biography descriptions in _source/pages.json differ from their existing generated HTML meta and JSON-LD descriptions. Existing Find output also lacks the new biography description. These are unresolved source/output drift checks, not evidence of a production bug or ranking effect.

Six standalone book and book-collection source/output pairs have identical Git blob SHA-1 IDs. The authored and generated Person/Book JSON-LD graph also matches exactly. Thus seven narrowly scoped checks are already in sync, while the 14 reviewed link checks, two manifest description checks and one Find description check remain blocked.

The 24-check focused status from connector inspection of the real branch is **7 matching and 17 blocked**. The full Python checker was not executed against a complete real checkout. Individual checks are not distinct broken pages and are not a website readiness percentage.

## Implemented guard

Added three paths to the isolated integration branch:

| File | Final reviewed Git blob |
| --- | --- |
| _scripts/strategic_generated_parity.py | 9744ea1a06a6900c9f4bbc06df4a4bee1d23056f |
| _tests/test_strategic_generated_parity.py | 9469e7d76ab41bac0adf48378b4b4786d3670717 |
| _scripts/local_release_checks.py | b87874acaddb9968e15983585219866faa6d3434 |

The Python check reads only files under the supplied local root. It verifies six exact standalone authored/generated HTML copies, one exact identity graph JSON serialization, fourteen reviewed native source-to-output links, home and bio manifest-to-meta/JSON-LD description parity, and the biography description's Find representation. It emits JSON findings per check, exits nonzero when blocked, and ALWAYS marks release_qualified=false. It creates no files, sends no network requests, and cannot deploy. Source and output checks are intentionally focused; the official full build, search-audit snapshot, internal links, generated Find inventory, HTML5 validation and browser acceptance remain separate mandatory gates.

The strict identity graph parser rejects duplicate JSON members, nonfinite JSON constants and overflowing float values rather than silently treating them as verified data. Valid metadata values are compared after HTML entity decoding. The explicit local release task list now includes this parity check and its synthetic negative controls. Existing release tasks were retained and the task-list edit is exactly reversible.

## Test result and verification boundary

Authoring/testing used a temporary local checkout-shaped fixture with _scripts and _tests folders, and only synthetic source, output, metadata, links and identity content. Ran:

```sh
python -m unittest discover -s _tests -p test_strategic_generated_parity.py -q
```

Result: **15 tests passed, zero failures**. Cases cover the positive synthetic fixture without claiming release qualification, stale and missing book outputs, changed identity, duplicate and nonfinite JSON, overflowing JSON float, missing source or published links, stale manifest, mismatched OG and JSON-LD descriptions, duplicate meta, stale Find, and legitimate HTML entity decoding. Initial local test used colocated files; fixed its import path to use the repository's _scripts directory and reran all fifteen in the checkout-shaped fixture. Both final committed Python blobs match git hash-object results from the locally executed files exactly. All three files were fetched back and matched intended text. A prior 14-test version of the suite and initial parser were strengthened to fifteen tests before recording the completed turn.

The real integration branch has not undergone an actual Python execution of this new checker, full build, full test inventory or live crawl because the full checkout is unavailable. The source/output drift is nevertheless directly supported by the pinned GitHub file contents and detailed connector checks; no pass result was manufactured for those files.

## Required next step

Use a complete local checkout on the reviewed integration branch and the existing standalone, shared and search-audit rebuild workflow. Before rebuilding, the read-only parity tool should exit nonzero and report the known stale generated files. Regenerate shared HTML, Find and the sitemap through the existing builder, not by selecting old output from PR483/484 or manually updating the search-audit count. Re-run the parity gate; it must report zero focused discrepancies but still NOT release qualification. Then run the existing deterministic build --check, local release checks --full --browser, full HTML5 validation, link/schema/sitemap and real audit snapshot checks, and review the isolated acceptance receipt. Only a separate reviewed release decision should cause deployment. PR485 retains strategic redesign candidates to integrate once the combined source baseline qualifies.

No main, prior draft PR heads, production content, user data, research findings, tracking, paid services or GitHub Actions workflow changed in Turn19. No measured traffic, search, ranking or sales improvement is claimed.

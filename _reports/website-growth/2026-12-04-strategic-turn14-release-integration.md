# Strategic growth sprint: Turn 14, technical integration readiness

Date: December 4, 2026 (Pacific). Status: verified integration inventory and tested read-only preflight; no merged release or deployment.

## Current release graph

All three PRs are open drafts based on main b7a354a752da816b11ebf5771b25cd3417ca0f76.

| PR | Reviewed head | Commits | Changed files |
| --- | --- | ---: | ---: |
| 483 | e319934e4def688120695ad5f659898822078490 | 27 | 60 |
| 484 | 195c2a44f444bed90461bf6256fb552455e2d62c | 39 | 123 |
| 485 (before Turn 14) | 03dd51cf3edbfab02c3458b3fbc372bc526e0a39 | 59 | 59 |

GitHub compare between 483 and 484 reports diverged, 39 ahead / 27 behind with the common main base. The changed-path intersection is 33: three builder/audit scripts, eleven authored source files, seven test files and twelve generated/public files. There are 27 paths unique to 483 and 90 unique to 484. PR 485's reviewed paths are report-only and have no changed-path overlap with either. This establishes overlapping work, not the exact count of textual merge conflicts; mergeability against main is not mergeability against the other draft. No merge was attempted.

## Integration inventory and executable guard

The [release manifest](turn14-integration/release-manifest.json) (blob 40f5d739f589b73206da8b7ebed32e1c344b526b) maps eleven existing source/download destinations with eighteen reviewed replacement variants, and ten proposed new assets (six CSS, four blank AFRI toolkit assets). Each variant records the original and candidate Git blob; each new asset records the staged Git blob. The manifest lists all 33 overlaps and remaining manual integration work, including shared site copy, Person graph, navigation, asset inclusion, test registration and generated output.

The manifest deliberately retains both reviewed options where earlier branches differ. A match to PR 484 is not permission to discard PR 483 changes. For the Projects, One Workflow at a Time and Hold'em sources, preserve the PR 483 changes and use that variant only if the reconciled bytes still match. For the four shared strategic source targets (home, about, catalog, AI Works), reconcile both earlier releases before reapplying the strategic design if needed. For the ICM, AI research and AFRI routes, gate strategic links until the prior release is qualified and verified serving. The latest Turn 13 AFRI series candidate already contains Turns 11 and 12 edits; do not apply obsolete full variants sequentially. Preserve access to the historic proposed protocol when releasing its revision. CSS names for shared-builder pages are proposed destinations; check the final builder/stylesheet integration. No authentic portrait was supplied; no portrait or book-cover asset is assumed.

The [read-only Python preflight](turn14-integration/release-preflight.py) (blob 01bf0eedf3671e767b0f3b0903585f009a9f045a) inspects working-tree bytes in two supplied local roots. It computes Git SHA-1 blob hashes, refuses missing or changed candidates, missing or drifted destinations, ambiguous matches, conflicting new asset bytes, duplicate targets and invalid relative/symlink paths. It prints a JSON disposition per target and returns nonzero on a blocked inventory. Even a successful hash review sets release_qualified=false and lists manual gates. It does not apply changes, authenticate the manifest, resolve conflicts, inspect branch ancestry, check a complete worktree, verify semantic equivalence or qualify deployment. Reconfirm the reviewed refs and cleanliness independently. Run only against trusted local checkouts and the reviewed manifest.

## Verification

Ten structural manifest checks passed. All 46 pinned hash comparisons matched: 36 original/candidate pairs counted as 18 variants x 2 reads, plus ten assets. The first six reads were marked reverified in the manifest; the remaining 40 were independently confirmed in subsequent bounded connector batches against the pinned revisions. The manifest's earlier per-entry provenance labels are retained; this report supersedes their verification timing. An initial oversized connector batch exceeded the per-call limit before writing; smaller batches completed successfully. No observed mismatch remains in the pinned hash inventory. This does not establish the final merged file contents.

The [regression suite](turn14-integration/test-release-preflight.py) (blob b16ceb0d7ef8b1131f5fc5f5e5a45f40e03fbb3e) ran 13 end-to-end CLI tests in temporary local directories: exact match, already-applied/identical assets, stale source, missing destination, changed candidate, missing asset, asset collision, ambiguous variant, duplicate target, parent path, absolute path, symlink and schema version. All passed (no skips), including preservation of the synthetic file bytes and nonzero failure exits. Both the committed script and test blobs match the locally executed files. All new artifacts were fetched back exactly after commit. The full 21-file manifest was not executed against a real reconciled checkout.

A fresh local Git probe failed with exit 128, Could not resolve host: github.com. Git 2.47.3, Node v22.16.0 and Python Playwright were available; html5lib was not installed. No local clone, actual merge, full build, full HTML5/browser acceptance, search audit regeneration or live byte check completed.

## Release sequence

1. Obtain a complete local checkout with working GitHub resolution and the existing test dependencies. Reconfirm all four reviewed commit refs and retrieve the existing owner-reviewed rebuild/acceptance tooling. Do not bypass it or replace it with this hash checker.
2. Reconcile PR 483 and PR 484 on an isolated nonproduction branch, retaining both unique sets and reviewing all shared paths. Resolve authored sources, manifests, builder/audit contracts and existing tests first. Preserve the existing main-safe reader destinations, exact author/Book identities, evidence disclosures, three existing retail anchors, candidate ICM evidence limitations, source-backed dates and both audit contracts. Review all 33 overlap paths; no blind ours/theirs merge.
3. Generate public outputs using the existing book and shared build pipeline rather than selecting arbitrary conflicting copies of index.html, Find, sitemap, identity graph or audit snapshots. Reconcile source/output parity and run full local acceptance for this baseline.
4. From the repository root of the strategic staging checkout, run the read-only preflight with the separately reconciled checkout as its target. Any drift, missing file or ambiguous candidate means reapply the reviewed change against the current source and record new reviewed hashes; do not force a stale full-file replacement. A hash match alone is not semantic approval.
5. Integrate site-wide navigation and approved shared copy together with scoped CSS and page candidates. Standalone book documents are handled by their own builder; keep their exact existing versioned CSS links. Shared pages use page-ID-based inclusion with content-derived version strings. Preserve navigation, local IDs, source-backed schema, book links and correct evidence status. Include only approved blank toolkit downloads. Test the actual Node toolkit CLI separately, as Turn 13 did not verify that wrapper end-to-end.
6. Run the existing deterministic build/rebuild and actual search-audit workflow. The inspected PR 484 rebuild script invokes _scripts/build_books.py, _scripts/build.py and _scripts/prepare_local_release.py --apply inside a detached worktree with receipt. Run the existing _scripts/local_release_checks.py --full --browser after required dependencies are installed and the actual search snapshot is regenerated. Review registered tests, HTML5 parsing, source/output parity, all internal links and fragments, no-JS/keyboard and mobile/enlarged-text journeys, versioned assets and all generated diffs. Do not manually edit audit counts, force test success or enable Actions.
7. Only after a separate reviewed release decision and successful baseline deployment/live verification, enable strategic links to research/ICM routes that were previously draft-only. Confirm the served routes, assets, canonicals, sitemap and production bytes; verify indexing and real outcomes separately. Use recorded pre-release refs and owner-approved rollback if needed.

## Commands for local review

From the strategic staging checkout root (substitute the path to the reconciled checkout):

```sh
python _reports/website-growth/turn14-integration/test-release-preflight.py
python _reports/website-growth/turn14-integration/release-preflight.py --manifest _reports/website-growth/turn14-integration/release-manifest.json --staged-root . --checkout /path/to/reconciled-checkout
```

These commands are read-only with respect to both checkouts. The tests create temporary synthetic fixtures only. The existing release builder is separate and may write generated outputs in its isolated worktree.

No main ref, production content, generated site assets, actual study data, tracking, paid service or workflow changed. No measured traffic/ranking or conversion lift claimed. PR 485 remains draft.

Recommended continuation: start nonproduction reconciliation of the two earlier releases, initially the authored-source and registry overlaps, with an explicit combined diff and acceptance tests; retain the strategic growth draft until the reconciled base is qualified. The exact original numbered strategic roadmap remains unavailable.

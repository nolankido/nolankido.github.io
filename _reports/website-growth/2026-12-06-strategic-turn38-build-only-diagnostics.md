# Strategic Turn 38: isolated build-only diagnostics

December 6, 2026. Nonproduction integration commit 62e6c886eada3738a4259ebf563104771e74d116, tree 25a0beb58d71788f546e81915c0eeea15fe8ee1e; parent 0a84f6943688c83e85670cfaeece04583b3ae374. No authored public content, generated output, audit snapshot, main or production changes.

## Improvement

The full validation launcher requires the pinned HTML5/browser packages and browser preflight before invoking the rebuild. A complete checkout could therefore remain ungenerated when only optional test dependencies are missing. Add an explicitly non-release-qualified build-only diagnostic mode to the existing isolated rebuild, rather than a second website generator.

- Existing deterministic book and site builders run in a new detached worktree pinned to the reviewed commit. Both official --check commands then run.
- A new receipt is mandatory. Record the generated Git tree; refuse changes to protected _source, _scripts, _tests or _reports paths, and refuse a different tree after the check commands. The original checkout and its staging index remain unchanged in the fixture tests.
- Successful build-only execution returns exit 2 and status built_not_qualified, release_qualified=false and deployment_verified=false. It records generated_tree, never validated_tree or acceptance_baseline. Exit 1 indicates a blocked execution. No full acceptance or audit rewrite occurs in this mode.
- The existing default full acceptance path remains intact. New tests are registered with the manual local release runner.
- The pinned handoff now supports --build-only, skipping the HTML5/browser dependency and capability preflights only in this explicitly incomplete mode. It retains complete checkout verification and separately validates the receipt. The normal release receipt checker rejects a build-only receipt.

## Executed verification

- 10/10 new build-only test methods passed locally, exercising real temporary Git worktrees with synthetic builder/acceptance subprocesses, exit code 2, protected source and audit mutations, check failure/mutation, mandatory receipt, original checkout/index preservation, and representative default-mode success/failure receipts. Exact tested script/test blobs 240ad9d5e706e40f4911e912584dbc3e9139f243 and 061a5f3379ee218f28d808f7e79bb9a0489e0a36. The preexisting full-checkout release suite and original rebuild test module were not executed this turn.
- All three integration paths verified on commit readback. Complete tree contains 2,472 tracked blobs and zero repository-authored workflow files.
- 24/24 handoff tests passed, including the original 18 and six build-only receipt/dispatch controls. Actual full launcher exited 1 at the dependency preflight: Playwright 1.57.0 instead of 1.55.0, standalone html5lib 1.1 absent. Actual build-only launcher exited 1 at clone because github.com could not resolve. Both retained a blocked preflight JSONL record. The actual site's builders did not run.
- Updated three-entry handoff ZIP checked against exact local file bytes, 8,431 bytes, SHA256 34094031a7100365c35f83d24a8cfac29236e8930fa873ad56ae15d6bb3f6370. The report branch preserves earlier pins as history.

## Next actionable release step

Extract the new handoff on a computer with Git, Python 3.10+ and network access, or supply an existing complete clean checkout at the exact pin. Run python validate_candidate.py --workspace ./turn38-build --build-only to diagnose actual generation even before installing browser dependencies. Inspect build-only.jsonl, preflight.jsonl and retained worktree; exit 2 is not release acceptance. After installing the existing pinned test packages and browser, run python validate_candidate.py --workspace ./turn38-validation (a separate new workspace) for full acceptance. Preserve actual failures and receipts for diagnosis. No merge or deployment from a partial checkpoint. Full regeneration of the Decision Center, book, contextual links, sitemap, Find and search audit, full tests, and separate post-release public GET receipts remain mandatory. Do not continue adding speculative features or repeating handoff-only turns in place of actual build evidence. No Actions, new infrastructure, tracking or paid services.

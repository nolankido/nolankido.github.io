# Strategic Turn 40: consolidated release regression checkpoint

December 6, 2026. Reviewed integration commit 9a806cb4f961bf1adb27c65e5b6d27aa333d9177, tree 8b2a5b666d5a5fe05348932452b70e0984dbe546. Keep this integration pin unchanged. The Turn 39 handoff remains current. This is a qualification checkpoint, not a new public-content or release-script change.

## Executed local regression evidence

Reassembled the existing local fixture files and the original worktree regression module from the pinned repository. All eleven repository files (three Python helpers, six test/support files, historical sitemap and current sitemap) matched their Git blob identifiers in the actual integration tree; all three handoff files matched the draft report branch. The original worktree test reconstruction was corrected until its exact blob matched b85da2c500f941308866c14fc393ce599d1280d5 before execution.

The first combined invocation exceeded the local execution timeout; it was not counted as a completed run. Re-ran the suites in bounded completed batches, all with exit 0 and no skips:

| Scope | Passed |
| --- | ---: |
| Reviewed sitemap inventory | 10 |
| Exact generated output bytes and safe paths | 13 |
| Strategic generated parity | 31 |
| Build-only worktree controls | 10 |
| Original isolated rebuild and acceptance-tree controls | 16 |
| Pinned handoff | 24 |
| Total | 104 |

The worktree suites use actual temporary Git repositories and synthetic builder/release subprocesses, not the complete site generator. The other suites exercise the checked-in helper logic, temporary files, historical sitemap evidence and synthetic fixtures. This is a cumulative rerun of targeted tests, not the full historical site suite or browser acceptance. No additional public content, code or generated output changed. In particular, the original 16 acceptance/worktree tests now have a fresh successful run against the Turn 38/39 rebuild code.

## Observed candidate and environment

Authenticated recursive tree readback: 2,474 tracked blobs; zero repository-authored workflows; all four investment tool source/output pairs match. The intended hub output is absent, and the standalone workflow book source/output pair is still stale. The actual current sitemap was parsed locally from its previously reconstructed, blob-verified bytes: 236 URLs, with exactly one missing reviewed canonical (the Decision Center) relative to the independent 237-URL release contract. The intended count is not a claim of observed regenerated output or indexing.

Actual pinned launcher attempts: build-only exit 1 at clone (could not resolve github.com); full exit 1 at dependency checks (Playwright 1.57.0 rather than 1.55.0 and standalone html5lib 1.1 absent). Both preflight JSONL records have status blocked and deployment_verified=false. Neither actual generator ran. The main commit remains b7a354a752da816b11ebf5771b25cd3417ca0f76. No live requests, deployment or merge.

## Next executable action

Freeze the integration pin rather than repeatedly repinning handoffs or changing code without a real build result. Use the existing Turn39_Release_Validation_Handoff.zip (8,432 bytes, SHA256 92a61a7f81d99b5e67521f4f768d520600802db8e3a3fe13d3d4d978f9be8100). On a capable local computer, extract it and run:

    python validate_candidate.py --workspace ./turn40-build --build-only

Retain preflight.jsonl, build-only.jsonl (if produced), console output and detached candidate worktree. Exit 2 means generated and checked, not release-qualified. After installing pinned requirements and Chromium, run full validation in a separate workspace:

    python validate_candidate.py --workspace ./turn40-validation

Share the actual failure output or completed acceptance receipt for the next diagnostic turn. Alternatively, a complete local checkout of the reviewed commit with Git history would permit the deterministic builders to be investigated offline; a source-only ZIP is insufficient for historical release tests. Full generation, search audit, HTML5, full unit/browser acceptance, reviewed generated delta and separate post-release public GET receipts remain required. Do not merge or deploy from these partial results. No Actions, new infrastructure, tracking, paid services or generated edits.

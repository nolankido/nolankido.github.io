# Turn 39 local release validation handoff

This validates the exact isolated Turn 39 integration commit. It does not publish, push, merge, enable workflows, or alter an existing source checkout. The combined website is not yet release-qualified.

Reviewed candidate:
- Commit: `9a806cb4f961bf1adb27c65e5b6d27aa333d9177`
- Tree: `8b2a5b666d5a5fe05348932452b70e0984dbe546`
- Branch: `strategic-integration-turn15-20261204`
- Tracked files: 2,474 regular Git blobs

## Optional: build-only diagnostics before installing browser dependencies

With Git, Python 3.10+ and a complete checkout (or network access to clone it), run:

```sh
python validate_candidate.py --workspace ./turn39-build --build-only
```

This uses the original deterministic book and site generators, then both `--check` commands, in a new detached worktree. It skips only the test-dependency and browser preflights and full acceptance. It still verifies the exact commit, tree and complete checkout. Review `turn39-build/build-only.jsonl`, `turn39-build/preflight.jsonl` and the retained `turn39-build/candidate` directory. Exit 2 and `built_not_qualified` mean both builds and checks finished but the release is NOT qualified. Exit 1 means blocked. Do not commit or deploy the generated candidate merely on this result. Authored inputs, tests, scripts and the existing search-audit report must remain unchanged. Once test dependencies and browser access are available, run the full validation below in a separate new workspace.

## Full acceptance on a computer with Git, Python 3.10+ and normal browser/network access

Create a fresh virtual environment and activate it. For example, on Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
```

On macOS or Linux:

```sh
python3 -m venv .venv
source .venv/bin/activate
```

Install the exact existing test dependencies and their browser (these are explicit user-run commands, not actions performed by the launcher):

```sh
python -m pip install playwright==1.55.0 html5lib==1.1
python -m playwright install chromium
```

From the extracted handoff directory, run:

```sh
python validate_candidate.py --workspace ./turn39-validation
```

The workspace must not already exist. Alternatively, supply `--existing-checkout` pointing to a clean, complete checkout whose HEAD is the pinned commit. The workspace must be outside that checkout. The launcher checks dependencies, all tracked file hashes, commit ancestry, shallow/partial clone status, the exact tree and the existing browser capability preflight. It then invokes the existing pinned detached-worktree rebuild and full acceptance pipeline. The reviewed commit includes historical test fixtures, so a source ZIP or shallow clone is insufficient. Local acceptance is not deployment verification.

Inspect `turn39-validation/preflight.jsonl`, `turn39-validation/acceptance.jsonl` (if created), and the retained `turn39-validation/candidate` worktree. A blocked or interrupted run is not a pass. Do not merge or deploy based on partial evidence. Review the regenerated changes and validated tree separately before any release decision.

The new sitemap membership regression preserves the November 21 historical sitemap and explicitly lists seven reviewed additions. The expected 237 routes are a release contract, not an observed regenerated sitemap or search-engine indexing result. If generation or validation stops, preserve the worktree and share the actual error and JSONL receipts for diagnosis.

Run the launcher's offline regression suite with `python -m unittest -v test_validate_candidate.py`.

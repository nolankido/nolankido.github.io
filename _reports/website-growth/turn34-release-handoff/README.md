# Turn 34 local release validation handoff

This validates the exact isolated Turn 34 integration commit. It does not publish, push, merge, enable workflows, or alter an existing source checkout. The combined website is not yet release-qualified.

Reviewed candidate:
- Commit: `bb3401dc75ab0355f702dbd75079a6c548b29c41`
- Tree: `86385abb3e9b2a77259ab42921efac5855b41f8f`
- Branch: `strategic-integration-turn15-20261204`
- Tracked files: 2,468 regular Git blobs

## Run on a computer with Git, Python 3.10+ and normal browser/network access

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
python validate_candidate.py --workspace ./turn34-validation
```

The workspace must not already exist. Alternatively, supply `--existing-checkout` pointing to a clean, complete checkout whose HEAD is the pinned commit. The workspace must be outside that checkout. The launcher checks dependencies, all tracked file hashes, commit ancestry, shallow/partial clone status, the exact tree and the existing browser capability preflight. It then invokes the existing pinned detached-worktree rebuild and full acceptance pipeline. The reviewed commit includes historical test fixtures, so a source ZIP or shallow clone is insufficient. Local acceptance is not deployment verification.

Inspect `turn34-validation/preflight.jsonl`, `turn34-validation/acceptance.jsonl` (if created), and the retained `turn34-validation/candidate` worktree. A blocked or interrupted run is not a pass. Do not merge or deploy based on partial evidence. Review the regenerated changes and validated tree separately before any release decision.

Run the launcher's offline regression suite with `python -m unittest -v test_validate_candidate.py`.

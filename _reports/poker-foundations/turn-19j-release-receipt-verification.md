# T19J: Fail closed on incomplete release receipts

Date: 2026-12-04 Pacific. Previous branch checkpoint: 2bd8f2a5e86c8d1c9fabf72c084b7293f59ba1f2. Substantive course candidate remains d14494c5a80074fb0dffd2876b554a9c7f2dbba3.

## Observed defect

The T19I standalone launcher checked only the final receipt row. Reproduced a false technical pass using a committed local Git fixture whose replacement rebuild script wrote a single finished/pass receipt and never created a candidate worktree. The actual old launcher returned exit 0, reported technical-pass, and the candidate directory did not exist. This was a synthetic failure reproduction, not an observed production rebuild result.

## Correction

The [T19J standalone release launcher](poker_foundations_release_launcher_t19j.py) supersedes the T19I launcher while retaining the same substantive candidate pin. Require all nine receipt rows in the exact version-1 sequence: initial metadata, creation of the detached worktree, start/pass pairs for book build, site build and full local release preparation, then a matching terminal pass. Reject missing, inconsistent or reordered receipt events and mismatched revision/worktree metadata. Require a real detached candidate, its correct repository root and Git common directory, the reviewed HEAD, and Git porcelain status matching the recorded status. Continue to refuse existing workspace directories and preserve logs and blocked status. No deployment, new service or workflow.

Git blob 9490cb8e16c269565d651c2b5cd22afd4cd5070d. SHA-256 a248e403ae29cf37dfac34d7e615e2f7a1e4684cf156cf1be5e90a3f135f560a.

## Actual verification

Local Git 2.47.3 and Python 3.13.5. All 13 [local regression tests](test_release_launcher_t19j.py) passed in 31.912 seconds. Tested the actual pinned rebuild helper (Git blob 46af816b7a40529695b567bd3bcf5a10384f0a48) with real temporary repositories, detached worktrees and synthetic book/site/validation subprocesses. Positive control used the unchanged helper. Negative controls used deliberately corrupted receipts and candidate state, including terminal-only evidence, missing/reordered stages, wrong path or SHA, missing candidate, changed Git status or HEAD, branch attachment, foreign checkout, actual failing build subprocess, and preexisting destination protection. Exact tested launcher and regression blobs were read back from GitHub; test blob 8f111451acf0fc13f9feb0e24cf345be3fd68426.

The T19J launcher was also executed against the actual GitHub candidate. Fetch exited 128: Could not resolve host: github.com. It correctly returned 1, recorded blocked at the fetch step, and performed no rebuild. Windows execution remains untested.

The check establishes receipt sequence and worktree consistency, not cryptographic proof that arbitrary receipt-producing code ran correctly, or that generated file bytes cannot change while retaining the same Git status. The actual site, complete Python/Node suites, generated-site browser checks, teaching review, and owner publication decision remain outstanding.

## Run the current launcher

Download the launcher from this directory (or the conversation download). In a shell with Git, Python, and the existing repository test/browser dependencies installed, run:

```powershell
python .\poker_foundations_release_launcher_t19j.py "$HOME\pf19j-release"
```

Use a new workspace directory. Return the launcher-status.json, release-console.log and, when present, release-receipt.jsonl for diagnosis. Preserve the candidate worktree and review generated diffs. Do not interpret a fixture pass or a valid technical receipt as independent teaching approval or authorization to publish.

From a complete development checkout the standalone fixture suite can be rerun with:

```text
python _reports/poker-foundations/test_release_launcher_t19j.py -v
```

## Boundary and next action

This documentation/standalone-handoff change does not modify the substantive candidate, lesson or question data, generated website, production code or independent review worksheet. No merge or deployment. T19K should address actual build logs or demonstrable remaining failures rather than add curriculum.

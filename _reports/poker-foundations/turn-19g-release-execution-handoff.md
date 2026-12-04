# T19G: Release execution handoff

Date: 2026-12-04 Pacific. Reviewed technical candidate: 63f9cfbff9a7d996eb3b35668991d0838a747514.

The fresh direct git ls-remote and an actual invocation of the new standalone release launcher both failed at GitHub access (exit 128, Could not resolve host: github.com). No complete checkout was obtained, and no site rebuild, generated-page browser validation, merge, or deployment occurred. The launcher preserves the blocked status and console output.

A standalone Python launcher was produced as a conversation download (poker_foundations_release_launcher.py, SHA256 4be41ea5f6f11e719d32d63c29ef84532ccaaf34a2c4079b17823bd647aff824). It pins the above candidate, clones only the named branch into a new workspace, refuses mismatched HEAD before building, invokes the existing isolated rebuild script, captures the full console log, and requires a matching completed technical receipt. It never deploys. Existing directories are refused. It assumes Git, Python and the repository's existing test/browser dependencies are installed; no automatic installation. The launcher was syntax-checked and six local Git fixture tests passed (successful receipt, head mismatch, failed subprocess, absent receipt, wrong receipt, existing workspace). The fixture runner was synthetic, not the actual site. Windows execution has not been tested.

The substantive source candidate remains the above pin. This report is a documentation-only checkpoint; to execute the launcher after this checkpoint, use the direct pinned-worktree method below, or use the downloaded launcher with its PIN updated to the explicitly reviewed current branch head. Do not silently accept a newer revision.

## Direct execution on an existing local repository

From the local repository root, in PowerShell, after ensuring Git/Python and the repo's existing dependencies are available:

```powershell
git fetch origin poker-foundations-t01-baseline-2026-12-01
if ($LASTEXITCODE -ne 0) { throw "Fetch failed" }
git worktree add --detach ../pf19g-reviewed 63f9cfbff9a7d996eb3b35668991d0838a747514
if ($LASTEXITCODE -ne 0) { throw "Worktree creation failed" }
Push-Location ../pf19g-reviewed
try {
    python _scripts/rebuild_release_candidate.py --worktree ../pf19g-candidate --expected-head 63f9cfbff9a7d996eb3b35668991d0838a747514 --receipt ../pf19g-receipt.jsonl 2>&1 | Tee-Object ../pf19g-console.log
    if ($LASTEXITCODE -ne 0) { throw "Release checks failed; inspect receipt and console" }
} finally { Pop-Location }
```

All destination paths must be new. Review and retain the receipt, console log and generated diff. A passing technical receipt does not establish independent teaching review or authorize publication.

## Next step

Do not continue speculative feature turns while the environment blocks the full build. Obtain actual release output from the pinned candidate, correct observed failures, and preserve independent instructional and owner approval gates.

# T19T: Offline release execution from a full local repository

Date: 2026-12-05 Pacific. Parent checkpoint `f107688dec6aface05ae34ac7ec999d7622bef71`. Substantive site candidate remains `0f86971313c14a69125259a1e758731ad50162d0`.

## Observed blocker and scope

The branch was 150 commits ahead of main and zero behind at the start of this turn. Fresh native `git ls-remote` exited 128 with "Could not resolve host: github.com"; the complete course checkout was not available in the execution environment. The GitHub connector does provide individual repository files and commit metadata, but that is not an actual full checkout. T19S explicitly prioritized complete rendering and historical compatibility. Rather than change more lessons or weaken historical tests, this turn adds a supported local-source path to the existing pinned release launcher.

## Change

[Standalone T19T launcher](poker_foundations_release_launcher_t19t.py) preserves the T19S pin, default GitHub fetch, exact receipt validation, detached-worktree identity and status checks. With `--local-repo`, it reads committed objects from an existing full local repository or bare repository, refuses a shallow source or a missing pin, uses only the local file transport for the explicit fetch, preserves the pin's history rather than requesting depth 1, and verifies the copied repository is not shallow. The selected source must be its root; the output workspace must be new and outside the source. It does not switch the source branch, copy dirty working files, push, merge or deploy. The status records sourceMode. A local full repository containing the pin and the existing test prerequisites are still needed. The option does not manufacture missing Git objects or repair network DNS.

Run from a shell with Python and Git, after making the standalone launcher available:

```text
python poker_foundations_release_launcher_t19t.py /path/to/new-release-workspace --local-repo /path/to/existing-full-repository
```

The workspace parent must already exist. For ordinary GitHub access, omit the option. Inspect the console log, JSON status, full receipt and retained candidate worktree. Do not interpret a failed or missing receipt as a pass. Even a technical pass is not independent teaching approval or permission to publish.

## Actual native validation

Python ran eight new Git integration tests (8 passed) against synthetic local repositories using the exact existing rebuild helper (Git blob `46af816b7a40529695b567bd3bcf5a10384f0a48`) and three deliberately synthetic build/release scripts. Covered exact older pin rather than newer HEAD, full history, unchanged source branch/refs/dirty files, ignored untracked source file, actual isolated generated fixture output and four-step receipt; bare-repository input; missing pin; shallow source; subdirectory source; nested workspace; non-repository; and a genuine failing fixture build that returns blocked and retains the failed receipt. CLI help also passed. Test command from the full repository root:

```text
python _reports/poker-foundations/test_release_launcher_t19t.py -v
```

Locally tested launcher Git blob: `7c648754aa1a5bdb41b33db275a476ad5cd7668e`. Test Git blob: `502b506a20706d9efae47d72bba7cb59f37dba10`. Original T19S launcher was recovered and matched `02bfb8a9b77c5bd86310ca1761a2c4bf52df27f3`.

## Release boundary and T19U

No course source, curriculum, question bank, generated HTML, historical baseline, history adapter or independent-review worksheet changed. The 421-anchor generated-home contract remains expected, not verified by a complete render. No full course/site build, historical compatibility result, generated-site browser regression, independent teaching approval or publication is claimed. Windows execution and partial-clone input have not been tested; use a complete local repository with all required objects.

T19U: run the actual pinned release validation from a full checkout (using the new local-repository option if appropriate), inspect the retained build outputs and real failures, reconcile exact historical source/output differences while preserving the frozen predecessor, and rerun the complete gates. Keep new course expansion paused.

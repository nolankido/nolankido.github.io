# Strategic Turn 39: exact generated output bytes

December 6, 2026. Nonproduction integration commit 9a806cb4f961bf1adb27c65e5b6d27aa333d9177, tree 8b2a5b666d5a5fe05348932452b70e0984dbe546; parent 62e6c886eada3738a4259ebf563104771e74d116. No source content, generated site files, search-audit snapshot, main or production changes.

## Concrete defect and improvement

The main builder previously compared target.read_text(encoding='utf-8') with intended output strings. Universal-newline translation could hide CRLF-only drift: the actual bytes did not match, yet --check passed and ordinary generation did not repair the file. Invalid UTF-8 in an existing generated target could also prevent regeneration. Replace the existing write/check loop with a small standard-library exact UTF-8 byte synchronizer. Encode intended strings and compare actual bytes, leave exact files untouched, report missing/stale files in check mode without writing, and write the intended bytes only in build mode. The generated output dictionary, ownership and existing orphan-page guard are unchanged.

Preflight all requested output paths and bytes before writing: reject absolute or parent-traversing paths, symlinked targets/ancestors, nonregular and hardlinked targets, file/ancestor collisions, and invalid intended encodings. This deliberately treats hardlinks as unsafe for this local generator. The helper is not an atomic multi-file transaction or protection against concurrent writers; the full release gate still applies. No new dependency or builder.

## Executed verification

- 13/13 local helper regression methods passed, no skips, using temporary files. Cases include CRLF-only drift and repair, invalid UTF-8 target repair, intended CRLF preservation, unchanged-file timestamp preservation, missing check-only outputs, idempotent build, invalid later path/encoding leaving earlier files untouched, output/ancestor collisions, symlink and hardlink rejection and nonregular paths. Exact locally tested blob identifiers abad51cf3b7602ba1e76e6e7ee6711c77a259642 and c827e787db63d121eda94259e1f5c86140d45339.
- Executed five bounded CLI outcomes with byte-verified original and revised main() excerpts (8f2f0b5711f175456dbad3c80f680f4e04769ac9 and 9faf2f41af6f167dc0ca0b703504c33bbca9060f) and a synthetic build_outputs dictionary. Old check incorrectly returned 0 for CRLF drift; new check returned 1 without writing; new build returned 0 and repaired exact bytes; repeated check returned 0; original orphan guard returned 1 without changing an earlier file. This tests the CLI control flow and actual helper, not the full generator or checkout.
- All four integration paths verified after committing the new helper, regression suite, generator wiring and existing manual runner entry. Complete recursive tree contains 2,474 tracked blobs and no repository-authored workflow files. The full local suite and generated-site acceptance were not run.
- Repinned the existing Turn 38 handoff; all 24 launcher unit tests passed. Full attempt actually exited 1 at dependency preflight: Playwright 1.57.0 instead of 1.55.0 and standalone html5lib 1.1 absent. Build-only attempt actually exited 1 at clone because github.com could not resolve. Both blocked receipts were retained locally. Three-entry handoff ZIP verified byte for byte (8,432 bytes, SHA256 92a61a7f81d99b5e67521f4f768d520600802db8e3a3fe13d3d4d978f9be8100).

## Remaining gate

Actual complete checkout, deterministic regeneration, search audit, HTML5, historical unit and browser suites and separate post-release live receipts remain outstanding. Run the pinned handoff on a capable local computer. Build-only mode never grants release acceptance. No generated page was edited by hand, no new tracking or paid service, no Actions, merge or deployment. The highest-value next step requires actual builder output or failure evidence rather than additional feature or handoff churn.

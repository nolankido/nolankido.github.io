# T19Z: Verify current and archived original-course progress compatibility

Parent checkpoint `d52dd0a8cb2c98a6db03dc330770c391f357e3b4`. Substantive candidate `f25380371f3653493ce3b9a562bfab7e822cf194`.

## Findings

Native git ls-remote again exited 128, unable to resolve github.com. The existing expanded-progress Python tests substitute the archived v1 configuration; the registered JavaScript progress suite also uses that fixture. Those checks do not exercise the real current original-course config adapter. The archived Study Desk output at T04 commit d59e8ea3f978a47101913ce6d03d1be0f794fd40, blob af6dd89c10e6c8eb954739a612147bf4407b2d35, embeds revision 93ce9518282713365b4c91e0af0469fa0e6c397b40be1506006f0acbd88b95fe. Its six IDs/titles and fourteen destinations match the original fixture.

Read all thirteen exact material inputs named by poker_progress.config. Their Git blob hashes independently matched the fetched bytes. Reproduced the source's sorted, compact UTF-8 JSON and SHA-256 recipe in the connector JavaScript environment (verified ASCII keys and integer JSON numeric literals; hash implementation checked against standard abc vectors). The resulting current revision is 1a0d2903e1e343f983ab3681321599cefcf66c6532c8ae3ac046924b67b885c5. All thirteen input blobs and the committed Study Desk HTML are identical at the existing main base b7a354a752da816b11ebf5771b25cd3417ca0f76, T04, and the T19Y checkpoint. This is inherited source/output drift, not a new change to the original lesson materials. All six lesson IDs/titles and fourteen destinations agree across the two configurations. The actual Python adapter has not been run on the complete checkout.

## Improvement

Retain the strict original-material fingerprint checks, no automatic migration, and no modification of original records. Clarify the dashboard and failed legacy-review message: only compatible notes can be restored; notes from another revision are not migrated; keep existing exported copies. Previously the failure directed readers to review in the Study Desk without explaining that it also requires a matching revision. The new message makes the boundary explicit. This does not restore or recover incompatible records or promise that the old record can be restored after rebuilding.

Add a deterministic JavaScript compatibility matrix using the original and expanded parsers and read-only controller. Add a real-repository Python integration method, distinct from the existing stubbed tests. It reads the immutable archived page with the existing pinned reviewed_release helper, verifies the archived fixture, runs the actual original config and renderer, runs the current expanded adapter using the validated catalog, checks the embedded config in the dashboard and all thirty panels, and invokes the matrix in Node. The existing 34-test progress suite and historical fixture are unchanged. Both source code changes are bounded to reader guidance; no storage key, record schema, parser acceptance, course question, lesson version or original material fingerprint changes.

## Executed verification

The matrix ran against the exact recovered original and corrected expanded JavaScript modules in the connector's JavaScript execution environment, with current configuration projected from the verified source material and the archived configuration extracted from the exact T04 page. This is not a native Node run or a real browser run.

| Cases | Result |
|---|---:|
| Matching current revision, all 14 destinations x 4 note-state patterns | 56 passed |
| Matching archived revision, same destination/state coverage | 56 passed |
| Archived record evaluated against current revision | 56 rejected as incompatible, preserved unchanged |
| Invalid record mutations | 8 rejected |
| Legacy-review storage writes in the controlled storage fixture | 0 |

Total 176 cases; the old script failed the added explicit-version-guidance assertion on the first stale case. Both revised assets/test helper and the current-source projection were read from the pinned candidate; eighteen source/test blobs (including all thirteen material inputs) independently verified as Git blobs. The state tests use synthetic saved notes, not private learner data.

| Changed path | Git blob |
|---|---|
| assets/poker-foundations-progress.js | fd050b05ae6687c2123ddb53fd26cf441fe62435 |
| _scripts/poker_foundations_progress.py | 64fc826da79e98dd764c9813dc24921f6d3a0bd7 |
| _tests/pf_progress_revision_contract.cjs | 7347e06109c83b8f1e01fd615cd550ea7917c884 |
| _tests/test_poker_foundations_progress.py | 74c3ad72e83c6eeb9031e7b52d929233e05e38a2 |

## Release boundary

The new Python integration method, native Node wrapper, complete generated HTML, real browser persistence and historical regressions still require the full checkout. The [T19Z launcher](poker_foundations_release_launcher_t19z.py) repins the T19Y full-history transport and receipt verification without changing logic. All 30 lessons, 300 questions, 12 tools, original progress inputs, 330 pending teaching-review dispositions, generated public outputs and main branch remain unchanged. No merge, workflow, or deployment. Next turn: T20A, prioritize completing actual release validation and resolving observed failures. Avoid speculative expansion.

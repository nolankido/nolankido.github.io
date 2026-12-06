# T19Y: Historical archive compatibility and full-history release transport

Date: 2026-12-05 Pacific. Parent checkpoint `af33fd2853eacd536c75ae0cf5bb6489dfaadd02`. Substantive candidate `0eccf5eb23b9ee277c1910c835ccf5e927a8bc4f`.

## Observed blockers

Native `git ls-remote` again exited 128, unable to resolve github.com. The actual current course catalog and 300-question bank were read through the repository connector. Every lesson reference path and every question sourceOrDerivation resolved to a registered public route in the pinned _source/pages.json. This is a source registration check, not generated link or teaching validation.

The prior default remote launcher fetched with --depth 1. Existing historical tests use git show, git ls-tree and parent commit identities; a shallow fetch cannot satisfy those older-revision requirements. Five course-specific regression modules also still read the deliberately deleted .github/workflows/site-checks.yml directly from the current checkout. The owner's AGENTS.md explicitly prohibits restoring or executing that workflow.

## Implementation

Use a narrowly scoped test-only helper, archived_poker_workflow.before, which delegates every ordinary path to its original working-copy reversal. Only the deleted workflow path uses reviewed_release.read with an explicit historical commit and Git blob pin. A present workflow or dangling symlink is a hard failure. The existing caller's frozen SHA-256 assertions are unchanged. Adapt the exact predecessor checks in test_course_route.py, test_short_lessons.py, test_final_hands.py, test_position_maps.py and test_poker_progress.py, including the latter's successor/unknown-change test. No historical baseline, digest, production file, curriculum or learner-facing asset was changed.

All six archive objects were retrieved from the actual pinned Git commits, and their ASCII bytes independently SHA-256 hashed in the connector execution environment (hash implementation checked against the standard abc vector). All six matched the existing frozen digests, including the progress successor. GitHub comparison metadata confirms all six are ancestors of the parent course branch; the two additional historical commits used by test_best_five_history.py are ancestors as well.

| Historical commit | Git blob | Frozen SHA-256 |
|---|---|---|
| 2e9f369d57be882cc9ffbaf983056af3f4d1e07e | cc6a4a94314c7639507ec0201933c9c85fd5bc50 | 4cd4f50d49ab0c662d9dfd0e57e226d0276ce79729ce1ac6ce0b2f8a064cd510 |
| b55e003f43f48289ab791683ac7d1583eb79451e | cc6a4a94314c7639507ec0201933c9c85fd5bc50 | same |
| bf9a4ae8a4f6afb173ce309bd18a954718db1eca | cc6a4a94314c7639507ec0201933c9c85fd5bc50 | same |
| 515ca7e2fec02ed8177d3e0aa474a7a28fce5dc6 | 84aa2b9f158de6c10b613b5e9088e20ad22ce778 | 4a580d7a4dfe618a6a4831e0be01c18e90581bd67b2f4ca9154b81bcfd3ed821 |
| ca0264c251f2c999a8375d9e748521fe46ef22fe | 84aa2b9f158de6c10b613b5e9088e20ad22ce778 | same |
| 9021d4604c9427c37dc6c788753ddf9675dfc7ba | 1c589b31f3862f242ed6abe6da5d51f7fc6054b1 | bf50014108faf6c3e039f3e71ffbd005ad02112a73a02b07d1a6e4cf03aeeade |

The [T19Y launcher](poker_foundations_release_launcher_t19y.py) removes the depth-one restriction from remote fetches, fetches the exact pin without tags, and requires nonshallow copied history for both source modes before checkout. Existing receipt validation and isolation remain unchanged.

## Actual validation

Six native Git fixture tests passed for archive handling: exact historical bytes, untouched ordinary path behavior, restored file rejection, dangling symlink rejection, wrong pin/blob rejection, wrong repository root rejection. Used the unchanged recovered reviewed_release helper (blob ebbcf6305b3371352a922d86c2da0d4a792cfed1). Three native Git launcher tests passed using the actual unchanged rebuild_release_candidate.py (blob 46af816b7a40529695b567bd3bcf5a10384f0a48) and synthetic build commands: full remote-style file URL fetch, local-repository fetch, and shallow remote rejection before rebuild. Both full-history cases read an ancestor's deleted data with git show inside the detached rebuilt worktree and verified the four-step receipt.

| File | Native-tested Git blob |
|---|---|
| _tests/archived_poker_workflow.py | 4b1146b8e406d65d1c5e3293aa36db12fc1a8862 |
| _tests/test_poker_foundations_archived_workflow.py | 750bed2e79ed591ca9c551835c2b31078c6db376 |
| _reports/poker-foundations/poker_foundations_release_launcher_t19y.py | c467f6928eb677db9a4e7fb2c8e3c6d8664d6e88 |
| _reports/poker-foundations/test_release_launcher_t19y.py | 25b83ddf42f3e50011e4a80cd823cf6bd672ff0c |

This is nine passing native methods, not the complete historical modules or a real website rebuild. The five modified full-site test modules have not run against generated outputs. Additional archived-file checks elsewhere and current historical source/output differences may still fail. Complete remote GitHub transfer remains untested, and a full history transfer will use more disk and bandwidth than the old shallow path. The T19U inventory remains a frozen checkpoint, not a new approval.

## Next turn

T19Z: obtain a full local checkout or successful full-history fetch, verify the T19U inventory, run T19Y launcher, and reconcile actual generated-output/historical failures without weakening original digests. All 30 lessons, 300 questions, 12 tools, 330 pending review dispositions, generated public HTML and main remain unchanged. No deployment or workflow execution.

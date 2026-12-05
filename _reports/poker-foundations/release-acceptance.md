# Poker Foundations expanded-course release acceptance checklist

Development candidate only. No approval is implied by creating this checklist. Review the exact candidate revision and regenerated output diff. Repository-authored GitHub Actions and external CI are prohibited; no new paid services.

## Acceptance gates

| Gate | Required evidence | Current evidence |
|---|---|---|
| Source inventory | Validated 30 lessons, 300 questions, 30 recall guides, 12 tools; exact bank and quality reports | Draft inventory exists; full current Python validation pending |
| Generated-course parity | Read-only parity auditor passes all nine routes; totals 30/300/30/12; no missing/stale fragments, duplicate course anchors or asset versions; legacy routes remain separate | Blocked: committed expanded outputs are absent |
| Deterministic site rebuild | Existing book/site builders run; deterministic checks, HTML5, link/fragment checks and generated search audit pass | Not run on complete checkout |
| Python regression | Existing full historical suite and all registered course modules pass, including recall, page batch, accessibility and parity regressions | [T19N: native math and range checks](turn-19n-native-python-math-validation.md) passed 3 existing range tests, all 55 math scenarios/165 option labels, 10 equity fixtures (2,203 runouts) and 8 odds presets using exact recovered modules and verified scenario projection. Full bank, remaining modules, full tracked inventory and site integration remain pending |
| JavaScript regression | All seven standalone Node suites meet receipt floors; 34/34 progress tests run through Python wrapper | [T19M: all seven native standalone suites](turn-19m-complete-native-js-regressions.md) passed the actual per-suite runner/evidence floors; 34/34 progress tests passed native Node with verified curriculum field projection. Complete committed-inventory checks and Python wrapper remain pending; mocked DOM/storage checks are not browser evidence |
| Generated-page browser | Existing browser inventory passes including the expanded continuity and two-path navigation journeys; desktop/mobile widths, keyboard, no-script, enlarged text, real storage and native fragment arrival | Isolated fixture results only. The T19F chooser helpers passed 24 fixture cases; the actual generated-site journey remains unexecuted because loopback access is blocked in the current environment |
| Independent teaching review | Reviewer checks each lesson, worked example, recall points and its assigned questions; resolves any material factual, clarity or answer issues | [Source-linked blank worksheet ready](independent-teaching-review-worksheet.md); all 330 lesson/question dispositions remain NOT REVIEWED; no reviewer or learner outcomes claimed |
| Publication review | Owner reviews exact regenerated diff and separate teaching and technical evidence; explicit decision to publish or retain draft | Pending |
| Live verification after authorized publication | Fetch the exact published course routes and asset versions; confirm expected bytes/anchors and real production browser journeys | Not applicable before release |

## Reviewer record (blank)

Use the [source-bound review worksheet, repinned at T19I](independent-teaching-review-worksheet.md) for the 30 lessons and 300 questions. Copy it to private storage before completing it. Its links pin the substantive technical candidate; if source changes, review the changed records at the new revision. The [T19H verification report](turn-19h-teaching-review-handoff.md) records the separate structural source checks, not approval.

Candidate revision: [not recorded]

Reviewer: [not assigned]

For each module M01 through M06 (five lessons each), record lesson IDs reviewed, exact question IDs or complete assigned-question range, any scenario/answer errors, clarity or prerequisite problems, corrective commits, and a disposition of PASS, REVISE, or NOT REVIEWED. Confirm terminology is defined before it is needed; assumptions match the example; numeric derivations, tied hands and pot eligibility are correct; all wrong-answer feedback and recall points agree with the source; native self-checks do not claim mastery or profitability. Separately record any time-estimate or difficulty calibration findings; no empirical calibration has been performed.

Do not upgrade review status or claim independent approval based only on an AI review, a populated draft, or passing automated tests. Keep release claims proportional to evidence.

## Local execution sequence

Current substantive candidate: `99e77a9d09460ccdbc6687830ff23d4deb6abb55`. Use the [T19K launcher](poker_foundations_release_launcher_t19k.py), which retains the T19J complete-receipt and worktree checks with a new pin for the expanded reverse navigation correction. See [T19K verification](turn-19k-expanded-reverse-navigation.md). The independent-review worksheet's pinned source records remain valid because both curriculum and question-bank blobs are unchanged. The 13 T19J launcher fixture tests passed; the T19K helper's eight scoped tests passed. Full generated-site forward/reverse browser traversal and actual build remain pending.

From a complete checkout of the intended course development branch, verify the current revision with `git rev-parse HEAD`. Install the existing test requirements and local Chromium where needed. Use the repository's existing isolated rebuild:

```text
python _scripts/rebuild_release_candidate.py --worktree ../poker-foundations-release-candidate --expected-head REVIEWED_COMMIT_SHA --receipt ../poker-foundations-release-receipt.jsonl
```

Substitute the reviewed full SHA; choose new worktree and receipt paths. This regenerates the site and invokes the full existing local release preparation, including the new parity gate. It does not push, merge or deploy. Preserve failed receipts and correct actual failures before retrying. Inspect generated diffs, the search-audit result and all registered test evidence. To diagnose course-specific output independently in the rebuilt worktree:

```text
python _scripts/poker_foundations_release_audit.py
python _scripts/poker_foundations_bank_audit.py --check
python _scripts/poker_foundations_quality_audit.py --check
```

The full local release runner automatically includes `_tests/poker_foundations_paths_browser.py`. To diagnose the two learning paths independently after a real site rebuild, run `python _tests/poker_foundations_paths_browser.py`. This must use the generated checkout and actual local HTTP responses. The script checks local fragments and original-course forward/backward navigation with JavaScript enabled and disabled; an in-memory fixture pass is not a substitute.

The parity audit checks rendered draft content, not teaching approval, WCAG conformance, actual browser behavior, production serving or rankings. It is not a release authorization.

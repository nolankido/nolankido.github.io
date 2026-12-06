# Poker Foundations expanded-course release acceptance checklist

Development candidate only. No approval is implied by creating this checklist. Review the exact candidate revision and regenerated output diff. Repository-authored GitHub Actions and external CI are prohibited; no new paid services.

## Acceptance gates

| Gate | Required evidence | Current evidence |
|---|---|---|
| Source inventory | Validated 30 lessons, 300 questions, 30 recall guides, 12 tools; exact bank and quality reports | T19H structural report parity; T19P verified complete 300-ID roster, scenarios, expected answers and ordered labels; full current Python bank schema/prose validation pending |
| Generated-course parity | Read-only parity auditor passes all nine routes; totals 30/300/30/12; no missing/stale fragments, duplicate course anchors or asset versions; legacy routes remain separate | [T19Q shared-page assembly parity](turn-19q-shared-page-assembly-parity.md): 6/6 roster-based route fixtures pass; 13 reproduced false passes and 24 additional adverse route fixtures rejected. T19S adds all four restored review IDs to required home targets. T19V additionally requires the exact adapted original card-basics fragment and its three original lesson handoffs. [T19W](turn-19w-asset-contract.md) rejects inactive or unreviewed course asset attributes, misplaced declarations and duplicate-attribute masking. [T20A](turn-20a-reference-handoffs.md) directs 73 expanded reference occurrences to the existing full reference heading and requires that heading on every shared route. Full generated output remains absent and must be rebuilt and audited |
| Deterministic site rebuild | Existing book/site builders run; deterministic checks, HTML5, link/fragment checks and generated search audit pass | Not run on complete checkout |
| Python regression | Existing full historical suite and all registered course modules pass, including recall, page batch, accessibility and parity regressions | [T19P: all 300 native scenario contracts](turn-19p-native-question-verification.md), 906 ordered option labels, 86 kinds and shared scenario fragments passed with exact recovered modules, SHA256-verified projections and fixture card faces. T19N/T19O scoped math and table regressions passed. T19Q: 24/24 scoped auditor/assembler tests passed. [T19R](turn-19r-two-path-entry.md): 32/32 scoped entry/auditor/assembly tests passed; [T19S](turn-19s-original-review-handoffs.md) restored four missing original review IDs and reconciled current-home expectations to 421 exact IDs and 15 ordered practice destinations; 4/4 new scoped tests passed. T19V: eight scoped native card-handoff tests passed, including actual renderer/data with fixture dependencies. T19W: 26/26 native parity tests passed, including rejection of 18 reproduced false passes. [T19Y](turn-19y-historical-archive.md) checks six actual archived workflow digests and fixes five course historical test modules to read pinned archive bytes; six helper and three full-history launcher fixture tests passed. T20A: 11/11 native lesson-access methods passed and 354 projected reference occurrences checked; complete renderer regression pending. Full historical hash/inventory and complete lesson/site integration remain pending |
| JavaScript regression | All seven standalone Node suites meet receipt floors; 34/34 progress tests run through Python wrapper | [T19M: all seven native standalone suites](turn-19m-complete-native-js-regressions.md) passed the actual per-suite runner/evidence floors; 34/34 progress tests passed native Node with verified curriculum field projection. [T19X](turn-19x-committed-test-integrity.md) now requires direct committed test bytes and a stable HEAD snapshot between suites; 11/11 native gate fixture regressions passed. [T19Z](turn-19z-progress-revision-contract.md) verifies 176 current/archived revision cases in a connector JavaScript environment, with zero legacy-review writes and explicit incompatible-note guidance. A new actual Python-adapter/Node integration test is registered but not yet run. Complete candidate inventory checks and Python wrapper execution remain pending; mocked DOM/storage checks are not browser evidence |
| Generated-page browser | Existing browser inventory passes including the expanded continuity and two-path navigation journeys; desktop/mobile widths, keyboard, no-script, enlarged text, real storage and native fragment arrival | Isolated fixture results only: T19F chooser helpers passed 24 fixture cases; T19R entry controls passed eight Chromium fixtures, 40 native Tab focus checks and 16 local fragment arrivals. T19S passed eight local review arrivals in four source-fragment Chromium contexts. T19V reconciles the old map and menu selectors and requires all three card-basics lesson arrivals. T20A adds three reference handoffs per existing viewport/script context. Full generated-site journey including all five header arrivals and restored review handoffs remains unexecuted; browser navigation is blocked in this environment |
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

Current substantive candidate: `5d968f2483bd43d5bd53c07c32c4497fa76a3edb`. Use the [T20A launcher](poker_foundations_release_launcher_t20a.py), retaining complete receipt/worktree checks, requiring nonshallow copied history for either transport, and permitting an explicit full local repository. Curriculum and bank blobs are unchanged, so the independent-review worksheet remains valid. All T19M through T20A results are scoped evidence; full checkout/build, exact historical source/output hash reconciliation, generated-output parity, browser traversal and independent teaching review remain pending.

Before reconciling historical tests, inspect the [T19U historical delta inventory](t19u-history-inventory.json) and run `python _reports/poker-foundations/history_inventory_t19u.py /path/to/full-local-repository` with all three pinned commits available. Main already changed 142 frozen source files and 121 frozen outputs before the course branch; the archived workflow is absent. The substantive course candidate changes 11 source paths and adds 55, with no changed committed index.html paths. Do not reset historical hashes or restore an active workflow. The inventory verifies the earlier T19S committed objects, not regenerated output or release acceptance. [T19V](turn-19v-card-basics-handoffs.md) records the exact six-file follow-on candidate delta; T19W adds two substantive audit/test paths; T19X updates two gate/test paths; T19Y updates seven test-only paths and corrects full-history launcher transport; T19Z updates four progress guidance/test paths; T20A updates seven reference navigation and validation paths. The prior pinned inventory is unchanged.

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

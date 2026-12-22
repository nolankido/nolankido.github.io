# AFRI study preparation kit

Version 1.0 | December 4, 2026 | Prospective Division A supplied-document research only.

This is a blank preparation kit and structural checker, not an AFRI study, preregistration, result, independent review or financial recommendation. The example in the checker is entirely constructed. AFRI-001 v0.1 remains unchanged. No real study ID is assigned. Division B and C require separate instruments; do not use this checker to claim those conditions were validated.

## Files

- [Blank frozen plan template](afri-plan-template.json)
- [Blank run and item-score ledger template](afri-ledger-template.json)
- [Offline structural validator](afri-validate.mjs)

The templates intentionally contain blank fields. They are not valid completed plans. Copy the files to a private local folder outside any public repository. Do not upload completed ledgers, response exports, account identifiers, private documents or credentials. Share only approved, rights-cleared evidence. Keep original raw material private; a reference in the ledger should be a local evidence ID, not a secret or personal identifier.

## Workflow

1. Inspect the validator source. Use Node.js 18 or newer. It uses built-in file and checksum modules only, reads the supplied files, and prints results; it makes no network calls or writes.
2. Copy the plan and ledger templates to plan.json and ledger.json. Define a study-specific plan, actual source packets, expected answers and tolerances, task versions, allowed tools, product configurations, planned attempts, order, stopping rule, calibration boundary, and outcomes. Record source and prompt hashes from the exact files/bytes; the checker tests their syntax only, not their correspondence to the underlying materials. Keep actual evidence locally.
3. Record the actual UTC freeze timestamp before collecting scored responses (ISO format YYYY-MM-DDTHH:MM:SSZ). Freeze the plan's exact bytes, including whitespace. Obtain the hash using the command below and copy it and the plan ID into the ledger. Preserve the frozen copy and timestamp independently. Do not change it after observing outputs; document amendments separately.
4. Expand ledger.runs to account for every planned run, using the frozen task, configuration and repeat. Record actual model labels, settings and plan/API, tools observed, evidence for document access, chronology, deviations, and raw evidence references/hashes when retained. Use unknown for unexposed settings. For an unstarted run, use null timestamps, not_started access and session, and no raw record. Completed runs may still have missing items. Keep all failed attempts.
5. For every run (including any retry), create one score row per item and applicable dimension from the frozen plan, and one coverage row per item flagged coverage. Applicability is defined in the plan: do not add or remove dimensions after collection. Score states are pass, fail, missing, unresolved. Nonapplicable dimensions have no row. Coverage states are supplied, not_supplied, unknown; unknown is reported separately and does not become a verified supplied item. A pass or fail requires a retained raw evidence reference/hash, response location, rationale and recorded human final reviewer decision. Record original human judgments and AI assistance in reviews, with reviewer IDs, roles (human or ai_assist), decisions, scope, conflicts and blinding notes. Preserve disagreements and unresolved decisions. The software does not verify reviewer identity or independence.
6. Give a retry a new run ID and retry_of referencing its original planned run. This version supports the original-only primary analysis policy; retries require full ledger rows but are excluded from primary denominators. Record deviations separately. Other retry policies require a new predeclared instrument.
7. Validate and inspect the output by declared configuration. Investigate any error rather than modifying historical data to force a pass. Do not infer a product ranking or independent verification from a successful structural check.

## Commands

Run these commands in the private folder:

```sh
node afri-validate.mjs --self-test
node afri-validate.mjs --hash plan.json
node afri-validate.mjs plan.json ledger.json
```

The first command runs invented examples and invalid-input checks. The second prints the exact file SHA-256. The third validates structure and outputs JSON summaries, or prints an error and returns nonzero. A zero denominator is null, not zero accuracy. Each configuration's coverage denominator is planned coverage items, conditional accuracy is pass / (pass + fail), and verified success is pass / planned applicable items. Unknown coverage, missing scores, unresolved scores and all terminal run statuses remain explicit. It does not pool configurations.

## Boundaries

This is a deliberately limited first version: it checks plan/ledger identity and hash, primary attempt accounting, required fields, references, applicable rows, status consistency and summary arithmetic. It does not read or verify sources, prompts or raw evidence, grade claims, verify independent timestamping, establish that runs followed the intended conditions, determine whether declared deviations invalidate a comparison, calculate uncertainty intervals, or adjudicate reviewer disagreement. The reviewer decisions, amendments, correction and release notes must be reviewed manually. It does not enforce complete research governance or automatically certify a study for publication. Pairwise task/repeat analysis, multiple study divisions, and statistical analyses are outside its current scope.

Use the prospective AFRI benchmark protocol for publication controls and the existing citation/reproduction guide for AFRI-001. Do not claim a study is independently reviewed unless the scope and actual evidence access are documented.

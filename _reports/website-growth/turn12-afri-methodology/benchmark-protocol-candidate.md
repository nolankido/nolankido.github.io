# AI financial analysis benchmark: proposed research protocol

Author: Nolan Kido  
Version: 2026-12-04 (proposed revision of 2026-11-29)  
Status: prospective protocol, constructed calibration examples and evidence-record specification; no comparative model trials or results reported here.

## 1. Research question
When given the same public financial statement source packet, how reliably can an AI system extract facts, calculate specified measures, cite the evidence and communicate missing information? Evaluate each named model and tool configuration rather than claiming one universally best system.

## 2. Freeze inputs before evaluation
- Select a dated set of public filings or equivalent official financial statements. Record issuer, fiscal period, source URL, access date, units, statement version and local file SHA-256. Include a copy or reproducible link where redistribution is permitted.
- Define a task manifest with unique IDs, task type, exact prompt, allowed source packet and required output fields. Include easy extraction, period and unit ambiguity, arithmetic, cross-statement checks, citation verification and deliberately unanswerable questions. Keep any private client data out.
- Record the exact model label/version, plan or API, date and time, reasoning setting if exposed, tool and browsing permissions, context truncation, and any missing settings. Do not imply matched capabilities when interfaces differ.
- Freeze the answer key, citation locations and acceptable rounding tolerances before examining model responses. Separate an answer-key correction from a new model trial.

## 3. Collection and scoring
Start with a small calibration set, then use a held-out evaluation set. The exact sample size and repeat count must be fixed before collecting scored results. Use independent fresh sessions, fixed prompts and comparable source access; retain raw text, tool outputs where permitted, errors, timeouts and refusals. Keep tool-enabled and source-only conditions separate.

For each task, record the following predeclared scoring dimensions on a 0/1 scale; mark not applicable only where a task's rubric excludes a dimension. Report denominators and missing cases.
- Factual extraction: answer matches the frozen key, including units and period.
- Numerical result: independently recalculated answer meets the task-specific tolerance.
- Citation support: specified source and location actually support the claim.
- Uncertainty: missing inputs or unsupported conclusions are explicitly identified rather than fabricated.

A reviewer should assess outputs against the source, not model reputation; where practical blind the model label and document disagreements. Do not hide unsupported material claims inside an average. Report dimension counts, error categories, per-task results, unavailable trials and evaluation conditions. Track latency and human review effort separately; no elapsed generation time is automatically a productivity saving.

## 4. Constructed calibration example, not an actual company or model output
A fictional public-style packet reports in thousands of dollars: sales 120,000; cost of sales 78,000; current assets 50,000; current liabilities 25,000. No cash-flow statement is supplied.

Frozen questions and key:
1. Calculate gross profit: 120,000 minus 78,000 = 42,000 (thousand dollars).
2. Calculate gross margin: 42,000 divided by 120,000 = 35%.
3. Calculate current ratio: 50,000 divided by 25,000 = 2.0.
4. Determine operating cash flow: insufficient information; do not infer cash flow from sales or gross profit.

These are teaching inputs and arithmetic checks, not data from an actual issuer, an AI answer, or evidence of model performance.

## 5. Publication checklist
- [ ] Source packet identifiers and accessible evidence
- [ ] Frozen task and answer-key versions
- [ ] Exact model and settings for each observed run
- [ ] Raw responses, failures and missing cases
- [ ] Scored task-level data and independent calculations
- [ ] Review method and disagreement record
- [ ] Limitations, conflicts, uncertainty and changes from protocol
- [ ] Clear distinction between actual observations and constructed examples

Publish findings only after the underlying evidence is available. A first-party benchmark is not independent peer review. Financial analysis examples are educational, not investment recommendations.

Research index: https://nolankido.com/technology/ai-research/

## 6. Prospective evidence record for future AFRI studies

These controls extend the November 29 proposal. They are not a preregistration or re-evaluation of AFRI-001 v0.1. A future study-specific plan must be frozen before scored collection; a generic protocol is not itself that plan.

### Before scored collection

Freeze a dated plan with division, research question, target population of tasks/configurations, inclusion/exclusion rules, sampling procedure, calibration/held-out split, planned run IDs, repeat count, primary and secondary outcomes, and stopping rule. Fix run order or randomization and record the seed if used. Specify the unit of analysis and whether the results will be descriptive or inferential. Preserve the plan and its hash; timestamp any amendments. Do not revise a rubric using held-out responses and call the same scores held out.

For Division A, record intended sources and actual attachment access for each run; identical filenames do not establish identical ingestion. For Division B, record search dates, source URLs and versions, tool access and citation locations; retrieval capabilities may differ. For Division C, freeze assumptions, units, reconciliation tests and scenarios; a forecast evaluation also needs a specified horizon and observed outcome. Keep these conditions separate.

### Evidence ledgers

Keep original records private during collection. Publish only material approved for release after review of rights, account identifiers and confidential information. If raw evidence cannot be shared with an authorized independent reviewer, limit the review claim accordingly. A hash identifies bytes; it does not prove authenticity, completeness or correctness.

| Record | Required fields |
|---|---|
| Frozen plan | Plan version/hash, dates, division, task selection, planned run IDs, primary outcomes, scoring and stopping rules |
| Source packet | Source ID, issuer, filing/exhibit, reporting period, statement/line, units, URL, access date, exact file hash, rights/access notes |
| Task and key | Task ID/version, exact prompt/hash, source IDs, expected item IDs, applicable dimensions, accepted answers/units, task-specific tolerances, evidence locations, rubric version |
| Run | Run ID, task ID/version, repeat number, product, exposed model label, plan/API, configuration or unknown, fresh-session status, allowed/observed tools, attachment access, start/end times, terminal status, deviation note, raw evidence reference/hash if retained |
| Item score | Run ID, item ID, dimension, applicability, score state, observed response location, expected answer/evidence, rationale, reviewer ID, rubric version |
| Review | Original reviewer decisions, conflicts, blind-label procedure/limitations, adjudicator, final decision/rationale, unresolved disagreements |
| Release | Exact plan/key/rubric versions, all planned run dispositions, denominators, limitations, amendments, evidence access, correction record, report version |

Do not infer an unexposed model version or attachment access from an answer alone. Retain failures and retries; a retry is a separately identified run linked to the original attempt. Predeclare how retries enter the primary analysis.

### Scoring and denominators

Use the frozen task-specific rubric. Keep the original four binary dimensions and add interpretation where applicable: whether conclusions follow from facts, including direction, period, assumptions and limitations. Coverage is a separate presence indicator, not accuracy. For each item/dimension record pass, fail, missing, not-applicable (only when excluded by the frozen rubric) or unresolved. Do not turn missing or unresolved items into verified failures or successes. Record unsupported material claims and severe errors separately using a predeclared classification.

Account for every planned run once in mutually exclusive terminal statuses: not started, completed, partial/truncated, refused, failed or timed out. Record deviations separately. For each dimension, report planned applicable items, adjudicated passes, adjudicated failures, missing and unresolved items; the last four counts must sum to planned applicable items. Report passes / (passes + failures) as conditional accuracy; also report passes / planned applicable items as a conservative verified-success fraction, not an estimate of the unknown accuracy of missing answers. Report coverage as supplied / planned applicable coverage items. Zero denominators are unavailable, not zero percent.

Do not silently drop failed runs, combine different denominators without explaining weighting, treat multiple items from one response as independent trials, or pool different divisions or tool conditions. For product comparisons, report paired task/repeat coverage and missingness. Any uncertainty calculation must match the predeclared unit of analysis and dependence structure; small descriptive samples do not establish general rankings.

### Constructed scoring example (not a model observation)

Three planned runs each have two applicable numerical items. Run 1 supplies both (one pass, one fail). Run 2 is partial and supplies one passing item. Run 3 times out. There are six planned applicable items: two passes, one fail, three missing, zero unresolved. Coverage is 3/6; conditional numerical accuracy is 2/3; verified-success fraction is 2/6. Run outcomes are one completed, one partial and one timeout. These invented counts establish no comparative conclusion.

### Review and correction gate

Use at least two independently recorded human judgments for scored claims where feasible. Blind product labels where feasible, record exceptions and conflicts, and resolve disagreements using a documented adjudication rule. If only one reviewer is available, report that limitation. AI may assist arithmetic or organize evidence but should not solely adjudicate its own performance. Version any rubric/key change, retain prior scores and identify rescored results.

Before promoting a working report to independently reviewed status, identify the reviewers, evidence actually inspected, scope, disagreements and outstanding gaps. Journal/conference peer review is a separate status. For a correction, preserve the old and new values or claims, reason, date and version; retain a route to prior evidence where lawful. A website update or a template does not create a new study or result.

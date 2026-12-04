# AI financial analysis benchmark: proposed research protocol

Author: Nolan Kido  
Version: 2026-11-29  
Status: proposed protocol and constructed calibration example, no comparative model trials or results reported here.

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

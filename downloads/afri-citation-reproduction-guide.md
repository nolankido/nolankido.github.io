# AFRI citation and reproduction guide

Nolan Kido | Guide version 1.0 | December 3, 2026

This guide explains how to cite and check material from the AI Financial Research Index (AFRI). It does not change the version, evidence status or findings of any study. AFRI is a first-party research series, not a market index or a model leaderboard.

## 1. Cite the exact work

**Series:** Kido, Nolan (2026). *AI Financial Research Index (AFRI)*. Research series index, November 29, 2026. https://nolankido.com/technology/ai-research/afri/

**Study:** Kido, Nolan (2026). *AFRI-001: AI financial analysis of Costco FY2026*. AI Financial Research Index, Division A, working summary v0.1, November 29, 2026. https://nolankido.com/technology/ai-research/afri-001-costco/

**Reusable study citation:** Kido, Nolan (year). *[Study ID: exact title]*. AI Financial Research Index, [division], [evidence status and version], [report date]. [Canonical report URL]. Add your actual access date if required by your citation style. Check the [study register](https://nolankido.com/downloads/afri-study-register.json) for the version and status; cite the individual report rather than the series for a finding. A proposed study has no assigned identifier or results until documented.

The November 26, 2026 draft is the source of the provisional response observations. November 29, 2026 is the working summary date. The date of this guide is not a new study date. Do not imply a DOI, journal publication, peer review or an independent endorsement.

## 2. Match the citation to the claim

| Claim | Evidence to cite | Boundary |
|---|---|---|
| Costco reported financial figures | Original SEC filing and the applicable exhibit | Check period, units and statement line; AFRI is not the issuer. |
| Recomputed reference metric | AFRI-001 v0.1 [reference key](https://nolankido.com/technology/ai-research/afri-001-costco/#afri-001-answer-key), underlying filing and formula | A correct reference answer is not evidence of a model's accuracy. |
| Comparative response observation | AFRI-001 v0.1 [results and evidence limits](https://nolankido.com/technology/ai-research/afri-001-costco/#afri-001-evidence) | Provisional transcribed observations; coverage is not accuracy. No independent response adjudication or peer review. |
| Future evaluation design | [Proposed benchmark protocol](https://nolankido.com/downloads/ai-financial-analysis-benchmark-protocol.md) | Prospective method, not completed trials or preregistration for AFRI-001. |

For example: "Kido's AFRI-001 working summary v0.1 reports 144 of 165 expected numerical slots supplied across the first-prompt responses; these provisional counts have not been independently rescored and do not establish comparative accuracy."

## 3. Reproduce the reference arithmetic offline

Save the following two files in the same folder without renaming either file:

- [afri-001-costco-reference.json](https://nolankido.com/downloads/afri-001-costco-reference.json)
- [afri-001-verify.py](https://nolankido.com/downloads/afri-001-verify.py)

Inspect the Python source before running it. Open a terminal in that folder. With Python 3 installed, run one of the following commands:

Windows:

```powershell
py -3 afri-001-verify.py
```

macOS or Linux:

```sh
python3 afri-001-verify.py
```

No packages, network calls or AI credentials are needed. A successful run checks eleven reference metrics (M01 to M11), two interpretation calculations, product-specific recorded counts and aggregate consistency. Example values for v0.1 are M01 = 10.13%, M05 = USD 9,390 million and M11 = 8.99. The transcribed totals are 144/165 numerical slots, 12/15 complete first-prompt responses and 14/15 explicit premise challenges. The checker must finish with its PASS message. An error is a reason to inspect the inputs and code, not to alter the reference data to force a pass.

## 4. Verify source provenance separately

The intended financial source packet is Costco Wholesale Corporation's Form 8-K of September 24, 2026 (accession 0000909832-26-000084), covering the fiscal year ended August 30, 2026:

- [Form 8-K](https://www.sec.gov/Archives/edgar/data/909832/000090983226000084/cost-20260924.htm)
- [Exhibit 99.1: earnings release and statements](https://www.sec.gov/Archives/edgar/data/909832/000090983226000084/costex9918-k92426.htm)
- [Exhibit 99.2: supplemental slides](https://www.sec.gov/Archives/edgar/data/909832/000090983226000084/costex9928-k92426.htm)

Compare the JSON inputs with the original statements and verify formula definitions, units and reporting periods. Preserve the exact downloaded files and record the access date and SHA-256 hashes. On Windows, use `Get-FileHash -Algorithm SHA256 -Path .\afri-001-costco-reference.json,.\afri-001-verify.py`; on macOS or Linux, use `shasum -a 256 afri-001-costco-reference.json afri-001-verify.py` if available. Record your Python version and checker output. These hashes identify your copies; they are not independent source validation.

## 5. Know what remains unreproduced

The [intended prompts](https://nolankido.com/downloads/afri-001-intended-prompts.md) are transcribed from the working draft. They do not prove that each product received identical accessible documents, prompts, model versions or tool settings. Raw response exports are not in the public package. The checker does not grade model responses, establish independent adjudication or reproduce the original AI trials. Numerical coverage is not full-claim accuracy; the observed counts do not establish a universal model ranking or an investment recommendation.

A full response re-audit would need authorized raw exports, exact input and configuration records, item-level scoring, independent reviewers and documented disagreements. A new experiment must be labeled as a new run, not a replication of undocumented conditions. Use the prospective protocol for that purpose.

For a correction, preserve the study ID, version, report URL, metric or claim, source evidence and suggested change. Contact https://nolankido.com/contact/. Keep the original citation and record any later correction separately.

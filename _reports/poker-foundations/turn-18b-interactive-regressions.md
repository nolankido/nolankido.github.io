# T18B: Execute all interactive-tool regression bodies and enforce coverage floors

Date: 2026-12-03 Pacific. Tested parent 55fb3a3daef7c0323fbd5496581c6daf9e7c6d1b.

Direct git ls-remote was retried from the local environment and failed with "Could not resolve host: github.com". Node v22.16.0 and Python 3.13.5 are available locally, but a full checkout was not available. No GitHub Actions or remote CI were introduced.

Retrieved the pinned test bodies, JavaScript modules and data fixtures individually through the GitHub connection. Recomputed Git SHA-1 blob hashes against the pinned tree for all 27 distinct files. Executed every unmodified test body in an isolated V8 harness, using in-memory CommonJS resolution, strict assertion adapters, JSON-only structured clone and path/file-read adapters. These are scoped actual JavaScript executions, not real Node CLI, browser, or full-site results. All eight completed without assertion failure (259,918 assertion calls). See the accompanying receipt for exact per-suite results.

No reproducible interactive logic defect was identified. A separate release-gate weakness was identified: the existing evidence check accepted any positive completion counts, including one case per field. Extracted its receipt validator and enforce minimum reviewed counts for each metric from the deterministic suites; additional coverage is accepted, removed coverage requires review. Both text receipt formats now require both counts to meet their floors. The gate still requires actual subprocess exit zero; receipt counts do not substitute for assertions. Progress remains checked in the Python wrapper. The course question data, tool logic and generated public HTML are untouched.

Actual isolated Python execution of the new evidence helper and four test methods passed (4/4). Exact tested blobs: d134476095b5b274ea58dbe4e7a78545f2a59cd2 and 2eec7c80ffb86b96f4368256db61f580a68c5d05. The tests cover every receipt count field below its baseline, missing fields, wrong types, additional fields, increased coverage, partial text receipts and unknown suites. The integrated gate and full Python suite have not been executed in a complete checkout.

Next: T18C, verify the Python course regression modules and native HTML rendering, then deterministic site build, browser/mobile and independent teaching checks. No release approval, merge or deployment. All 300 questions remain draft.

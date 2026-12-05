# T19L: Native Node regression execution from exact recovered files

Date: 2026-12-04 Pacific. Previous checkpoint cde614ca3ed08a3e512fb761bdca6a5930b5536c. Substantive candidate 99e77a9d09460ccdbc6687830ff23d4deb6abb55 is unchanged.

## Scope

Fresh direct GitHub branch lookup exited 128: Could not resolve host: github.com. Instead of treating the inaccessible full build as a pass or adding speculative features, recovered the exact files for two standalone registered JavaScript suites and the expanded progress suite. Executed them using installed Node.js v22.16.0 with native Node modules, filesystem and assertions. The progress test uses its existing simulated Storage class, not a real browser. Git 2.47.3 and Python 3.13.5 were available.

## Source binding

All of the following recovered local files were independently checked with git hash-object and matched their GitHub blobs at the substantive candidate:

| File | Git blob |
|---|---|
| assets/poker-foundations-progress.js | 94b0759ab9b640b21ea07d53d7a453ff2d10f86c |
| _tests/test_poker_foundations_progress.cjs | 294cfad48a939a149c72c8441ddad188ee94a3a9 |
| _tests/pf_progress_continuity.cjs | eff73ee77de1084283ea70d9998aeb1de96adb9c |
| _tests/fixtures/pf-progress-v1-config.json | c1ba352766afc4e230b301dde90ea62029f80aa7 |
| assets/poker-foundations-position-trainer.js | f6c0863714869842ef6f4d345b6a6781f9cadc0f |
| _tests/test_poker_foundations_position_trainer.cjs | beff7910ac38f542d3b4385bfeded280692415b4 |
| _source/poker/foundations-position-trainer.json | 8f337a5cc63becf3a8df7fbdaa81a656ee7a6629 |
| assets/poker-hand-lab.js | a9a859a8f6a20eba41a82ce81d20bfbd7336c908 |
| assets/poker-foundations-hand-trainers.js | 9d6a6b9486c8a5741c1afa303615f5936dbcc68d |
| _tests/test_poker_foundations_hand_trainers.cjs | 46c861bdf4d823a55666102af18c2d64ca200c46 |
| _source/poker/foundations-hand-trainers.json | 7e95c9c634a1e75b3169d23a052700bfb6a13051 |

The progress suite consumes the six module objects and seven fields (id, moduleId, title, contentVersion, status, canonicalPath, anchor) of each of 30 curriculum lessons. Recovered precisely that field projection rather than the full curriculum JSON. Computed its Git blob independently in the connector from the full pinned curriculum (blob 49029b10cffe2e40972b9572342bfffdd25fcf15); connector and local Git hash both equal 783f75260906bb54d60587296d3b6e683b7b3881. This projection is a local test input only, not a replacement for the actual curriculum file.

## Observed native CLI results

All three commands returned exit 0 in the scoped recovered directory:

```text
node _tests/test_poker_foundations_progress.cjs
34/34 progress tests passed

node _tests/test_poker_foundations_position_trainer.cjs
59400 complete answer combinations passed across 18 cases.

node _tests/test_poker_foundations_hand_trainers.cjs
14 comparisons and 12 builders passed against the unchanged legacy evaluator.
```

Raw stdout SHA-256 fingerprints:
- progress-node.log: 8aefdedf8077fd4c0987ba50e0695d2d9bf18821548a445888311f1ef127c87f
- position-node.log: 6778e48346f8d350068d29e49061ecfde7a47eb413f7098ce047ff12d4a77163
- hand-trainers-node.log: 896330f3d5b6b2348743e0fd1b9cbe3934759ef02ecf9e97c6f63e5bf1527ca5

The actual progress tests cover opt-in, temporary marks, preserved original/unrelated storage, revision mismatch, corrupt/newer records, failed writes, cross-tab conflicts, cache return, all 30 sequential resume destinations and the L20 version bump. No test or application code was substituted. The position suite checks every four-field combination for the 18 authored cases. The hand trainer suite checks 3,402 ranking-answer combinations (14 x 9 x 9 x 3), 252 five-card builder selections (12 x 21), and its negative controls against the unchanged legacy evaluator.

## Additional independent computation

A separate Python calculation used clockwise seat rotation and active-state filtering to verify all 18 authored position cases. A separate five-card ranking function enumerated 840 five-card selections for the 28 comparison holdings and 12 builder holdings, independently matching every authored best-five score and all builder optimal-selection multiplicities. These are bounded checks of the supplied examples, not validation of every possible poker situation or independent human teaching review.

## Release boundary

This is new native CLI evidence for two of seven standalone suites plus all 34 progress tests, not a complete release run. The five remaining standalone suites, complete tracked-inventory gate, full Python wrapper and historical regression, actual generated site, local HTTP browser checks, teaching review and owner decision remain pending. No substantive source patch was justified by these passing tests. Course source, generated output, launcher pin and review worksheet remain unchanged; no merge or publication.

Next T19M: recover and execute remaining native suites where possible, or use actual full-checkout release logs to address reproduced failures. Avoid changing the course merely to create additional commits.

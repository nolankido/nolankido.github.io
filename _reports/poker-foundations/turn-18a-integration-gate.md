# T18A: Close the course release-test coverage gap

Parent: fed5fa8aa24d2a1e8da31f8faf4516567ced5943. Isolated draft development, no production deployment.

## Confirmed gap

The existing local release checklist did not explicitly execute seven standalone course JavaScript regression scripts. The progress script was already run by its Python wrapper. The normal checklist also lacked a dedicated Poker Foundations Python discovery group, although the full historical unit inventory covers Python modules.

## Implemented

- Added a bounded local Node gate for betting tools, context tools, equity tools, guided replays, hand trainers, position trainer and range explorer.
- Requires the eight committed course JavaScript tests, including progress, and matching committed/local Python inventory with the progress wrapper present. Unknown, missing or symlinked test files block the gate.
- Each standalone Node test must exit zero and emit its expected completion-record shape with positive counts. Empty output, errors, timeouts, and malformed records fail. These completion checks do not substitute for assertions in the tests.
- Registered the standalone gate and course Python discovery group in the existing local release checklist. The existing full-unit plan deduplicates the discovery group; the progress Node test remains in its existing Python wrapper.
- No GitHub Actions, external CI, scheduled process, new dependency, question content, public HTML, or deployment changes.

## Actual local test evidence

Direct git checkout remains blocked by DNS. An isolated local directory recovered the exact position trainer source, test script and fixture. Git blob hashes matched the committed tree:

- assets/poker-foundations-position-trainer.js: f6c0863714869842ef6f4d345b6a6781f9cadc0f
- _tests/test_poker_foundations_position_trainer.cjs: beff7910ac38f542d3b4385bfeded280692415b4
- _source/poker/foundations-position-trainer.json: 8f337a5cc63becf3a8df7fbdaa81a656ee7a6629

Node v22.16.0 executed the actual committed test, including 59,400 answer combinations across 18 fixtures. It passed both direct execution and execution through the new gate's run_suite function.

The exact new Python gate and tests passed 5/5 focused unittest methods (Python 3.13.5), exercising actual Node subprocess success, missing output, nonzero exit, thrown error and timeout, plus inventory checks in temporary Git fixture repositories. Gate blob: a1995b175eb2b803caaf198099279c93e032a5db. Test blob: 79d6f19feda4ace35212f35afdd965474f96b0df.

The other six standalone Node suites and the progress wrapper were not executed in this turn. The complete integration gate has not run against a full checkout. The current generated site, historical Python suite, browser/mobile checks and independent teaching review remain outstanding. All 300 question records remain draft.

## Next executable step

On a complete checkout of the reviewed draft, run the existing isolated worktree release preparation. Run the new scoped gate with `python _scripts/poker_foundations_js_gate.py` and course-specific Python tests with `python -m unittest discover -s _tests -p "test_poker_foundations*.py" -v`. Then run the full deterministic rebuild and release checks according to AGENTS.md. Do not promote the draft until real evidence passes.

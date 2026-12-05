# T19I: Correct the river action boundary in L20

Date: 2026-12-04 Pacific. Previous checkpoint 40c4b9549c91682a363199e44e60409c28a2ef47. New substantive candidate d14494c5a80074fb0dffd2876b554a9c7f2dbba3.

## Observed instructional defect and correction

L20 previously stated "On earlier streets, future cards and future decisions matter; on the river they do not." This incorrectly included subsequent betting decisions and contradicted the existing L20 practice feedback. A river check can be followed by an opponent bet, and a legal raise may require a further call or fold.

Revised L20 teaching, worked example and recall prompt/feedback. No next community card follows the river, but betting decisions can continue until action closes. The fictional heads-up example starts with a pot of 40, sufficient stacks and no fees or side pots: A checks, B bets 10, A raises to 20 total, and B calls 10 more. Each player adds 20; the final pot is 80. Only after action closes does the example reach showdown. This demonstrates action and accounting, not a recommended line.

Bumped only L20 contentVersion from 1 to 2 in both curriculum and bank. All 300 question records are unchanged; all 29 other lesson records and all 89 recall-point allocations are unchanged. Coverage and quality reports measure the preserved question data and allocations. Added a full-checkout rendered-lesson regression (not executed here) and a targeted progress regression. Updated the Python progress wrapper to require 34/34 tests.

## Actual verification

- Read both full source files from the pinned parent and verified the exact edits and readbacks. Only L20 metadata and lesson content changed; all 300 ordered question records match the parent. The eight existing L20 expected choices agree with an independent scenario-to-purpose/response mapping.
- Independently computed the river action and additional contributions in JavaScript: pot sequence after actions 40, 50, 70, 80. The raise increment is a full 10; both players end the street with matched contributions of 20.
- Executed all 34 progress test bodies against the actual unchanged progress JavaScript and continuation helper in V8 using mocked filesystem/path/assertion functions and JSON cloning for plain test fixtures. 34/34 passed, 557 assertion calls. The new case confirms 29 other completed marks remain complete, L20's version-1 mark becomes revisit, L20 is the next destination, no automatic saved-state write occurs, an explicit new completion stores version 2, and original/unrelated storage is preserved. This was not a native Node CLI or browser run.
- Repinned the blank teaching-review worksheet to the new substantive candidate. Verified all 300 question links and 60 complete catalog/lesson ranges against the new source; all 330 dispositions remain NOT REVIEWED.
- Updated the standalone release launcher as a conversation download, poker_foundations_release_launcher_t19i.py, SHA256 5aa5550fd3cf1675b71ea93c082b30f87e1267137682702b3b173288ddd48975. It differs from the T19G launcher only in its reviewed commit pin; syntax and CLI help checked. Full Windows execution is untested. The older launcher remains historical, not the current candidate.

Committed blobs: curriculum 49029b10cffe2e40972b9572342bfffdd25fcf15; lesson bank b19d4ed1f12ae181c96fb6d469f07e0d617d3341; rendered regression 5f2ac12cfe1a1c4aa9527c3deb49b35fdc3329f4; progress test 294cfad48a939a149c72c8441ddad188ee94a3a9; Python wrapper 9202d371e7f3ce80ddd35da798a2e04e9f58adbd.

## Release boundary

A fresh direct git ls-remote returned exit 128, Could not resolve host: github.com. Complete checkout, actual generated site build, full Python and real browser checks, independent teaching review and owner approval remain outstanding. This is an AI editorial correction, not independent human approval. No generated HTML or search snapshot was changed; no merge or deployment. Next T19J: obtain actual release logs or independent reviewer findings and address demonstrated failures.

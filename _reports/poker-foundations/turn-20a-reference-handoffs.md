# T20A: Direct reference handoffs from expanded lessons

Parent checkpoint `ec9fffdfbe439cf4fea72e58c0957521152f3540`. Substantive candidate `5d968f2483bd43d5bd53c07c32c4497fa76a3edb`.

## Observed issue

Native git ls-remote exited 128, unable to resolve github.com. No complete local checkout was available. Retrieved the actual current catalog and question bank (Git blobs 49029b10cffe2e40972b9572342bfffdd25fcf15 and b19d4ed1f12ae181c96fb6d469f07e0d617d3341). The question feedback renderer and optional-reference list previously linked to bare source routes, even when the route is shared with the original course. On these six pages the expanded lesson blocks precede the original short lesson and full reference article. Following a bare reference URL sends a learner to the page entrance instead of the full article. The existing original course builder supplies the native lesson-reference heading on every shared lesson route.

| Destination route | Question references | Optional lesson references | Total |
|---|---:|---:|---:|
| first-decisions | 11 | 4 | 15 |
| starting-hand-decisions | 21 | 5 | 26 |
| first-flop-decisions | 10 | 3 | 13 |
| turn-and-river-decisions | 8 | 1 | 9 |
| betting-with-a-purpose | 8 | 1 | 9 |
| ranges-for-beginners | 0 | 1 | 1 |
| Total | 58 | 15 | 73 |

## Correction

Map only bare references to the six shared routes to the existing #lesson-reference destination. Apply the adapter to the 300 feedback reference links and 54 optional lesson reference links. Other routes, exact repair links, original short-lesson navigation, expanded lesson navigation, video links, metadata, authored explanations, stored progress keys and teaching data remain unchanged. No question or lesson versions are changed. The parity plan now requires the native full-reference target on all six shared pages and rejects a target enclosed in a disclosure. Existing missing/duplicate/unavailable anchor and link checks remain intact.

Added a full-render regression method covering all 354 reference occurrences in order, a parity test for absent, duplicated, hidden and disclosure-wrapped reference targets, and browser paths for same-page feedback, cross-page feedback, and optional-reference arrivals in the existing JS-on/off 320/768-pixel contexts. These new integration checks are registered but not executed in the incomplete checkout.

## Executed verification

Recovered the exact previous lesson-access module and test module; native git hash-object matched ccaf8b6e7271b6f09dd9edf9a85c1da6cbb66d55 and b56630fe8012d7bd5feb17d16a64c47b8e26e800. The eight existing native unittest methods passed on Python 3.13.5 before the change. After adding the adapter, all eleven methods passed, including three new tests for the six exact routes, unchanged nonshared/already-fragmented links, and preservation of metadata and continuation paths.

A second native Python check used the actual pinned source's grouped reference inventory (31 distinct routes, 354 occurrences): 73 changed to the existing full-reference fragment and 281 retained their original destinations. This is a projection-based adapter check, not a render of all questions or generated site. The committed adapter and its scoped test file match the native-tested bytes:

| Path | Git blob |
|---|---|
| _scripts/poker_foundations_lesson_access.py | 8621e12b84e5fc7e5a151d55f2ea768b7032c8a5 |
| _tests/test_poker_foundations_lesson_access.py | 28f3b7838284e70c0da1c2317b6322473d4938c0 |

The full lesson-render, parity and browser changes are source-reviewed, not a claim of passing those suites.

## Release boundary

The [T20A release launcher](poker_foundations_release_launcher_t20a.py) repins the full-history T19Z launcher without changing its execution logic. The 30 lessons, 300 questions, 30 recall guides, 12 tools, original material fingerprint, historical frozen digests, teaching worksheet, committed generated public HTML and main branch are unchanged. The 330 independent teaching dispositions remain NOT REVIEWED. No merge, workflow or deployment occurred. The next priority is completing the real full-history checkout and deterministic rebuild, then fixing observed integration failures. Do not substitute more scoped tests for complete release validation.

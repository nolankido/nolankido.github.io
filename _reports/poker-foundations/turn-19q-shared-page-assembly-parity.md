# T19Q: Shared-page assembly parity hardening

Date: 2026-12-04 Pacific. Parent checkpoint 58237f9505fec56c5eca197646311da63902ac95. New substantive candidate 5628ecdddbb146525834b785a237a514832b58e2.

## Actual defect reproduced

The parity auditor checked exact fragment membership and anchor inventories, but an intact set of fragments could pass even when the course chooser or expanded lessons were placed in the wrong location relative to the original short lesson. Wrapping a primary learning target in a native details disclosure could also pass because disclosures were intentionally allowed for individual questions. An original short-lesson heading detached from its section could pass as well.

Recovered the prior auditor, page assembler, legacy navigation validator and existing parity tests at their pinned Git hashes. Ran the 20 existing auditor tests and reproduced 13 false-pass layouts against the prior implementation: four placement/interruption cases, eight open/closed disclosure wrappers, and one detached original heading.

## Improvement

- Require the actual contiguous shared-page insertion contract: the chooser, every expanded lesson in planned order, and the original short-lesson section immediately following.
- Require exactly one original first-pass section and its original heading inside that section.
- Reject primary learning anchors enclosed in details, even if the disclosure starts open. Preserve ordinary optional-practice, answer and recall disclosures inside lessons.
- Add four regression methods exercising the actual page assembler with deterministic fixture lesson HTML. The existing Python discovery pattern automatically includes the new test file.

Verified Git blobs:

| File | Git blob |
|---|---|
| _scripts/poker_foundations_release_audit.py | 2abb5458f10dbe98cf32517982dd21ea51f26a36 |
| _tests/test_poker_foundations_shared_assembly.py | 5d11104f457bdec1295804a7bbe5892eb9cb6dda |
| _reports/poker-foundations/poker_foundations_release_launcher_t19q.py | 57cef20d2c7c71213bc5d9b36420b2505d29b71e |

## Observed results

All 24 scoped native Python methods passed, including the prior 20 and four new methods. The 13 reproduced false passes are now rejected.

Separately ran the exact recovered batch assembler and hardened auditor against six route fixtures using the pinned catalog roster, reconstructed original navigation excerpts and synthetic expanded lesson markup. The catalog field projection and the original markup excerpts matched the connector-derived length and FNV checksums; the six chooser fragments matched the earlier saved chooser bytes exactly. These checksums detect transcription drift and are not a substitute for complete Git-blob verification.

| Route | Lesson IDs | Question IDs |
|---|---:|---:|
| /poker/first-decisions/ | 5 | 38 |
| /poker/starting-hand-decisions/ | 6 | 61 |
| /poker/first-flop-decisions/ | 6 | 87 |
| /poker/turn-and-river-decisions/ | 5 | 46 |
| /poker/ranges-for-beginners/ | 3 | 24 |
| /poker/betting-with-a-purpose/ | 5 | 44 |
| Total | 30 | 300 |

All six positive route fixtures passed; each preserved its original fixture bytes after removing the inserted batch. All 30 recall disclosure placeholders were present. Verified 24 original navigation/heading excerpts against the pinned source checksums and rejected 24 additional adverse route fixtures (four per route). Checked the current source for the existing original-course browser selectors; no selector change was needed.

The complete checkout remains unavailable because direct GitHub access failed DNS resolution. The six assembly cases use the real assembler, verified roster and legacy markup excerpts, but a synthetic expanded lesson renderer. They do not constitute real generated-course output, full lesson rendering, full native regression, browser evidence or independent teaching approval. A complete build must confirm that the strengthened byte-placement contract holds after all site decoration passes.

Repinned the hardened release launcher to 5628ecdddbb146525834b785a237a514832b58e2; the launcher logic is unchanged and syntax/help checks passed. Course data, question records, original course material and the independent-review worksheet were not modified. Existing T19M through T19P scenario and JavaScript evidence remains scoped to unchanged source inputs. No production output, merge, publication or deployment.

T19R: obtain a complete checkout or recover the remaining full-renderer dependencies and data. Prioritize actual generated HTML parity and browser results over additional synthetic coverage.

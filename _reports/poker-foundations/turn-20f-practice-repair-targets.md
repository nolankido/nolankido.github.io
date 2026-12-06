# T20F: Require original practice repair destinations in generated-course parity

Date: 2026-12-06 Pacific. Parent checkpoint `70c053d6a6eab30dbaf35d5617ade3fffc3f2b58`. Substantive candidate `e2092a1adc6f8ebe8f4fbe9e9a9323d0bf78158f`.

## Observed validation gap

T20E requires the exact adapted original practice fragment, including its six full-stage links and eighteen unchanged question-repair links. However, the course link resolver previously checked only expanded-course anchor prefixes and already-required legacy destinations. The original eighteen repair links pointed to legacy headings outside that required set. Consequently, exact source links could survive while their actual destination headings were missing, duplicated or hidden.

Read the actual practice bank (blob 13f0d7339dfdf3be38f46ee8781e03f7a01c9b2f) and all six committed lesson pages. The eighteen authored repair-link occurrences point to these thirteen distinct existing h2 destinations:

| Route slug | Heading IDs | Occurrences |
|---|---|---:|
| first-decisions | chips-owed, round-complete, best-five | 5 |
| starting-hand-decisions | position | 2 |
| first-flop-decisions | made-and-drawing, counterfeited | 4 |
| turn-and-river-decisions | river-reset | 1 |
| ranges-for-beginners | remove-known-cards, known-and-possible, one-reveal | 3 |
| betting-with-a-purpose | value, bluff, purpose | 3 |

Every listed heading occurred exactly once in the corresponding committed page. This is a committed-object inspection, not regenerated output or live HTTP evidence.

## Correction

The parity plan derives the eighteen exact repair occurrences from the expected adapted original practice renderer, not the observed generated page. It adds their deduplicated route-bound anchors to the existing required target sets. The existing link resolver then checks all those occurrences. Shared original-article headings must be unique h2 elements, not hidden/inert/template targets or targets enclosed in a disclosure. This does not change the authored practice renderer, question bank, any learner-facing link or content, or the ten-route parity scope. Exact expanded-fragment checks, native optional feedback, expanded asset checks and original navigation checks remain in place.

The expected source adapter rejects missing or extra repair occurrences and invalid or out-of-plan destinations. This is a narrow source-level check, not a general HTML conformance, CSS visibility or browser navigation engine.

## Actual validation

Fresh native git ls-remote exited 128: Could not resolve host github.com. Full checkout remains unavailable.

Recovered the exact previous audit and navigation modules, with native git hash-object matching c23efe5f821326b355f3f972b559ec43d02e460a and b5084f63f3fdf3c95e1487657298ee7b2a04be19. Used the actual authored destination roster in controlled markup fixtures. The old link resolver counted only the six full-article links and skipped all eighteen repairs. It returned no link issues for all 39 mutations (each of thirteen destinations removed, duplicated or hidden).

The revised native Python 3.13.5 tests passed all six new methods:
- Count all 24 original practice link occurrences (six full articles plus eighteen repairs).
- Reject all 39 previously missed missing, duplicate and hidden destination mutations.
- Reject 39 additional heading-type or disclosure-wrapper mutations (thirteen each for non-h2, open details and closed details).
- Reject seven invalid expected-source repair inventories.
- Reject a target supplied only on a different route.
- Preserve the expected target plan if observed repair markup is removed.

Reran all eight existing original-navigation methods and seven T20E practice-handoff fixture methods against the same unchanged navigation module: 15/15 passed. Total 21 passing scoped native methods. Full-repository practice renderer, full historical/expanded audit suite and final generated-site parity remain unexecuted. No browser pass claimed.

| File | Verified native-tested Git blob |
|---|---|
| _scripts/poker_foundations_release_audit.py | 4ac17e33bba1e8de285344131f8747b0e36750d8 |
| _tests/test_poker_foundations_repair_targets.py | e3f4258e5acd5345b185dadb3a4437714c0d2c08 |

The committed audit and regression test blobs match the exact native-tested files. The existing Python course discovery pattern includes the new test module. The full source renderer is still required for actual release evidence.

## Release boundary

The [T20F launcher](poker_foundations_release_launcher_t20f.py) repins the full-history T20E launcher with no execution change. All 30 expanded lessons, 300 questions, 89 recall points, 12 tools, original practice examples and questions, teaching source blobs, historical frozen hashes, progress material, review worksheet and committed generated outputs remain unchanged. All 330 independent teaching dispositions remain NOT REVIEWED. No main change, merge, workflow or deployment. T20G priority: obtain the complete checkout and reconcile actual build failures; do not substitute further fixture checks for complete release validation.

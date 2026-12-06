# T20E: Direct original-practice reference handoffs

Date: 2026-12-06 Pacific. Parent checkpoint `427230141b9bdbe75c546e84e93ae74e8708381d`. Substantive candidate `70c73697edf7b53f99068699ebb0aacace927cb9`.

## Observed navigation defect

The original practice room renderer still produces six bare lesson-route links labelled "Read the full stage explanation". Expanded lessons precede the original short lesson and full article on those shared pages. As with the T20A expanded reference correction, these links need to select the native full-article heading rather than the page entrance.

Retrieved the actual original practice bank (blob 13f0d7339dfdf3be38f46ee8781e03f7a01c9b2f) and the unchanged committed practice page (blob 4d38f7e42ce1889ad7e37208c4affba66b37e310). All six worked-example links and all eighteen precise question-repair links match the ordered bank inventory. Each of the six committed destination pages contains exactly one h2 with id="lesson-reference" and text "Full explanation and more examples". These are committed-object checks, not live HTTP results or a rebuilt candidate.

## Improvement

Keep poker_practice.py and its original data unchanged. Add a narrowly bounded post-render adapter to the existing original-course navigation module. It requires the six actual anchors with their exact original labels and ordered bare lesson destinations, rejects missing, extra, misdirected or ambiguous links, and inserts only the #lesson-reference suffix. The main builder uses this adapted renderer; the read-only parity plan now includes the original practice fragment as a tenth course route. The existing nine-route scope and expanded totals remain intact. All other rendered bytes, including the original eighteen exact repair links, stay unchanged by the adapter. The whole-site generated-output diff remains to be reviewed.

The full-repository regression checks the real practice renderer, six model disclosures, eighteen questions and repair links, and reverses precisely the six href changes to recover the original markup. The existing practice browser suite now requires all six native full-reference arrivals in each of the normal enhanced, JavaScript-disabled and practice-script-blocked contexts (18 arrivals total). These complete integration checks are registered but not executed.

## Actual validation

Native git ls-remote failed with exit 128: Could not resolve host github.com. Recovered the exact prior original-course navigation module (blob b8fbf33eb512588bb08749d5a08189eec14e63e6) and existing regression module (blob 3860c4304acaede76d57b7764c30a0637d2594eb); both were verified using native git hash-object. All eight existing navigation methods and seven new practice-handoff fixture methods passed on native Python. The new fixture preserves the actual six destination and eighteen repair-link roster from the bank; it is not a complete rendering of the authored original exercises. Reversing the six changes recovers every fixture byte. Adverse tests cover missing, duplicate, mislabeled, reordered, already-pinned or wrong destinations, duplicate hrefs, an extra bare route, and comments/scripts used to impersonate an anchor. Unrelated markup and Unicode offsets are preserved.

A separate connector inspection confirmed the same six bare hrefs and eighteen repair hrefs in the actual committed practice page. Native local Chromium launched, but its first navigation to the temporary loopback HTTP fixture returned net::ERR_BLOCKED_BY_ADMINISTRATOR. No browser arrival passed; the restriction was respected. The full-repository renderer, final parity auditor and registered browser journey remain unexecuted.

| Path | Committed Git blob |
|---|---|
| _scripts/build.py | 9dbb2aa6bb1f854569836616680eba472e36d44e |
| _scripts/poker_foundations_legacy_nav.py | b5084f63f3fdf3c95e1487657298ee7b2a04be19 |
| _scripts/poker_foundations_release_audit.py | c23efe5f821326b355f3f972b559ec43d02e460a |
| _tests/poker_practice_browser.py | 72e88fc3cbdcc5cf223cae6fe6c1dc943dcaf85f |
| _tests/test_poker_foundations_practice_handoff.py | 758f88fcd996b7cca4aa64f5c2d9dd55522fea0e |

The revised navigation adapter and new test blob match the native-tested bytes. The other three integration files are source-reviewed, not executed on a complete checkout.

## Release boundary

The [T20E launcher](poker_foundations_release_launcher_t20e.py) repins the existing full-history launcher without changing execution logic. The 30 expanded lessons, 300 questions, 89 recall points, 12 tools, six original practice examples and eighteen original practice cases remain unchanged. No original lesson material or saved-progress fingerprint inputs, original practice bank, historical frozen hashes, teaching-review worksheet, committed public outputs, main branch or deployment changed. The independent worksheet remains pinned to T20D because teaching source bytes are unchanged, with all 330 lesson/question dispositions NOT REVIEWED. Full checkout, deterministic build, historical integration and generated-site browser evidence remain mandatory. T20F: obtain full-checkout release results and address actual integration failures rather than adding speculative scope.

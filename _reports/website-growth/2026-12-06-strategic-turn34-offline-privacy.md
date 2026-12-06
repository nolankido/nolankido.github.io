# Strategic Turn 34: enforce offline tool privacy before release

December 6, 2026 (Pacific). Integrated on the isolated combined branch at bb3401dc75ab0355f702dbd75079a6c548b29c41, tree 86385abb3e9b2a77259ab42921efac5855b41f8f; parent 3dad09697efc5e1ad53041f5686828089ee41473. Full release still blocked; no production or main change.

## Observed constraints and concrete improvement

Retried GitHub git ls-remote: exit 128, unable to resolve github.com. No complete local checkout, installed Playwright 1.57.0 rather than 1.55.0, standalone html5lib missing (vendored 1.1 available). Full pinned rebuild was not executed. The standalone book and public hub, contextual links, sitemap, Find and search audit remain pending the actual full build. Do not edit generated site files manually.

The four noindex investment companions already relied on local script handlers and offline markup to prevent requests. In a controlled Chromium negative test of the exact Turn 32 documents, all four allowed a synthetic fetch attempt; every request was intercepted and aborted before transmission. No evidence of existing unsolicited requests or actual disclosure. Added a strict meta Content Security Policy before active content on all four authored pages, preserving scripts and existing links. Policy permits existing inline script/style, denies other default resources, connections, form submissions, base URI and objects. Intentional user navigation to reviewed links remains allowed; this is defense in depth, not a guarantee against hostile browser extensions or all possible malicious inline script. Registry requires one exact early policy, rejects missing/weakened/duplicate/misplaced policy and other HTTP-equiv metadata, retaining all prior checks.

## Executed evidence

- Reconstructed the exact four Turn 32 HTML blobs from Turn 30 ZIP and reviewed path/copy transforms; verified before hashes. Added only the CSP meta. Generated new four output documents by executing the actual registry merge_outputs function locally, twice identical; exact public_assets parity passed.
- 24/24 Python registry tests (18 existing + six policy negative controls). Four full companion HTML5 documents passed vendored html5lib 1.1 with zero parse errors; malformed-page negative control passed.
- First Chromium run exposed an existing reset test string-evaluation assertion incompatible with the stricter policy. Replaced it with locator visibility wait; no unsafe-eval permitted. Corrected run: 16/16 isolated configurations at 320/1280px, JS on/off, 18 internal link occurrences resolved, no ordinary page requests/errors. Four additional synthetic privacy probes each observed connect-src, img-src, script-src-elem and form-action violations, zero requests. All probes route-aborted any attempted network; no user data. No native navigation, public hub browser run or real full-site suite.
- 28/28 existing financial regression groups passed in isolated JS from candidate Git blobs; scripts byte-identical to Turn 32. Node wrapper not executed.
- All 11 modified integration paths verified against tested hashes in the actual commit tree; tracked blob count remains 2,468 and zero repository-authored workflow files.
- Re-pinned Turn 33 validation launcher to new exact commit/tree, retained prior handoff as history. All 18 launcher unit tests passed again. The new ZIP was verified against its three local files (6,920 bytes; SHA256 4a0b95b5516ed7d79e9e9f5cda86b1c2716e947637dcec6117261cb00d466f38). Actual full launch blocked by the environment; do not interpret fixture results as acceptance.

## Remaining release gate

Complete checkout, pinned dependencies and normal localhost/browser capability, existing standalone book and site builders, real search audit, full unit/browser suite, sitemap and Find regeneration, review generated delta and separate live GETs after an approved release. Use the Turn 34 handoff instead of the old pin. Do not merge or deploy on partial checks. No Actions, paid services, new analytics, source manifest or public hub changes. Next Turn 35: obtain actual full rebuild receipt and resolve observed integration failures; do not add more prototype features.

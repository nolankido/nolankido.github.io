# Strategic Turn 36: exact generated-artifact parity and release blockers

December 6, 2026. Isolated integration commit 336de896c40d9041e2228991a0278ff1909edb2a, tree b99c4e2ea7521d4ff6a560e9d19ec8bb4f912996, parent b23f37061e726600b96d5409555711032682cdbc. Production, main, generated pages and the source content are unchanged.

## Implemented

- Correct the existing focused parity gate's standalone file and identity-graph comparisons to use actual bytes rather than text reads that normalize line endings. Decode standalone HTML separately to retain UTF-8 validity checks. Remove redundant entity unescaping from parsed metadata attributes; HTMLParser already performs that decoding.
- Extend the existing parity checker with four source/output companion pairs and four reviewed contextual links. Add four independent findings for manifest/source ownership, generated hub canonical/anchors/tool links, sitemap membership, and Find card/section projection. A missing hub cannot hide separate sitemap and Find gaps. The complete fixture now exercises 36 findings rather than 24; passing this gate remains focused parity only, never release qualification.
- Expand the already registered parity test suite from 15 to 31 methods (including negative cases for line-ending drift, double-encoded descriptions, duplicate or excluded manifest owner, missing source anchors, wrong generated canonical, stale contextual links, duplicate sitemap membership and companion leakage into Find/sitemap). All 31 methods passed locally in synthetic temporary repositories against the exact committed Python files: 66440d84e1134b7dda41f41ff0e8643a71bc9259 and 235f0f8d49edf4923f64424b1c0415cf6529e3b8. This is not a full build, HTML5, live indexability or browser test.

## Observed candidate status

Fresh connector-side inspection of the unchanged generated artifacts at the parent, using the actual recursive Git tree and retrieved manifest, source, sitemap, Find and contextual files (not a Python execution against a complete checkout):

- The tree contains 2,469 tracked blobs and no repository-authored workflows. Both changed files match their tested hashes on integration readback.
- Four of four companion pairs have identical source/output Git blob identifiers. The hub has exactly one manifest owner, six source anchor IDs and four intended source tool links.
- The generated hub path does not exist in the tree. All four reviewed contextual links occur once in their respective source and zero times in their generated outputs.
- The current sitemap contains 236 locations, zero hub locations and zero companion locations. Find has no hub card or packed hub sections and no companion link.
- Five of six standalone book pairs match; One Workflow at a Time remains stale (source c2b0e4d1a6374312e9bfbc4c2a82dd6887af5e86, output 693a4a1e236a6635dace11eba1aa9a821592b7ed).

These observations identify seven unresolved Decision Center projection/link findings plus the independent book byte mismatch. Other historical parity findings were not re-executed on the actual complete repository. Do not interpret these eight findings as a complete inventory of release failures.

## Release readiness

Retried GitHub resolution and git ls-remote; the host is still unavailable (exit 128). Installed Playwright 1.57.0 rather than the pinned 1.55.0; standalone html5lib absent. No full checkout or actual pinned rebuild. Re-pinned the existing validation handoff to 336de896c40d9041e2228991a0278ff1909edb2a and b99c4e2ea7521d4ff6a560e9d19ec8bb4f912996; all 18 launcher tests passed locally. ZIP contains three verified files, 6,920 bytes, SHA256 b51f2a4f02d7f923a2ea60fb6a1016988c5b1c0825cfe70e86302ff8ac5a3cfa. No manual generated-output changes, workflow changes, new service, live requests, merge or deployment. Next action remains a complete local checkout, official deterministic rebuild, real search audit, strict HTML5, full unit/browser acceptance, review and separate post-release GET receipts. Do not add feature scope merely to avoid the environment blocker.

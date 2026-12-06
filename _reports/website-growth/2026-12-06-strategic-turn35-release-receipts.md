# Strategic Turn 35: close Decision Center release-receipt coverage gaps

December 6, 2026. Integrated nonproduction commit b23f37061e726600b96d5409555711032682cdbc, tree 50805b83cf6e31b9b5c5ca4c6721fb82652152d5; parent bb3401dc75ab0355f702dbd75079a6c548b29c41. No production, main, calculator, public content, or generated site output changes.

## Observed problem

The existing default priority GET receipt had 59 targets but omitted the proposed canonical Decision Center, all four noindex tools, and the Resources page carrying its new contextual link. Its prior scope could pass without evaluating those routes. The live indexability audit likewise did not require the proposed hub when absent from the sitemap and did not explicitly inspect the four noindex downloads. These are verification coverage defects, not evidence that the live website is missing or incorrectly indexing anything.

## Implemented

- Extend priority exact-byte receipt to 65 unique routes, retaining all 59 previous targets. The hub, four companions, Resources, Technology, workflow pilot, book, Find and sitemap now all have explicit priority coverage.
- Require the hub, Resources and workflow pilot in the existing indexability sample, and add all four companion URLs to the global-noindex exclusion checks (five to nine exclusions). Preserve existing crawl, status, canonical, reachability, robots and exact-byte logic. No real HTTP checks performed.
- Register 11 new offline regression methods in the existing manual release runner. They require every changed public surface; missing local registration blocks before GET even for explicit selection, stale or missing response bytes fail, transport uncertainty stays inconclusive, missing hub in sitemap fails, canonical/noindex mismatch fails, and every tool must be HTML at its exact URL with global noindex and absent from the sitemap.

## Executed evidence and limits

- 11/11 new regression methods passed in a local isolated Python fixture, with 11 missing-registration scenarios, 18 synthetic HTTP/byte mismatch scenarios, 20 synthetic tool metadata/status/redirect scenarios and four sitemap-exclusion scenarios among their subtests. Three selected tests also failed as expected after reverting just the route additions, reproducing the original omission.
- Local tests used the exact new test file (Git blob b149773bfc87635b4557f4cedc88fcfce339d71b), byte-verified excerpts of real candidate audit/classification functions and route declarations (f25f889f2e1677d31d0920ef7e5eca8489bfa2e8, 26f741b63b4c4b0379a229975152230658d30cc7), and the actual directive parser excerpt (4f27c33ff4f2150d824bbc69a0e89e0aeea77ab8). Full checkout dependencies were not reconstructed; the unused import symbols and check_live inventory/transport boundary were fail-closed stubs, and all HTTP calls were forbidden. No full module import, actual check_live.targets inventory execution, HTTP transport or actual sitemap parsing tested in this isolated run. The committed test imports the normal real modules on a complete checkout.
- Four integration paths verified on commit readback. Recursive tree has 2,469 tracked blobs and zero repository-authored workflow files.
- Re-pinned existing validation launcher to the exact new commit/tree/count; 18/18 launcher tests passed locally. Three-entry ZIP verified against local files: 6,922 bytes, SHA256 9823c10186d560016cefc03c08a6b36c71020ccd840f5029a03eb030e753c6ba.

## Release status

Retried git ls-remote: exit 128, could not resolve github.com. Playwright 1.57.0 rather than pinned 1.55.0; standalone html5lib package still absent. The complete pinned rebuild cannot run in this environment. Existing stale book, new hub, contextual outputs, sitemap, Find, search audit, full local unit/browser suite and release receipt remain outstanding. No actual live status, byte, indexing or ranking claims. No GitHub Actions, external infrastructure, new analytics, paid services or deployment. Use the Turn 35 handoff instead of Turn 34. The next release step is to run it on a capable local checkout, review the actual generated delta and address observed failures; additional prototype turns are not a substitute for that release gate.

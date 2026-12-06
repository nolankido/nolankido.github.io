# Strategic Turn 30: offline workflow usability and bounded browser qualification

December 5, 2026. Parent: df5cbf2e41a754f58f2b1fece83dd4f9c3ff239e. Draft PR 485 only.

## Changes

Added visible links back to the decision center and onward to the next stage in all three calculators. Inputs remain manual and unsaved; the hub warns readers to keep the four folders together and record inputs before leaving. Controls are disabled until JavaScript initializes. Changed inputs and quality choices hide stale results and announce the dirty state. Successful submissions focus the result heading and failed submissions focus the error. Reset regenerates the fictional defaults. Print styles avoid forcing long fieldsets to remain on one page. No changes to the three pure financial cores or the hub worksheet script. Unknown/failed quality remains a hold.

## Executed verification

- 28 prior cross-model numerical regression groups passed in an isolated JS runtime on candidate cores; the Node file-loading CLI wrapper was not executed.
- Reconstructed all four candidate HTML files locally and verified exact Git blob hashes. Actual headless Chromium set_content: 16/16 isolated page configurations (four pages, 320/1280px, JS on/off), including skip link focus/activation, overflow, default and reverted quality holds, input errors, stale-result suppression, result/error focus, reproducible reset, no-JS disabled calculator controls, worksheet print rendering, literal markup in notes, no page errors or automatic requests.
- 18 internal link occurrences resolved to exact packaged local targets and fragments; duplicate IDs and orphan labels checked. Actual file:// navigation returned ERR_BLOCKED_BY_ADMINISTRATOR. Native inter-page browser navigation not executed; no attempt to circumvent browser policy. External targets were not live-tested.
- Separate Chromium Letter PDF smoke: three pages, all 80 synthetic numbered evidence lines and final sentinel retained, quality-hold text present (text extraction only, not physical printer or visual pagination validation).
- Deterministic preview packager: four exact Git blobs, six ZIP entries including README and SHA256SUMS; CRC and bytes verified; two builds byte-identical. ZIP SHA256 d474ae15db2af4382cfbc66d7e7d0045b2751062f45dc058507116f0297ef2eb (22,803 bytes). The ZIP is a separately supplied user artifact, not a repository binary.

Exact HTML blobs:
- turn25-workflow-economics/calculator.html: af9d36024e8b2243cc5317c8728248e9677d02ab
- turn26-investment-analysis/scenarios.html: a417433aa85a6d625baeab7dc1bfd3267955c483
- turn27-investment-risk/risk.html: fa68df216515610fa0672e73350e8532fc0a649e
- turn28-decision-center/index.html: 738bb04533b2cb555ac31a61f985dce7a38a9ae2

Run from repository root:
```
python _reports/website-growth/turn30-offline-qualification/test_workflow_browser.py
python _reports/website-growth/turn30-offline-qualification/build_preview.py /path/to/preview.zip
```
Browser tests require local Playwright and Chromium (CHROMIUM_PATH may be set); packager uses Python standard library. Open the extracted turn28-decision-center/index.html on a trusted browser that permits local HTML files.

## Scope

Staged offline qualification only. Full checkout/build, strict HTML5 (missing html5lib), search audit, whole-site browser suite, native file navigation, full print visual validation, live HTTP and production deployment not qualified. GitHub DNS remains unavailable in the local execution environment. No tracking, external dependencies in HTML, paid service, Actions, main or production changes.

Next: Turn 31, prepare reviewed public integration and source/route ownership plan for the four-stage investment workflow; preserve the existing noindex offline tool boundary and full release gate.

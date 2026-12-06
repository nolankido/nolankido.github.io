# Strategic growth sprint: Turn 07, authentic photography and visual identity

Date: 2026-12-04 (Pacific). Status: staged visual components and tested private preparation tool; no production deployment.

## Visual audit

Reviewed 14 main-branch HTML pages: Home, About, Bio, Technology, Projects, AI in Real Life, Books, three individual book pages, Poker, player profile, Living Well and Creative. Neither Home/About nor Bio contains an embedded author portrait. The Books catalog and all three sampled book pages lack embedded cover imagery. The Projects and AI in Real Life hubs lack embedded images. The Technology hub already uses two real project screenshots and two tool screenshots. The Poker hub contains one comic and six archived video thumbnails. The Creative hub contains comics, a project screenshot and a fictional RightsReceipt illustration. The existing social metadata and sharing-card validator are already established; retain them rather than inventing a new identity graphic. The separate Person graph contains no image field. This is a sample of the named pages, not an exhaustive repository image inventory or a live browser audit.

Pinned main commit b7a354a752da816b11ebf5771b25cd3417ca0f76. Fetched these ten asset files as binary/base64 from the repository and parsed dimensions from their PNG/JPEG headers. Counts are file bytes, not measured network transfer sizes.

| Asset (relative to assets/) | Pixels | Bytes |
| --- | --- | ---: |
| projects/preflight-holmes-report.png | 1200 x 1349 | 273839 |
| projects/dinner-on-time-preview.jpg | 2400 x 1396 | 154226 |
| work/task-brief-preview.png | 1044 x 600 | 81265 |
| work/ai-time-savings-preview.png | 1044 x 600 | 67916 |
| poker/comics/learn-no-limit-holdem.jpg | 687 x 1024 | 274822 |
| poker/comics/best-five-cards-win.jpg | 512 x 286 | 102350 |
| poker/comics/good-decision-bad-river.jpg | 512 x 286 | 94977 |
| poker/video-thumbnails/portland-deepstack.jpg | 480 x 360 | 19101 |
| poker/video-thumbnails/reserve-day-1.jpg | 480 x 360 | 17282 |
| social/nolan-kido-ai.png | 1200 x 630 | 10306 |

Existing provenance:
- [Project sources](../visibility-sprint/project-sources.md) documents the archived Preflight screenshot, pinned source commit and retained MIT notice. Do not repurpose an archived report as current performance evidence.
- [Work preview provenance](../work-preview-provenance.json) documents the real browser tool captures using fictional teaching inputs. The two images' dimensions match the committed records and current Technology markup; current file blobs are 31222c211e299f18f890e915d2c206928de14a67 and b268197dfc18275873e9ae7344f357291826c227. No fresh visual recapture or independent SHA-256 comparison to the historical ledger was performed.
- [NolanPoker thumbnail manifest](../../_source/poker/nolanpoker-video-thumbnails.json) identifies local snapshots and recorded provenance. A video thumbnail is not automatically approved for use as the author's professional portrait. Comics and fictional demonstration art remain labeled as such.
- [Existing identity roadmap](../identity-visibility-strategy-2026-11-04.md) explicitly requires owner approval of real image rights for a portrait. No rights-approved portrait or exact book cover has been supplied in this turn.

## Implemented visual improvement

Add the two existing tool screenshots to their corresponding cards on the Projects hub, directly below the existing title links, using the current local images. Total added potential image payload: 149181 bytes, before caching/transfer effects. Include explicit dimensions, lazy loading, async decoding, descriptive alt text, an accessible full-size screenshot link, and captions that identify the fictional inputs and avoid a productivity claim. Use scoped CSS, responsive image width and preserved aspect ratio, with no extra script, third-party request, schema claim, artificial portrait or image derivative. Preserve all original page prose, anchors and links.

- [Reusable visual figures](strategic-turn07-project-visuals.html), blob ef7e23ab3c60e8487050f5151bf65bfed12199b0.
- [Scoped stylesheet](strategic-turn07-project-visuals.css), blob 8d92469413cdc95b3a134f6393313f38a7c72248.
- [Main and PR 484 staged source](strategic-turn07-projects-main-and-pr484-candidate.html). Original shared Projects blob 6894c8383fba667b61addf7c4c7287f42bb16e81, candidate a68c218364db756a3f84d9750bf3456fdf64f756.
- [PR 483 staged source](strategic-turn07-projects-pr483-candidate.html). Original blob 3c5b4be03d7328c9b873dbcdd22aa0dea717a6b5, candidate 6eb55607f161f1139207a59d3df4160a4b8bed56.

24 structural assertions passed across the three pinned source versions (8 each). The original source is byte-identical after removing the inserted figures; 11 IDs retained per version; existing distinct hrefs retained, increasing from 43 to 45 for main/484 and 44 to 46 for 483. All four committed files read back exactly. In a standalone Chromium test at 320, 390, 768 and 1280 px, both figures retained aspect ratio without horizontal overflow and native keyboard focus was visible. The component CSS and markup hashes match committed files. The browser blocked navigation, so tests used set_content with synthetic dimension-matched data images substituted only for image sources. No actual screenshot rendering, full-page CSS integration or accessibility compliance is claimed. No HTTP requests or page errors occurred during those four fixture checks.

## Authentic portrait preparation

Implemented [prepare_author_photo.py](turn07-photo-preparation/prepare_author_photo.py) and [ten regression tests](turn07-photo-preparation/test_prepare_author_photo.py). The optional local tool requires Pillow with WebP support. It checks an explicit approval record for the exact source SHA-256 and intended website portrait use, preserves the original file, applies EXIF orientation and color conversion where supported, writes pixel-only JPEG/WebP derivatives at up to 320/640/960px widths without upscaling, checks each output is <=250000 bytes, and refuses to overwrite existing output directories. It does not crop, upload, publish, establish ownership, guarantee visually private content, or enforce a destination outside the repo. Keep source, approval and output receipt private. Human visual and rights review remains mandatory. HEIC must be exported to a supported format first. All ten local tests passed on synthetic geometric fixtures, including metadata stripping, orientation, missing approval, wrong hash/context, path traversal-like slug, existing output protection, no upscaling, transparency rejection and small-source rejection. Committed script/test blobs 1bcba035fc308a50c1d3532bf8edaad843cebf68 and b53f73cd2fbc5f96f52760ebd8ce4d2479ea9e18 match the locally executed files. No real portrait was processed. The separate downloadable kit includes a shot brief, unapproved template, script and tests.

## Next authentic assets and acceptance

1. Owner-approved vertical chest-up portrait for Home/About, neutral background, adequate resolution (prefer >=1200 pixels wide), rights checked, no private details. Prefer a text-led homepage until an actual portrait is approved; no empty placeholder or synthetic face. Once approved, use actual dimensions, responsive picture/srcset with JPEG fallback, appropriate first-screen loading priority and contextual alternative text. Confirm the served file before adding it to Person metadata.
2. Landscape working photograph in a real writing/research/software environment, independently cleared. Check backgrounds for identifiable records, messages and third-party faces. Use only where it explains actual work.
3. Real tournament photograph for the player profile if relevant and approved for website use, with accurate factual caption. Do not imply professional status, profit or tournament results from a photograph.
4. Exact approved publication covers, matched to title and edition; keep publishing files and approvals private until selected. Do not mistake current typographic social cards for the actual covers.

PRs 483/484 remain draft at the inspected heads e319934e4def688120695ad5f659898822078490 and 195c2a44f444bed90461bf6256fb552455e2d62c. Fresh Git preflight failed DNS (exit 128). Integrate the staged Projects insertions and scoped stylesheet only on a reconciled release base with actual source comparison, deterministic build, search audit, full tests and actual browser rendering, then verify public bytes. No public source, main, tracking, canonical, existing asset or Person schema changed. No new site dependency, paid service or workflow. No measured SEO, engagement or performance gain claimed.

Next: Turn 08, complete verified book inventory; distinguish author-supplied retailer evidence, user-reported publication, candidate catalog entries, exact editions and cover assets, and preserve the existing book-discovery releases.

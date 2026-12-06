# Strategic growth sprint: Turn 08, verified author book inventory

Date: December 4, 2026 (Pacific). Status: reconciled work identities and edition-evidence register, staged for catalog implementation; no production changes.

## Findings

The live Books catalog lists three author-described works with author-supplied Kindle links. The pinned main and PR 483 Person graphs and sitemap contain three separate canonical book identities. PR 483 also has a publication notice for The Definitive Guide to ICM, but no separate ICM canonical; PR 484 has four canonical author pages and an AI books collection. Both release candidates remain draft and unmerged at review.

The historical edition ledger at downloads/nolan-kido-book-edition-evidence.json (blob 86b6fac3405b56e6a7cfb03102cb66da42fbd91e) contains two format matrices and a supplementary third title. Its scope predates the third standalone author page and fourth candidate. Preserve this historical record and existing verifier contracts. The new [normalized inventory](2026-12-04-strategic-turn08-book-inventory.json) covers four works and twelve format-specific rows (Kindle, paperback, hardcover). It distinguishes author evidence from independently verified retailer metadata, and website release state from book publication state.

| Work | Main | PR 483 | PR 484 | Kindle evidence |
| --- | --- | --- | --- | --- |
| One Workflow at a Time | Author page | Author page | Author page | Author-supplied ASIN B0HRQNCP7Y |
| How to Play No-Limit Texas Hold’em | Author page | Author page | Author page | Author-supplied ASIN B0HSB98324 |
| AI Works, Human Decides | Author page | Author page | Author page | Author-supplied ASIN B0HSF8K76R |
| The Definitive Guide to ICM | Not listed | Publication notice | Separate author page | Author-reported publication, exact retailer link and ASIN not established |

Three exact author-supplied Amazon product URLs were attempted using web retrieval; none provided accessible product-detail evidence. Searches did not establish an exact independently inspectable ICM listing. Inaccessibility or absent search results do not establish nonpublication or nonavailability. No KDP account was inspected. All twelve format rows retain retailer verification status not_verified. No retail price, stock, reviews, ISBN, publication date or official cover has been authenticated. Private or pending publishing plans are deliberately excluded from this public repository report. Do not infer a book edition from the separate 10 BB study resource or any course.

## Verification receipt

80 connector-side assertions passed against the three pinned sitemap, author graph and catalog sets and the four selected canonical book pages (three main and one candidate). Checked: canonical membership and catalog links, exact identity and author ID, graph counts, three exact author-supplied links and ASIN suffixes, PR 483 publication notice, selected page canonical and Book entity, three existing companion links per work, absence of unsupported edition fields in Book entities, and absence of an invented ICM buy link. This is a structural comparison of the listed repository documents, not a complete source/output parity, live crawl or retailer validation.

Pinned base main b7a354a752da816b11ebf5771b25cd3417ca0f76; PR 483 e319934e4def688120695ad5f659898822078490; PR 484 195c2a44f444bed90461bf6256fb552455e2d62c. The inventory records exact catalog, graph, sitemap and selected page blobs. Read-back validation confirmed four unique work IDs, twelve edition rows, three known author-supplied ASINs and no promoted retail or cover verification.

## Catalog implementation requirements (Turn 09)

1. Reconcile PRs 483 and 484 before overlapping changes. Do not build another independent ICM page or AI collection. Use the existing main catalog routes until candidate release is qualified and served.
2. Present two clear reader categories: practical AI and poker. Use the existing individual book titles, author descriptions and free companion exercises. Distinguish author-supplied Kindle links from author-reported publication without an exact listing. No invented offers, formats or official covers. A prepared manuscript or cover is not publication proof.
3. Keep the current Book entity IDs, Person ID, native retail destinations and existing analytics contracts. Preserve all existing catalog bookmarks and original educational materials. Reuse the existing book metadata and source parity validators rather than hand-writing conflicting generated output.
4. Obtain exact edition-level evidence before promoting each format. Record title/byline, format, marketplace, ASIN or print ISBN as applicable, precise retailer URL, observation date and evidence source. Separately obtain cover rights approval and match the cover to that edition. Do not store private KDP exports, account details or private source manuscripts in this public repository.
5. After integration, run the existing deterministic build, search audit and local regression/browser validation, then verify live bytes. No GitHub Actions, new tracking, subscriptions or production mutations were performed in this turn.

Next: Turn 09, redesign the Books catalog using this register and existing release candidates.

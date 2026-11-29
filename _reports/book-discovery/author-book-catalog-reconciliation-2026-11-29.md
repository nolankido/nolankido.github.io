# Author and book discovery sprint, first catalog reconciliation
Date: November 29, 2026

## Changes
- Clarify the two AI book entry points in the first catalog section, with Nolan Kido explicitly identified as the author and a distinct reader purpose for each.
- Add a visible, separate publication update for The Definitive Guide to ICM by Nolan Kido: Kindle publication is author-confirmed; product URL, ASIN and print retailer status are unestablished. Link to the existing independently authored tournament-equity workshop, not an alleged book excerpt.
- Include the new title and status in catalog description, Open Graph, Twitter, visible summary, CollectionPage description and native Find description.
- Set the catalog revision to November 29, 2026 in its registry and sitemap; retain the exact three reviewed canonical Book entities and their existing retail destinations.
- Do not associate pen-name titles, add unconfirmed tournament volumes, infer ISBNs, invent an Amazon link or claim retailer verification.

## Scope and verification
The existing book builder copies exact reviewed source bytes to standalone HTML; the same candidate blob is used for both paths. Bounded connector-side checks confirmed the original three itemList entries are unchanged, the catalog canonical book links remain unique, the new ICM anchor has a matching link, the ICM companion appears in the existing sitemap, the old Amazon anchor count is unchanged, metadata is aligned, and the revised catalog lastmod is present. This was not a full checked-out Python build, HTML5 parser, browser run, or live deployment check. The container could not resolve GitHub to clone the repository. The inherited search audit snapshot is stale and has not been hand-edited. Run the local release checks and regenerate the search audit before merging. No GitHub Actions or new service was introduced.

A future turn should establish an exact retailer product URL and ASIN and integrate the dedicated ICM author page with the full Book registry, sitemap, Find, identity graph and validation. Author confirmation is not independent verification of Amazon listing metadata.

# Author-discovery release: Turn 40 native book navigation

Reviewed December 2, 2026. Parent candidate `847f3a9c22dff9cfa339a439c6c728e0e85bd008`; main `b7a354a752da816b11ebf5771b25cd3417ca0f76`.

The direct Git checkout preflight remains blocked by DNS resolution (exit 128). A public source archive could not be downloaded either. Reused the exact four repository Python modules and Turn 39 fixture suite from the previous isolated local recovery, checking their committed Git blob identifiers.

Reproduced a release-registry defect: raw href substring checks could count a comment, a non-link data attribute or an inert example as a real native link, and could reject a valid differently quoted/cased anchor. Eleven new test methods exposed ten failures and two errors (including the two subtests of the inert example check). A missing real link from Technology to the AI collection previously allowed an unrelated catalog rewrite.

Use one shared HTMLParser-based native-link counter for individual book inbound routes, the main catalog's exact work links, return-to-catalog links, AI collection expectation and its inbound and item links. Preserve exact canonical relative route matching and the original presence versus exactly-once requirements. Ignore comments, templates and text-only element content; reject repeated href attributes. Parse Home and Creative once per published-book inventory call. This is a structural HTML check, not a browser visibility or full HTML5 check. The new suite is mandatory in the focused local release checklist.

After repair, all 54 locally executed focused tests passed: 43 retained parser/metadata/builder tests and 11 new actual registry integration tests with synthetic pages. Changed local Git blob IDs: book_pages.py 9b900ff6e25f8b7077456b516ae76122367eb25f and test_turn40_native_book_links.py 0ee7a35fe66046394c17ed9d4ab1e117795a7bae. An independent bounded connector-side inspection of eleven committed public HTML files confirmed 26 reviewed navigation contracts; no repeated href attributes were detected in those files. The AI collection has two legitimate catalog backlinks and the contract requires at least one. No full-book or full-site validation against actual checked-out pages is implied.

No public HTML, source content, author claims, audit counts, main ref, deployment or workflow changed. Complete repository checkout, deterministic build, audit regeneration, HTML5, full historical and browser tests, merge and live verification remain outstanding. No SEO/GEO ranking or citation gain claimed.

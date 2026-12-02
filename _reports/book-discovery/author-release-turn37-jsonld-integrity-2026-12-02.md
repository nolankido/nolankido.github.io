# Author-discovery release: Turn 37 strict structured-data integrity

Reviewed December 2, 2026. Parent candidate `09bcfa56c3167a3cfe9fccbac5e99e8a124adc8f`; main `b7a354a752da816b11ebf5771b25cd3417ca0f76`.

Direct Git ls-remote still failed with DNS resolution (Git exit 128). Instead of assuming a full release pass, isolate the actual metadata module and original ten-test metadata suite retrieved from the pinned GitHub candidate. Local Git blob hashes matched both committed originals. Reproduce the ordinary JSON decoder's silent acceptance of contradictory canonical URLs and nested author identifiers.

Add a shared strict single-object JSON-LD decoder to the existing search metadata module. Reject duplicate decoded member names at every depth (including equal duplicate values and escaped key aliases), non-finite constants/numeric overflow, malformed JSON and non-object roots. Preserve valid connected objects, nested lists, numbers and Unicode text. Use this decoder in the main generated-page search audit and the individual book, general catalog and AI-only collection registries. Register the new standalone unit suite in the default focused release checklist. No change to public text, author claims, actual JSON-LD values, sitemap dates, edition links or historical evidence.

Local Python executed the exact original ten tests plus eleven new controls against the revised helper: 21/21 passed. The locally tested revised helper blob is 7139e3128869b76cf351bf62574a01e582393c4c; new test blob is 8bece9364d062c05c2cd6f4933ab5cd140898641. Independent connector-side structural inspection checked sixteen pinned page JSON-LD documents (Home, About, Bio, Technology, Poker, Creative, Find, four works, two book collections, and three AI research pages); all are single objects without duplicate keys or non-finite numbers. Those are bounded checks, not the full search audit or a browser run. Integrated audit/registry invocation, complete checkout, full deterministic rebuild, audit snapshot regeneration, HTML5, browser and exact-byte production gates remain mandatory.

No Actions, paid APIs, main-ref or production mutation. Do not claim a ranking or generative-citation gain.

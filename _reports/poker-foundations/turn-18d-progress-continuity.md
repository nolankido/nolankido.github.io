# T18D: Safe cached-page progress continuity and browser journey regression

Date: 2026-12-03 Pacific. Parent 663a0a6b7b0b1d73a67c302776d2ef64e587f8a1. Development branch only.

## Confirmed behavior gap and correction

The existing persisted-pageshow listener called the same conflict-suspension method as a live storage event. Returning to a cached lesson after completing another lesson could therefore leave the returning page with stale progress and remembering disabled until an explicit reload. Track whether the current page state is a clean copy of successfully read or written saved progress. On a persisted pageshow, only that clean saved state can be rehydrated from storage without writing. Temporary marks, a local edit with a failed save, and explicit disable/reset actions are not automatically replaced. An externally cleared record stays cleared; corrupt/newer data and storage failure stay blocked with the last readable page state. Existing optimistic compare-before-write and live storage-event behavior are retained. No atomic localStorage race guarantee is added.

No changes to stored schema, course questions, answer keys, lesson IDs/versions, routes, source content or generated public HTML.

## Actual executed checks

- Retried direct git checkout/ls-remote; github.com DNS resolution failed.
- Reconstructed the exact parent progress asset locally; Git blob hash matched d7fd5848fcb65b1ee36aa15c2a1e9ab60fb10b64. Applied the patch and executed Node v22.16.0 against the revised asset (94b0759ab9b640b21ea07d53d7a453ff2d10f86c) and the exact new continuity test helper (eff73ee77de1084283ea70d9998aeb1de96adb9c), using the 30-lesson and original six-stage configuration projection read from the pinned repository and the existing in-memory storage fixture interface.
- Actual local Node run: 8/8 new tests passed, covering clean saved refresh with earlier storage notification, external reset, temporary conflicting marks, failed local save, opt-out, malformed or newer data, unavailable storage, and 30 consecutive recreated controllers/resume destinations. This is a controller-level test, not real navigation.
- Retrieved the staged asset, extended suite, helper, pinned full curriculum and legacy fixture through the connector and ran the full unmodified test bodies using an isolated V8 CommonJS/assertion and file/path adapter. All 33/33 tests completed, 512 assertion calls. This is not a full Node CLI run of all 33 tests.
- Syntax checks passed for the local revised asset and helper. New browser test source compiled in Python.

## Browser verification remains blocked

Added _tests/poker_foundations_continuity_browser.py (4d14c242d18a30d8ab890e36b4cacdbb4c36f4fd). The existing browser inventory discovers the new script. It requires the generated site and checks the dashboard links, all 30 sequential lesson transitions, opt-in persistence, external storage notification and explicitly dispatched persisted-pageshow event, completion/reset behavior, legacy and unrelated-key isolation, and one native optional-question fragment arrival with JavaScript disabled and feedback still closed. The event dispatch deliberately does not claim actual browser back/forward cache activation.

Chromium 144.0.7559.96 launched through Playwright against a separate locally constructed route/markup fixture, but its first loopback HTTP navigation failed with net::ERR_BLOCKED_BY_ADMINISTRATOR. No browser journey passed; no attempt to circumvent that restriction. Full generated-site execution, actual browser accessibility/reflow and whole-site integration remain unverified.

## Next step

Execute the full course source/render/build and browser release suite from a complete checkout with ordinary local loopback browser access. The new continuity browser regression must pass on real generated pages, not fixture pages. No publication or teaching approval. All 300 questions remain drafts.

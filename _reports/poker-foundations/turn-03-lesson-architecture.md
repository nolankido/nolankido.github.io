# T03: Expanded lesson architecture and first pilot

Date: 2026-12-02. Parent 3e17df9208ca8d4acb6a3bcd19dfcc28bb651612. Source implementation, focused tests and integration hooks; not a production release.

The interrupted T03 chat did not commit its temporary files. This turn reconstructed the complete plan roster from the master specification (section 5) rather than guessing its state.

## Implementation
- `_source/poker/foundations-curriculum.json`: schema version 1, six modules, 30 stable lesson IDs L01-L30, 30 primary skill IDs, 225 minutes, 300 allocated future questions. All 31 distinct on-site reference/resume/map paths verified against the pinned public manifest. Module totals exactly match the plan. Sequence prerequisites are recommended order, not access gates. Planned records have no actionable canonical route/anchor or practice IDs.
- `_source/poker/foundations-pilots.json`: one L01 draft pilot (4 minutes; two question records, both draft), worked example, assumptions, corrective feedback, misconceptions, recall, optional video field null. Objective and quota match master plan. No claim of human review, validated bank or learning outcomes.
- `_scripts/poker_foundations_v2.py`: strict roster, module totals, prior-dependency, ID, link, question proof and card validation, HTML escaping, semantic static renderer with native disclosures; uses existing card renderer in production. Pilot location /poker/first-decisions/#pf-l01. Retains original six-stage lesson and reference; unavailable L02-L05 are text, not links. The next button takes learners to the existing short lesson. Previous/map and Study Desk links retain existing destinations. No scripts, storage mutations, analytics or new canonical. Expanded-lesson progress is explicitly not saved yet.
- Shared `poker_beginner_path.decorate` invokes the new decorator after legacy lesson support; `poker_finder.guide_sections` uses that same hook. This is source-level integration for build, library and Finder. Original first-lesson manifest row receives the substantive date/revision, not a new route. Existing legacy selectors are preserved; pilot uses distinct pf-* identifiers and classes. No public output edited.
- The 13 v1 progress fingerprint inputs are untouched, including poker_course.py, poker_lessons.py and all six authored lesson bodies. Existing Study Desk source/config and storage key unchanged; confirm actual v1 imports in full browser validation.
- Existing local test discovery will see `_tests/test_poker_foundations_v2.py`. Five Python test methods ran successfully in a local scoped fixture of relevant manifest routes and a stub card renderer; 18 mutation subtests rejected, markup checks passed, HTML escaping and optional companion-link contract tested. Test file and implementation are exact local files, whose expected Git blobs are listed below. No full-site build, historical suite, actual Finder rendering, browser or deployed verification performed here.

## Authoring contract
1. Maintain stable Lxx, Mxx, skill and q.lxx.nnn IDs; keep existing 225-minute/300-quota allocation unless a reviewed plan revision changes it. Prerequisites must reference earlier IDs. Do not use lesson labels or URLs as progress identifiers.
2. A planned record has null canonicalPath/anchor, empty practiceIds. To add a pilot, choose a reviewed existing lesson path and a unique pf-lxx anchor; supply matching contentVersion and question IDs, and a corresponding content record. This version supports pilot sections on the six legacy lesson routes. Future standalone pages require coordinated manifest/build/search work, not guessed URLs.
3. Each content record requires teach paragraphs, worked setup/answer, questions, misconceptions, recall and optional video. Question options have stable IDs, text and specific feedback. Two typed rules scenario kinds are supported here: fold-winner (positive fictional pot, sole remaining player a or b) and shared-cards (two hole cards per player, 3/4/5 distinct community cards, legal deck). Correct choices derived from scenario, not trusted blindly. Add tested typed validators for new question kinds. Do not mislabel strategic judgment or prose as mechanically proven.
4. Reference paths must be registered indexable on-site poker routes. Optional video link pair requires separately verified existing companion and transcript routes; null until available. Route validation alone does not verify the actual video. Do not add speculative video or book links. Rendered feedback is native closed details; no answers sent or saved.
5. Reuse existing styling/card renderer. Keep native navigation, no-JS content and existing six-stage progress. T04 must implement explicit expanded progress version/adapter and migration decisions; don't equate completing a legacy stage with mastery of all mapped new skills.
6. Run `python -m unittest discover -s _tests -p test_poker_foundations_v2.py -v`. In a complete checkout run existing builder and full release suite, inspect actual generated first lesson, Finder passages, metadata, mobile/keyboard behavior and legacy progress. Resolve T02 stale output and any historical regression with reviewed current-byte evidence; never hand-edit generated outputs or snapshots.

## Tested file identity
- _source/poker/foundations-curriculum.json: 9d3068af8172c5971a7bf2b0d0f7c1accbfc4614
- _source/poker/foundations-pilots.json: 537acbda755231da4f63e8319ed73d5df1159a20
- _scripts/poker_foundations_v2.py: 72ac783b21d2dea4a23e27d25f8e2485043044a9
- _tests/test_poker_foundations_v2.py: 832ed5bb336fcf1147770d8f27fcd55e82e29e22

## Gate
T03 source and scoped test work complete. Full integration build and release remain blocked by DNS/checkout and previous browser navigation restrictions. T02 release gate is still open. No merge or production deployment. Next isolated development T04: compatible progress adapter, local-only dashboard, migration tests.

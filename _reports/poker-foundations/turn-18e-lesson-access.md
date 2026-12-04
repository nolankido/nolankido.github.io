# Poker Foundations Turn 18E: Lesson access and mobile readability

Status: source improvement implemented on the course development branch; complete generated-site validation and publication remain pending.

## Changes

- Add per-lesson, native section navigation for explanation, worked example, core practice, optional practice (where present), common mistakes, review and progress (where rendered). Section targets are focusable without introducing extra sequential tab stops.
- Number practice-question headings, preserve their existing stable question anchors, and associate each native feedback summary with its visible label and specific question heading. No script, quiz form, automatic scoring or answer reveal is required. Standalone feedback callers retain their prior markup.
- Scope reflow, card dimensions, narrow-screen panel padding, section-link wrapping, minimum 44px section-link and disclosure targets, and focus styles to the expanded lessons. Preserve the existing progress storage behavior, lesson and question data, answer order, and original Study Desk.
- Add five isolated markup tests, an all-question renderer regression (requires complete checkout), and an offline representative Chromium fixture.

## Actual validation

Reconstructed the existing progress CSS and verified its parent Git blob hash 31108777b6342398bd737e0928d6e3d3d539eaf5. The revised CSS and new isolated helper/test files were executed locally and matched the staged blobs. Python: 5/5 isolated unit tests passed. Chromium 144.0.7559.96: 12/12 representative fragment cases passed (320, 390, 768 and 1440 CSS pixels at ordinary size; 320 and 390 at 200% root text with increased line, letter, word and paragraph spacing; each with JavaScript enabled and disabled). Verified native answer opening/closing by keyboard, target sizes, unique accessibility-tree feedback names, stable link targets, card names, focus outline and no horizontal overflow in the tested fragment. At 320px in the stressed nested optional question fixture, measured figure width 131px to 259px and document width 381px to 320px, comparing the same new markup with old vs revised CSS. These measurements do not establish whole-site accessibility conformance or a full-site performance result.

The fixture uses representative selected existing layout declarations, not the complete generated page. Direct GitHub checkout remains DNS-blocked in this environment; complete source/render tests, generated-site/browser validation, teaching review and deployment remain outstanding. The added full-bank renderer test is authored, not executed. No public output generated, no publication approval, no changes to the 300 draft questions.

## Reproduction on a complete checkout

Run `python -m unittest discover -s _tests -p 'test_poker_foundations_lesson_access.py' -v` and `python _tests/test_poker_foundations_v2.py`. For the optional isolated fixture, install Playwright with Chromium and run `python _tests/pf_lesson_access_fixture.py` (set PF_CHROMIUM for a local Chromium executable). Continue with the existing deterministic site build, actual generated-page mobile and accessibility checks, independent teaching review, and release gate before publication.

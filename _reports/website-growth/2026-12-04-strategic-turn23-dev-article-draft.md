# 347 Tests Passed. One Extra HTML Tag Still Slipped Through.

**Editorial draft only.** Prepared December 4, 2026 with AI assistance. Owner must verify and understand all claims and code before publication. DEV prohibits AI-assisted articles primarily for personal branding or promotion; publish only if the genuine purpose is sharing a useful technical lesson. No external submission made.

During an October 11, 2026 update to my personal website, an AI-assisted change passed the build process, search metadata audit and 347 unit/content tests. A separate HTML5 parser check still identified an extra closing div tag on the AI task brief page.

## Different checks answer different questions

The build checked generation, the metadata audit checked search properties, and the tests checked their defined requirements. None of these results established HTML5 validity across every page. A browser can recover from invalid markup, so readable output does not establish valid source.

## Reproduce the failure

Install html5lib==1.1 separately. This reduced teaching example is not the full historical page.

```python
import html5lib

invalid = "<section><div><p>Example</p></div></div></section>"
valid = "<section><div><p>Example</p></div></section>"

def errors(markup):
    parser = html5lib.HTMLParser(strict=False)
    parser.parseFragment(markup)
    return parser.errors

assert errors(invalid), "Invalid markup was accepted"
assert not errors(valid), "Valid markup was rejected"
```

An intentionally wrong fixture tests whether the check can expose the failure it is supposed to catch. The above fragment example is illustrative and not newly executed in this turn. The original downloadable full-document reproduction uses a more specific assertion for the end-tag-too-early div error: https://nolankido.com/downloads/website-check-reproduction.py

## What happened after repair?

The extra closing tag was removed and HTML5 validation moved earlier in the checking sequence. The historical record reports passing build and HTML checks, 347 unit/content tests and 21 browser suites on the repaired candidate. After deployment, 235 public GET targets matched expected responses. These checks address different properties, not complete correctness.

The original case and pinned evidence: https://nolankido.com/technology/checking-ai-website-changes/

## A useful verification workflow

1. Requirements: did the change accomplish the intended task?
2. Source review: did it introduce unrelated or unsupported changes?
3. Structural validity: is generated output valid for its format?
4. Functional behavior: do relevant interactions work?
5. Accessibility: can people use the result under different conditions?
6. Deployment: are visitors receiving the intended release?

For each layer ask which defect can escape detection. Where practical, introduce a deliberately incorrect fixture and check whether the relevant validator rejects it.

## Limits

This case does not establish AI code is generally unreliable, that human-written code would avoid the defect, that AI saves time, or that the site is fully accessible, secure or better ranked. Confidence should extend only as far as the checks that support it.

Disclosure: This article was prepared with AI assistance using a documented historical website release. The example is illustrative; historical counts were not newly executed.

## Owner-only editorial notes (remove before posting)

Suggested tags: testing, webdev, html, ai.
Source evidence: https://nolankido.com/downloads/website-check-evidence.json
Source page blob d67807d743a353d581b94d20a6fed8cc604bc1a5.
DEV policy: https://dev.to/guidelines-for-ai-assisted-articles-on-dev/
DEV disclosure: https://dev.to/devteam/introducing-ai-disclosure-on-dev-tools-for-nuance-clarity-and-better-feeds-34mk/
This draft was substantially AI-generated; choose the accurate AI disclosure tier, not handwritten. Verify code locally and review facts before submitting. Use canonical URL only if actually cross-posting the original article, not automatically for a distinct adaptation. Do not use generated comments, promotional calls to action or automated submissions. No production edits, new trackers, paid services or GitHub Actions.

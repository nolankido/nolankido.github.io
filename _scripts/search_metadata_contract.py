"""Inspect HTML metadata and HTTP crawler directives for search blockers."""
from collections import defaultdict
import re

SINGLETONS = frozenset({'description', 'og:url', 'og:title', 'og:description',
                        'og:image', 'og:image:type', 'og:image:width', 'og:image:height',
                        'og:image:alt', 'twitter:card', 'twitter:image', 'twitter:image:alt',
                        'twitter:title', 'twitter:description'})
SNIPPET_BLOCKERS = frozenset({'nosnippet', 'max-snippet:0'})
INDEX_BLOCKERS = frozenset({'noindex', 'none'})
RULES_WITH_VALUES = frozenset({'max-snippet', 'max-image-preview', 'max-video-preview',
                               'unavailable_after'})


def crawler_field(name):
    return name == 'robots' or bool(re.fullmatch(r'[a-z0-9_-]*bot(?:-[a-z0-9_-]+)?', name))


def directives(value):
    # Preserve colon-qualified values such as max-image-preview: none.
    return set(re.split(r'[,\s]+', re.sub(r'\s*:\s*', ':', value.lower())))


def google_header_blockers(values):
    """Find rules that suppress Google web indexing or snippets in X-Robots-Tag."""
    blockers = set()
    for value in values:
        agent = None
        for rule in value.lower().split(','):
            prefix, colon, remainder = rule.strip().partition(':')
            prefix = prefix.rstrip()
            # A crawler prefix scopes subsequent rules in the same header.
            if colon and prefix not in RULES_WITH_VALUES and re.fullmatch(r'[a-z0-9_-]+', prefix):
                agent, rule = prefix, remainder
            if agent in (None, 'googlebot'):
                blockers.update(directives(rule) & (INDEX_BLOCKERS | SNIPPET_BLOCKERS))
    return sorted(blockers)


def inspect_metadata(meta, *, expected_noindex):
    """Return normalized values, the explicit global noindex flag, and errors.

    Indexable pages must not contain global or crawler-specific noindex/none.
    The robots and Googlebot tags must also allow text snippets on those pages.
    Utility pages must retain a global noindex, not just a bot-specific rule.
    The counters in the existing audit still count explicit global noindex.
    """
    fields = defaultdict(list)
    for attrs in meta:
        for attribute in ('name', 'property'):
            name = (attrs.get(attribute) or '').strip().lower()
            if name:
                fields[name].append(attrs.get('content') or '')
    errors = []
    for name, values in sorted(fields.items()):
        if len(values) > 1 and (name in SINGLETONS or crawler_field(name)):
            errors.append('Duplicate search metadata (' + name + ')')
    crawl_directives = {name: set().union(*(directives(value) for value in values))
                        for name, values in fields.items() if crawler_field(name)}
    global_noindex = 'noindex' in crawl_directives.get('robots', ())
    blocking = sorted(name for name, tokens in crawl_directives.items() if tokens & INDEX_BLOCKERS)
    if expected_noindex and not global_noindex:
        errors.append('Robots directive disagrees with explicit crawl policy')
    elif not expected_noindex and blocking:
        errors.append('Robots directive disagrees with explicit crawl policy (' + ', '.join(blocking) + ')')
    if not expected_noindex:
        for name in ('robots', 'googlebot'):
            snippet_blockers = SNIPPET_BLOCKERS.intersection(crawl_directives.get(name, ()))
            if snippet_blockers:
                errors.append(f'Google text snippet blocked by {name} meta ({", ".join(sorted(snippet_blockers))})')
    return {name: values[-1] for name, values in fields.items() if values}, global_noindex, errors


def share_preview_errors(values, origin):
    """Check the site's large share-card metadata on an indexable page."""
    errors = []
    image = values.get('og:image', '')
    if not re.fullmatch(re.escape(origin) + r'/assets/social/[a-z0-9-]+\.png', image):
        errors.append('Sharing image must use an absolute URL for a local social PNG')
    if values.get('twitter:image') != image:
        errors.append('Sharing images must agree')
    alt = values.get('og:image:alt', '')
    if not alt.strip() or values.get('twitter:image:alt') != alt:
        errors.append('Sharing images need matching, nonempty alternative text')
    format_and_size = (values.get('og:image:type'), values.get('og:image:width'), values.get('og:image:height'))
    if format_and_size != ('image/png', '1200', '630'):
        errors.append('Sharing image metadata must declare a 1200 by 630 PNG')
    if values.get('twitter:card') != 'summary_large_image':
        errors.append('Sharing card must declare summary_large_image')
    return errors

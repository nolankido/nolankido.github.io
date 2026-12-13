"""Inspect generated-page metadata without losing conflicting crawl directives."""
from collections import defaultdict
from html.parser import HTMLParser
import json
import math
import re

SINGLETONS = frozenset({'description', 'og:url', 'og:title', 'og:description',
                        'og:image', 'twitter:image', 'twitter:title',
                        'twitter:description'})


def crawler_field(name):
    return name == 'robots' or bool(re.fullmatch(r'[a-z0-9_-]*bot(?:-[a-z0-9_-]+)?', name))


def directives(value):
    # Preserve colon-qualified values such as max-image-preview: none.
    return set(re.split(r'[,\s]+', re.sub(r'\s*:\s*', ':', value.lower())))


def inspect_metadata(meta, *, expected_noindex):
    """Return normalized values, the explicit global noindex flag, and errors.

    Indexable pages must not contain global or crawler-specific noindex/none.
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
    global_noindex = any('noindex' in directives(v) for v in fields['robots'])
    blocking = sorted(name for name, values in fields.items() if crawler_field(name)
                      and any(directives(value) & {'noindex', 'none'} for value in values))
    if expected_noindex and not global_noindex:
        errors.append('Robots directive disagrees with explicit crawl policy')
    elif not expected_noindex and blocking:
        errors.append('Robots directive disagrees with explicit crawl policy (' + ', '.join(blocking) + ')')
    return {name: values[-1] for name, values in fields.items() if values}, global_noindex, errors


def parse_schema_object(raw):
    """Read the site's single-object JSON-LD contract without ambiguous fields.

    Python's default decoder silently keeps the last value of duplicate keys
    and accepts non-finite numeric constants. Check every nested object before
    identity, authorship or canonical validation consumes its decoded values.
    The site intentionally uses one connected object per JSON-LD script.
    """
    def unique_object(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError('Duplicate JSON-LD member: ' + repr(key))
            result[key] = value
        return result

    def reject_constant(value):
        raise ValueError('Non-finite JSON-LD number: ' + value)

    def finite_float(value):
        number = float(value)
        if not math.isfinite(number):
            raise ValueError('Non-finite JSON-LD number: ' + value)
        return number

    data = json.loads(raw, object_pairs_hook=unique_object,
                      parse_constant=reject_constant, parse_float=finite_float)
    if not isinstance(data, dict):
        raise ValueError('JSON-LD must contain one connected object')
    return data


def is_schema_type(value):
    """Recognize the JSON-LD media type independently of HTML attribute spelling."""
    return (value or '').split(';', 1)[0].strip().lower() == 'application/ld+json'


class SchemaDocument(HTMLParser):
    """Collect actual inline JSON-LD scripts, not strings resembling script tags.

    Count every recognized script, including reordered attributes and media-type
    case variants. Refuse ambiguous type attributes, external sources, and
    self-closing or unclosed JSON-LD scripts rather than silently losing records.
    Subclasses may collect other page metadata during the same parser pass.
    """
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.schemas = []
        self._schema_parts = None
        self.feed(content)
        self.close()
        if self._schema_parts is not None:
            raise ValueError('Unclosed JSON-LD script')

    def handle_starttag(self, tag, attrs):
        if tag != 'script':
            return
        types = [value for key, value in attrs if key == 'type']
        if not any(is_schema_type(value) for value in types):
            return
        if len(types) != 1:
            raise ValueError('Ambiguous JSON-LD script type attributes')
        if any(key == 'src' for key, _ in attrs):
            raise ValueError('JSON-LD script must be inline, without src')
        self._schema_parts = []

    def handle_startendtag(self, tag, attrs):
        if tag == 'script' and any(key == 'type' and is_schema_type(value)
                                   for key, value in attrs):
            raise ValueError('Self-closing JSON-LD script')
        super().handle_startendtag(tag, attrs)

    def handle_data(self, data):
        if self._schema_parts is not None:
            self._schema_parts.append(data)

    def handle_endtag(self, tag):
        if tag == 'script' and self._schema_parts is not None:
            self.schemas.append(parse_schema_object(''.join(self._schema_parts)))
            self._schema_parts = None

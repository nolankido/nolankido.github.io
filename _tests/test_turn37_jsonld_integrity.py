"""Reject ambiguous structured data before identity and discovery validation."""
import json
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
from search_metadata_contract import parse_schema_object


class JsonLdIntegrityTests(unittest.TestCase):
    def test_valid_nested_connected_object_keeps_original_values(self):
        record = {'@context': 'https://schema.org', '@type': 'CollectionPage',
                  'name': 'Texas Hold’em', 'mainEntity': {'@type': 'ItemList',
                  'itemListElement': [{'position': 1, 'item': {'@type': 'Book',
                  'name': 'Original work', 'author': {'@id': 'https://nolankido.com/about/#nolan-kido'}}}]},
                  'example': {'amount': 43.57, 'active': False, 'missing': None}}
        self.assertEqual(parse_schema_object(json.dumps(record, ensure_ascii=False)), record)

    def test_conflicting_canonical_cannot_be_overwritten(self):
        raw = '{"url":"https://wrong.invalid/","url":"https://nolankido.com/"}'
        self.assertEqual(json.loads(raw)['url'], 'https://nolankido.com/')
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON-LD member'):
            parse_schema_object(raw)

    def test_duplicate_equal_members_are_still_ambiguous(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON-LD member'):
            parse_schema_object('{"@type":"Book","@type":"Book"}')

    def test_nested_author_identity_cannot_be_overwritten(self):
        raw = '{"mainEntity":{"author":{"@id":"wrong","@id":"correct"}}}'
        self.assertEqual(json.loads(raw)['mainEntity']['author']['@id'], 'correct')
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON-LD member'):
            parse_schema_object(raw)

    def test_conflicting_members_inside_itemlist_are_rejected(self):
        raw = '{"mainEntity":{"itemListElement":[{"position":1,"position":2}]}}'
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON-LD member'):
            parse_schema_object(raw)

    def test_escaped_key_names_compare_after_json_decoding(self):
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON-LD member'):
            parse_schema_object(r'{"author":1,"\u0061uthor":2}')

    def test_nonfinite_literals_at_any_depth_are_rejected(self):
        for token in ('NaN', 'Infinity', '-Infinity'):
            with self.subTest(token=token), self.assertRaisesRegex(ValueError, 'Non-finite'):
                parse_schema_object('{"nested":[{"value":' + token + '}]}')

    def test_numeric_overflow_is_rejected(self):
        for token in ('1e400', '-1e400'):
            with self.subTest(token=token), self.assertRaisesRegex(ValueError, 'Non-finite'):
                parse_schema_object('{"value":' + token + '}')

    def test_non_object_roots_fail_with_an_actionable_error(self):
        for raw in ('[]', '[{"@type":"Book"}]', 'null', 'true', '42', '"Book"'):
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, 'one connected object'):
                parse_schema_object(raw)

    def test_invalid_json_remains_a_parse_failure(self):
        for raw in ('', '{', '{"x":1,}', '{}{}'):
            with self.subTest(raw=raw), self.assertRaises(json.JSONDecodeError):
                parse_schema_object(raw)

    def test_same_key_in_separate_objects_is_valid(self):
        self.assertEqual(parse_schema_object('{"items":[{"name":"A"},{"name":"B"}]}'),
                         {'items': [{'name': 'A'}, {'name': 'B'}]})


if __name__ == '__main__':
    unittest.main()

"""HTML-aware JSON-LD discovery and strict identity controls, entirely offline."""
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
from search_metadata_contract import SchemaDocument


VALID = '<script type="application/ld+json">{"@type":"Book","name":"A"}</script>'


class SchemaScriptDiscoveryTests(unittest.TestCase):
    def test_standard_script_and_decoded_text(self):
        doc = SchemaDocument(VALID)
        self.assertEqual(doc.schemas, [{'@type': 'Book', 'name': 'A'}])
        raw = '<script type="application/ld+json">{"name":"A &amp; B"}</script>'
        self.assertEqual(SchemaDocument(raw).schemas[0]['name'], 'A &amp; B')

    def test_attribute_order_quotes_case_and_spacing(self):
        for opener in ('<script id="data" type="application/ld+json">',
                       "<SCRIPT TYPE='Application/LD+JSON'>",
                       '<script type = application/ld+json >',
                       '<script type=" application/ld+json ">',
                       '<script type="application/ld+json; charset=utf-8">'):
            with self.subTest(opener=opener):
                doc = SchemaDocument(opener + '{"name":"B"}</script>')
                self.assertEqual(doc.schemas, [{'name': 'B'}])

    def test_reordered_second_script_cannot_hide_from_count(self):
        duplicate = '<script id="other" type="application/ld+json">{"name":"B"}</script>'
        self.assertEqual(len(SchemaDocument(VALID + duplicate).schemas), 2)
        self.assertEqual(len(SchemaDocument(duplicate + VALID).schemas), 2)

    def test_equal_second_script_still_counts_as_second_record(self):
        self.assertEqual(len(SchemaDocument(VALID + VALID).schemas), 2)

    def test_comments_and_escaped_script_examples_are_not_records(self):
        examples = '<!-- ' + VALID + ' --><p>&lt;script type="application/ld+json"&gt;</p>'
        self.assertEqual(SchemaDocument(examples + VALID).schemas, [{'@type': 'Book', 'name': 'A'}])
        self.assertEqual(SchemaDocument(examples).schemas, [])

    def test_other_scripts_do_not_count_as_jsonld(self):
        other = '<script>const item = "test";</script><script type="application/json">{"x":1}</script>'
        self.assertEqual(len(SchemaDocument(other + VALID).schemas), 1)
        self.assertEqual(SchemaDocument(other).schemas, [])

    def test_duplicate_type_attributes_are_ambiguous(self):
        for attrs in ('type="application/ld+json" type="text/javascript"',
                      'type="text/javascript" type="application/ld+json"',
                      'type="application/ld+json" TYPE="application/ld+json"'):
            with self.subTest(attrs=attrs), self.assertRaisesRegex(ValueError, 'Ambiguous'):
                SchemaDocument('<script ' + attrs + '>{}</script>')

    def test_external_and_empty_src_are_rejected(self):
        for src in ('src="https://example.invalid/data.json"', 'src=""', 'src'):
            with self.subTest(src=src), self.assertRaisesRegex(ValueError, 'must be inline'):
                SchemaDocument('<script ' + src + ' type="application/ld+json">{}</script>')

    def test_self_closing_jsonld_is_rejected(self):
        with self.assertRaisesRegex(ValueError, 'Self-closing'):
            SchemaDocument('<script type="application/ld+json" />')

    def test_unclosed_jsonld_is_rejected(self):
        for raw in ('<script type="application/ld+json">', VALID[:-9]):
            with self.subTest(raw=raw), self.assertRaisesRegex(ValueError, 'Unclosed'):
                SchemaDocument(raw)

    def test_invalid_second_record_cannot_be_ignored(self):
        raw = VALID + '<script id="other" type="application/ld+json">{"url":"bad","url":"good"}</script>'
        with self.assertRaisesRegex(ValueError, 'Duplicate JSON-LD member'):
            SchemaDocument(raw)

    def test_nested_values_and_non_object_roots_still_fail(self):
        for value in ('{"author":{"@id":"a","@id":"b"}}', '{"amount":1e400}', '[]'):
            with self.subTest(value=value), self.assertRaises(ValueError):
                SchemaDocument('<script type="application/ld+json">' + value + '</script>')

    def test_subclass_can_collect_metadata_in_same_parser_pass(self):
        class Page(SchemaDocument):
            def __init__(self, content):
                self.tags = []
                super().__init__(content)

            def handle_starttag(self, tag, attrs):
                super().handle_starttag(tag, attrs)
                self.tags.append(tag)

        doc = Page('<main><h1>Title</h1>' + VALID + '</main>')
        self.assertEqual(doc.tags, ['main', 'h1', 'script'])
        self.assertEqual(len(doc.schemas), 1)


if __name__ == '__main__':
    unittest.main()

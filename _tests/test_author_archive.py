"""Complete native discovery with direct preservation of existing publications."""
from copy import deepcopy
from hashlib import sha256
from pathlib import Path
import json
import re
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import author_archive
import author_archive_history as history
import build
from release_snapshot import git_archive_files
from test_author_archive_standalone import VisibleArchive

ARCHIVE_RELEASE = '85b7bf609912c8ac9fc3243709496da60b7f46ea'

class AuthorArchiveTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.pages=build.public_pages();cls.outputs=build.build_outputs()
        cls.entries = author_archive.records(cls.pages, ROOT)
        cls.visible = VisibleArchive(cls.outputs[Path('notes/index.html')])
        cls.original_entries = author_archive.records(history.baseline()['pages'])
        cls.published = git_archive_files(ARCHIVE_RELEASE, history.baseline()['outputs'])

    def test_exactly_the_actual_articles_are_listed_once(self):
        actual=[]
        for p in self.pages:
            raw=self.outputs[build.output_path(p['path'])]
            schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',raw)[1])
            if schema['@type'] == 'Article' and not p.get('noindex'):
                actual.append(p['id'])
        self.assertCountEqual(actual, [p['id'] for p in self.entries if 'archive_kind' not in p])
        self.assertCountEqual([row['id'] for row in self.visible.rows], [p['id'] for p in self.entries])
        archived = VisibleArchive(self.published['notes/index.html'].decode('utf-8'))
        self.assertEqual(len(archived.rows), 90)
        self.assertCountEqual([row['id'] for row in archived.rows], [p['id'] for p in self.original_entries])

    def test_all_preexisting_outputs_survive_bounded_additions(self):
        for path,digest in history.baseline()['outputs'].items():
            raw = history.before(path, self.published[path])
            self.assertEqual(sha256(raw).hexdigest(), digest, path)

    def test_original_archive_preserves_article_and_feed_bytes(self):
        for p in self.original_entries:
            path = str(build.output_path(p['path']))
            self.assertEqual(sha256(self.published[path]).hexdigest(), history.baseline()['outputs'][path], path)
        for path,digest in history.baseline()['outputs'].items():
            if path.endswith('feed.xml') or path == 'writing.xml':
                self.assertEqual(sha256(self.published[path]).hexdigest(), digest, path)

    def test_schema_order_names_and_destinations_match_the_visible_archive(self):
        raw=self.outputs[Path('notes/index.html')]
        schema=json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',raw)[1])
        listing=schema['mainEntity'];entries=self.entries
        self.assertEqual(listing['numberOfItems'],len(entries))
        self.assertEqual([v['position'] for v in listing['itemListElement']],list(range(1,len(entries)+1)))
        by_id={p['id']:p for p in entries}
        self.assertEqual([(v['url'],v['name']) for v in listing['itemListElement']],
                         [('https://nolankido.com' + by_id[row['id']]['path'], by_id[row['id']]['title'])
                          for row in self.visible.rows])
        self.assertEqual(schema['creator']['@id'],'https://nolankido.com/about/#nolan-kido')

    def test_proposals_cannot_be_mistaken_for_completed_cases(self):
        planned = {p['id'] for p in self.entries if p.get('living_well_kind') == 'experiment'}
        recorded = {p['id'] for p in self.entries
                    if p['id'] != 'accounting-research'
                    and (p.get('evidence_article') or p.get('archive_kind') == 'reply-audit')}
        labels = {row['id']: row['meta'].partition(' · ')[0] for row in self.visible.rows}
        self.assertTrue(planned)
        self.assertEqual({ident for ident, label in labels.items() if label == 'Proposed experiment'}, planned)
        self.assertEqual({ident for ident, label in labels.items() if label == 'Recorded case'}, recorded)
        self.assertEqual(labels['accounting-research'], 'Published research explanation')

    def test_original_publication_dates_are_visible_for_every_entry(self):
        dates = {p['id']: p['date'] for p in self.entries}
        for row in self.visible.rows:
            self.assertEqual(row['dates'], [dates[row['id']]])
            self.assertIn('Published ', row['meta'])

    def test_archive_has_four_native_groups_and_no_new_runtime_scripts(self):
        raw=self.outputs[Path('notes/index.html')]
        self.assertEqual(raw.count('<details class="archive-group"'),4)
        archived = self.published['notes/index.html'].decode('utf-8')
        old_scripts=re.findall(r'<script[^>]*src="([^"]+)"',history.before('notes/index.html',archived))
        self.assertEqual(re.findall(r'<script[^>]*src="([^"]+)"',archived),old_scripts)
        old_scripts=re.findall(r'<script[^>]*src="([^"]+)"',history.before('notes/index.html',raw))
        self.assertEqual(re.findall(r'<script[^>]*src="([^"]+)"',raw),old_scripts)
        self.assertIn('href="/notes/#all-writing"',self.outputs[Path('about/index.html')])

    def test_records_do_not_mutate_input_and_exclude_utilities(self):
        before=deepcopy(self.pages);author_archive.records(self.pages)
        self.assertEqual(self.pages,before)
        self.assertTrue(all(not p.get('noindex') for p in self.entries))
        self.assertFalse(author_archive.is_article({'id':'private','noindex':True,'note':True}))

    def test_unmarked_article_change_is_not_hidden_by_predecessor_view(self):
        path='notes/trustworthy-tools/index.html'
        original = self.published[path]
        changed = original.replace(b'A working tool', b'A changed tool', 1)
        self.assertNotEqual(changed, original)
        self.assertEqual(history.before(path, changed), changed)
        self.assertNotEqual(sha256(changed).hexdigest(), history.baseline()['outputs'][path])

if __name__=='__main__':unittest.main()

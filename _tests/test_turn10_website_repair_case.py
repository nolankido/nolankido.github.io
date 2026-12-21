"""Turn 10: source-backed HTML5 regression lesson and portable offline checker."""
from contextlib import redirect_stdout
import importlib.util
import io
import json
from pathlib import Path
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
SCRIPT = ROOT / 'downloads/website-check-reproduction.py'
RECORD = ROOT / 'downloads/website-check-evidence.json'
RUNBOOK = ROOT / 'downloads/website-check-offline-runbook.md'
SOURCE = ROOT / '_source/technology/checking-ai-website-changes.html'
BUILT = ROOT / 'technology/checking-ai-website-changes/index.html'


def checker():
    spec = importlib.util.spec_from_file_location('website_check_reproduction', SCRIPT)
    module = importlib.util.module_from_spec(spec)
    assert spec.loader is not None
    spec.loader.exec_module(module)
    return module


class TestWebsiteRepairTurn10(unittest.TestCase):
    def test_source_check_replays_published_inputs_and_correction(self):
        module = checker()
        record = json.loads(RECORD.read_text())['source_closure']
        article = BUILT.read_text()
        documents = []
        for name, ref, code, verdict in [('wrong', 'pre_repair_ref', 1, 'FAIL'),
                                         ('right', 'repaired_ref', 0, 'PASS')]:
            path = SCRIPT.with_name(f'source-{name}.txt')
            doc = path.read_text()
            documents.append(doc)
            self.assertFalse(module.errors(doc))
            self.assertIn(f'/{record[ref]}/{record["path"]}', doc)
            self.assertIn(f'href="/downloads/{path.name}"', article)
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(module.main(['--file', str(path), '--check-source']), code)
            self.assertEqual(output.getvalue().strip(), f'HTML PASS | source {verdict}')
            self.assertIn(output.getvalue().strip(), article)
        fixed = documents[0].replace(record['pre_repair_ref'], record['repaired_ref'])
        self.assertEqual(fixed, documents[1])
        with tempfile.TemporaryDirectory() as tmp:
            copy = Path(tmp) / 'copy.txt'
            for doc, code in [(fixed, 0), (fixed.replace('</body>', '<a>Other</a></body>'), 1),
                              (module.BAD, 1), (module.GOOD, 1)]:
                copy.write_text(doc)
                with redirect_stdout(io.StringIO()):
                    self.assertEqual(module.main(['--file', str(copy), '--check-source']), code)

    def test_annotated_change_record_separates_intent_and_release(self):
        source = SOURCE.read_text()
        block = source.split('id="change-record"', 1)[1].split('</section>', 1)[0]
        self.assertIn(block, BUILT.read_text())
        self.assertIn('href="#change-record"', source)
        self.assertEqual(block.count('<h3>'), 4)
        for fact in ('original request, paraphrased', 'pull/573',
                     'commit/60821f75ff677b773f04f6649bd591c180133609',
                     'exit 1', 'exit 0', 'I approved early publication',
                     'commit/db92ce6681fde60bfb94a7488143bb283206d305',
                     'Missing rationale', 'mark it unknown'):
            self.assertIn(fact, block)
        lines = block.split('<pre>', 1)[1].split('</pre>', 1)[0].splitlines()
        self.assertEqual(len(lines), 2)
        code = [line.strip() for line in SCRIPT.read_text().splitlines()]
        for line in lines:
            self.assertTrue(line.startswith('+ '))
            self.assertIn(line[2:], code)

    def test_negative_control_identifies_exact_html5_failure(self):
        module = checker()
        bad, good = module.errors(module.BAD), module.errors(module.GOOD)
        self.assertTrue(module.expected_failure(bad))
        self.assertFalse(good)
        self.assertFalse(module.expected_failure(good))
        with redirect_stdout(io.StringIO()) as output:
            self.assertEqual(module.main([]), 0)
        report = json.loads(output.getvalue())
        self.assertEqual(report['expected_error'],
                         {'code': 'end-tag-too-early', 'tag': 'div'})
        self.assertEqual(report['status'], 'pass')

    def test_optional_file_mode_accepts_valid_and_rejects_invalid(self):
        module = checker()
        with tempfile.TemporaryDirectory() as temporary:
            local = Path(temporary) / 'example.html'
            for content, result in ((module.GOOD, 0), (module.BAD, 1)):
                local.write_text(content, encoding='utf-8')
                with redirect_stdout(io.StringIO()) as output:
                    self.assertEqual(module.main(['--file', str(local)]), result)
                report = json.loads(output.getvalue())
                self.assertEqual(report['status'], 'pass' if result == 0 else 'fail')
            local.unlink()
            with redirect_stdout(io.StringIO()) as output:
                self.assertEqual(module.main(['--file', str(local)]), 2)
            self.assertEqual(json.loads(output.getvalue())['status'], 'read-error')

    def test_pinned_source_provenance_is_consistent(self):
        record = json.loads(RECORD.read_text(encoding='utf-8'))
        closure = record['source_closure']
        self.assertEqual(closure['path'], '_source/technology/task-brief.html')
        self.assertEqual(closure['pre_repair_ref'], record['pre_repair']['commit'])
        self.assertEqual(closure['repaired_ref'], record['repaired']['candidate'])
        self.assertEqual(closure['pre_repair_last_line'], '</div></div></section>')
        self.assertEqual(closure['repaired_last_line'], '</div></section>')
        self.assertNotEqual(closure['pre_repair_blob_sha'], closure['repaired_blob_sha'])
        for key in ('pre_repair_blob_sha', 'repaired_blob_sha'):
            self.assertRegex(closure[key], r'^[0-9a-f]{40}$')
        self.assertIn('not re-executed', record['limitations'][-1])

    def test_source_and_generated_case_link_to_real_evidence(self):
        source = SOURCE.read_text(encoding='utf-8')
        built = BUILT.read_text(encoding='utf-8')
        record = json.loads(RECORD.read_text(encoding='utf-8'))
        closure = record['source_closure']
        for content in (source, built):
            self.assertIn('id="case-source-diff"', content)
            self.assertIn('href="#case-source-diff"', content)
            self.assertIn('/downloads/website-check-offline-runbook.md', content)
            self.assertIn('python website-check-reproduction.py --file', content)
            for key in ('pre_repair_blob_sha', 'repaired_blob_sha'):
                self.assertIn(closure[key], content)

    def test_public_download_registration_and_runbook_scope(self):
        import sys
        sys.path.insert(0, str(ROOT / '_scripts'))
        import check_live
        targets = check_live.targets(ROOT)
        for route in ('/downloads/website-check-reproduction.py',
                      '/downloads/website-check-evidence.json',
                      '/downloads/website-check-offline-runbook.md'):
            self.assertEqual(targets[route][0], 200)
        guide = RUNBOOK.read_text(encoding='utf-8')
        self.assertIn('--file path/to/built/index.html', guide)
        self.assertIn('end-tag-too-early', guide)
        self.assertIn('No verified Google indexing', json.dumps(
            json.loads(RECORD.read_text(encoding='utf-8'))['limitations']))
        self.assertIn('Do not add or rely on GitHub Actions', guide)


if __name__ == '__main__':
    unittest.main()

"""Local JavaScript release gate: real Node results and fail-closed inventory."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_js_gate as gate


class JavaScriptGateTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.tests = self.root / '_tests'
        self.tests.mkdir()
        def git(*args):
            subprocess.run(['git', '-C', str(self.root), *args], check=True,
                           capture_output=True)
        git('init', '-q')
        for name in (*gate.SUITES, gate.PROGRESS):
            (self.tests / name).write_text('// fixture\n', encoding='utf-8')
        (self.tests / gate.PROGRESS_WRAPPER).write_text('# fixture\n', encoding='utf-8')
        git('add', '_tests')
        git('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
            'commit', '-qm', 'Fixture inventory')

    def test_inventory_includes_all_registered_suites_except_wrapped_progress(self):
        self.assertEqual(gate.inventory(self.root), gate.SUITES)
        self.assertEqual(len(gate.SUITES), 7)
        self.assertNotIn(gate.PROGRESS, gate.SUITES)
        (self.tests / gate.PROGRESS).unlink()
        with self.assertRaisesRegex(ValueError, 'inventory mismatch'):
            gate.inventory(self.root)

    def test_missing_python_progress_wrapper_fails_closed(self):
        (self.tests / gate.PROGRESS_WRAPPER).unlink()
        with self.assertRaisesRegex(ValueError, 'Python inventory mismatch'):
            gate.inventory(self.root)

    def test_unregistered_local_suite_fails_closed(self):
        (self.tests / (gate.PREFIX+'extra.cjs')).write_text('', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'inventory mismatch'):
            gate.inventory(self.root)

    def test_evidence_requires_real_completion_counts(self):
        name=gate.PREFIX+'betting_tools.cjs'
        good=gate.MIN_COUNTS['betting_tools'].copy()
        self.assertTrue(gate.evidence(name,json.dumps(good)))
        for bad in ('', '{}', json.dumps(dict(good,rounds=0)), json.dumps(dict(good,rounds=True)), 'not JSON'):
            self.assertFalse(gate.evidence(name,bad))
        self.assertTrue(gate.evidence(gate.PREFIX+'position_trainer.cjs',
                                     '59400 complete answer combinations passed across 18 cases.'))
        self.assertFalse(gate.evidence(gate.PREFIX+'position_trainer.cjs',
                                      '0 complete answer combinations passed across 18 cases.'))
        self.assertTrue(gate.evidence(gate.PREFIX+'hand_trainers.cjs',
            '14 comparisons and 12 builders passed against the unchanged legacy evaluator.'))
        self.assertFalse(gate.evidence(gate.PROGRESS,'25/25 progress tests passed'))

    def test_actual_node_exit_and_output_gate(self):
        name=gate.PREFIX+'position_trainer.cjs'
        path=self.tests/name
        success="console.log('59400 complete answer combinations passed across 18 cases.');\n"
        for content, expected in [(success,True),('',False),(success+'process.exit(1);',False),
                                  ("throw Error('fixture failure');",False)]:
            path.write_text(content,encoding='utf-8')
            with contextlib.redirect_stdout(io.StringIO()):
                self.assertEqual(gate.run_suite(self.root,name),expected)
        path.write_text('setInterval(()=>{},1000);', encoding='utf-8')
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertFalse(gate.run_suite(self.root,name,timeout=0.2))


    def commit_fixture(self):
        for args in [('add', '-A'), ('-c', 'user.name=Test', '-c', 'user.email=test@example.invalid',
                                      'commit', '-qm', 'Updated fixture')]:
            subprocess.run(['git', '-C', str(self.root), *args], check=True, capture_output=True)

    def receipt_scripts(self):
        # Deliberate synthetic receipts, not poker test results.
        for name in gate.SUITES:
            key = name[len(gate.PREFIX):-4]
            message = {'position_trainer': '59400 complete answer combinations passed across 18 cases.',
                       'hand_trainers': '14 comparisons and 12 builders passed against the unchanged legacy evaluator.'}.get(key)
            if message is None:
                message = json.dumps(gate.MIN_COUNTS[key])
            (self.tests / name).write_bytes(('console.log('+json.dumps(message)+');\n').encode())

    def main_result(self):
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()) as err:
            result = gate.main(self.root)
        return result, err.getvalue()

    def test_receipt_only_replacements_cannot_run_as_committed_tests(self):
        self.receipt_scripts()
        with patch.object(gate, 'run_suite', side_effect=AssertionError('must not run')):
            result, error = self.main_result()
        self.assertEqual(result, 2)
        self.assertIn('differs from committed bytes', error)

    def test_staged_test_edit_is_not_committed(self):
        name = gate.SUITES[0]
        (self.tests / name).write_bytes(b'// staged fixture\n')
        subprocess.run(['git', '-C', str(self.root), 'add', '_tests/'+name], check=True)
        with self.assertRaisesRegex(ValueError, 'differs from committed bytes'):
            gate.inventory(self.root)

    def test_progress_script_and_python_wrapper_bytes_are_checked(self):
        for name in (gate.PROGRESS, gate.PROGRESS_WRAPPER):
            path = self.tests / name
            original = path.read_bytes()
            try:
                path.write_bytes(original + b'changed')
                with self.subTest(name=name), self.assertRaisesRegex(ValueError, 'differs from committed bytes'):
                    gate.inventory(self.root)
            finally:
                path.write_bytes(original)

    def test_clean_committed_synthetic_receipt_scripts_pass(self):
        self.receipt_scripts()
        self.commit_fixture()
        self.assertEqual(self.main_result(), (0, ''))

    def test_native_suite_mutation_blocks_before_next_suite(self):
        self.receipt_scripts()
        first, second = gate.SUITES[:2]
        marker = self.root / 'second-ran'
        first_path = self.tests / first
        first_path.write_bytes(first_path.read_bytes() + (
            'require("node:fs").appendFileSync('+json.dumps(str(self.tests / second))+
            ', "// changed during execution\\n");\n').encode())
        second_path = self.tests / second
        second_path.write_bytes(second_path.read_bytes() + (
            'require("node:fs").writeFileSync('+json.dumps(str(marker))+', "ran");\n').encode())
        self.commit_fixture()
        result, error = self.main_result()
        self.assertEqual(result, 2)
        self.assertIn('differs from committed bytes: '+second, error)
        self.assertFalse(marker.exists())

    def test_head_change_with_identical_test_inventory_blocks(self):
        initial = gate.inventory_snapshot(self.root)
        def move_head(root, name):
            (root / 'unrelated.txt').write_bytes(b'new committed revision')
            self.commit_fixture()
            return True
        with patch.object(gate, 'run_suite', side_effect=move_head) as runner:
            result, error = self.main_result()
        self.assertEqual(result, 2)
        self.assertIn('revision or inventory changed', error)
        self.assertEqual(runner.call_count, 1)
        self.assertEqual(gate.inventory_snapshot(self.root)[1], initial[1])
        self.assertNotEqual(gate.inventory_snapshot(self.root)[0], initial[0])


if __name__=='__main__':
    unittest.main()

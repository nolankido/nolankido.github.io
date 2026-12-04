"""Local JavaScript release gate: real Node results and fail-closed inventory."""
import contextlib
import io
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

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
        good={k:1 for k in gate.JSON_FIELDS['betting_tools']}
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


if __name__=='__main__':
    unittest.main()

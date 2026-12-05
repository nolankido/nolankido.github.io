"""Local Git fixture tests for the T19J release launcher, not a site build."""
import contextlib
import importlib.util
import io
import json
from pathlib import Path
import shutil
import subprocess
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
SPEC = importlib.util.spec_from_file_location('release_launcher', HERE/'poker_foundations_release_launcher_t19j.py')
launcher = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(launcher)
# Repository copy: this file lives in _reports/poker-foundations/.
REBUILD = HERE.parents[1]/'_scripts/rebuild_release_candidate.py'
if not REBUILD.is_file():
    REBUILD = HERE/'rebuild_release_candidate.py'


def git(path, *args):
    return subprocess.check_output(['git','-C',str(path),*args], text=True,
                                   stderr=subprocess.STDOUT).strip()


class LauncherTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix='pf19j-')
        self.addCleanup(self.temp.cleanup)
        self.root = Path(self.temp.name)
        self.repo = self.root/'repo with spaces'
        self.repo.mkdir()
        (self.repo/'_scripts').mkdir()
        self.script = self.repo/'_scripts/rebuild_release_candidate.py'
        shutil.copyfile(REBUILD, self.script)
        (self.repo/'_scripts/build_books.py').write_text('from pathlib import Path\nPath("books.html").write_text("fixture books")\n',encoding='utf-8')
        (self.repo/'_scripts/build.py').write_text('from pathlib import Path\nassert Path("books.html").is_file()\nPath("site.html").write_text("fixture site")\n',encoding='utf-8')
        (self.repo/'_scripts/prepare_local_release.py').write_text('import sys\nfrom pathlib import Path\nassert sys.argv[1:]==["--apply"]\nassert Path("site.html").is_file()\nPath("audit.json").write_text("fixture audit")\n',encoding='utf-8')
        git(self.repo,'init','-q')
        self.workspace = self.root/'new workspace'

    def commit(self):
        git(self.repo,'add','.')
        git(self.repo,'-c','user.name=Fixture','-c','user.email=fixture@example.invalid','commit','-qm','fixture')
        self.pin = git(self.repo,'rev-parse','HEAD')

    def launch(self):
        self.commit()
        with contextlib.redirect_stdout(io.StringIO()), contextlib.redirect_stderr(io.StringIO()):
            result = launcher.launch(self.workspace, repo=self.repo.as_uri(), pin=self.pin)
        state = json.loads((self.workspace/'launcher-status.json').read_text())
        self.assertFalse(state['deploymentPerformed'])
        return result,state

    def blocked(self, phrase):
        result,state = self.launch()
        self.assertEqual(result,1)
        self.assertEqual(state['status'],'blocked')
        self.assertIn(phrase,state['reason'])

    def mutate_after_real_rebuild(self, body):
        # Call the exact real receipt writer first, then simulate corrupted evidence.
        self.script.write_text(self.script.read_text(encoding='utf-8').replace(
            "if __name__ == '__main__':\n    raise SystemExit(main())",
            "if __name__ == '__main__':\n    code = main()\n    if code:\n        raise SystemExit(code)\n"+body), encoding='utf-8')

    def test_real_rebuild_fixture_receipt_passes(self):
        result,state = self.launch()
        self.assertEqual(result,0)
        self.assertEqual(state['status'],'technical-pass')
        self.assertEqual(state['receiptStepsVerified'],4)
        self.assertEqual(git(self.workspace/'candidate','rev-parse','HEAD'),self.pin)
        self.assertFalse((self.workspace/'source/site.html').exists())
        self.assertTrue((self.workspace/'candidate/site.html').is_file())
        self.assertEqual(git(self.repo,'status','--porcelain'),'')

    def test_terminal_only_receipt_false_pass_rejected(self):
        self.script.write_text('import argparse,json,pathlib\np=argparse.ArgumentParser()\np.add_argument("--worktree");p.add_argument("--expected-head");p.add_argument("--receipt");a=p.parse_args()\npathlib.Path(a.receipt).write_text(json.dumps(dict(event="finished",status="pass",head=a.expected_head,deployment_verified=False))+"\\n")\n',encoding='utf-8')
        self.blocked('Incomplete or inconsistent rebuild receipt sequence')
        self.assertFalse((self.workspace/'candidate').exists())

    def test_missing_step_rejected(self):
        self.mutate_after_real_rebuild('    p = Path(sys.argv[sys.argv.index("--receipt")+1])\n    lines=p.read_text().splitlines()\n    del lines[3]\n    p.write_text("\\n".join(lines)+"\\n")\n')
        self.blocked('Incomplete or inconsistent rebuild receipt sequence')

    def test_reordered_steps_rejected(self):
        self.mutate_after_real_rebuild('    p = Path(sys.argv[sys.argv.index("--receipt")+1])\n    lines=p.read_text().splitlines()\n    lines[3],lines[5]=lines[5],lines[3]\n    p.write_text("\\n".join(lines)+"\\n")\n')
        self.blocked('Incomplete or inconsistent rebuild receipt sequence')

    def test_wrong_receipt_path_rejected(self):
        self.mutate_after_real_rebuild('    p = Path(sys.argv[sys.argv.index("--receipt")+1])\n    rows=[json.loads(line) for line in p.read_text().splitlines()]\n    rows[0]["worktree"]="wrong directory"\n    p.write_text("\\n".join(json.dumps(row) for row in rows)+"\\n")\n')
        self.blocked('Incomplete or inconsistent rebuild receipt sequence')

    def test_wrong_receipt_head_rejected(self):
        self.mutate_after_real_rebuild('    p = Path(sys.argv[sys.argv.index("--receipt")+1])\n    rows=[json.loads(line) for line in p.read_text().splitlines()]\n    rows[-1]["head"]="0"*40\n    p.write_text("\\n".join(json.dumps(row) for row in rows)+"\\n")\n')
        self.blocked('No matching completed release receipt')

    def test_candidate_removed_rejected(self):
        self.mutate_after_real_rebuild('    import shutil\n    shutil.rmtree(Path(sys.argv[sys.argv.index("--worktree")+1]))\n')
        self.blocked('Rebuilt candidate worktree is missing or unsafe')

    def test_candidate_status_drift_rejected(self):
        self.mutate_after_real_rebuild('    p = Path(sys.argv[sys.argv.index("--worktree")+1])\n    (p/"unexpected.txt").write_text("drift")\n')
        self.blocked('Candidate status differs from rebuild receipt')

    def test_candidate_head_drift_rejected(self):
        self.mutate_after_real_rebuild('    p = Path(sys.argv[sys.argv.index("--worktree")+1])\n    git(p,"add",".")\n    git(p,"-c","user.name=Fixture","-c","user.email=fixture@example.invalid","commit","-qm","drift")\n')
        self.blocked('Candidate HEAD differs from reviewed commit')

    def test_candidate_not_detached_rejected(self):
        self.mutate_after_real_rebuild('    p = Path(sys.argv[sys.argv.index("--worktree")+1])\n    git(p,"checkout","-b","wrong-branch")\n')
        self.blocked('Candidate is not detached')

    def test_foreign_checkout_rejected(self):
        self.mutate_after_real_rebuild('    import shutil\n    p = Path(sys.argv[sys.argv.index("--worktree")+1])\n    shutil.rmtree(p)\n    git(ROOT,"clone","--no-checkout",str(ROOT),str(p))\n    git(p,"checkout","--detach",sys.argv[sys.argv.index("--expected-head")+1])\n')
        self.blocked('Candidate does not belong to the reviewed repository')

    def test_real_rebuild_failure_rejected(self):
        (self.repo/'_scripts/build.py').write_text('raise SystemExit(7)\n',encoding='utf-8')
        self.blocked('isolated rebuild: exit 1')

    def test_existing_directory_preserved(self):
        self.workspace.mkdir()
        marker=self.workspace/'keep.txt';marker.write_text('keep')
        self.commit()
        with self.assertRaises(FileExistsError):
            launcher.launch(self.workspace,repo=self.repo.as_uri(),pin=self.pin)
        self.assertEqual(marker.read_text(),'keep')

if __name__=='__main__':
    unittest.main()

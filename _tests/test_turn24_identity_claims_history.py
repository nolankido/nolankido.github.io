"""Exact predecessor verification for the identity evidence reconciliation."""
from pathlib import Path
import json
import subprocess
import unittest

import turn24_identity_claims_history as history
from reviewed_release import read as reviewed_bytes

RELEASE = "a1e2f1c64e185c3d97fc813f47c75968cc769ab9"
RELEASE_TREE = "2783476629164f50d68e2360b1c8a9e1459e5516"
PARENT_TREE = "9f9e94891f35913fbb816794e28eff95cc6e514d"


class IdentityClaimsHistoryTests(unittest.TestCase):
    def test_original_release_provenance(self):
        def revision(ref):
            return subprocess.check_output(
                ["git", "rev-parse", ref], cwd=history.ROOT).decode("ascii").strip()
        self.assertEqual(revision(RELEASE + "^"), history.PARENT)
        self.assertEqual(revision(RELEASE + "^{tree}"), RELEASE_TREE)
        self.assertEqual(revision(history.PARENT + "^{tree}"), PARENT_TREE)

    def test_exact_predecessor_and_idempotence(self):
        self.assertEqual(set(history.BLOBS), {
            "_source/person-schema.jsonld",
            "assets/nolan-kido-identity.jsonld",
            "_tests/test_identity_jsonld.py",
        })
        for path, (old_sha, new_sha) in history.BLOBS.items():
            with self.subTest(path=path):
                current = reviewed_bytes(RELEASE, path, new_sha)
                self.assertEqual(history.blob(current), new_sha)
                previous = history.before(path, current)
                self.assertEqual(history.blob(previous), old_sha)
                self.assertEqual(previous, reviewed_bytes(history.PARENT, path, old_sha))
                self.assertEqual(history.before(path, previous), previous)
                self.assertEqual(history.before(Path(path), current.decode("utf-8")),
                                 previous.decode("utf-8"))

    def test_unreviewed_changes_are_never_rewritten(self):
        for path, (_, new_sha) in history.BLOBS.items():
            for current in (reviewed_bytes(RELEASE, path, new_sha),
                            (history.ROOT / path).read_bytes()):
                for changed in (current + b"UNREVIEWED", b"UNREVIEWED" + current, current[1:]):
                    self.assertEqual(history.before(path, changed), changed)
                self.assertEqual(history.before("other/" + path, current), current)

    def test_current_identity_export_agrees_without_rewinding(self):
        source = history.ROOT / "_source/person-schema.jsonld"
        public = history.ROOT / "assets/nolan-kido-identity.jsonld"
        self.assertEqual(json.loads(source.read_bytes()), json.loads(public.read_bytes()))

    def test_unknown_binary_input_is_unchanged(self):
        raw = b"\xff\x00"
        self.assertEqual(history.before("other.bin", raw), raw)


if __name__ == "__main__":
    unittest.main()

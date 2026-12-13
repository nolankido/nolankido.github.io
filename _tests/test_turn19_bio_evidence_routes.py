"""Turn 19: the public biography routes readers to source-backed AI and poker work."""
from html.parser import HTMLParser
import json
from pathlib import Path
import re
import sys
import unittest

from test_site import ROOT, build
import turn19_bio_evidence_routes_history as history
import turn27_profile_history as turn27
from reviewed_history_blob import read_blob

SOURCE = ROOT / "_source/bio.html"
PUBLIC = ROOT / "bio/index.html"
CURRENT_DATE = "2026-11-29"
CURRENT_INSERTION = history.INSERTION.replace(
    "/technology/#site-visibility-evidence", "/technology/ai-website-visibility/")


class Links(HTMLParser):
    def __init__(self, content):
        super().__init__(convert_charrefs=True)
        self.hrefs = []
        self.ids = []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        item = dict(attrs)
        if tag == "a":
            self.hrefs.append(item.get("href"))
        if "id" in item:
            self.ids.append(item["id"])


class Turn19EvidenceRoutesTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.source = SOURCE.read_text(encoding="utf-8")
        cls.html = PUBLIC.read_text(encoding="utf-8")

    def test_generated_biography_remains_exactly_buildable(self):
        self.assertEqual(build.build_outputs()[Path("bio/index.html")], self.html)
        self.assertEqual(self.source.count(CURRENT_INSERTION), 1)
        self.assertEqual(self.html.count(CURRENT_INSERTION), 1)
        self.assertEqual(self.source.count('id="profile-evidence-routes"'), 1)
        self.assertNotIn("\u2014", self.source)
        self.assertNotIn("<form", self.source.lower())

    def test_paths_are_unique_and_public_targets_exist(self):
        routes = {
            "/technology/ai-website-visibility/": ROOT / "technology/ai-website-visibility/index.html",
            "/technology/#small-business-ai-pilot": ROOT / "technology/index.html",
            "/poker/nolan-kido/#creator-introduction": ROOT / "poker/nolan-kido/index.html",
        }
        for document in (self.source, self.html):
            for route in routes:
                self.assertEqual(document.count('href="' + route + '"'), 1)
        parsed = Links(self.html)
        self.assertEqual(len(parsed.ids), len(set(parsed.ids)))
        for route, target in routes.items():
            self.assertTrue(target.is_file(), route)
            target_html = target.read_text(encoding="utf-8")
            if "#" in route:
                self.assertIn('id="' + route.split("#", 1)[1] + '"', target_html, route)
            else:
                self.assertIn('rel="canonical" href="https://nolankido.com' + route + '"',
                              target_html, route)
            self.assertIn(route, parsed.hrefs)

    def test_no_biography_copy_metadata_or_tracking_regression(self):
        site = json.loads((ROOT / "_source/site.json").read_text(encoding="utf-8"))
        for kind in ("short", "long"):
            self.assertIn(site["bio_" + kind], self.html)
            self.assertEqual((ROOT / ("downloads/nolan-kido-" + kind + "-bio.txt")).read_text(encoding="utf-8"),
                             site["bio_" + kind] + "\n")
        self.assertEqual(len(re.findall(r'data-profile-copy="[^"]+"', self.html)), 3)
        self.assertEqual(self.html.count("cloud.umami.is/script.js"), 1)
        self.assertIn('"dateModified": "' + CURRENT_DATE + '"', self.html)
        manifest = json.loads((ROOT / "_source/pages.json").read_text(encoding="utf-8"))
        self.assertEqual(next(p["updated"] for p in manifest if p["id"] == "bio"), CURRENT_DATE)
        self.assertIn('id="profile-short-text"', self.html)
        self.assertIn('id="profile-long-text"', self.html)
        self.assertIn("not endorsements, official creator credentials", history.INSERTION)
        self.assertIn("not a general performance claim", self.html)

    def test_historical_bio_dates_remain_exact(self):
        # Recheck the approved Turn 27 state and its predecessor, not the latest page.
        later = read_blob(ROOT, turn27.BLOBS["bio/index.html"][1]).decode("utf-8")
        self.assertIn('"dateModified": "2026-11-04"', later)
        self.assertIn('"dateModified": "2026-10-28"', turn27.before("bio/index.html", later))
        manifest = json.loads(read_blob(ROOT, turn27.BLOBS["_source/pages.json"][1]))
        record = next(p for p in manifest if p["id"] == "bio")
        self.assertEqual(record["updated"], "2026-11-04")
        self.assertEqual(turn27.pages([record])[0]["updated"], "2026-10-28")

    def test_exact_prior_versions_and_fail_open_mutations(self):
        for path, (old_sha, new_sha) in history.BLOBS.items():
            with self.subTest(path=path):
                # These adapters may only rewind their reviewed inputs.
                later = read_blob(ROOT, turn27.BLOBS[path][1])
                reviewed = read_blob(ROOT, new_sha)
                self.assertEqual(turn27.before(path, later), reviewed)
                self.assertEqual(reviewed.count(history.INSERTION.encode("utf-8")), 1)
                previous = history.before(path, later)
                self.assertEqual(history.blob(previous), old_sha)
                self.assertEqual(previous, read_blob(ROOT, old_sha))
                self.assertEqual(history.before(path, reviewed), previous)
                self.assertEqual(history.before(path, previous), previous)
                self.assertEqual(history.before(Path(path), later.decode("utf-8")),
                                 previous.decode("utf-8"))
                for value in (later, reviewed, (ROOT / path).read_bytes()):
                    for modified in (value + b"UNKNOWN", b"UNKNOWN" + value, value[1:]):
                        self.assertEqual(history.before(path, modified), modified)
                    self.assertEqual(history.before("other/" + path, value), value)


if __name__ == "__main__":
    unittest.main()

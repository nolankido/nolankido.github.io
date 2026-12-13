"""Turn 14: sitemap dates reflect observed substantial edits, not build time."""
import json
import re
from datetime import date
import subprocess
import unittest
from pathlib import Path
from xml.etree import ElementTree as ET

import turn14_freshness_history as history
from reviewed_release import read as reviewed_bytes


ROOT = Path(__file__).resolve().parents[1]
RELEASE = "d9c9944e0c144bb2b4e4759c543fbf1834b71e6a"
RELEASE_TREE = "2760cb064755c024374dcfa5c008169660446a3a"
PARENT_TREE = "51f598ad8e098a744ceac44b3978f4f6baea60d6"
ABOUT_BLOB = "53f0230fef94558288629b017f99aa2ebb766f4e"
CHANGED = {
    "/": "2026-10-28",
    "/about/": "2026-10-28",
    "/technology/": "2026-10-28",
    "/poker/": "2026-10-15",
}
REVIEWED_DATE = "2026-11-03"
ORIGIN = "https://nolankido.com"
NS = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}


def sitemap_rows(text):
    root = ET.fromstring(text)
    rows = {}
    for item in root.findall("sm:url", NS):
        url = item.findtext("sm:loc", namespaces=NS)
        modified = item.findtext("sm:lastmod", namespaces=NS)
        if not url or url in rows:
            raise AssertionError("Missing or repeated sitemap canonical URL")
        rows[url] = modified
    return rows


def original(path, *, previous=False):
    """Read the original path in its reviewed commit and verify its ledger hash."""
    if path == "about/index.html":
        expected = ABOUT_BLOB
    else:
        expected = history.BLOBS[path][0 if previous else 1]
    return reviewed_bytes(history.PARENT if previous else RELEASE, path, expected)


class Turn14SitemapFreshnessTests(unittest.TestCase):
    def test_original_release_provenance(self):
        def revision(ref):
            return subprocess.check_output(
                ["git", "rev-parse", ref], cwd=ROOT).decode("ascii").strip()
        self.assertEqual(revision(RELEASE + "^"), history.PARENT)
        self.assertEqual(revision(RELEASE + "^{tree}"), RELEASE_TREE)
        self.assertEqual(revision(history.PARENT + "^{tree}"), PARENT_TREE)
        self.assertEqual(original("about/index.html"), original("about/index.html", previous=True))

    def test_only_four_reviewed_source_dates_changed(self):
        previous = {p["path"]: p for p in json.loads(original("_source/pages.json", previous=True))}
        current = {p["path"]: p for p in json.loads(original("_source/pages.json"))}
        self.assertEqual(set(previous), set(current))
        for route, page in current.items():
            before = previous[route]
            if route in CHANGED:
                self.assertEqual(before["updated"], CHANGED[route])
                self.assertEqual(page, {**before, "updated": REVIEWED_DATE})
            else:
                self.assertEqual(page, before)

    def test_sitemap_preserves_all_urls_and_other_dates(self):
        previous = sitemap_rows(original("sitemap.xml", previous=True))
        current = sitemap_rows(original("sitemap.xml"))
        self.assertEqual(set(previous), set(current))
        for url, old_date in previous.items():
            route = url.removeprefix(ORIGIN)
            if route in CHANGED:
                self.assertEqual(old_date, CHANGED[route])
                self.assertEqual(current[url], REVIEWED_DATE)
            else:
                self.assertEqual(current[url], old_date)

    def test_schema_freshness_matches_sitemap(self):
        for path in ("index.html", "technology/index.html", "poker/index.html"):
            with self.subTest(path=path):
                html = original(path).decode("utf-8")
                self.assertEqual(html.count('"dateModified": "' + REVIEWED_DATE + '"'), 1)
        # ProfilePage deliberately omits a day-only DateTime. Do not invent one.
        about = original("about/index.html").decode("utf-8")
        self.assertNotIn('"dateModified": "' + REVIEWED_DATE + '"', about)

    def test_current_hub_freshness_matches_current_public_metadata(self):
        # Current pages are deliberately not rewound to a historical release.
        pages = json.loads((ROOT / "_source/pages.json").read_text(encoding="utf-8"))
        rows = sitemap_rows((ROOT / "sitemap.xml").read_bytes())
        for route in CHANGED:
            with self.subTest(route=route):
                records = [p for p in pages if p["path"] == route]
                self.assertEqual(len(records), 1)
                modified = records[0]["updated"]
                self.assertGreaterEqual(date.fromisoformat(modified),
                                        date.fromisoformat(REVIEWED_DATE))
                self.assertEqual(rows[ORIGIN + route], modified)
                path = route.lstrip("/") + "index.html"
                html = (ROOT / path).read_text(encoding="utf-8")
                self.assertEqual(re.findall(r'<link rel="canonical" href="([^"]+)">', html),
                                 [ORIGIN + route])
                schemas = re.findall(r'<script type="application/ld\+json">(.*?)</script>', html, re.S)
                self.assertEqual(len(schemas), 1)
                schema = json.loads(schemas[0])
                self.assertEqual(schema["url"], ORIGIN + route)
                if route == "/about/":
                    self.assertEqual(schema["@type"], "ProfilePage")
                    self.assertNotIn("dateModified", schema)
                else:
                    self.assertEqual(schema["dateModified"], modified)

    def test_exact_predecessor_rewinds_only_reviewed_blobs(self):
        for path, (old_sha, current_sha) in history.BLOBS.items():
            with self.subTest(path=path):
                content = original(path)
                self.assertEqual(history.blob(content), current_sha)
                older = history.before(path, content)
                self.assertEqual(history.blob(older), old_sha)
                self.assertEqual(older, original(path, previous=True))
                self.assertEqual(history.before(path, older), older)
                self.assertEqual(
                    history.before(Path(path), content.decode("utf-8")),
                    older.decode("utf-8")
                )

    def test_unknown_mutations_survive(self):
        for path in history.BLOBS:
            for current in (original(path), (ROOT / path).read_bytes()):
                for changed in (current + b"UNKNOWN", b"UNKNOWN" + current, current[1:]):
                    self.assertEqual(history.before(path, changed), changed)
                self.assertEqual(history.before("other/" + path, current), current)
        self.assertEqual(history.before("other.bin", bytes([0, 255])),
                         bytes([0, 255]))


if __name__ == "__main__":
    unittest.main()

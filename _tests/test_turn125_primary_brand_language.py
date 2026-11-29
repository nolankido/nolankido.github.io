"""Keep the preferred tagline coherent on identity, search and sharing surfaces."""

import html
import json
from pathlib import Path
import re
import unittest
from xml.etree import ElementTree as ET


ROOT = Path(__file__).resolve().parents[1]
TAGLINE = "AI Works, Human Decides"
# Exact current reviewed dates; the Turn 125 copyedit did not itself republish pages.
# Later bibliography and practical-AI revisions legitimately superseded older dates.
ROUTES = {
    "/": ("index.html", "2026-11-29"),
    "/about/": ("about/index.html", "2026-11-29"),
    "/technology/": ("technology/index.html", "2026-11-29"),
    "/notes/keep-the-judgment/": ("notes/keep-the-judgment/index.html", "2026-11-29"),
}


def current_metadata_errors(page: dict, public: str) -> list[str]:
    errors = []
    for field in ("seo_title", "description"):
        if TAGLINE not in page[field] or "AI Works Human Decides" in page[field]:
            errors.append(field + " does not use the agreed brand phrase")
    if "<title>" + html.escape(page["seo_title"]) + "</title>" not in public:
        errors.append("browser title drifted from the manifest")
    for name in ('name="description"', 'property="og:description"', 'name="twitter:description"'):
        if f'<meta {name} content="{html.escape(page["description"], quote=True)}">' not in public:
            errors.append("description metadata drifted: " + name)
    schema = [json.loads(value) for value in re.findall(r'<script type="application/ld\+json">(.*?)</script>', public, re.S)]
    if not schema or not any(item.get("name") == page["seo_title"] and item.get("description") == page["description"] for item in schema):
        errors.append("structured page name or description drifted")
    if 'rel="canonical" href="https://nolankido.com' + page['path'] + '"' not in public:
        errors.append("canonical URL changed")
    return errors


class PrimaryBrandLanguageTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.site = json.loads((ROOT / "_source/site.json").read_text())
        cls.pages = {p["path"]: p for p in json.loads((ROOT / "_source/pages.json").read_text())}
        cls.public = {route: (ROOT / path).read_text() for route, (path, _) in ROUTES.items()}

    def test_primary_pages_have_matching_visible_search_and_structured_language(self):
        self.assertEqual(self.site["tagline"], TAGLINE)
        for route in ROUTES:
            with self.subTest(route=route):
                page = self.pages[route]
                self.assertEqual(current_metadata_errors(page, self.public[route]), [])
                self.assertIn(TAGLINE, self.public[route])
        self.assertIn('<p class="hero-copy brand-statement">' + TAGLINE + '</p>', self.public['/'])
        self.assertIn('<h2 class="section-title" id="ai-works-human-decides-title">' + TAGLINE + '</h2>', self.public['/technology/'])
        self.assertIn('<strong>' + TAGLINE + '</strong>', self.public['/about/'])
        self.assertIn('<strong>' + TAGLINE + '</strong>', self.public['/notes/keep-the-judgment/'])
        self.assertIn('id="ai-works-human-decides"', self.public['/technology/'])

    def test_biographies_machine_identity_and_share_descriptions_agree(self):
        self.assertTrue((ROOT / "README.md").read_text().startswith("# Nolan Kido | " + TAGLINE + "\n"))
        for key, file in (("bio_short", "nolan-kido-short-bio.txt"), ("bio_long", "nolan-kido-long-bio.txt")):
            self.assertIn(TAGLINE, self.site[key])
            self.assertEqual((ROOT / "downloads" / file).read_text(), self.site[key] + "\n")
            self.assertIn(html.escape(self.site[key]), (ROOT / "bio/index.html").read_text())
        identity = json.loads((ROOT / "assets/nolan-kido-identity.jsonld").read_text())
        self.assertIn(TAGLINE, json.dumps(identity))
        self.assertIn("Former Chief Operating Officer of Hawaii Dental Clinic and Affiliates", json.dumps(identity))
        self.assertIn("https://nolankido.com/about/#nolan-kido", json.dumps(identity))
        for route in ("/", "/about/"):
            self.assertIn('content="Nolan Kido. ' + TAGLINE + '. Practical AI for real life. nolankido.com."', self.public[route])
            self.assertIn('content="https://nolankido.com/assets/social/nolan-kido-ai.png"', self.public[route])

    def test_reviewed_revision_dates_match_manifest_and_sitemap(self):
        sitemap = ET.fromstring((ROOT / "sitemap.xml").read_text())
        modified = {entry.findtext("{*}loc"): entry.findtext("{*}lastmod") for entry in sitemap}
        for route, (_, prior_date) in ROUTES.items():
            with self.subTest(route=route):
                self.assertEqual(self.pages[route]["updated"], prior_date)
                self.assertEqual(modified["https://nolankido.com" + route], prior_date)
        self.assertEqual(self.pages["/notes/keep-the-judgment/"]["date"], "2026-10-11")

    def test_framework_is_an_author_attributed_citable_section(self):
        source = (ROOT / "_source/notes/keep-the-judgment.html").read_text(encoding="utf-8")
        page = self.public["/notes/keep-the-judgment/"]
        anchor = "ai-works-human-decides-framework"
        self.assertIn(source, page)
        self.assertEqual(page.count('id="' + anchor + '"'), 1)
        self.assertIn('href="#' + anchor + '"', page)
        self.assertIn("AI Works, Human Decides is Nolan Kido’s practical AI framework", page)
        for phrase in ("AI Works:", "Human Decides:", "Proof Matters:", "Decision boundaries:", "Constructed example:", "Suggested citation:"):
            self.assertIn(phrase, source)
        for route in ("/", "/about/", "/technology/"):
            self.assertIn('href="/notes/keep-the-judgment/#ai-works-human-decides-framework"', self.public[route])
        self.assertIn('href="/notes/keep-the-judgment/#ai-works-human-decides-framework"', (ROOT / "books/ai/index.html").read_text(encoding="utf-8"))
        self.assertIn(anchor, (ROOT / "find/index.html").read_text(encoding="utf-8"))
        self.assertIn("not a reproduced book excerpt", page)
        self.assertIn("not an observed customer outcome", page)
        self.assertIn('content="2026-11-29"', page)
        self.assertIn('content="2026-10-11"', page)

    def test_research_collection_preserves_evidence_boundaries(self):
        route = "/technology/ai-research/"
        public = (ROOT / "technology/ai-research/index.html").read_text(encoding="utf-8")
        source = (ROOT / "_source/technology/ai-research.html").read_text(encoding="utf-8")
        self.assertIn(source, public)
        record = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', public, re.S).group(1))
        self.assertEqual(record["@type"], "CollectionPage")
        self.assertEqual(record["about"]["@id"], "https://nolankido.com/about/#nolan-kido")
        self.assertEqual(record["url"], "https://nolankido.com" + route)
        self.assertNotIn("datePublished", record)
        for phrase in ("8/20 = 40%", "8/10 = 80%", "19.006 seconds", "zero model calls", "No benchmark results", "not a list of peer-reviewed AI papers"):
            self.assertIn(phrase, source)
        for route2 in ("/", "/about/", "/technology/"):
            self.assertIn('href="' + route + '"', self.public[route2])
        self.assertIn('href="' + route + '"', (ROOT / "find/index.html").read_text(encoding="utf-8"))
        protocol = (ROOT / "downloads/ai-financial-analysis-benchmark-protocol.md").read_text(encoding="utf-8")
        self.assertIn("no comparative model trials", protocol)
        self.assertIn("insufficient information", protocol)
        self.assertEqual((ROOT / "sitemap.xml").read_text(encoding="utf-8").count("<loc>https://nolankido.com" + route + "</loc>"), 1)

    def test_afri_001_working_report_preserves_source_and_scope(self):
        import subprocess
        import sys
        page = (ROOT / "technology/ai-research/afri-001-costco/index.html").read_text(encoding="utf-8")
        source = (ROOT / "_source/technology/afri-001-costco.html").read_text(encoding="utf-8")
        self.assertIn(source, page)
        data = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S).group(1))
        self.assertEqual(data["mainEntity"]["@type"], "Report")
        self.assertEqual(data["mainEntity"]["author"]["@id"], "https://nolankido.com/about/#nolan-kido")
        for marker in ("144/165", "14/15", "27.35 basis points lower", "not independently rescored", "not peer reviewed"):
            self.assertIn(marker, source)
        result = subprocess.run([sys.executable, str(ROOT / "downloads/afri-001-verify.py")], capture_output=True, text=True)
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertIn("PASS: reference arithmetic", result.stdout)
        self.assertIn('href="/technology/ai-research/afri-001-costco/"', (ROOT / "technology/ai-research/index.html").read_text(encoding="utf-8"))

    def test_afri_series_register_and_report_identity(self):
        route = "/technology/ai-research/afri/"
        study_route = "/technology/ai-research/afri-001-costco/"
        origin = "https://nolankido.com"
        page = (ROOT / "technology/ai-research/afri/index.html").read_text(encoding="utf-8")
        report = (ROOT / "technology/ai-research/afri-001-costco/index.html").read_text(encoding="utf-8")
        source = (ROOT / "_source/technology/afri-series.html").read_text(encoding="utf-8")
        self.assertIn(source, page)
        entity = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', page, re.S).group(1))["mainEntity"]
        member = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>', report, re.S).group(1))["mainEntity"]
        self.assertEqual(entity["@type"], "CreativeWorkSeries")
        self.assertEqual(entity["@id"], origin + route + "#series")
        self.assertEqual(entity["author"]["@id"], member["author"]["@id"])
        self.assertEqual(entity["hasPart"], [{"@id": member["@id"]}])
        self.assertEqual(member["isPartOf"], {"@id": entity["@id"]})
        reg = json.loads((ROOT / "downloads/afri-study-register.json").read_text(encoding="utf-8"))
        self.assertEqual([d["id"] for d in reg["divisions"]], ["A", "B", "C"])
        self.assertEqual(len(reg["studies"]), 1)
        study = reg["studies"][0]
        self.assertEqual((study["study_id"], study["division"], study["url"], study["version"], study["status"]),
                         ("AFRI-001", "A", origin + study_route, "0.1", "working_report"))
        self.assertFalse(study["peer_reviewed"])
        self.assertFalse(study["independent_response_adjudication"])
        self.assertFalse(study["raw_response_exports_in_package"])
        self.assertTrue(all("study_id" not in p and "results" not in p for p in reg["proposed_research"]))
        self.assertIn("not a claim that AFRI-001 was preregistered", page)
        self.assertIn('href="' + route + '"', report)
        self.assertIn('href="' + route + '"', (ROOT / "technology/ai-research/index.html").read_text(encoding="utf-8"))
        self.assertIn('href="' + route + '"', (ROOT / "find/index.html").read_text(encoding="utf-8"))
        self.assertEqual((ROOT / "sitemap.xml").read_text(encoding="utf-8").count("<loc>" + origin + route + "</loc>"), 1)

    def test_old_brand_variant_and_metadata_drift_are_rejected(self):
        page = self.pages["/"]
        public = self.public["/"]
        self.assertTrue(current_metadata_errors({**page, "seo_title": page["seo_title"].replace(TAGLINE, "AI Works Human Decides")}, public))
        self.assertTrue(current_metadata_errors({**page, "description": page["description"].replace(TAGLINE, "AI Works Human Decides")}, public))
        self.assertTrue(current_metadata_errors(page, public.replace('name="description"', 'name="broken-description"', 1)))
        self.assertTrue(current_metadata_errors(page, public.replace('rel="canonical"', 'rel="alternate"', 1)))


if __name__ == "__main__":
    unittest.main()

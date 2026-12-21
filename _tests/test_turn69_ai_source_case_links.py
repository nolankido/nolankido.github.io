"""Turn 69: connect two AI source-check guides to the recorded editing case.

Source-backed internal learning paths only. No network, new page, visitor
tracking, actual personal records, or claims of measured time savings.
"""
from pathlib import Path
import json
import re
import sys
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_scripts"))
import build

ROUTES = {
    "summary": {
        "source": "_source/technology/check-ai-summary.html",
        "published": "technology/check-ai-summary/index.html",
        "path": "/technology/check-ai-summary/",
        "destination": "/technology/ai-weekly-reset/#notes-case-sources",
        "published_date": "2026-10-12",
    },
    "notes": {
        "source": "_source/technology/organize-public-notes.html",
        "published": "technology/organize-public-notes/index.html",
        "path": "/technology/organize-public-notes/",
        "destination": "/technology/ai-weekly-reset/#notes-case-checks",
        "published_date": "2026-10-27",
    },
}
UPDATED = {"summary": "2026-12-21", "notes": "2026-12-21"}
URL = "https://nolankido.com"


def excerpt(page: str):
    matches = re.findall(r'<p class="source-review-case-route">.*?</p>', page, re.S)
    if len(matches) != 1:
        raise ValueError("Expected one labeled link to independently checked editorial example")
    return matches[0]


def route_errors(page: str, destination: str):
    try:
        block = excerpt(page)
    except ValueError:
        return ["missing/duplicated contextual case link"]
    issues = []
    if block.count('href="' + destination + '"') != 1:
        issues.append("broken or duplicated link")
    if "<script" in block or "onclick=" in block or "utm_" in block:
        issues.append("unwanted runtime or tracking")
    if "time sav" not in block.lower():
        issues.append("missing no-productivity-claim boundary")
    if ("private calendar" not in block and "person's calendar" not in block):
        issues.append("missing non-private-source boundary")
    return issues


class Turn69SourceCaseLinks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.texts = {kind: {
            key: (ROOT / data[key]).read_text(encoding="utf-8")
            for key in ("source", "published")
        } for kind, data in ROUTES.items()}
        cls.target = (ROOT / "technology/ai-weekly-reset/index.html").read_text(encoding="utf-8")
        cls.manifest = {p["path"]: p for p in json.loads(
            (ROOT / "_source/pages.json").read_text(encoding="utf-8")
        )}

    def test_two_distinct_relevant_links_and_exact_published_paragraphs(self):
        for kind, data in ROUTES.items():
            with self.subTest(kind=kind):
                source = self.texts[kind]["source"]
                page = self.texts[kind]["published"]
                self.assertEqual(route_errors(source, data["destination"]), [])
                self.assertEqual(route_errors(page, data["destination"]), [])
                self.assertEqual(excerpt(source), excerpt(page))
                self.assertEqual(source.count('href="' + data["destination"] + '"'), 1)
                self.assertEqual(page.count('href="' + data["destination"] + '"'), 1)
        self.assertIn("fictional", self.texts["summary"]["source"].lower())
        self.assertIn("an assistant organized eight working notes into a publication checklist", self.texts["notes"]["source"])

    def test_target_has_distinct_recorded_source_and_checks_sections(self):
        for data in ROUTES.values():
            target_id = data["destination"].split("#", 1)[1]
            self.assertEqual(self.target.count('id="' + target_id + '"'), 1)
        self.assertIn("AI Works, Human Decides", self.target)
        self.assertNotIn("This verified a private calendar", self.target)

    def test_original_canonicals_and_article_dates_are_preserved(self):
        xml = ET.fromstring((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        self.assertEqual(len(list(xml)), 231)
        for kind, data in ROUTES.items():
            with self.subTest(kind=kind):
                page = self.texts[kind]["published"]
                record = self.manifest[data["path"]]
                self.assertEqual(record["date"], data["published_date"])
                self.assertEqual(record["updated"], UPDATED[kind])
                self.assertIn('<link rel="canonical" href="' + URL + data["path"] + '">', page)
                self.assertEqual(page.count('property="article:modified_time" content="' + UPDATED[kind] + '"'), 1)
                schema = json.loads(re.search(r'<script type="application/ld\+json">(.*?)</script>',
                                              page, re.S).group(1))
                self.assertEqual(schema["datePublished"], data["published_date"])
                self.assertEqual(schema["dateModified"], UPDATED[kind])
                self.assertEqual(schema["url"], URL + data["path"])
                entry = [x for x in xml if x.findtext("{*}loc") == URL + data["path"]]
                self.assertEqual(len(entry), 1)
                self.assertEqual(entry[0].findtext("{*}lastmod"), UPDATED[kind])

    def test_weekly_practice_is_distinct_from_the_recorded_case(self):
        for html in ((ROOT / "_source/technology/ai-weekly-reset.html").read_text(), self.target):
            self.assertEqual(html.count('id="weekly-plan-practice"'), 1)
            self.assertIn('href="#weekly-plan-practice"', html)
            practice, case = html.split('id="notes-to-plan-case"', 1)
            self.assertIn("This scheduling exercise is fictional", practice)
            self.assertIn("At most 20 minutes", practice)
            self.assertIn("4:20 p.m.", practice)
            self.assertIn("My choice in this example", practice)
            self.assertIn("Cite the note numbers", practice)
            self.assertIn('href="/technology/organize-public-notes/#notes-practice"', practice)
            self.assertEqual(case.count('data-case-check='), 5)
            self.assertIn("No calendar was accessed", case)
        self.assertIn('property="article:published_time" content="2026-10-27"', self.target)
        self.assertIn('property="article:modified_time" content="2026-12-18"', self.target)

    def test_email_summary_separates_confirmed_time_from_proposed_location(self):
        page = self.texts["summary"]["published"]
        self.assertIn('href="#email-summary"', page)
        example = page.split('id="email-summary">', 1)[1].split('</section>', 1)[0]
        for text in ("fictional pickup", "Noon works for me", "Could we meet",
                     "The pickup location is still open", "permission to share",
                     "Leave unconfirmed fields blank", 'href="#summary-worksheet"'):
            self.assertIn(text, example)
        self.assertIn('id="email-summary-prompt"', example)

    def test_changed_date_does_not_confirm_a_new_time(self):
        from datetime import date
        self.assertEqual(date(2027, 5, 7).weekday(), 4)
        self.assertEqual(date(2027, 5, 9).weekday(), 6)
        for page in self.texts["summary"].values():
            self.assertEqual(page.count('id="email-date-change"'), 1)
            case = page.split('id="email-date-change"', 1)[1].split('id="email-summary-prompt"', 1)[0]
            thread, answer = case.split('id="email-date-answer"')
            self.assertIn("Sunday, May 9 works. I’ll check whether I can make 11.", thread)
            before, after = answer.split("Yes, 11 a.m. Sunday works for me.")
            for phrase in ("Remove Saturday’s event", "Personal reminder", "Leave it blank",
                           "Storage unit, 12 Oak Lane", "only to Saturday"):
                self.assertIn(phrase, before)
            self.assertIn("Sunday, May 9, 2027 at 11 a.m. at the storage unit, 12 Oak Lane", after)

    def test_reschedule_requires_a_zone_and_acceptance(self):
        from datetime import date
        import re
        self.assertEqual(date(2027, 5, 11).weekday(), 1)
        for page in self.texts["summary"].values():
            self.assertIn('href="#reschedule-time-zone"', page)
            case = page.split('id="reschedule-time-zone"', 1)[1].split('id="email-summary-prompt"', 1)[0]
            for n in range(1, 4):
                self.assertEqual(page.count(f'id="call-line-{n}"'), 1)
            fields = re.findall(r'<li>(.*?)</li>', case)
            self.assertEqual([re.findall(r'href="#call-line-(\d)"', row) for row in fields],
                             [["1", "3"], ["2", "3"], ["1", "2"], ["3"], ["3"]])
            for phrase in ("I can’t make 10 a.m.", "Could we do 3 p.m. instead?",
                           "3 p.m. Seattle time or Honolulu time?", "leave the meeting unscheduled"):
                self.assertIn(phrase, case)
            self.assertIn("Do not create or change an event.", page)
            self.assertNotIn(".ics", case)

    def test_changed_decision_table_matches_spreadsheet_copy(self):
        import re
        for page in self.texts["notes"].values():
            case = page.split('id="changed-decision"', 1)[1].split('</section>', 1)[0]
            self.assertIn('Lee, please skip the room check', case)
            self.assertIn('href="/technology/ai-weekly-reset/#weekly-plan-practice"', case)
            rows = [[re.sub('<[^>]+>', '', cell) for cell in re.findall(
                r'<t[hd][^>]*>(.*?)</t[hd]>', row)] for row in re.findall(r'<tr>(.*?)</tr>', case)]
            copied = case.split('<textarea id="demo-rows"', 1)[1].split('>', 1)[1].split('</textarea>', 1)[0]
            self.assertEqual(rows, [line.split('\t') for line in copied.splitlines()])
            self.assertEqual(len(rows), 5)
            self.assertEqual(rows[1][2:], ['Withdrawn. Remove from active list.', '2 and 4'])
            self.assertEqual(rows[-1][2:], ['Suggestion only. No owner or deadline.', '5'])
            self.assertIn('href="#demo-correction"', case)
            self.assertIn('href="#demo-suggestion"', case)

    def test_notes_routes_distinguish_prompt_paper_and_tools(self):
        ai = '/technology/organize-public-notes/'
        paper = '/living-well/scattered-notes-to-next-step/'
        tools = '/living-well/tasks/organize-notes/'
        for path, title in [(ai, 'Organize Notes with AI'), (paper, 'Sort Personal Notes by Hand'),
                            (tools, 'Choose a note-taking app')]:
            page = (ROOT / path.strip('/') / 'index.html').read_text()
            self.assertIn('<title>' + title, page)
            self.assertIn(f'<link rel="canonical" href="https://nolankido.com{path}">', page)
            self.assertNotIn('noindex', page)
            self.assertNotIn('http-equiv="refresh"', page)
            for route, fragment in [(ai, '#notes-prompt'), (paper, '#part-2'), (tools, '')]:
                if route != path:
                    self.assertIn(f'href="{route}{fragment}"', page)
        self.assertEqual(self.texts['notes']['published'].count('id="notes-prompt"'), 1)

    def test_original_guides_keep_their_content_and_evidence_status(self):
        summary = self.texts["summary"]["source"]
        notes = self.texts["notes"]["source"]
        self.assertIn("Six problems, each tied to the source.", summary)
        self.assertIn("A review sequence for your own summary.", summary)
        self.assertIn("${summary_review_sheet}", summary)
        self.assertIn("fictional", summary.lower())
        self.assertIn("This page preserves the actual instruction", notes)
        self.assertIn("No timing", notes)
        self.assertIn("client data", excerpt(notes))

    def test_generator_matches_both_committed_article_outputs(self):
        outputs = build.build_outputs()
        for kind, data in ROUTES.items():
            with self.subTest(kind=kind):
                self.assertEqual(
                    outputs[Path(data["published"])],
                    self.texts[kind]["published"]
                )
        self.assertEqual(outputs[Path("sitemap.xml")],
                         (ROOT / "sitemap.xml").read_text(encoding="utf-8"))

    def test_wrong_fragment_lost_disclosure_and_duplicate_link_are_caught(self):
        for kind, data in ROUTES.items():
            original = self.texts[kind]["source"]
            link = data["destination"]
            block = excerpt(original)
            mutations = [
                original.replace(link, "/technology/ai-weekly-reset/#fake-section", 1),
                original.replace(block, block.replace("time sav", "hours earn"), 1),
                original.replace(block, block + block, 1),
                original.replace('<p class="source-review-case-route">',
                                 '<p class="unreviewed">', 1),
            ]
            for changed in mutations:
                with self.subTest(kind=kind):
                    self.assertTrue(route_errors(changed, link))

    def test_local_runner_no_actions_and_no_new_runtime(self):
        runner = (ROOT / "_scripts/local_release_checks.py").read_text(encoding="utf-8")
        self.assertIn("test_turn69_ai_source_case_links.py", runner)
        for values in self.texts.values():
            for source in values.values():
                self.assertNotIn(chr(0x2014), source)
        actions = ROOT / ".github/workflows"
        self.assertFalse(actions.exists() and any(
            p.is_file() and p.suffix.lower() in {".yaml", ".yml"}
            for p in actions.iterdir()
        ))


if __name__ == "__main__":
    unittest.main()

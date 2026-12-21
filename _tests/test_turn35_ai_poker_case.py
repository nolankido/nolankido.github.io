"""Release checks for the source-bounded AI-and-poker cross-interest case."""
import json
from pathlib import Path
import re
import subprocess
import sys
import unittest
from xml.etree import ElementTree as ET

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_scripts"))
import build
import practical_discovery
from reviewed_release import read as reviewed_bytes
import turn35_cross_interest_history as history

RELEASE = "da8de1e4022490c851a618778c564cedaf70f03c"

ROUTE = "/technology/ai-poker-video-evidence/"
SOURCE = ROOT / "_source/technology/ai-poker-video-evidence.html"
OUTPUT = ROOT / "technology/ai-poker-video-evidence/index.html"


class CrossInterestArticleTests(unittest.TestCase):
    def test_single_and_batch_replies_against_frozen_key(self):
        from collections import Counter
        folder = ROOT / "downloads"
        data = json.loads((folder / "recap-order.json").read_text())
        cases = json.loads((folder / "poker-recap-v1-questions.json").read_text())["cases"]
        key = {x["id"]: x["label"] for x in json.loads(
            (folder / "poker-recap-v1-answers.json").read_text())["answers"]}
        groups = [cases] + [[c] for c in cases]
        strict, relaxed = [Counter(), Counter()], [Counter(), Counter()]
        for i, (group, run, result) in enumerate(zip(groups, data['runs'], data['scores'], strict=True)):
            instruction, payload = run['prompt'].split('\n', 1)
            self.assertEqual(instruction, data['runs'][0]['prompt'].split('\n')[0])
            self.assertEqual(json.loads(payload), group)
            self.assertEqual(run['stopReason'], 'eogToken')
            self.assertFalse(result['extra'])
            for case, line, row in zip(group, run['reply'].splitlines(), result['rows'], strict=True):
                ident = case['id']
                self.assertEqual(row['id'], ident)
                for counts, text in [(strict, line), (relaxed, line.removesuffix('.'))]:
                    match = re.fullmatch(ident + ' (supported|contradicted|unknown)', text)
                    verdict = 'invalid' if not match else 'correct' if match[1] == key[ident] else 'wrong'
                    counts[int(i > 0)][verdict] += 1
                    if counts is strict:
                        self.assertEqual(row['verdict'], verdict)
        self.assertEqual(strict, [dict(correct=3, wrong=6), dict(invalid=8, wrong=1)])
        self.assertEqual(relaxed, [dict(correct=3, wrong=6), dict(correct=4, wrong=5)])
        for phrase in ('3 correct, 6 wrong, 0 invalid', '0 correct, 1 wrong, 8 invalid',
                       '4 correct (P03, P04, P07 and P09)', 'href="#recap-batch"'):
            self.assertIn(phrase, self.output)

    def test_scored_run_preserves_input_reply_and_grade(self):
        from hashlib import sha256
        root = ROOT / "downloads"
        record = json.loads((root / "poker-recap-v1-result.json").read_text())
        run = record["first_run"]
        prompt = (root / "poker-recap-v1-questions.json").read_bytes()
        key = json.loads((root / "poker-recap-v1-answers.json").read_bytes())
        self.assertEqual(run["prompt"].encode(), prompt)
        self.assertEqual(sha256(prompt).hexdigest(), run["questionHash"])
        self.assertEqual(sha256(run["reply"].encode()).hexdigest(), record["reply_sha256"])
        self.assertEqual(record["rubric"], key["rubric"])
        self.assertEqual(record["score"], 0)
        self.assertIn("0/9 on December 20, 2026", self.output)
        replies = json.loads(run["reply"].removeprefix("```json").strip().removesuffix("```"))
        for q, r, a, mark in zip(json.loads(prompt)["cases"], replies, key["answers"], record["marks"], strict=True):
            self.assertEqual({q["id"], r["id"], mark["id"]}, {a["id"]})
            self.assertEqual(r["label"], q["note"])
            self.assertNotIn(r["label"], ("supported", "contradicted", "unknown"))
            self.assertEqual(mark["points"], 0)
            self.assertEqual((mark["expected"], mark["correction"]), (a["label"], a["reason"]))
        self.assertEqual(replies[5]["evidence"], replies[6]["evidence"])
        self.assertIn(replies[6]["evidence"], self.output)
        script = (root / "poker-recap-v1-run.mjs.txt").read_text()
        for field in ("modelHash", "questionHash", "modelUrl", "systemPrompt"):
            self.assertIn(run[field], script)
        self.assertNotIn("answers.json", script)

    def test_recap_benchmark_questions_and_key(self):
        def read(part):
            path = f"downloads/poker-recap-v1-{part}.json"
            self.assertIn(f'href="/{path}" download', self.output)
            return json.loads((ROOT / path).read_text())

        questions, key = read("questions"), read("answers")
        self.assertEqual(questions["version"], key["version"])
        self.assertEqual(set(questions), {"version", "date", "prompt", "cases"})
        self.assertIn(questions["prompt"], self.output)
        self.assertIn(key["rubric"], self.output)
        self.assertEqual(len(questions["cases"]), 9)
        self.assertEqual(len(key["answers"]), 9)
        labels = "supported contradicted unknown unknown contradicted supported supported contradicted unknown"
        source_pages = set()
        for i, (item, answer, label) in enumerate(zip(questions["cases"], key["answers"], labels.split()), 1):
            self.assertEqual(set(item), {"id", "note", "claim"})
            self.assertEqual(item["id"], f"P{i:02}")
            self.assertEqual(answer["id"], item["id"])
            self.assertEqual(answer["label"], label)
            for phrase in (item["note"], item["claim"], answer["reason"]):
                self.assertIn(phrase, self.output)
            link = answer["source"].removeprefix("https://nolankido.com")
            self.assertTrue(link.startswith("/poker/episodes/"))
            self.assertIn(f'href="{link}"', self.output.split('id="recap-key"')[1])
            page, anchor = link.split("#")
            source_pages.add(page)
            article = (ROOT / page.lstrip("/") / "index.html").read_text()
            self.assertEqual(article.count(f'id="{anchor}"'), 1)
        self.assertEqual(len(source_pages), 3)

    @classmethod
    def setUpClass(cls):
        cls.pages = build.public_pages()
        cls.page = next(p for p in cls.pages if p["id"] == "ai-poker-video-evidence")
        cls.source = SOURCE.read_text(encoding="utf-8")
        cls.output = OUTPUT.read_text(encoding="utf-8")
        cls.episode = (ROOT / "_source/poker/portland-meadows-ep1.html").read_text(encoding="utf-8")

    def test_explicit_publication_and_single_canonical_identity(self):
        self.assertEqual(sum(p["path"] == ROUTE for p in self.pages), 1)
        self.assertEqual(self.page["date"], "2026-11-04")
        self.assertTrue(self.page["worked_guide"])
        self.assertEqual(practical_discovery.publication_label(self.page), "Worked guide")
        self.assertEqual(self.page["section"], "technology")
        self.assertEqual(self.page["source"], SOURCE.relative_to(ROOT / "_source").as_posix())
        self.assertEqual(sum(p["path"] == ROUTE for p in practical_discovery.articles(self.pages)), 1)
        self.assertIn('<link rel="canonical" href="https://nolankido.com' + ROUTE + '">', self.output)
        self.assertIn('"datePublished": "2026-11-04"', self.output)
        self.assertIn('"@type": "Article"', self.output)
        self.assertIn('"@id": "https://nolankido.com/about/#nolan-kido"', self.output)

    def test_reader_prompt_checks_units_and_keeps_inferences_separate(self):
        for html in (self.source, self.output):
            self.assertEqual(html.count('id="poker-ai-prompt"'), 1)
            self.assertIn('href="#poker-ai-prompt"', html)
            intro = html.split('id="poker-ai-case-intro"', 1)[1].split('</section>', 1)[0]
            self.assertIn('advertised first prize was $5,100', intro)
            self.assertIn('gross payout after a four-way deal was $2,900', intro)
            self.assertIn('/#event-numbers"', intro)
            prompt = html.split('id="poker-ai-prompt"', 1)[1].split('</section>', 1)[0]
            self.assertIn('/#hand-77-record"', prompt)
            for chips in (585000, 75000):
                self.assertIn(f"{chips:,} ÷ 30,000 = {chips / 30000:g} BB", prompt)
            self.assertIn("which note establishes my intent", prompt)
            self.assertIn("private details", prompt)

    def test_real_hand_source_and_arithmetic_before_conclusions(self):
        for text in ("13 players remain with 10 paid", "148,000", "15,000",
                     "585,000", "30,000", "75,000", "6-4 offsuit", "A-K suited",
                     "A-T offsuit", "$5,100", "$2,900"):
            with self.subTest(text=text):
                self.assertIn(text, self.episode)
        self.assertAlmostEqual(148000 / 15000, 9.87, places=2)
        self.assertEqual(585000 / 30000, 19.5)
        self.assertEqual(75000 / 30000, 2.5)
        for fragment in ("≈ 9.87 big blinds", "= 19.5 big blinds", "2.5 big blinds",
                         "gross reported payout, not profit", "solver recommendation"):
            self.assertIn(fragment, self.source)

    def test_three_proposed_captions_have_public_source_links(self):
        self.assertEqual(re.findall(r'data-poker-ai-caption="([^"]+)"', self.source),
                         ["64o", "77", "payout"])
        for anchor in ("hand-64o-record", "hand-77-record", "event-numbers"):
            self.assertIn('/poker/episodes/portland-meadows-ep1/#' + anchor, self.source)
            self.assertIn('id="' + anchor + '"', self.episode)
        self.assertIn("not transcriptions of overlays in the existing video", self.source)
        self.assertIn("not a recovered transcript from a previous model service", self.source)

    def test_evidence_gaps_and_human_approval_remain_visible(self):
        for phrase in ("not</strong> been independently reviewed", "not a parser for the prose captions",
                       "not accepted final graphics", "before any video-edit approval",
                       "constructed examples for this article", "No new poker solver run",
                       "no targeted flags", "does not open YouTube", "human release approval"):
            with self.subTest(phrase=phrase):
                self.assertIn(phrase, self.source)
        self.assertNotIn("\u2014", self.source)
        self.assertNotIn("data:text/html", self.source)
        self.assertNotIn("<script", self.source)
        self.assertEqual(self.source.count("<details"), 4)
        self.assertEqual(self.source.count("</details>"), 4)

    def test_source_record_is_explicitly_unapproved(self):
        record = json.loads((ROOT / "downloads/portland-meadows-ep1-scene-claims.json").read_text())
        self.assertEqual(len(record["scenes"]), 3)
        for field in ("current_public_cut_timestamps_checked", "current_public_cut_graphics_checked",
                      "human_release_approval", "confirmed_board_runouts"):
            self.assertIs(record[field], False, field)
        self.assertEqual(record["published_companion_date"], "2026-11-02")
        self.assertIn('datetime="2026-11-02"', self.episode)

    def test_original_readers_have_natural_cross_interest_routes(self):
        for relative, published in (
            ("_source/technology/home.html", "technology/index.html"),
            ("_source/poker/home.html", "poker/index.html"),
            ("_source/about.html", "about/index.html"),
        ):
            source = (ROOT / relative).read_text(encoding="utf-8")
            # Later navigation added a second legitimate Technology-hub route.
            # Retain a native entry point, and require generated parity.
            count = source.count('href="' + ROUTE + '"')
            self.assertGreaterEqual(count, 1, relative)
            self.assertEqual((ROOT / published).read_text(encoding="utf-8").count(
                'href="' + ROUTE + '"'), count)

    def test_generated_article_and_discovery_files_are_deterministic(self):
        expected = build.build_outputs()
        self.assertEqual(expected[Path(ROUTE.lstrip("/") + "index.html")], self.output)
        for relative in ("technology/index.html", "poker/index.html", "about/index.html", "find/index.html",
                         "technology/feed.xml", "writing.xml", "sitemap.xml"):
            path = Path(relative)
            self.assertEqual(expected[path], (ROOT / path).read_text(encoding="utf-8"), relative)
        for feed in ("technology/feed.xml", "writing.xml"):
            rss = ET.fromstring((ROOT / feed).read_text(encoding="utf-8"))
            links = [item.text for item in rss.findall("./channel/item/link")]
            self.assertEqual(links.count("https://nolankido.com" + ROUTE), 1)
        sitemap = ET.fromstring((ROOT / "sitemap.xml").read_text(encoding="utf-8"))
        urls = [e.text for e in sitemap.findall("{*}url/{*}loc")]
        self.assertEqual(urls.count("https://nolankido.com" + ROUTE), 1)

    def test_local_fact_gate_reproduces_bounded_result(self):
        tool = "downloads/poker-vlog-fact-gate.py"
        record = "downloads/portland-meadows-ep1-scene-claims.json"
        for args in (("--check", record), ("--self-test",)):
            with self.subTest(args=args):
                command = [sys.executable, tool, *args]
                proc = subprocess.run(command, cwd=ROOT, text=True, capture_output=True, timeout=15)
                self.assertEqual(proc.returncode, 0, proc.stderr + proc.stdout)
                data = json.loads(proc.stdout)
                if args[0] == "--check":
                    self.assertEqual(data["result"], "no_targeted_flags")
                    self.assertEqual(data["findings"], 0)
                    self.assertEqual(len(data["scenes"]), 3)
                else:
                    self.assertTrue(data["self_test_passed"])
                    self.assertEqual(data["flags_before"], 7)
                    self.assertEqual(data["flags_after"], 0)


class CrossInterestHistoryTests(unittest.TestCase):
    def test_every_rewound_file_has_a_verified_git_predecessor(self):
        for name, (older, newer) in history.records()["files"].items():
            with self.subTest(path=name):
                release = reviewed_bytes(RELEASE, name, newer)
                previous = reviewed_bytes(history.PARENT, name, older)
                self.assertEqual(history.before(name, release), previous)
                self.assertEqual(history.before(Path(name), release.decode("utf-8")),
                                 previous.decode("utf-8"))
                self.assertEqual(history.before(name, previous), previous)

    def test_unknown_edits_or_paths_are_never_hidden(self):
        for name in history.records()["files"]:
            current = (ROOT / name).read_bytes()
            for changed in (current + b"UNREVIEWED", current[1:], b"UNREVIEWED" + current):
                self.assertEqual(history.before(name, changed), changed)
            self.assertEqual(history.before("unknown/" + name, current), current)

    def test_added_files_and_page_require_exact_records(self):
        for name, digest in history.records()["added"].items():
            release = reviewed_bytes(RELEASE, name, digest)
            self.assertTrue(history.is_added_file(name, release))
            self.assertFalse(history.is_added_file(name, release + b"UNREVIEWED"))
            self.assertFalse(history.is_added_file("other/" + name, release))
        # The archival rewinder recognizes only the original release record.
        # Later source-checked descriptions and revision dates remain visible.
        page = history.records()["page"]
        current = next(p for p in build.public_pages() if p["id"] == "ai-poker-video-evidence")
        for key in ("id", "path", "date", "source", "section", "worked_guide", "title"):
            self.assertEqual(current[key], page[key])
        self.assertEqual(history.pages([page]), [])
        self.assertEqual(history.pages([current]), [current])
        changed = dict(page, title="Unreviewed change")
        self.assertEqual(history.pages([changed]), [changed])

    def test_only_exact_new_live_response_is_removed_from_old_inventory(self):
        name = OUTPUT.relative_to(ROOT).as_posix()
        body = reviewed_bytes(RELEASE, name, history.records()["added"][name])
        self.assertEqual(history.live_targets({ROUTE: (200, body)}), {})
        for altered in ((404, body), (200, body + b"EXTRA"), (200, "text")):
            self.assertEqual(history.live_targets({ROUTE: altered}), {ROUTE: altered})
        self.assertEqual(history.live_targets({"/unknown/": (200, body)}),
                         {"/unknown/": (200, body)})


if __name__ == "__main__":
    unittest.main()

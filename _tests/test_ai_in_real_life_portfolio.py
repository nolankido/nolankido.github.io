"""Regressions for the public AI in Real Life portfolio."""
import json
import re
import sys
import shutil
import subprocess
from pathlib import Path
from xml.etree import ElementTree as ET
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "_scripts"))
import build

def read(path):
    return (ROOT / path).read_text(encoding="utf-8")

class AIRealLifeTests(unittest.TestCase):
    def test_exercises_before_dinner_and_project_history(self):
        page = read("ai-in-real-life/index.html")
        opening = page.split('aria-label="Everyday AI exercises"', 1)[1].split("</nav>", 1)[0]
        self.assertLess(page.index(opening), page.index('id="real-life-intro-title"'))
        links = re.findall(r'href="([^"]+)"', opening)
        self.assertEqual(links, [
            "#dinner-plan-check",
            "/technology/check-ai-summary/#email-summary",
            "/technology/organize-public-notes/#notes-practice",
        ])
        self.assertEqual(re.findall(r'>([^<]+)</a>', opening), ["Dinner", "Email", "Notes"])
        preview = page.split(opening, 1)[1].split('id="real-life-intro-title"', 1)[0]
        self.assertIn("Bake at 7:00 and serve at 7:30", preview)
        self.assertIn("25-minute bake leaves just 5 minutes for a 10-minute rest", preview)
        for link in links:
            route, anchor = link.split("#")
            target = read(route.lstrip("/") + "index.html") if route else page
            self.assertEqual(target.count(f'id="{anchor}"'), 1)

    def test_source_and_manifest(self):
        pages = json.loads(read("_source/pages.json"))
        matches = [p for p in pages if p.get("id") == "ai-in-real-life" or p.get("path") == "/ai-in-real-life/"]
        self.assertEqual(len(matches), 1)
        record = matches[0]
        self.assertEqual(record["source"], "ai-in-real-life.html")
        self.assertEqual(record["section"], "technology")
        self.assertEqual(record["updated"], "2026-12-21")
        self.assertNotIn("date", record)
        self.assertFalse(record.get("noindex"))
        self.assertFalse(record.get("evidence_article"))
        source = read("_source/ai-in-real-life.html")
        self.assertEqual(source.count("<h2 "), 9)
        self.assertNotIn(chr(0x2014), source)
        for link in ("/technology/checking-ai-website-changes/", "/technology/local-ai-review-replies/",
                     "/technology/ai-book-continuity-checker/", "/technology/ai-poker-video-evidence/",
                     "/technology/dinner-on-time/", "/technology/ai-workflow-pilot/"):
            self.assertIn('href="' + link + '"', source)

    def test_flagship_website_case_is_source_verified(self):
        source = read("_source/ai-in-real-life.html")
        output = read("ai-in-real-life/index.html")
        evidence = json.loads(read("downloads/website-check-evidence.json"))
        start = '<section class="section folio-row" id="real-life-software"'
        end = '<section class="section folio-row" id="real-life-business"'
        self.assertIn(start, source)
        self.assertEqual(source.split(start, 1)[1].split(end, 1)[0],
                         output.split(start, 1)[1].split(end, 1)[0])
        self.assertEqual(source.count('id="real-life-software-evidence"'), 1)
        self.assertIn(str(evidence["pre_repair"]["unit_content_tests_passed"]), source)
        self.assertIn(str(evidence["repaired"]["browser_suites_passed"]), source)
        self.assertIn(str(evidence["published"]["matched_targets"]), source)
        for key in ("pre_repair_ref", "repaired_ref"):
            self.assertIn(evidence["source_closure"][key], source)
        for link in ("/downloads/website-check-evidence.json",
                     "/downloads/website-check-offline-runbook.md",
                     "/technology/checking-ai-website-changes/"):
            self.assertIn('href="' + link, source)
        self.assertIn("Not established:", source)
        self.assertIn("not the full archived release", source)

    def test_everyday_pilot_is_private_and_separate_from_demo_results(self):
        import check_live
        path = "downloads/everyday-task-pilot.html"
        timer = read(path)
        self.assertEqual(check_live.targets()["/" + path], (200, (ROOT / path).read_bytes()))
        for page in ("_source/ai-in-real-life.html", "ai-in-real-life/index.html"):
            guide = read(page)
            self.assertEqual(guide.count('id="everyday-task-study"'), 1)
            self.assertIn("No measured result yet", guide)
            self.assertIn("Local timing consent alone does not authorize publication", guide)
            self.assertIn('href="/' + path + '" download', guide)
        for token in ("localStorage", "sessionStorage", "fetch(", "XMLHttpRequest",
                      "sendBeacon", "<script src=", "umami", "<form"):
            self.assertNotIn(token, timer)
        for token in ("default-src 'none'", "if(!el('consent').checked)return",
                      "rows.every(r=>r.status==='accepted')",
                      "prep_s,draft_s,review_s,repair_s,total_s,quality",
                      "window.addEventListener('pagehide',reset)"):
            self.assertIn(token, timer)

    def test_real_machine_measurements_and_unmeasured_pilot(self):
        from csv import DictReader
        from io import StringIO
        observed = json.loads(read("downloads/local-ai-test-record.json"))
        self.assertEqual([r["case_elapsed_ms"] for r in observed["results"]], [19536, 18157, 19325])
        self.assertEqual(observed["human_assessments_recorded"], 0)
        self.assertIsNone(observed["unmeasured"]["manual_baseline_minutes"])
        source = read("_source/ai-in-real-life.html")
        page = read("ai-in-real-life/index.html")
        for fragment in ('id="real-life-business-measured"', 'id="real-life-business-pilot"',
                         "19.536 seconds", "18.157 seconds", "19.325 seconds", "19.006 seconds",
                         "not measured human time saved", "remain <strong>unmeasured</strong>"):
            self.assertIn(fragment, source)
            self.assertIn(fragment, page)
        for name in ("review-reply-paired-pilot-instructions.md", "review-reply-paired-pilot-blank.csv"):
            self.assertIn('/downloads/' + name, source)
        records = list(DictReader(StringIO(read("downloads/review-reply-paired-pilot-blank.csv"))))
        self.assertEqual([r["case_id"] for r in records],
                         ["RP01", "RP02", "RP03", "RP04", "RP05", "RP06"])
        for row in records:
            for key in ("manual_minutes", "ai_preparation_minutes", "ai_review_minutes",
                        "ai_repair_minutes", "quality_status"):
                self.assertEqual(row[key], "")
        instructions = read("downloads/review-reply-paired-pilot-instructions.md")
        self.assertIn("no paired observations", instructions)
        self.assertIn("NOT been run", instructions)
        self.assertNotIn(chr(0x2014), instructions)

    def test_browser_pilot_requires_real_measurements(self):
        import hashlib
        import shutil
        import subprocess
        source = read("_source/ai-in-real-life.html")
        built = read("ai-in-real-life/index.html")
        self.assertEqual(source.count('id="real-life-pilot-workspace"'), 1)
        self.assertEqual(built.count('id="real-life-pilot-workspace"'), 1)
        self.assertEqual(source.count('data-rr-case="RP'), 6)
        self.assertEqual(source.count('data-rr-field="manual_minutes"'), 6)
        self.assertEqual(source.count('data-rr-field="confirmed"'), 6)
        self.assertIn('id="rr-pilot-actions" hidden', source)
        self.assertIn("does not generate AI replies", source)
        for asset in ("review-reply-pilot.css", "review-reply-pilot.js"):
            expected = hashlib.sha256((ROOT / "assets" / asset).read_bytes()).hexdigest()[:12]
            self.assertIn("/assets/" + asset + "?v=" + expected, built)
            self.assertNotIn("/assets/" + asset, read("index.html"))
            self.assertIn("assets/" + asset, read("_scripts/check_live.py"))
        script = read("assets/review-reply-pilot.js")
        for forbidden in ("fetch(", "localStorage", "sessionStorage", "sendBeacon"):
            self.assertNotIn(forbidden, script)
        self.assertIn("Missing is not zero", script)
        self.assertIn("qualityGateMet", script)
        self.assertIn("window.addEventListener(\'pagehide\'", script)
        self.assertIn("window.addEventListener(\'pageshow\'", script)
        self.assertIn('autocomplete="off"', built)
        self.assertIn("review-reply-paired-observations.csv", script)
        if shutil.which("node"):
            result = subprocess.run(["node", str(ROOT / "_tests/review_reply_pilot_smoke.cjs")],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_rightsreceipt_submission_and_human_authority_are_bounded(self):
        source = read("_source/ai-in-real-life.html")
        html = read("ai-in-real-life/index.html")
        start = '<section class="section folio-row" id="real-life-rightsreceipt"'
        after = '<section class="section folio-row" id="real-life-business"'
        self.assertEqual(source.count(start), 1)
        self.assertEqual(source.split(start, 1)[1].split(after, 1)[0],
                         html.split(start, 1)[1].split(after, 1)[0])
        for marker in (
            "https://devpost.com/software/rightsreceipt",
            "https://www.youtube.com/watch?v=AzUeM4lXyuA",
            "646182a95faf6ab5448f10927ded1650ff38bdf5",
            'paymentEvidence: "simulated_only"',
            "24 rights-field comparisons",
            "USD 425.00",
            "not independently rerun",
            "do <strong>not</strong> establish",
            "/technology/rightsreceipt-ai-licensing/",
            "real PayPal Sandbox payment",
        ):
            self.assertIn(marker, source)
        self.assertIn('href="/ai-in-real-life/#real-life-rightsreceipt"', read("index.html"))
        self.assertEqual(source.count('id="real-life-rightsreceipt-title"'), 1)
        self.assertIn('"real-life-rightsreceipt-title"', read("find/index.html"))

    def test_creator_source_to_screen_publication_chain(self):
        source = read("_source/ai-in-real-life.html")
        html = read("ai-in-real-life/index.html")
        record = json.loads(read("downloads/portland-meadows-ep1-scene-claims.json"))
        a = '<section class="section folio-row" id="real-life-creator"'
        b = '<section class="section folio-row" id="real-life-everyday"'
        self.assertEqual(source.count(a), 1)
        self.assertEqual(source.split(a, 1)[1].split(b, 1)[0],
                         html.split(a, 1)[1].split(b, 1)[0])
        self.assertEqual(source.count("<h2 "), 9)
        self.assertEqual(record["video_url"], "https://www.youtube.com/watch?v=qABaiIcvvpU")
        self.assertEqual(record["companion_url"], "https://nolankido.com/poker/episodes/portland-meadows-ep1/")
        self.assertFalse(record["current_public_cut_graphics_checked"])
        self.assertFalse(record["current_public_cut_timestamps_checked"])
        self.assertFalse(record["human_release_approval"])
        self.assertEqual(len(record["scenes"]), 3)
        self.assertAlmostEqual(record["scenes"][0]["reported_stack_chips"] /
                               record["scenes"][0]["big_blind_chips"], 9.8666667, places=5)
        self.assertEqual(record["scenes"][1]["reported_stack_chips"] /
                         record["scenes"][1]["big_blind_chips"], 19.5)
        self.assertEqual(record["scenes"][2]["received_after_deal_usd"], 2900)
        for required in (
            'id="real-life-creator-chain"',
            'id="real-life-creator-numbers"',
            'id="real-life-creator-distribution"',
            "not establish that AI edited the final video",
            "seven deliberately seeded conflicts",
            "not</strong> errors observed in the upload",
            "/downloads/nolanpoker-content-production-evidence-ledger.md",
            "/downloads/poker-vlog-truth-to-screen-qa.md",
            "/downloads/reserve-day1-public-source-ledger.json",
            "/technology/ai-poker-video-evidence/#poker-ai-draft",
        ):
            self.assertIn(required, source)
        self.assertIn('href="/ai-in-real-life/#real-life-creator"', read("index.html"))
        ledger = read("downloads/nolanpoker-content-production-evidence-ledger.md")
        for key in ("current_public_cut_graphics_checked: false",
                    "human_release_approval: false",
                    "148000 / 15000",
                    "585000 / 30000",
                    "three proposed labels",
                    "https://www.youtube.com/watch?v=qABaiIcvvpU"):
            self.assertIn(key, ledger)
        self.assertIn("downloads/nolanpoker-content-production-evidence-ledger.md",
                      read("_scripts/check_live.py"))
        self.assertNotIn(chr(0x2014), ledger)
        self.assertNotIn(chr(0x2014), source)

    def test_public_transcript_checkpoint_is_limited_to_text(self):
        audit = json.loads(read("downloads/portland-meadows-public-transcript-audit-2026-11-20.json"))
        source = read("_source/ai-in-real-life.html")
        built = read("ai-in-real-life/index.html")
        historical = json.loads(read("downloads/portland-meadows-ep1-scene-claims.json"))
        self.assertEqual(audit["video_url"], historical["video_url"])
        self.assertEqual(audit["audit_date_hawaii"], "2026-11-20")
        self.assertEqual([item["timecode"] for item in audit["observations"]],
                         ["04:20", "06:27", "07:12", "08:08", "08:52"])
        self.assertEqual([item["seconds"] for item in audit["observations"]],
                         [260, 387, 432, 488, 532])
        self.assertTrue(audit["viewer_transcript_available"])
        self.assertTrue(audit["current_public_transcript_passages_inspected"])
        for key in ("current_public_cut_audio_audited",
                    "current_public_cut_frames_audited",
                    "current_public_cut_graphics_audited",
                    "current_public_cut_full_runtime_confirmed",
                    "current_public_cut_human_release_approval",
                    "transcript_timecodes_cross_checked_against_playing_media"):
            self.assertFalse(audit[key], key)
        for key in ("current_public_cut_timestamps_checked",
                    "current_public_cut_graphics_checked", "human_release_approval"):
            self.assertFalse(historical[key])
        self.assertEqual(source.count('id="real-life-creator-transcript"'), 1)
        begin = '<section class="section folio-row" id="real-life-creator"'
        end = '<section class="section folio-row" id="real-life-everyday"'
        self.assertEqual(source.split(begin, 1)[1].split(end, 1)[0],
                         built.split(begin, 1)[1].split(end, 1)[0])
        for marker in ("4:20", "6:27", "7:12", "8:08", "8:52",
                       "sign-in verification prompt", "not scene positions independently checked",
                       "/downloads/portland-meadows-public-transcript-audit-2026-11-20.json"):
            self.assertIn(marker, source)
        self.assertIn("## F. November 20 read-only transcript checkpoint",
                      read("downloads/nolanpoker-content-production-evidence-ledger.md"))
        self.assertIn("downloads/portland-meadows-public-transcript-audit-2026-11-20.json",
                      read("_scripts/check_live.py"))
        self.assertEqual(source.count("<h2 "), 9)
        self.assertNotIn(chr(0x2014), source)

    def test_offline_current_cut_qa_workstation_is_private_and_fail_closed(self):
        tool = read("downloads/nolanpoker-local-video-qa.html")
        source = read("_source/ai-in-real-life.html")
        built = read("ai-in-real-life/index.html")
        self.assertTrue(tool.startswith("<!doctype html>"))
        self.assertIn('content="noindex,nofollow"', tool)
        self.assertIn("connect-src 'none'", tool)
        self.assertIn("media-src blob:", tool)
        self.assertIn('<input id="local-file" type="file"', tool)
        self.assertEqual(tool.count('<article class="checkpoint" data-scene='), 5)
        self.assertEqual(tool.count('<option value="unreviewed">Not reviewed</option>'), 5)
        self.assertIn("A PASS requires a readable local video", tool)
        self.assertIn("current_video_independently_verified_by_tool:false", tool)
        self.assertIn("identity_independently_proven_by_tool:false", tool)
        self.assertIn("reviewer_reported_checklist_complete", tool)
        for item in ("fetch(", "XMLHttpRequest", "localStorage", "sessionStorage",
                     "sendBeacon", "<script src=", "<iframe"):
            self.assertNotIn(item, tool)
        self.assertEqual(source.count('id="real-life-creator-local-mp4-qa"'), 1)
        start = '<section class="section folio-row" id="real-life-creator"'
        end = '<section class="section folio-row" id="real-life-everyday"'
        self.assertEqual(source.split(start, 1)[1].split(end, 1)[0],
                         built.split(start, 1)[1].split(end, 1)[0])
        self.assertIn('href="/downloads/nolanpoker-local-video-qa.html"', source)
        self.assertIn("downloads/nolanpoker-local-video-qa.html", read("_scripts/check_live.py"))
        self.assertEqual(source.count("<h2 "), 9)
        historical = json.loads(read("downloads/portland-meadows-ep1-scene-claims.json"))
        for key in ("current_public_cut_timestamps_checked",
                    "current_public_cut_graphics_checked", "human_release_approval"):
            self.assertFalse(historical[key])
        transcript = json.loads(read("downloads/portland-meadows-public-transcript-audit-2026-11-20.json"))
        self.assertFalse(transcript["current_public_cut_audio_audited"])
        self.assertFalse(transcript["current_public_cut_frames_audited"])
        self.assertIn("## G. Offline current-cut audiovisual QA workstation",
                      read("downloads/nolanpoker-content-production-evidence-ledger.md"))
        self.assertNotIn(chr(0x2014), source)
        self.assertNotIn(chr(0x2014), tool)

    def test_local_video_qa_v2_fingerprint_and_continuous_scene_evidence(self):
        import shutil
        import subprocess
        html = read("downloads/nolanpoker-local-video-qa.html")
        self.assertIn("nolanpoker-local-current-cut-qa-v2", html)
        self.assertIn('id="hash-file"', html)
        self.assertIn('id="file-fingerprint"', html)
        self.assertIn("connect-src 'none'", html)
        self.assertIn("media-src blob:", html)
        self.assertIn("function makeSHA256()", html)
        self.assertIn("BigInt(bytesRead)*8n", html)
        self.assertIn("sha256_local:sha256Digest", html)
        self.assertIn("sha256_match_to_public_file_independently_verified:false", html)
        self.assertIn("identity_independently_proven_by_tool:false", html)
        self.assertIn("const allComplete=hasFile&&checksumReady&&coversTranscript&&identity", html)
        self.assertIn("c.querySelector('.notes').value.trim().length>=12", html)
        self.assertIn("position<video.duration", html)
        self.assertIn("fileGeneration++", html)
        for forbidden in ("fetch(", "XMLHttpRequest", "localStorage",
                          "sessionStorage", "sendBeacon", "<script src="):
            self.assertNotIn(forbidden, html)
        self.assertIn("Verification upgrade:", read("_source/ai-in-real-life.html"))
        self.assertIn("## H. Local media fingerprint and continuous evidence gate",
                      read("downloads/nolanpoker-content-production-evidence-ledger.md"))
        for key in ("current_public_cut_timestamps_checked",
                    "current_public_cut_graphics_checked", "human_release_approval"):
            old_record = json.loads(read("downloads/portland-meadows-ep1-scene-claims.json"))
            self.assertFalse(old_record[key])
        if shutil.which("node"):
            result = subprocess.run(["node", str(ROOT / "_tests/nolanpoker_local_video_sha256_smoke.cjs")],
                                    capture_output=True, text=True, check=False)
            self.assertEqual(result.returncode, 0, result.stderr)

    def test_v3_report_resume_never_restores_previous_approvals(self):
        import shutil
        import subprocess
        tool = read("downloads/nolanpoker-local-video-qa.html")
        self.assertIn("nolanpoker-local-current-cut-qa-v3", tool)
        self.assertIn('id="resume-report"', tool)
        self.assertIn("function validateSavedReview(", tool)
        self.assertIn("resumeInput.addEventListener('change'", tool)
        self.assertIn("raw.file.sha256_local !== currentSHA", tool)
        self.assertIn("raw.file.size_bytes !== currentSize", tool)
        self.assertIn("c.querySelector('.decision').value='unreviewed'", tool)
        self.assertIn("c.querySelector('.audio').checked=false", tool)
        self.assertIn("c.querySelector('.visual').checked=false", tool)
        self.assertIn("resume_prior_pass_and_release_approvals_cleared", tool)
        self.assertIn("checksumReady", tool)
        self.assertIn("connect-src 'none'", tool)
        for forbidden in ("fetch(", "XMLHttpRequest", "localStorage", "sessionStorage",
                          "sendBeacon", "<script src="):
            self.assertNotIn(forbidden, tool)
        self.assertIn("Resume an unfinished review:", read("_source/ai-in-real-life.html"))
        self.assertIn("## I. Checksum-bound review resumption",
                      read("downloads/nolanpoker-content-production-evidence-ledger.md"))
        for k in ("current_public_cut_timestamps_checked",
                  "current_public_cut_graphics_checked", "human_release_approval"):
            scene_record = json.loads(read("downloads/portland-meadows-ep1-scene-claims.json"))
            self.assertFalse(scene_record[k])
        if shutil.which("node"):
            p = subprocess.run(["node", str(ROOT / "_tests/nolanpoker_qa_resume_smoke.cjs")],
                               capture_output=True, text=True, check=False)
            self.assertEqual(p.returncode, 0, p.stderr)

    def test_public_youtube_video_review_does_not_require_mp4(self):
        import shutil
        import subprocess
        html = read("downloads/nolanpoker-public-youtube-review.html")
        source = read("_source/ai-in-real-life.html")
        output = read("ai-in-real-life/index.html")
        self.assertTrue(html.startswith("<!doctype html>"))
        self.assertIn("nolanpoker-public-youtube-qa-v1", html)
        self.assertIn("qABaiIcvvpU", html)
        self.assertIn("frame-src 'none'", html)
        self.assertIn("connect-src 'none'", html)
        self.assertIn("noindex,nofollow", html)
        self.assertEqual(html.count('<article class="checkpoint" data-scene='), 6)
        for sec in (31,260,387,432,488,532):
            self.assertIn('https://www.youtube.com/watch?v=qABaiIcvvpU&amp;t='+str(sec)+'s', html)
        self.assertIn("archived_v12_metadata_unverified_in_current_cut", html)
        self.assertIn("public_video_frames_independently_verified_by_tool:false", html)
        self.assertIn("independent_external_certification:false", html)
        self.assertIn("function validateSaved(raw)", html)
        for forbidden in ("fetch(", "XMLHttpRequest", "sendBeacon", "localStorage", "sessionStorage"):
            self.assertNotIn(forbidden, html)
        self.assertIn('id="real-life-creator-public-youtube"', source)
        self.assertIn('href="/downloads/nolanpoker-public-youtube-review.html"', source)
        self.assertEqual(source.count("<h2 "), 9)
        begin = '<section class="section folio-row" id="real-life-creator"'
        end = '<section class="section folio-row" id="real-life-everyday"'
        self.assertEqual(source.split(begin,1)[1].split(end,1)[0],
                         output.split(begin,1)[1].split(end,1)[0])
        self.assertIn("downloads/nolanpoker-public-youtube-review.html",
                      read("_scripts/check_live.py"))
        self.assertIn("## J. Source-linked public YouTube viewing path",
                      read("downloads/nolanpoker-content-production-evidence-ledger.md"))
        original = json.loads(read("downloads/portland-meadows-ep1-scene-claims.json"))
        for key in ("current_public_cut_timestamps_checked",
                    "current_public_cut_graphics_checked", "human_release_approval"):
            self.assertFalse(original[key])
        self.assertNotIn(chr(0x2014), source)
        if shutil.which("node"):
            r = subprocess.run(["node", str(ROOT / "_tests/nolanpoker_public_youtube_qa_smoke.cjs")],
                               capture_output=True, text=True, check=False)
            self.assertEqual(r.returncode, 0, r.stderr)

    def test_dinner_exercise_and_recorded_demo_are_separate(self):
        page = read("ai-in-real-life/index.html")
        self.assertEqual(page.count('id="dinner-plan-check"'), 1)
        exercise = page.split('id="dinner-plan-check"', 1)[1].split("</section>", 1)[0]
        demo = page.split('id="real-life-everyday"', 1)[1].split("</section>", 1)[0]
        self.assertIn("fictional example", exercise)
        self.assertIn("6:10 p.m.", exercise)
        self.assertIn("50 more minutes", exercise)
        self.assertIn("25 minutes in the oven, then 10 minutes to rest", exercise)
        start = 6 * 60 + 10 + 50
        finish = start + 25 + 10
        self.assertIn(f"earliest serving time is {finish // 60}:{finish % 60:02d} p.m.", exercise)
        self.assertIn("<summary>Check the timing and get the prompt</summary>", exercise)
        self.assertIn("Ask before shortening or dropping a step", exercise)
        self.assertNotIn("<form", exercise)
        self.assertIn('href="#real-life-everyday"', exercise)
        self.assertIn('href="#dinner-plan-check"', demo)
        self.assertIn("7:30 serving target", demo)
        self.assertIn("eleven future steps", demo)
        self.assertIn('href="/technology/dinner-on-time/#dinner-demo"', demo)
        self.assertIn("eleven moved future steps", read("_source/technology/dinner-on-time.html"))
        self.assertIn('href="/technology/ai-poker-video-evidence/#poker-ai-case-intro"', page)

    def test_late_start_overlaps_prep_but_preserves_rest(self):
        page = read("ai-in-real-life/index.html").split('id="late-dinner-prompt"', 1)[1].split('</section>', 1)[0]
        case = read("technology/dinner-on-time/index.html").split('id="late-dinner"', 1)[1].split('</section>', 1)[0]
        self.assertIn('href="/technology/dinner-on-time/#late-dinner"', page)
        self.assertIn('href="/ai-in-real-life/#late-dinner-prompt"', case)
        self.assertIn('href="/downloads/dinner-schedule.pdf" download', case)
        self.assertIn('separate from the recorded rice simulation', case)
        start = max(15, 10)
        done = start + 25
        serve = done + 10
        for text in (page, case):
            for minutes in (10, start, done, serve):
                self.assertIn(f"7:{minutes:02d}", text)
        self.assertIn(f"rest at 7:{done+5} and serve at 7:{serve+5}", case)
        if shutil.which("pdftotext"):
            pdf = subprocess.check_output(["pdftotext", "-layout", str(ROOT / "downloads/dinner-schedule.pdf"), "-"], text=True)
            for phrase in ("7:10", f"7:{serve+5}", "Start at the later time"):
                self.assertIn(phrase, pdf)

    def test_busy_oven_schedule_and_printable_fallback(self):
        import check_live
        page = read("ai-in-real-life/index.html")
        exercise = page.split('id="dinner-plan-check"', 1)[1].split("</details>", 1)[0]
        route = "/downloads/dinner-schedule.pdf"
        self.assertIn(f'href="{route}" download', exercise.split("<details")[0])
        pdf = ROOT / route.lstrip("/")
        self.assertEqual(check_live.targets()[route], (200, pdf.read_bytes()))
        self.assertIn(b"https://nolankido.com/ai-in-real-life/#dinner-plan-check", pdf.read_bytes())
        now, target = 6 * 60 + 10, 7 * 60 + 30
        start, bake, rest = now + 50, 25, 10
        def clock(t):
            return f"{t // 60}:{t % 60:02d}"
        times = [now, start, start + bake, target, start + bake + rest]
        self.assertEqual(re.findall(r"<li><strong>([0-9]:[0-9]{2})</strong>", exercise),
                         list(map(clock, times)))
        late = start + 15
        fallback = [late, late + bake, late + bake + rest]
        self.assertEqual(target - bake - rest, start - 5)
        self.assertIn(f"ready at {clock(late)}, bake until {clock(late+bake)} and rest until {clock(late+bake+rest)}", exercise)
        if shutil.which("pdftotext"):
            text = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"], text=True)
            self.assertEqual(text.count(chr(12)), 1)
            for t in times + fallback + [target - bake - rest]:
                self.assertIn(clock(t), text)
            self.assertIn("25 min bake", text)
            self.assertIn("10 min rest", text)

    def test_everyday_prompts_and_workflow_results_have_distinct_entry_points(self):
        guide = read("ai-in-real-life/index.html")
        tests = read("technology/index.html")
        self.assertLess(guide.index('id="dinner-plan-check"'), guide.index('id="household-prompts"'))
        self.assertLess(guide.index('id="household-prompts"'), guide.index('id="real-life-software"'))
        for text in ("Would 2 to 4 work?", "45 minutes before travel", "remove names",
                     'href="/technology/#technology-intro-title"'):
            self.assertIn(text, guide)
        for route in ("technology/dinner-on-time", "living-well/topics/everyday-ai"):
            self.assertIn('href="/ai-in-real-life/#dinner-plan-check"', read(route + "/index.html"))
        self.assertIn('href="/ai-in-real-life/#household-prompts"',
                      read("living-well/ai-and-personal-productivity/index.html"))
        intro = tests.split('id="technology-intro-title"', 1)[1].split('</section>', 1)[0]
        audit = read("technology/review-reply-evidence-audit/index.html")
        for phrase in ("We will refund the charge.", "We will reimburse the charge."):
            self.assertIn(phrase, intro)
            self.assertIn(phrase, audit)
        for phrase in ("three archived", "two unsupported offers", "quotation by mistake",
                       'href="/technology/review-reply-evidence-audit/#reply-audit-boundaries"',
                       'href="/ai-in-real-life/"', 'href="/projects/"'):
            self.assertIn(phrase, intro)

    def test_generated_outputs_and_discovery(self):
        outputs = build.build_outputs()
        for path in ("index.html", "technology/index.html", "ai-in-real-life/index.html",
                     "find/index.html", "sitemap.xml"):
            with self.subTest(path=path):
                self.assertEqual(outputs[Path(path)], read(path))
        page = read("ai-in-real-life/index.html")
        self.assertEqual(page.count('<h1 class="page-title">'), 1)
        self.assertIn('rel="canonical" href="https://nolankido.com/ai-in-real-life/"', page)
        self.assertIn('"@type": "CollectionPage"', page)
        for path in ("index.html", "technology/index.html", "find/index.html"):
            self.assertIn('href="/ai-in-real-life/"', read(path))
        urls = [item.findtext("{*}loc") for item in ET.fromstring(read("sitemap.xml"))]
        self.assertEqual(urls.count("https://nolankido.com/ai-in-real-life/"), 1)
        self.assertIn('"ai-in-real-life":', read("find/index.html"))

if __name__ == "__main__":
    unittest.main()

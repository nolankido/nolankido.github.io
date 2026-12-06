#!/usr/bin/env python3
"""Run website release checks locally without any CI or network actions."""
from __future__ import annotations

import argparse
import json
import subprocess
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def forbid_workflows() -> None:
    folder = ROOT / '.github' / 'workflows'
    active = sorted(p for p in folder.glob('*') if p.is_file() and p.suffix.lower() in {'.yml', '.yaml'})
    if active:
        raise RuntimeError('GitHub Actions are prohibited for this site: ' + ', '.join(str(p.relative_to(ROOT)) for p in active))


def check(label: str, args: list[str]) -> bool:
    print(f'\n=== {label} ===', flush=True)
    if args[:3] == ['-m', 'unittest', 'discover']:
        # All registered discovery groups use this exact command shape. Run
        # each matched module through the same real-result gate as --full.
        from check_historical_batches import discover, run_file
        if len(args) != 8 or args[3:6] != ['-s', '_tests', '-p'] or args[7] != '-q':
            print(f'{label}: FAIL (unsupported unittest discovery command)', flush=True)
            return False
        pattern = args[6]
        try:
            modules = discover(pattern, folder=ROOT / '_tests')
        except ValueError as exc:
            print(f'{label}: FAIL ({exc})', flush=True)
            return False
        if not modules:
            print(f'{label}: FAIL (no tests match {pattern})', flush=True)
            return False
        results = []
        for module in modules:
            result = run_file(module, 90, root=ROOT)
            results.append(result)
            print(f"{module}: {result['status']} ({result['passed']} passed, "
                  f"{result['skipped']} skipped, {result['expected_failures']} expected failures)", flush=True)
            if result['status'] != 'PASS' and result['output']:
                print(result['output'][-4000:], flush=True)
        passed = all(result['status'] == 'PASS' for result in results)
        print(f'{label}: {"PASS" if passed else "FAIL"}', flush=True)
        return passed
    result = subprocess.run([sys.executable, *args], cwd=ROOT, check=False)
    print(f'{label}: {"PASS" if result.returncode == 0 else "FAIL"}', flush=True)
    return result.returncode == 0


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--full', action='store_true', help='Also run historical units in per-module bounded processes (can take time)')
    parser.add_argument('--browser', action='store_true', help='Also run local browser scripts; requires Playwright and browsers')
    args = parser.parse_args()
    try:
        forbid_workflows()
    except RuntimeError as exc:
        print('BLOCKED: ' + str(exc), file=sys.stderr)
        return 2

    tasks = [
        ('Deterministic build', ['_scripts/build.py', '--check']),
        ('Book pages source/output build', ['_scripts/build_books.py', '--check']),
        ('Reconciled generated content parity', ['_scripts/strategic_generated_parity.py']),
        ('Reconciled parity negative controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_strategic_generated_parity.py', '-q']),
        ('Player profile build', ['_scripts/build_player_profile.py', '--check']),
        ('Portland video companion build', ['_scripts/build_poker_episode.py', '--check']),
        ('Stand Off video companion build', ['_scripts/build_standoff_episode.py', '--check']),
        ('Reserve Day 1 video companion build', ['_scripts/build_reserve_day1_episode.py', '--check']),
        ('Local laptop guide build', ['_scripts/build_local_laptop_case.py', '--check']),
        ('Independent reply audit build', ['_scripts/build_reply_audit_case.py', '--check']),
        ('Independent reply audit contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_reply_audit_case.py', '-q']),
        ('Local laptop article and loopback contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_local_laptop_case.py', '-q']),
        ('Portland video companion contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_portland_episode.py', '-q']),
        ('Stand Off video companion contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn33_standoff_companion.py', '-q']),
        ('Reserve Day 1 companion contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn13_reserve_companion.py', '-q']),
        ('Reserve video listing offline agreement', ['_scripts/check_reserve_video_listing.py']),
        ('Reserve video listing drift negative controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn14_reserve_listing_alignment.py', '-q']),
        ('Release integrity regressions', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn34_release_integrity.py', '-q']),
        ('AI and poker evidence article', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn35_ai_poker_case.py', '-q']),
        ('About reader navigation and proof', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn36_about_reader.py', '-q']),
        ('Public internal links and fragments', ['_scripts/check_internal_links.py']),
        ('Internal link negative controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn37_internal_links.py', '-q']),
        ('Homepage evidence and provenance', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn38_home_proof.py', '-q']),
        ('Homepage evidence shortcut', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn39_home_shortcut.py', '-q']),
        ('Homepage practical first choice', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn99_home_useful_first.py', '-q']),
        ('Resources hub: discoverable original kits', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_resources_hands_on_kits.py', '-q']),
        ('Evidence-linked public project portfolio', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_public_project_portfolio.py', '-q']),
        ('Public RightsReceipt source-backed licensing case', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_rightsreceipt_public_case.py', '-q']),
        ('Turn 44 RightsReceipt local software proof and acceptance boundary', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn44_rightsreceipt_software_proof.py', '-q']),
        ('Turn 45 project hub routes to pinned RightsReceipt evidence', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn45_project_proof_navigation.py', '-q']),
        ('Turn 45 Review Reply Writer owner decisions and synthetic checker misses', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn45_reply_owner_decision_lab.py', '-q']),
        ('Turn 46 four-case AI stop rules, human authority and private worksheet', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn46_ai_stop_rules.py', '-q']),
        ('Published accounting research authorship and findings', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_published_accounting_research.py', '-q']),
        ('Source-linked public biography and fact guide', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_profile_public_fact_guide.py', '-q']),
        ('Source-linked wine tasting guide and blank worksheet', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_wine_tasting_notes.py', '-q']),
        ('Original incremental game lab, upgrade logic and playtest protocol', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_incremental_game_loop.py', '-q']),
        ('AI answer citation panel offline checker and synthetic controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_ai_citation_panel.py', '-q']),
        ('Turn 40: frozen 25-prompt mode roster and exact question evidence', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn40_frozen_observation_integrity.py', '-q']),
        ('AI citation guide discoverability in local site search', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_ai_citation_find_discovery.py', '-q']),
        ('Incremental upgrade payback calculator and source-linked teaching guide', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_incremental_upgrade_payback.py', '-q']),
        ('Reproducible AI business workflow pilot and offline audit', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_ai_workflow_pilot.py', '-q']),
        ('Homepage mobile practical shortcut', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn100_mobile_start_shortcut.py', '-q']),
        ('AI task brief one-click quick start', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn101_brief_quick_start.py', '-q']),
        ('AI task brief example opening focus', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn102_brief_opening_focus.py', '-q']),
        ('AI task brief assembled preview handoff', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn103_brief_result_handoff.py', '-q']),
        ('AI task brief reviewed-preview export route', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn104_brief_review_to_export.py', '-q']),
        ('AI task brief visible manual selection', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn105_brief_selection_visibility.py', '-q']),
        ('AI task brief selection starts at first line', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn106_brief_selection_start.py', '-q']),
        ('AI task brief truthful export outcomes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn107_brief_export_outcomes.py', '-q']),
        ('AI task brief visible copy instruction', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn108_brief_visible_copy_cue.py', '-q']),
        ('AI task brief readable and accessible manual copy', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn109_brief_copy_accessibility.py', '-q']),
        ('AI task brief extreme reflow navigation', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn110_brief_extreme_reflow.py', '-q']),
        ('AI task brief manual native-copy command', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn111_brief_manual_copy_command.py', '-q']),
        ('AI task brief incomplete-selection warning', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn112_brief_partial_selection.py', '-q']),
        ('AI task brief keyboard and touch copy guidance', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn114_brief_copy_shortcuts.py', '-q']),
        ('AI task brief nearby export alternatives', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn115_brief_export_alternatives.py', '-q']),
        ('AI task brief short viewport export handoff', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn116_brief_short_viewport.py', '-q']),
        ('AI task brief enlarged-text answer-check handoff', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn117_brief_enlarged_handoff.py', '-q']),
        ('AI task brief visible fallback copy guidance', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn118_brief_visible_fallback_copy.py', '-q']),
        ('AI task brief native copy and partial selection state', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn119_brief_selection_state.py', '-q']),
        ('AI task brief exhausted export recovery', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn120_brief_dual_export_failure.py', '-q']),
        ('AI task brief honest unconfirmed text selection', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn121_brief_unconfirmed_selection.py', '-q']),
        ('AI task brief keyboard focus-loss copy guidance', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn122_brief_focus_loss.py', '-q']),
        ('Homepage significant-change freshness', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn47_home_freshness.py', '-q']),
        ('Free Search Console checker synthetic visitor demo', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn48_visibility_demo.py', '-q']),
        ('Current public poker video discovery', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn40_poker_videos.py', '-q']),
        ('NolanPoker channel visitor route', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn41_channel_route.py', '-q']),
        ('Public website-visibility case and source limits', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn42_site_visibility_case.py', '-q']),
        ('Website case migration and preserved reader routes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn51_visibility_article.py', '-q']),
        ('Reciprocal website case reader paths', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn123_website_case_links.py', '-q']),
        ('Technology hub direct case routes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn124_technology_case_routes.py', '-q']),
        ('Primary identity tagline and search previews', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn125_primary_brand_language.py', '-q']),
        ('Practical AI articles explain the canonical method', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn126_article_method_links.py', '-q']),
        ('Standalone AI cases summarize evidence and limits', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn127_evidence_snapshots.py', '-q']),
        ('Standalone AI cases show bounded evidence before long prose', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn128_early_evidence.py', '-q']),
        ('Mobile evidence summaries have native hero shortcuts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn129_mobile_evidence_jumps.py', '-q']),
        ('Missing links recover to public routes without guessing', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn130_404_recovery.py', '-q']),
        ('Explicit topic acronyms find the matching public articles', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn131_find_acronyms.py', '-q']),
        ('Public AI cases link their author to bounded evidence', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn132_case_author_context.py', '-q']),
        ('About evidence arrives on verifiable work with visible target', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn133_about_evidence_arrival.py', '-q']),
        ('Public wine and game interests have honest, private-safe entrypoints', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn134_hobby_identity_bridge.py', '-q']),
        ('About profile menu reaches all six sections on desktop and mobile', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn135_about_hobby_navigation.py', '-q']),
        ('Homepage proof and practical AI native arrivals visibly identify targets', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn136_home_ai_arrivals.py', '-q']),
        ('Homepage AI proof links directly to the source-backed project example', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn137_home_project_evidence.py', '-q']),
        ('Anchored Review Reply Writer sections visibly identify the arrival', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn138_project_fragment_arrivals.py', '-q']),
        ('Mobile project evidence shortcuts remain labeled and tappable', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn143_project_shortcuts.py', '-q']),
        ('Scrollable evidence tables explain touch and keyboard navigation', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn144_table_scroll_guidance.py', '-q']),
        ('Review Reply Writer evidence routes to method and limits', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn145_reply_evidence_paths.py', '-q']),
        ('Technology hub evidence tables explain sideways reading', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn146_technology_hub_table_hints.py', '-q']),
        ('All Technology evidence tables explain sideways reading', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn147_remaining_table_hints.py', '-q']),
        ('Public South Point video links and provenance boundaries', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn148_south_point_video.py', '-q']),
        ('Mobile-first NolanPoker gallery and retained source notes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn149_nolanpoker_gallery.py', '-q']),
        ('Local NolanPoker thumbnails and checked public titles', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn150_nolanpoker_thumbnails.py', '-q']),
        ('NolanPoker first-video choice and accessible card arrivals', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn151_nolanpoker_choices.py', '-q']),
        ('Poker short-stack 3 to 20 BB reader path', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn152_short_stack_route.py', '-q']),
        ('NolanPoker real-hand to short-stack study links', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn153_poker_hand_study.py', '-q']),
        ('Reciprocal study links in both Portland companion pages', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn154_companion_study_routes.py', '-q']),
        ('Real-hand reading links inside 6–10 and 10–20 BB guides', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn155_real_hand_guides.py', '-q']),
        ('Outcome-independent questions in both tournament companions', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn156_hand_review_exercises.py', '-q']),
        ('Responsive hand-review answers and direct lesson links', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn157_hand_review_accessibility.py', '-q']),
        ('Keyboard focus position and browser test contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn158_keyboard_focus.py', '-q']),
        ('In-memory responsive hand-review browser contract', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn159_content_browser.py', '-q']),
        ('Browser root provenance and installed Chromium selection', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn160_browser_provenance.py', '-q']),
        ('Three verified tournament hands in the hand-review method', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn161_hand_review_routes.py', '-q']),
        ('Annotated two-decision A-K review and upgraded private worksheet', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn162_two_decision_review.py', '-q']),
        ('Source-limited 6-4 bubble shove review and ICM uncertainty', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn163_64o_bubble_review.py', '-q']),
        ('Four-handed pocket sevens and separate opening/calling ranges', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn164_sevens_review.py', '-q']),
        ('Cross-review accuracy and Stand Off survivor payout context', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn165_worked_review_consistency.py', '-q']),
        ('Unseen fictional review case and separate objective checking key', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn166_outcome_blind_practice.py', '-q']),
        ('Mobile readable poker practice and separate checking key', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn167_mobile_practice_readers.py', '-q']),
        ('Matched practice step anchors and review return links', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn168_practice_anchor_journeys.py', '-q']),
        ('Two narrated real hand records', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_real_portland_hands.py', '-q']),
        ('Public Poker and combined RSS receipts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_manual_poker_feed.py', '-q']),
        ('Player sitemap and live-target contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_player_sitemap.py', '-q']),
        ('Player Find index contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_player_find.py', '-q']),
        ('Standalone Find section contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_standalone_search_sections.py', '-q']),
        ('Standalone reader arrival contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_standalone_reader_arrivals.py', '-q']),
        ('Public profile and topical search', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_site_find.py', '-q']),
        ('Complete author archive and standalone articles', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_author_archive_standalone.py', '-q']),
        ('Standalone book publication and release coverage', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_book_pages.py', '-q']),
        ('Turn 48 book reader routes, native exercises and narrow-screen keyboard support', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn48_book_reader_journeys.py', '-q']),
        ('PBG-03 poker book first-screen conversion, free preview and exact ASIN safeguards', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg03_poker_book_landing.py', '-q']),
        ('PBG-04 contextual beginner-book links and frozen 11-page coverage', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg04_poker_book_contextual_links.py', '-q']),
        ('PBG-05 read-only Amazon click-path contract audit', ['_scripts/poker_book_click_path_audit.py']),
        ('PBG-05 Amazon href/event provenance and mutation controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg05_book_click_path_audit.py', '-q']),
        ('PBG-06 canonical question and beginner-intent map audit', ['_scripts/poker_beginner_intent_map.py']),
        ('PBG-06 beginner intent owner and free study routing regressions', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg06_beginner_intent_map.py', '-q']),
        ('PBG-07 no-limit guide worked river range EV and reader choices', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg07_no_limit_guide.py', '-q']),
        ('PBG-08 two-case straight board practice and authentic guide hand ratings', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg08_straight_board_hand_rankings.py', '-q']),
        ('PBG-09 button AJs raised-vs-unopened pot math and lesson continuity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg09_button_action_contrast.py', '-q']),
        ('PBG-10 exact 44-river clean-outs verifier with no network', ['downloads/holdem-clean-outs-turn-verify.py', '--json']),
        ('PBG-10 exact clean outs, worksheet and poker math page regressions', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg10_clean_outs_turn.py', '-q']),
        ('Viewer guide four-showdown independent evaluator regressions', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_viewer_guides.py', '-q']),
        ('Turn 49 topic-to-book exercises and reciprocal free-guide paths', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn49_topic_book_paths.py', '-q']),
        ('Turn 50 first-screen practical AI proof and task routes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn50_first_screen_identity.py', '-q']),
        ('Turn 51 practical AI topic ownership and guide-to-calculator distinction', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn51_topic_ownership.py', '-q']),
        ('Turn 52 standalone 10 BB ICM audit and sitemap registration', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn52_10bb_playbook.py', '-q']),
        ('Turn 65 10 BB site Find reader discovery and section routes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn65_tenbb_find.py', '-q']),
        ('Turn 66 playbook contextual reader paths', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn66_tenbb_reader_paths.py', '-q']),
        ('Turn 67 standalone written Playbook status and section navigation', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn67_playbook_standalone.py', '-q']),
        ('Turn 68 practical AI workflow pilot discovery from Home and Start Here', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn68_workflow_pilot_discovery.py', '-q']),
        ('Turn 69 recorded AI source-check crosslinks and evidence limits', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn69_ai_source_case_links.py', '-q']),
        ('Turn 70 dated website visibility follow-up and original 25-turn evidence', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn70_visibility_case_current_status.py', '-q']),
        ('Turn 71 source-linked AI repair and core mobile journey contract', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn71_start_here_release_navigation.py', '-q']),
        ('Turn 72 source-to-live coverage of three reader paths and 10 BB download', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn72_reader_release_coverage.py', '-q']),
        ('Turn 73 selected-route exact-byte receipts and no-false-success controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn73_live_byte_receipts.py', '-q']),
        ('Turn 74 final canonical URL and redirect integrity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn74_final_route_guard.py', '-q']),
        ('Turn 75 first-screen source-backed website release checklist', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn75_early_case_checklist.py', '-q']),
        ('Turn 78 direct beginner-to-short-stack poker learning route', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn78_poker_reader_handoff.py', '-q']),
        ('Turn 79 optional course-finish to 10 BB educational guide', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn79_course_to_tenbb.py', '-q']),
        ('Turn 80 About identity and educational Poker proof boundary', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn80_about_poker_teaching.py', '-q']),
        ('Turn 81 exact ICM worksheet sensitivity and independent payout math', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn81_10bb_worksheet_math.py', '-q']),
        ('Turn 82 bounded live release retry and honest outcome controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn82_publication_retry_window.py', '-q']),
        ('Turn 83 preserve observed mismatch evidence across network retries', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn83_observed_mismatch_retention.py', '-q']),
        ('Turn 84 discover separately published 10 BB teaching without false library counts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn84_standalone_poker_discovery.py', '-q']),
        ('Turn 85 standalone Playbook native Poker Finder search and filters', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn85_poker_finder_manual.py', '-q']),
        ('Turn 86 tournament overview into verified 10 BB written study', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn86_tournament_overview_handoff.py', '-q']),
        ('Turn 87 source-verified Playbook in tournament topic directory', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn87_tournament_topic_companion.py', '-q']),
        ('Turn 88 original AI Works Human Decides public draft review and worksheet', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn88_ai_human_decision_lab.py', '-q']),
        ('Turn 89 exact poker call/bluff sensitivity and publication boundary', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn89_pot_odds_sensitivity.py', '-q']),
        ('Turn 90 static offline pot-odds sensitivity lab release and noindex boundary', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn90_offline_sensitivity_lab.py', '-q']),
        ('Turn 91 exact modeled break-even boundary drill and keyboard presets', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn91_threshold_boundary_drill.py', '-q']),
        ('Turn 92 private copyable fixed-scenario study note and no-data safety', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn92_private_study_record.py', '-q']),
        ('Turn 93 complete print record without clipped form controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn93_full_print_record.py', '-q']),
        ('Turn 94 restore the four original fictional poker lab settings', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn94_restore_lab_baseline.py', '-q']),
        ('Turn 95 fixed poker opponent-frequency denominators and uncertainty', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn95_poker_opponent_frequency.py', '-q']),
        ('Turn 96 stratified 3-bet Simpson reversal and equal-mix evidence boundaries', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn96_position_mix_reversal.py', '-q']),
        ('Turn 97 optimization-safe fixed statistical self-test with false-pass mutations', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn97_optimized_frequency_self_test.py', '-q']),
        ('Turn 98 optimization-safe pot-odds self-test and corrupted-expectation probes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn98_optimized_pot_odds.py', '-q']),
        ('Turn 99 Omaha Hi-Lo optimized pot-conservation and card-ranking safeguards', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn99_omaha_hilo_optimized.py', '-q']),
        ('Turn 100 Stud8 and Razz optimized runtime pot conservation and scoring', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn100_stud8_razz_optimized.py', '-q']),
        ('Turn 101 PLO flush and paired-board optimized blocker validation', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn101_plo_flush_pair_optimized.py', '-q']),
        ('Turn 102 PLO wrap optimization and six-verifier audit regression', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn102_plo_wrap_optimized.py', '-q']),
        ('Turn 103 satellite split-pot outcomes and exact seat equity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn103_satellite_tie_branch.py', '-q']),
        ('Turn 104 exact mystery-bounty inventory and conditional draw arithmetic', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn104_mystery_bounty_inventory.py', '-q']),
        ('Turn 105 three-way main and side pot ICM and optional reading estimates', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn105_multiway_icm_workbook.py', '-q']),
        ('Turn 106 multiway ICM counterfactual fold and same-call outcome checks', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn106_icm_fold_counterfactual.py', '-q']),
        ('Turn 107 discover optional poker study titles without exercise answers', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn107_optional_finder_summaries.py', '-q']),
        ('Turn 108 three-title identity bibliography and metadata agreement', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn108_three_title_identity.py', '-q']),
        ('Turn 109 exact-title catalog and source-bounded third book entity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn109_catalog_identity.py', '-q']),
        ('Turn 110 staged author page and public evidence handoff', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn110_staged_author_page.py', '-q']),
        ('Turn 111 canonical third book migration and discovery', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn111_book_migration.py', '-q']),
        ('Turn 112 fail-closed release preparation and rollback', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn112_prepare_local_release.py', '-q']),
        ('Turn 114 standalone book search/share metadata parity and negative controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn114_book_metadata.py', '-q']),
        ('Turn 137 exact full release unit inventory without duplicate runs', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn137_full_unit_plan.py', '-q']),
        ('Turn 139 committed unit and browser test inventory', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn139_release_test_inventory.py', '-q']),
        ('Turn 140 local browser preflight and execution policy', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn140_browser_gate.py', '-q']),
        ('Turn 136 commit-pinned local release receipts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn136_release_receipt.py', '-q']),
        ('Turn 115 isolated local release candidate rebuild', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn115_rebuild_release_candidate.py', '-q']),
        ('Unqualified deterministic build checkpoint', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_rebuild_build_only.py', '-q']),
        ('Exact generated UTF-8 output bytes and safe paths', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_generated_output_bytes.py', '-q']),
        ('Turn 116 canonical Book entity parity across all author surfaces', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn116_book_entity_parity.py', '-q']),
        ('Turn 117 all six book links and untracked third author-page boundary', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn117_untracked_book_link.py', '-q']),
        ('Turn 118 offline live author-crawl failure controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn118_live_author_crawl.py', '-q']),
        ('Turn 120 cross-inventory book discovery metadata and sitemap dates', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn120_book_discovery_audit.py', '-q']),
        ('Exact reviewed book source and generated output bytes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_book_source_bytes.py', '-q']),
        ('AI collection required when advertised and standalone builder integration', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn39_ai_collection_release.py', '-q']),
        ('Native book navigation and preflight link integrity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn40_native_book_links.py', '-q']),
        ('Fresh single-pass book inventory and atomic sitemap projection', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn41_registry_pass.py', '-q']),
        ('AFRI-001 public reference arithmetic and per-product count integrity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn44_afri_observation_integrity.py', '-q']),
        ('AFRI-001 authored/generated public tables and downloadable reference parity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn47_afri_public_table_parity.py', '-q']),
        ('Canonical book WebPage and publisher identity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_book_webpage_identity.py', '-q']),
        ('Turn 124 shared book catalog breadcrumb hierarchy', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn124_book_breadcrumbs.py', '-q']),
        ('Turn 49 catalog choice-to-practice handoff and Home overview deduplication', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn49_book_catalog_handoff.py', '-q']),
        ('Turn 47: unknown-versus-verified book edition provenance and ISBN/ASIN safety', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn47_book_edition_evidence.py', '-q']),
        ('Focused release groups require real test passes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_focused_unit_groups.py', '-q']),
        ('Historical release results count real passes', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_historical_result_contract.py', '-q']),
        ('Minimal search audit fixtures and mandatory Playbook registration', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_search_audit_fixture.py', '-q']),
        ('Canonical sitemap document structure', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_sitemap_contract.py', '-q']),
        ('Reviewed canonical release membership', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_current_release_inventory.py', '-q']),
        ('Generated search metadata and crawler directive conflicts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_search_metadata_contract.py', '-q']),
        ('Strict JSON-LD object integrity and ambiguous-identity controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn37_jsonld_integrity.py', '-q']),
        ('HTML-aware JSON-LD script discovery and hidden duplicate controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn38_schema_script_discovery.py', '-q']),
        ('SEO, metadata and snapshot parity', ['_scripts/check_search.py', '--verify-snapshot', '_reports/search-audit.json']),
        ('SEO snapshot drift negative controls', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_search_audit_snapshot.py', '-q']),
        ('Private GSC/Bing/Umami scorecard evidence and zero/null safety', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_visibility_private_scorecard.py', '-q']),
        ('PBG-02 book click scorecard and privacy/ASIN boundaries', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_pbg02_poker_book_growth_scorecard.py', '-q']),
        ('Turn 41 evidence-prioritized canonical routes and beginner prerequisites', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn41_evidence_opportunities.py', '-q']),
        ('Turn 42 source-backed website repair proof path', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn42_repair_proof_path.py', '-q']),
        ('Turn 43 published content receipt and video approval limits', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn43_published_content_receipt.py', '-q']),
        ('Turn 53 real published companion revision and open audiovisual QA', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn53_poker_published_revision.py', '-q']),
        ('Turn 54 featured NolanPoker public video-title and companion link agreement', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn54_nolanpoker_listing_accuracy.py', '-q']),
        ('Turn 55 featured video to source-limited question and fictional practice', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn55_video_to_practice.py', '-q']),
        ('Turn 56 official TDA 2026 short all-in reopen scope and player history', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn56_tda_reopening.py', '-q']),
        ('Turn 57 independent three-player ICM and payout sensitivity', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn57_icm_prize_audit.py', '-q']),
        ('Turn 58 cutoff shove versus big blind call price and omitted actions', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn58_shove_branch.py', '-q']),
        ('Turn 59 personal cash versus fictional payout ladder and quiz', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn59_payout_consistency.py', '-q']),
        ('Turn 60 complete card-filtered Bayes range update, exact source and blocker checks', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn60_bayes_update.py', '-q']),
        ('Book discovery release priority and sharing assets', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_book_release_priority.py', '-q']),
        ('Live diagnostic result classification and priority scope', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn38_live_evidence.py', '-q']),
        ('Investment center exact-byte and crawl receipt coverage', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_ai_investment_release_receipts.py', '-q']),
        ('Turn 62 10 BB HTML5 publication coverage and fail-closed guards', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn62_html5_tenbb.py', '-q']),
        ('Turn 63 public noindex HTML download safety', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_turn63_public_html_downloads.py', '-q']),
        ('AI investment tool source and output contracts', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_ai_investment_tools.py', '-q']),
        ('AI Investment Decision Center public integration', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_ai_investment_public_integration.py', '-q']),
        ('HTML5 parsing including standalone pages', ['_tests/check_html5.py']),
    ]
    tasks.append(('Poker evidence regressions', ['-m', 'unittest', 'discover', '-s', '_tests', '-p', 'test_visibility_poker_player*.py', '-q']))
    if args.full:
        from release_unit_plan import full_unit_plan
        from release_test_inventory import verify_tracked_units
        try:
            retained, inventory, groups, covered = full_unit_plan(tasks, ROOT / '_tests')
            verify_tracked_units(ROOT, inventory)
        except (OSError, ValueError) as exc:
            print('BLOCKED: ' + str(exc), file=sys.stderr)
            return 2
        print(f'Full unit coverage: {len(inventory)} modules include {covered} focused '
              f'modules from {groups} registered groups. Run each module once.', flush=True)
        with TemporaryDirectory(prefix='local-release-inventory-') as directory:
            pin = Path(directory) / 'inventory.json'
            pin.write_text(json.dumps(inventory), encoding='utf-8')
            retained.append(('Full historical unit suite (bounded)', [
                '_scripts/check_historical_batches.py', '--all', '--timeout-seconds', '90',
                '--expected-inventory', str(pin)]))
            return run_tasks(retained, browser=args.browser)
    return run_tasks(tasks, browser=args.browser)


def run_tasks(tasks, *, browser: bool) -> int:
    tasks = list(tasks)
    if browser:
        from release_test_inventory import browser_inventory
        from release_browser_gate import preflight, run_browser
        try:
            suites = browser_inventory(ROOT)
        except (OSError, ValueError) as exc:
            print('BLOCKED: ' + str(exc), file=sys.stderr, flush=True)
            return 2
        print(f'Local browser coverage: {len(suites)} scripts, including all committed suites.', flush=True)
        if not preflight(ROOT):
            print('BLOCKED: local browser capability check failed before release tasks', file=sys.stderr, flush=True)
            return 2
    results = [(label, check(label, command)) for label, command in tasks]
    if browser:
        for name in suites:
            label = f'Local browser: {Path(name).stem}'
            print(f'\n=== {label} ===', flush=True)
            results.append((label, run_browser(ROOT, str(Path('_tests') / name))))
        try:
            if browser_inventory(ROOT) != suites:
                raise ValueError('Browser test inventory changed during release validation')
        except (OSError, ValueError) as exc:
            print('BLOCKED: ' + str(exc), file=sys.stderr, flush=True)
            return 2
    count = sum(passed for _, passed in results)
    print(f'\nLocal release checks: {count}/{len(results)} passed. No GitHub Actions were invoked.')
    failures = [label for label, passed in results if not passed]
    if failures:
        print('Failed release groups: ' + ', '.join(failures))
    return 0 if not failures else 1


if __name__ == '__main__':
    raise SystemExit(main())

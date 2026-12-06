"""Read-only parity gate for the generated expanded Poker Foundations course."""
import argparse
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import unquote, urljoin, urlsplit
import poker_foundations_legacy_nav as legacy_nav

ROOT = Path(__file__).resolve().parents[1]
HOME = '/poker/free-poker-learning-path/'
ORIGIN = 'https://nolankido.com'
EXPECTED_TOTALS = {'lessons':30,'questions':300,'recallGuides':30,'tools':12}
TOOLS = ('pf-hand-rankings', 'pf-best-five', 'pf-guided-table', 'pf-position-trainer',
         'pf-betting-simulator', 'pf-starting-hand-explorer', 'pf-board-texture-trainer',
         'pf-pot-odds-trainer', 'pf-equity-visualizer', 'pf-side-pot-simulator',
         'pf-range-explorer', 'pf-tournament-simulator')


class Markup(HTMLParser):
    # Closed native details remain usable; only explicit unavailable contexts
    # are tracked. This is a source check, not a browser visibility engine.
    VOID = {'area','base','br','col','embed','hr','img','input','link','meta',
            'param','source','track','wbr'}

    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.ids = Counter()
        self.h2_ids = Counter()
        self.unavailable_ids = Counter()
        self.disclosure_ids = Counter()
        self.first_pass_sections = 0
        self.first_pass_titles = 0
        self.unavailable_recalls = 0
        self.unavailable_assets = []
        self.invalid_course_assets = []
        self.stack = []
        self.lessons = []
        self.questions = []
        self.recalls = 0
        self.assets = []
        self.links = []
        self.practice_repairs = []
        self.syllabus_lists = 0
        self.unavailable_syllabuses = 0
        self.syllabus_links = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        in_head = bool(self.stack and self.stack[-1][0] == 'head')
        unavailable = (bool(self.stack and self.stack[-1][1])
                       or tag in {'template', 'noscript'}
                       or 'hidden' in a or 'inert' in a
                       or (a.get('aria-hidden') or '').strip().lower() == 'true')
        classes = set(a.get('class', '').split())
        in_disclosure = tag == 'details' or bool(self.stack and self.stack[-1][2])
        first_pass = tag == 'section' and 'course-first-pass' in classes
        in_first_pass = first_pass or bool(self.stack and self.stack[-1][3])
        syllabus = tag == 'ol' and 'poker-foundations-syllabus' in classes
        in_syllabus = syllabus or bool(self.stack and self.stack[-1][4])
        if syllabus:
            self.syllabus_lists += 1
            if unavailable or in_disclosure:
                self.unavailable_syllabuses += 1
        if first_pass:
            self.first_pass_sections += 1
        if tag not in self.VOID:
            self.stack.append((tag, unavailable, in_disclosure, in_first_pass, in_syllabus))
        ident = a.get('id')
        if ident:
            self.ids[ident] += 1
            if tag == 'h2':
                self.h2_ids[ident] += 1
            if unavailable:
                self.unavailable_ids[ident] += 1
            if in_disclosure:
                self.disclosure_ids[ident] += 1
            if tag == 'h2' and ident == 'course-first-pass-title' and in_first_pass:
                self.first_pass_titles += 1
        if 'data-lesson-id' in a:
            self.lessons.append((a['data-lesson-id'], ident))
        if 'pf-attempt' in classes:
            self.questions.append(ident)
        if 'pf-recall-check' in classes:
            self.recalls += 1
            if unavailable:
                self.unavailable_recalls += 1
        if tag == 'a' and a.get('href'):
            self.links.append(a['href'])
        if tag == 'a' and in_syllabus:
            self.syllabus_links.append(a.get('href') if not (unavailable or in_disclosure) else None)
        if tag == 'a' and 'data-drill-repair' in a:
            self.practice_repairs.append(a.get('href'))
        # The eight reviewed head renderers emit exactly these attributes.
        # Inspect the raw attribute list too: HTMLParser's dict conversion can
        # mask duplicates, while browsers use the first duplicate attribute.
        if tag in {'script', 'link'}:
            key = 'src' if tag == 'script' else 'href'
            refs = [value for name, value in attrs if name == key and value
                    and urlsplit(value).path.startswith('/assets/poker-foundations-')]
            if refs:
                allowed = {'src', 'defer'} if tag == 'script' else {'href', 'rel'}
                if (not in_head or len(attrs) != 2 or set(a) != allowed
                        or (tag == 'link' and a.get('rel') != 'stylesheet')):
                    self.invalid_course_assets.extend(refs)
        asset = None
        if tag == 'script' and a.get('src'):
            asset = ('script', a['src'], 'defer' in a)
        if tag == 'link' and a.get('rel') == 'stylesheet' and a.get('href'):
            asset = ('style', a['href'], False)
        if asset is not None:
            self.assets.append(asset)
            if unavailable:
                self.unavailable_assets.append(asset)

    def handle_endtag(self, tag):
        for i in range(len(self.stack)-1, -1, -1):
            if self.stack[i][0] == tag:
                del self.stack[i:]
                break


def course_assets(root, names):
    result = []
    for name in names:
        path = 'assets/poker-foundations-' + name
        for extension, kind in (('.css', 'style'), ('.js', 'script')):
            asset = path + extension
            version = sha256((root / asset).read_bytes()).hexdigest()[:12]
            result.append((kind, '/' + asset + '?v=' + version, kind == 'script'))
    return result


def inspect_page(html, fragments, assets, required_ids=(), *, observed=None):
    """Compare complete generated fragments and parsed roster, not mere markers."""
    observed = Markup(html) if observed is None else observed
    expected = Markup('\n'.join(fragments.values()))
    issues = []
    for label, fragment in fragments.items():
        if not fragment or html.count(fragment) != 1:
            issues.append('missing, stale or repeated fragment: ' + label)
    if 'original homepage syllabus' in fragments:
        if (observed.syllabus_lists != 1 or observed.unavailable_syllabuses
                or observed.syllabus_links != [route+legacy_nav.FIRST for route in legacy_nav.ROUTES]):
            issues.append('original homepage syllabus availability or destination mismatch')
    if 'page paths' in fragments:
        # Match the actual page-batch insertion contract, not just membership.
        # The chooser and every expanded lesson are contiguous before the
        # original section. Only question-level disclosures may enclose targets.
        assembled = '\n'.join(fragments.values()) + '\n<section class="course-first-pass"'
        if html.count(assembled) != 1:
            issues.append('shared lesson batch placement mismatch')
        if observed.first_pass_sections != 1 or observed.first_pass_titles != 1:
            issues.append('original short-lesson heading/section mismatch')
        primary = {'pf-page-paths', 'pf-page-paths-title', 'course-first-pass-title'}
        primary.update(ident for _, ident in expected.lessons if ident)
        primary.update(required_ids)
        for ident in sorted(required_ids):
            if observed.h2_ids[ident] != 1:
                issues.append('required original article target is not a unique h2: ' + ident)
        for ident in sorted(primary):
            if observed.disclosure_ids[ident]:
                issues.append('primary learning target inside disclosure: ' + ident)
    for ident in sorted(set(expected.ids) | set(required_ids)):
        if observed.ids[ident] != 1:
            issues.append('missing or duplicate target: ' + ident)
        if observed.unavailable_ids[ident] != expected.unavailable_ids[ident]:
            issues.append('target unavailable in unexpected context: ' + ident)
    expected_pf_ids = {k:v for k,v in expected.ids.items() if k.startswith('pf-')}
    observed_pf_ids = {k:v for k,v in observed.ids.items() if k.startswith('pf-')}
    if observed_pf_ids != expected_pf_ids:
        issues.append('expanded ID inventory mismatch')
    if observed.lessons != expected.lessons:
        issues.append('expanded lesson roster/order mismatch')
    if observed.questions != expected.questions:
        issues.append('question roster/order mismatch')
    if observed.recalls != expected.recalls:
        issues.append('recall disclosure inventory mismatch')
    if observed.unavailable_recalls != expected.unavailable_recalls:
        issues.append('recall disclosure unavailable in unexpected context')
    actual = [a for a in observed.assets
              if urlsplit(a[1]).path.startswith('/assets/poker-foundations-')]
    if Counter(actual) != Counter(assets):
        issues.append('expanded asset inventory, version or defer mismatch')
    for href in sorted(set(observed.invalid_course_assets)):
        issues.append('expanded asset declaration must use reviewed head attributes: ' + href)
    if any(urlsplit(a[1]).path.startswith('/assets/poker-foundations-')
           for a in observed.unavailable_assets):
        issues.append('expanded asset declared in unavailable context')
    return {'status':'fail' if issues else 'pass', 'lessons':len(observed.lessons),
            'questions':len(observed.questions), 'recallGuides':observed.recalls,
            'tools':sum(observed.ids[ident]==1 for ident in TOOLS),
            'courseAssets':len(actual), 'issues':issues}


def add_practice_repair_targets(plan, fragment, routes):
    """Require the exact repair headings from the expected original practice markup."""
    links = Markup(fragment).practice_repairs
    if len(links) != 18:
        raise ValueError('Unexpected original practice repair inventory')
    by_route = {route: [] for route in routes}
    for href in links:
        if not isinstance(href, str):
            raise ValueError('Missing original practice repair href')
        route, sep, anchor = href.partition('#')
        if (not sep or route not in by_route or not anchor
                or any(ch not in 'abcdefghijklmnopqrstuvwxyz-' for ch in anchor)
                or route not in plan):
            raise ValueError('Invalid original practice repair destination: ' + href)
        if anchor not in by_route[route]:
            by_route[route].append(anchor)
    for route, anchors in by_route.items():
        if anchors:
            fragments, assets, required = plan[route]
            plan[route] = (fragments, assets, tuple(dict.fromkeys((*required, *anchors))))


def page_plan(root):
    """Render expected fragments with the same validated, current source inputs."""
    import poker_foundations_v2 as pf
    import poker_foundations_progress as progress
    import poker_foundations_overview as overview
    import poker_beginner_path as path
    import poker_course

    catalog, bank = pf.load(root)
    config = progress.configuration(root, catalog=catalog)
    lessons = catalog['lessons']
    if (len(lessons) != 30 or sum(len(l['questions']) for l in bank['lessons']) != 300
            or any(l['status']!='pilot' for l in lessons)):
        raise ValueError('Expected the complete 30-lesson, 300-question draft')
    cards = poker_course.cards
    plan = {}
    home_fragments = {'dashboard':progress.dashboard(config),
                      'course overview':overview.render(catalog, bank),
                      'hand trainers':path.hand_trainers.render(root,cards),
                      'position trainer':path.position_trainer.render(root),
                      'betting tools':path.betting_tools.render(root,cards),
                      'guided replays':path.guided_replays.render(root,cards),
                      'context tools':path.context_tools.render(root,cards),
                      'equity tools':path.equity_tools.render(root,cards),
                      'range explorer':path.range_explorer.render(root),
                      'original card basics':legacy_nav.pin_card_basics(path.poker_hand_lab.render(root), legacy_nav.ROUTES)}
    plan[HOME] = (home_fragments, course_assets(root, ('progress','hand-trainers',
        'position-trainer','betting-tools','guided-replays','context-tools','equity-tools','range-explorer')),
        ('pf-dashboard', *TOOLS, 'beginner-practice','card-basics','first-hand-practice','betting-rehearsal','practice-tools',
         'beginner-next-step','beginner-next-step-heading','return-practice','return-practice-title'))
    by_id = {l['id']:l for l in bank['lessons']}
    for route in sorted(pf.LEGACY):
        selected = [l for l in lessons if l['canonicalPath']==route]
        if not selected:
            raise ValueError('Missing expanded lesson route: '+route)
        fragments = {'page paths':pf.page_batch.route_index(catalog, selected)}
        fragments.update({l['id']:pf.render(catalog,by_id[l['id']],cards,lambda lesson:progress.panel(config,lesson))
                          for l in selected})
        plan[route] = (fragments,course_assets(root,('progress',)),('course-first-pass-title','lesson-reference'))
    # Original Study Desk and checkpoint must not acquire expanded panels/assets.
    plan['/poker/study/'] = ({},[],('course-progress',))
    plan['/poker/beginner-checkpoint/'] = ({},[],('course-hand', *('situation-'+n for n in
        ('one','two','three','four','five','six'))))
    # Keep the original practice examples and exact repair handoffs separate.
    practice = legacy_nav.practice_fragment(root)
    plan['/poker/beginner-practice/'] = ({'original practice':practice},[],
                                        ('practice-room-title',))
    add_practice_repair_targets(plan, practice, legacy_nav.ROUTES)
    plan['/poker/'] = ({'original homepage syllabus':legacy_nav.syllabus_fragment(root)},[],
                      ('foundations-title',))
    return plan


def course_link_issues(documents, plan):
    """Check expanded anchors and links to required legacy targets in the same snapshot.

    Scope is the eleven course routes, not the whole-site link or browser audit.
    Closed details are valid targets; explicitly unavailable targets are not.
    """
    problems = {route: [] for route in plan}
    checked = 0
    for route, markup in documents.items():
        # Preserve the number of link occurrences, but report a bad destination once.
        bad = set()
        for href in markup.links:
            target = urlsplit(urljoin(ORIGIN + route, href))
            if (target.scheme, target.netloc) != ('https', 'nolankido.com'):
                continue
            anchor = unquote(target.fragment)
            path = target.path
            legacy_target = path in plan and anchor in plan[path][2]
            if not anchor or not (anchor.startswith(('pf-', 'pfht-')) or legacy_target):
                continue
            checked += 1
            destination = documents.get(path)
            if (destination is None or destination.ids[anchor] != 1
                    or destination.unavailable_ids[anchor]):
                bad.add(path + '#' + anchor)
        problems[route] = ['unresolved or unavailable course link: ' + href for href in sorted(bad)]
    return checked, problems


def audit(root, *, outputs=None):
    """Inspect committed/generated files, or one complete build output map.

    Preview intentionally has no fallback to the old disk HTML, even for a
    missing route. A preview pass never establishes on-disk parity.
    """
    root = Path(root)
    plan = page_plan(root)
    pages, documents = {}, {}
    for route,(fragments,assets,anchors) in plan.items():
        relative = Path(route.strip('/')) / 'index.html'
        try:
            if outputs is None:
                html = (root / relative).read_text(encoding='utf-8')
            else:
                html = outputs[relative]
                if not isinstance(html, str):
                    raise TypeError('expected generated HTML text')
        except (OSError,UnicodeError,KeyError,TypeError) as exc:
            kind = 'generated HTML' if outputs is None else 'build preview HTML'
            pages[route] = {'status':'fail','issues':['cannot read '+kind+': '+str(exc)],
                            'lessons':0,'questions':0,'recallGuides':0,'tools':0,'courseAssets':0}
            continue
        observed = documents[route] = Markup(html)
        pages[route] = inspect_page(html,fragments,assets,anchors,observed=observed)
        navigation = legacy_nav.issues(html, route, legacy_nav.ROUTES)
        if navigation:
            pages[route]['issues'].extend(navigation)
            pages[route]['status'] = 'fail'
    checked, problems = course_link_issues(documents, plan)
    for route, issues in problems.items():
        if issues:
            pages[route]['issues'].extend(issues)
            pages[route]['status'] = 'fail'
    totals = {k:sum(p[k] for p in pages.values()) for k in EXPECTED_TOTALS}
    passed = (all(p['status']=='pass' for p in pages.values()) and totals==EXPECTED_TOTALS)
    return {'status':'pass' if passed else 'fail',
            'scope':'generated draft course parity only' if outputs is None else 'in-memory site build preview only',
            'input':'disk' if outputs is None else 'build-preview',
            'courseLinksChecked':checked, 'totals':totals, 'pages':pages,
            'publicationApproved':False}


def preview(root):
    """Use the final site builder output, including its post-processing, without writing it."""
    import build
    if Path(root).resolve() != build.ROOT.resolve():
        raise ValueError('Build preview requires the matching repository root')
    return audit(root, outputs=build.build_outputs())


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', action='store_true',
                        help='Audit the in-memory final site build; do not write generated pages')
    args = parser.parse_args(argv)
    try:
        report = preview(ROOT) if args.preview else audit(ROOT)
    except (ValueError,OSError,TypeError,KeyError,ImportError) as exc:
        print('Poker Foundations parity blocked: '+str(exc),file=sys.stderr)
        return 2
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return 0 if report['status']=='pass' else 1


if __name__=='__main__':
    raise SystemExit(main())

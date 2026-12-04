"""Read-only parity gate for the generated expanded Poker Foundations course."""
from collections import Counter
from hashlib import sha256
from html.parser import HTMLParser
import json
from pathlib import Path
import sys
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[1]
HOME = '/poker/free-poker-learning-path/'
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
        self.unavailable_ids = Counter()
        self.unavailable_recalls = 0
        self.unavailable_assets = []
        self.stack = []
        self.lessons = []
        self.questions = []
        self.recalls = 0
        self.assets = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        unavailable = (bool(self.stack and self.stack[-1][1])
                       or tag in {'template', 'noscript'}
                       or 'hidden' in a or 'inert' in a
                       or (a.get('aria-hidden') or '').strip().lower() == 'true')
        if tag not in self.VOID:
            self.stack.append((tag, unavailable))
        ident = a.get('id')
        if ident:
            self.ids[ident] += 1
            if unavailable:
                self.unavailable_ids[ident] += 1
        classes = set(a.get('class', '').split())
        if 'data-lesson-id' in a:
            self.lessons.append((a['data-lesson-id'], ident))
        if 'pf-attempt' in classes:
            self.questions.append(ident)
        if 'pf-recall-check' in classes:
            self.recalls += 1
            if unavailable:
                self.unavailable_recalls += 1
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


def inspect_page(html, fragments, assets, required_ids=()):
    """Compare complete generated fragments and parsed roster, not mere markers."""
    observed = Markup(html)
    expected = Markup('\n'.join(fragments.values()))
    issues = []
    for label, fragment in fragments.items():
        if not fragment or html.count(fragment) != 1:
            issues.append('missing, stale or repeated fragment: ' + label)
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
    if any(urlsplit(a[1]).path.startswith('/assets/poker-foundations-')
           for a in observed.unavailable_assets):
        issues.append('expanded asset declared in unavailable context')
    return {'status':'fail' if issues else 'pass', 'lessons':len(observed.lessons),
            'questions':len(observed.questions), 'recallGuides':observed.recalls,
            'tools':sum(observed.ids[ident]==1 for ident in TOOLS),
            'courseAssets':len(actual), 'issues':issues}


def page_plan(root):
    """Render expected fragments with the same validated, current source inputs."""
    import poker_foundations_v2 as pf
    import poker_foundations_progress as progress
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
                      'hand trainers':path.hand_trainers.render(root,cards),
                      'position trainer':path.position_trainer.render(root),
                      'betting tools':path.betting_tools.render(root,cards),
                      'guided replays':path.guided_replays.render(root,cards),
                      'context tools':path.context_tools.render(root,cards),
                      'equity tools':path.equity_tools.render(root,cards),
                      'range explorer':path.range_explorer.render(root)}
    plan[HOME] = (home_fragments, course_assets(root, ('progress','hand-trainers',
        'position-trainer','betting-tools','guided-replays','context-tools','equity-tools','range-explorer')),
        ('pf-dashboard', *TOOLS, 'beginner-practice','card-basics','first-hand-practice','betting-rehearsal','practice-tools'))
    by_id = {l['id']:l for l in bank['lessons']}
    for route in sorted(pf.LEGACY):
        fragments = {l['id']:pf.render(catalog,by_id[l['id']],cards,lambda lesson:progress.panel(config,lesson))
                     for l in lessons if l['canonicalPath']==route}
        if not fragments:
            raise ValueError('Missing expanded lesson route: '+route)
        plan[route] = (fragments,course_assets(root,('progress',)),('course-first-pass-title',))
    # Original Study Desk and checkpoint must not acquire expanded panels/assets.
    plan['/poker/study/'] = ({},[],('course-progress',))
    plan['/poker/beginner-checkpoint/'] = ({},[],('course-hand', *('situation-'+n for n in
        ('one','two','three','four','five','six'))))
    return plan


def audit(root):
    pages = {}
    for route,(fragments,assets,anchors) in page_plan(root).items():
        filename = root / route.strip('/') / 'index.html'
        try:
            html = filename.read_text(encoding='utf-8')
        except (OSError,UnicodeError) as exc:
            pages[route] = {'status':'fail','issues':['cannot read generated HTML: '+str(exc)],
                            'lessons':0,'questions':0,'recallGuides':0,'tools':0,'courseAssets':0}
            continue
        pages[route] = inspect_page(html,fragments,assets,anchors)
    totals = {k:sum(p[k] for p in pages.values()) for k in ('lessons','questions','recallGuides','tools')}
    passed = (all(p['status']=='pass' for p in pages.values()) and
              totals=={'lessons':30,'questions':300,'recallGuides':30,'tools':12})
    return {'status':'pass' if passed else 'fail','scope':'generated draft course parity only',
            'totals':totals,'pages':pages,'publicationApproved':False}


def main():
    try:
        report = audit(ROOT)
    except (ValueError,OSError,TypeError,KeyError) as exc:
        print('Poker Foundations parity blocked: '+str(exc),file=sys.stderr)
        return 2
    print(json.dumps(report,indent=2,ensure_ascii=False))
    return 0 if report['status']=='pass' else 1


if __name__=='__main__':
    raise SystemExit(main())

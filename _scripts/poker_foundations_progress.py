"""One local-only progress adapter for the expanded pilot dashboard and lesson panels."""
from hashlib import sha256
from html import escape
import json
from pathlib import Path
import poker_foundations_v2 as pf

SCRIPT = 'assets/poker-foundations-progress.js'
CSS = 'assets/poker-foundations-progress.css'
DASH = pf.HOME + '#pf-dashboard'
MARKER = '<section id="beginner-practice" aria-labelledby="beginner-practice-heading">'


def configuration(root, *, catalog=None):
    # Reuse the actual legacy config, including its exact material fingerprint.
    # The old browser record is never copied into the new lesson marks.
    import poker_progress
    if catalog is None:
        catalog, _ = pf.load(root)
    legacy = poker_progress.config(root)
    return {'modules': catalog['modules'],
            'lessons': [{'id': l['id'], 'moduleId': l['moduleId'], 'title': l['title'],
                         'contentVersion': l['contentVersion'],
                         'href': l['canonicalPath'] + '#' + l['anchor'] if l['status'] == 'pilot' else None}
                        for l in catalog['lessons']],
            'legacy': {'revision': legacy['revision'],
                       'lessons': [{'id': l['id'], 'title': l['title']} for l in legacy['lessons']],
                       'destinations': legacy['destinations']}}


def config_attr(config):
    return ' data-pf-root data-pf-config="' + escape(json.dumps(config, ensure_ascii=True, separators=(',', ':')), quote=True) + '"'


def controls():
    return ('<div class="pf-mark-controls" data-pf-enhanced hidden>'
            '<p><label><input type="checkbox" data-pf-remember> Remember expanded marks on this device</label></p>'
            '<p class="small-copy">Off by default. An existing saved copy is restored automatically. Only lesson IDs, self-reported marks and content versions are stored. No answers, names, scores or browsing history. Without remembering, marks are lost when this page is closed or left.</p>'
            '<div class="pf-actions"><button type="button" data-pf-action="reload">Reload saved marks (replace page marks)</button>'
            '<button type="button" data-pf-action="ask-reset">Reset expanded progress</button></div>'
            '<div data-pf-confirm hidden><p>Clear all expanded marks on this device and in this page? Original Study Desk marks and other site data stay intact.</p>'
            '<div class="pf-actions"><button type="button" data-pf-action="cancel-reset">Cancel</button><button type="button" data-pf-action="reset">Clear expanded marks</button></div></div>'
            '<p role="status" aria-live="polite" data-pf-status></p></div>')


def panel(config, lesson):
    return ('<section class="pf-progress pf-lesson-progress"' + config_attr(config) + ' data-pf-lesson="' + lesson['id'] + '">'
            '<h3 id="' + lesson['anchor'] + '-progress" tabindex="-1">Keep your place</h3>'
            '<p>Mark this draft lesson deliberately after studying. A completion mark is your own note, not proof of skill. '
            + pf.link(DASH, 'Open your expanded learning dashboard') + '. The original six-stage Study Desk is separate.</p>'
            '<p data-pf-fallback>Progress controls need JavaScript. You can still learn, use every answer disclosure and keep a paper note.</p>'
            '<div data-pf-enhanced hidden><p>Lesson mark: <strong data-pf-mark="' + lesson['id'] + '">Not started</strong></p>'
            '<div class="pf-actions"><button type="button" data-pf-action="started">Mark in progress</button>'
            '<button type="button" data-pf-action="complete">Mark complete</button>'
            '<button type="button" data-pf-action="revisit">Mark for review</button></div></div>' + controls() + '</section>')


def dashboard(config):
    available = [l for l in config['lessons'] if l['href']]
    first = available[0] if available else None
    resume = (pf.link(first['href'], 'Start ' + first['id'] + ': ' + first['title'], 'button') if first else
              pf.link(pf.HOME + '#beginner-practice', 'Continue the original course', 'button'))
    resume = resume.replace('<a ', '<a data-pf-resume ', 1)
    rows = []
    for m in config['modules']:
        lessons = [l for l in available if l['moduleId'] == m['id']]
        summary = f'{len(lessons)} available draft pilot lesson(s)' if lessons else 'Planned, no pilot available'
        links = ''.join('<li>' + pf.link(l['href'], l['id'] + ': ' + l['title']) + ' <span data-pf-enhanced hidden> / <span data-pf-mark="' + l['id'] + '">Not started</span></span></li>' for l in lessons)
        rows.append('<li><strong>' + escape(m['title']) + '</strong><p data-pf-module="' + m['id'] + '">' + summary + '</p>' + ('<ul>' + links + '</ul>' if links else '') + '</li>')
    return ('<section class="viewer-example pf-progress" id="pf-dashboard" aria-labelledby="pf-dashboard-title"' + config_attr(config) + '>'
            '<h2 id="pf-dashboard-title">Your expanded learning dashboard</h2>'
            f'<p>{len(available)} draft pilot lesson(s) available; {len(config["lessons"])-len(available)} planned. The six original lessons are available separately. Start with the pilot or continue the original path.</p>'
            '<p>' + resume + ' ' + pf.link(pf.HOME + '#beginner-practice', 'Original six-lesson map') + '</p>'
            '<p data-pf-fallback>Without JavaScript, the links below work normally. Keep your own paper progress notes.</p>'
            '<p data-pf-enhanced hidden data-pf-summary></p><ol class="pf-module-list">' + ''.join(rows) + '</ol>' + controls() +
            '<p>Already have six-stage marks? ' + pf.link(pf.DESK, 'Open the original Study Desk') + ' to review, export or restore compatible notes. Notes from another course version are not migrated. Keep any exported copy. Original marks do not count as completion of the expanded lessons.</p>'
            '<div data-pf-enhanced hidden><button type="button" data-pf-action="legacy">Review saved six-stage marks</button><p data-pf-legacy role="status"></p>'
            '<p><a data-pf-legacy-next hidden></a></p></div></section>')


def decorate_lesson(page, body, root, card_renderer):
    # Use the same validated catalog for every panel on this page. No persistent cache.
    # The factory is invoked only when the page has selected pilot lessons.
    def factory(catalog):
        config = configuration(root, catalog=catalog)
        return lambda lesson: panel(config, lesson)
    return pf.decorate(page, body, root, card_renderer, progress_factory=factory)


def head(page, root):
    if page['path'] != pf.HOME and page['path'] not in pf.LEGACY:
        return ''
    if page['path'] != pf.HOME:
        catalog, _ = pf.load(root)
        if not any(l['status'] == 'pilot' and l['canonicalPath'] == page['path'] for l in catalog['lessons']):
            return ''
    root = Path(root)
    js = sha256((root / SCRIPT).read_bytes()).hexdigest()[:12]
    css = sha256((root / CSS).read_bytes()).hexdigest()[:12]
    return f'\n  <link rel="stylesheet" href="/{CSS}?v={css}">\n  <script defer src="/{SCRIPT}?v={js}"></script>'

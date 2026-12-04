"""Turn 04 navigation reference. Review artifact, not connected to production.
Pure server-side HTML renderer. No external dependencies or network requests.
"""
from html import escape
from urllib.parse import urlsplit
from xml.etree import ElementTree as ET
from pathlib import Path
import argparse

ORIGIN = 'https://nolankido.com'
ACCOUNTING = '/about/accounting-research/'
RESEARCH = '/technology/ai-research/'
CANDIDATE = 'https://github.com/nolankido/nolankido.github.io/blob/195c2a44f444bed90461bf6256fb552455e2d62c/technology/ai-research/index.html'
PRIMARY = (('Research', ACCOUNTING), ('Practical AI', '/technology/'), ('Books', '/books/'), ('Poker', '/poker/'), ('Living Well', '/living-well/'), ('About', '/about/'))
UTILITY = (('Search', '/find/'), ('Writing', '/notes/'), ('Start here', '/start-here/'), ('Contact', '/contact/'))
FOOTER = (('Practical AI', '/technology/'), ('Books', '/books/'), ('Living Well', '/living-well/'), ('Poker', '/poker/'), ('Creative Work', '/creative/'), ('Writing', '/notes/'), ('Resources', '/resources/'), ('About', '/about/'), ('Contact', '/contact/'), ('Privacy', '/privacy/'), ('Follow writing', '/follow/'))

def routes(sitemap):
    result = set()
    for item in ET.parse(sitemap).getroot().findall('{http://www.sitemaps.org/schemas/sitemap/0.9}url'):
        loc = item.findtext('{http://www.sitemaps.org/schemas/sitemap/0.9}loc')
        u = urlsplit(loc or '')
        if (u.scheme, u.netloc) != ('https', 'nolankido.com') or u.query or u.fragment or not u.path.startswith('/') or u.path in result:
            raise ValueError('Invalid or duplicate sitemap route')
        result.add(u.path)
    if not result:
        raise ValueError('Empty sitemap')
    return result

def items(research_verified=False):
    research = RESEARCH if research_verified else ACCOUNTING
    return (('Research', research),) + PRIMARY[1:]

def check_routes(sitemap_routes, utility_routes, research_verified=False):
    # Search is an intentionally non-sitemap utility. Require a real separate route inventory.
    expected = {p for _, p in items(research_verified) + FOOTER + UTILITY} | {ACCOUNTING, '/'}
    missing = expected - (set(sitemap_routes) | (set(utility_routes) & {'/find/'}))
    if missing or (research_verified and RESEARCH not in sitemap_routes):
        raise ValueError('Missing navigation routes: ' + ', '.join(sorted(missing)))
    return expected

def current_group(path):
    if path == ACCOUNTING or path.startswith(RESEARCH):
        return 'Research'
    if path.startswith('/technology/') or path == '/ai-in-real-life/':
        return 'Practical AI'
    for label, prefix in PRIMARY[2:]:
        if path.startswith(prefix):
            return label
    if path == '/bio/':
        return 'About'
    return None

def anchor(label, path, active=None, preview=False, draft=False):
    href = CANDIDATE if preview and draft and path == RESEARCH else (ORIGIN + path if preview else path)
    state = f' aria-current="{active}"' if active else ''
    return f'<a href="{escape(href, quote=True)}"{state}>{escape(label)}</a>'

def render_primary(path, research_verified=False, preview=False):
    group = current_group(path)
    links = []
    for label, target in items(research_verified):
        state = ('page' if path == target else 'location') if group == label else None
        links.append('<li>' + anchor(label, target, state, preview, research_verified) + '</li>')
    return '<nav class="sg-primary" aria-label="Primary navigation"><ul>' + ''.join(links) + '</ul></nav>'

def render_utility(path, preview=False):
    links = []
    for label, target in UTILITY:
        state = 'page' if path == target else 'location' if target == '/notes/' and path.startswith(target) else None
        links.append(anchor(label, target, state, preview))
    return '<nav class="sg-utility" aria-label="Site shortcuts">' + ''.join(links) + '</nav>'

def render_footer(research_verified=False, preview=False):
    destinations = (('Research', RESEARCH if research_verified else ACCOUNTING),) + FOOTER
    return '<nav class="sg-footer" aria-label="Footer navigation">' + ''.join(anchor(label, path, preview=preview, draft=research_verified) for label, path in destinations) + '</nav>'

CSS = '''.sg-primary ul{display:grid;grid-template-columns:repeat(6,minmax(0,1fr));gap:6px;list-style:none;padding:0;margin:0}.sg-primary li{min-width:0}.sg-primary a,.sg-utility a,.sg-footer a{display:flex;align-items:center;min-height:44px;padding:8px 10px;color:#16352a;text-decoration:none;overflow-wrap:anywhere}.sg-primary a{justify-content:center;border:1px solid #c4d1c7;border-radius:6px;text-align:center;font-weight:650}.sg-primary a[aria-current],.sg-utility a[aria-current]{background:#204438;color:white;text-decoration:underline;text-underline-offset:4px}.sg-primary a:hover,.sg-utility a:hover,.sg-footer a:hover{text-decoration:underline}.sg-primary a:focus-visible,.sg-utility a:focus-visible,.sg-footer a:focus-visible{outline:3px solid #a35a25;outline-offset:2px}.sg-utility,.sg-footer{display:flex;flex-wrap:wrap;gap:4px 12px}.sg-footer a{text-decoration:underline}@media(max-width:720px){.sg-primary ul{grid-template-columns:repeat(3,minmax(0,1fr))}}@media(max-width:360px){.sg-primary ul{grid-template-columns:repeat(2,minmax(0,1fr))}}'''

def preview_html():
    sections = []
    for heading, path, verified, note in (
        ('Current-site navigation', '/books/', False, 'Research opens the existing accounting research record. Books has its own active navigation item.'),
        ('After research release (simulation)', RESEARCH, True, 'Research becomes the AI research hub. For review safety its link opens the pinned draft on GitHub, not an unverified live route.'),
        ('Poker subsection example', '/poker/free-poker-learning-path/', False, 'Poker remains the active section. The existing nine-link Poker subsection menu is preserved during integration.'),
    ):
        sections.append(f'<section><h2>{heading}</h2><p>{note}</p>{render_utility(path, True)}{render_primary(path, verified, True)}<div class="example">Example page: {escape(path)}</div>{render_footer(verified, True)}</section>')
    return '<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1"><title>Navigation review | Nolan Kido</title><style>*{box-sizing:border-box}body{margin:0;background:#f4f5ef;color:#19332a;font:16px/1.5 system-ui,sans-serif}main{max-width:1060px;padding:24px 16px 50px;margin:auto}h1{font-size:clamp(1.8rem,5vw,3rem);line-height:1.1;margin:8px 0}h2{font-size:1.3rem;margin:0}p{max-width:74ch;color:#48584e}section{background:#fff;border:1px solid #c4d1c7;padding:16px;margin:24px 0;border-radius:10px}.example{margin:20px 0;padding:16px;background:#edf2eb;border-radius:8px;overflow-wrap:anywhere}.eyebrow{font-size:.78rem;letter-spacing:.12em;text-transform:uppercase;font-weight:700}.skip{position:absolute;left:-10000px}.skip:focus{left:16px;top:10px;background:white;padding:12px;z-index:1}' + CSS + '</style></head><body><a class="skip" href="#main">Skip to content</a><main id="main" tabindex="-1"><p class="eyebrow">Strategic growth sprint / Turn 04</p><h1>Find the work that matters to you.</h1><p>Proposed navigation component. Three examples show the current-site and post-release reader pathways. Nothing has been deployed. All links are native anchors; no menu script, tracker, or automatic external request.</p>' + ''.join(sections) + '</main></body></html>\n'

if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--preview', type=Path, required=True)
    args = parser.parse_args()
    args.preview.write_text(preview_html(), encoding='utf-8')

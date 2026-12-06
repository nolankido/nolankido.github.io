"""Native, keyboard-reachable section links and distinguishable feedback controls."""
from html import escape


def jump_navigation(anchor, *, has_extra, has_progress):
    links = [('idea','Explanation'),('worked','Worked example'),('practice','Core practice')]
    if has_extra:
        links.append(('extra-practice','Optional practice'))
    links.extend([('misconceptions','Common mistakes'),('recall','Review')])
    if has_progress:
        links.append(('progress','Keep your place'))
    safe = escape(anchor, quote=True)
    return ('<nav class="pf-jump" aria-label="Jump within lesson '+safe.removeprefix('pf-').upper()+'"><ul>'
            + ''.join('<li><a href="#'+safe+'-'+suffix+'">'+label+'</a></li>' for suffix,label in links)
            + '</ul></nav>')


def question_open(attempt_id, number, prompt):
    safe = escape(attempt_id, quote=True)
    return ('<section class="pf-attempt" id="'+safe+'" tabindex="-1">'
            '<h4 id="'+safe+'-prompt">Question '+str(number)+': '+escape(prompt)+'</h4>')


def feedback_summary(heading_id=None):
    """Keep the visible name while adding question context to the accessible name."""
    if heading_id is None:
        return '<summary>Check your explanation</summary>'
    heading = escape(heading_id, quote=True)
    label = heading+'-feedback-label'
    return ('<summary aria-labelledby="'+label+' '+heading+'">'
            '<span id="'+label+'">Check your explanation</span></summary>')


def previous_destination(previous, *, home):
    """Stay in the expanded path even when no previous pilot is available."""
    if previous is None or previous['status'] != 'pilot':
        return home + '#pf-dashboard', 'Return to expanded learning dashboard'
    return (previous['canonicalPath'] + '#' + previous['anchor'],
            'Previous: ' + previous['id'] + ' ' + previous['title'])


def reference_destination(href, *, shared_routes):
    """Send references to the full article, not the expanded lesson sequence."""
    return href + '#lesson-reference' if href in shared_routes else href

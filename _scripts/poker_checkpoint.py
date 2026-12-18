"""Native beginner practice connections and an exact private-workbook preview."""
from html import escape
import re
import poker_beginner_path
import poker_final_hands

ROUTE = '/poker/beginner-checkpoint/'
SHEET = 'downloads/poker-beginner-checkpoint.txt'
HAND_IDS = ('a', 'b')
HAND_STREETS = ('preflop', 'flop', 'turn', 'river')
RIVER_COMPARISON = 'course-hand-call-comparison'
REPAIR_RETURNS = {
    '/poker/first-decisions/': ('chips-owed', 'one'),
    '/poker/starting-hand-decisions/': ('position', 'two'),
    '/poker/first-flop-decisions/': ('made-and-drawing', 'three'),
    '/poker/turn-and-river-decisions/': ('catching-a-bluff', 'four'),
    '/poker/ranges-for-beginners/': ('known-and-possible', 'five'),
    '/poker/betting-with-a-purpose/': ('value', 'six'),
}
RETRY_REPAIRS = {label: f'{route}#{section}' for route, (section, label) in REPAIR_RETURNS.items()}
MARKER = '<!-- Beginner checkpoint workbook -->'
RETRY_BLOCK = re.compile(
    r'(?m)</div></details>\n<p>(?P<prompt><strong>Changed situation[^\n]+</p>\n)'
    r'(?P<answer><details class="poker-details viewer-question" id="retry-(?P<label>[a-z]+)">[^\n]+)</div></details>$'
)


def retry_url(label):
    return ROUTE + '#retry-' + label + '-question'


def retry_plan_anchor(label):
    return 'plan-checkpoint-retry-' + label


def hand_street_url(hand, street):
    return f'{ROUTE}#course-hand-{hand}-{street}'


def hand_plan_anchor(hand, street):
    return f'plan-hand-{hand}-{street}'


def render_retry(match):
    label = match['label']
    return (f'<p><a href="/poker/study/#{retry_plan_anchor(label)}" target="_blank" rel="noopener">'
            'Plan the changed question for later (new tab)</a>.</p></div></details>\n'
            f'<p id="retry-{label}-question" tabindex="-1">{match["prompt"]}{match["answer"]}'
            f'<p>Still unsure? <a href="{RETRY_REPAIRS[label]}">Review this step in the lesson</a>, '
            'then try the changed question again.</p>'
            f'<p><a href="{ROUTE}#course-hand" target="_blank" rel="noopener">Start Hand A (new tab)</a></p></div></details>')


def decorate(page, body, root):
    if page['path'] == ROUTE:
        if body.count(MARKER) != 1:
            raise ValueError('Checkpoint requires one workbook preview marker')
        preview = ('<details class="poker-details" id="checkpoint-workbook-preview">'
                   '<summary>Preview the complete blank checkpoint workbook</summary>'
                   '<div><pre class="worksheet-preview">' + escape((root / SHEET).read_text(encoding='utf-8')) +
                   '</pre></div></details>')
        final_marker = '<!-- Connected final hands -->'
        if body.count(final_marker) != 1:
            raise ValueError('Checkpoint needs one connected final exercise')
        if [match['label'] for match in RETRY_BLOCK.finditer(body)] != list(RETRY_REPAIRS):
            raise ValueError('Each checkpoint retry must follow its changed question')
        body = RETRY_BLOCK.sub(render_retry, body)
        final_exercise = poker_final_hands.render(root, poker_beginner_path.poker_course.cards)
        final_exercise = final_exercise.replace(
            'Answers stay with you; this exercise has no form, saved progress or automatic grade.',
            'Your answers stay with you. The Study Desk can save the decision you choose to revisit.',
            1,
        )
        for hand in HAND_IDS:
            for street in HAND_STREETS:
                answer = f'<details class="poker-details course-final-answer" id="course-hand-{hand}-{street}-answer">'
                if final_exercise.count(answer) != 1:
                    raise ValueError(f'Hand {hand.upper()} needs one decision at {street}')
                plan = (f'<p><a href="/poker/study/#{hand_plan_anchor(hand, street)}" target="_blank" rel="noopener">'
                        'Plan this decision (new tab)</a></p>')
                final_exercise = final_exercise.replace(answer, plan + answer, 1)
        ending = re.compile(r'(<details class="poker-details course-final-ending" id="course-hand-b-ending">.*?)</div></details>', re.S)
        compare = f'<p><a href="#{RIVER_COMPARISON}">Compare the two river call prices</a></p>'
        final_exercise, count = ending.subn(r'\g<1>' + compare + '</div></details>', final_exercise)
        if count != 1:
            raise ValueError('Hand B needs one scripted result before the river comparison')
        comparison_answer = re.compile(
            rf'(<details class="poker-details" id="{RIVER_COMPARISON}-answer">.*?</div></details>)', re.S
        )
        comparison_plan = poker_beginner_path.poker_course.river_plan_anchor(f'{ROUTE}#{RIVER_COMPARISON}')
        plan = (f'<p><a href="/poker/study/#{comparison_plan}" target="_blank" rel="noopener">'
                'Plan this comparison (new tab)</a></p>')
        final_exercise, count = comparison_answer.subn(r'\g<1>' + plan, final_exercise)
        if count != 1:
            raise ValueError('The river comparison needs one answer panel')
        later_visit = ('<p><a href="/poker/study/#progress-hand-b">Plan Hand B in the Study Desk</a>'
                       ' for a later visit.</p>')
        return body.replace(final_marker, final_exercise + later_visit, 1).replace(MARKER, preview, 1)
    if page['path'] == poker_beginner_path.PATH.split('#')[0]:
        anchor = '<section class="course-later" aria-labelledby="how-to-use">'
        # Keep the return-visit plan with the other optional resources.
        river = '<details class="course-extra" data-extra="river">'
        if river in body:
            anchor = river
        if body.count(anchor) != 1 or 'id="beginner-next-step"' in body:
            raise ValueError('Checkpoint route requires one original study-plan anchor')
        review = (root / '_source/poker/beginner-checkpoint-route.html').read_text(encoding='utf-8')
        return body.replace(anchor, '<details class="course-extra" data-extra="review">'
                            '<summary>Review a lesson or try another hand</summary>'
                            + review + '</details>' + anchor, 1)
    if page['path'] in REPAIR_RETURNS:
        repair, label = REPAIR_RETURNS[page['path']]
        heading = re.compile(rf'<h2 id="{repair}">[^\n]+?</h2>')
        practice_link = f'<a href="{retry_url(label)}">try the changed checkpoint question</a>'
        if repair == 'catching-a-bluff':
            practice_link += f' or <a href="{ROUTE}#{RIVER_COMPARISON}">compare the two river call prices</a>'
        return_prompt = f'<p>After reviewing this section, {practice_link}.</p>'
        body, count = heading.subn(r'\g<0>\n' + return_prompt, body)
        if count != 1:
            raise ValueError(f'Checkpoint repair heading must occur once: {repair}')
        anchor = '<nav class="article-navigation"'
        if body.count(anchor) != 1 or 'id="beginner-checkpoint-invite"' in body:
            raise ValueError('Checkpoint invitation requires one lesson continuation')
        return body.replace(anchor, (root / '_source/poker/beginner-checkpoint-invitation.html').read_text(encoding='utf-8') + anchor, 1)
    return body

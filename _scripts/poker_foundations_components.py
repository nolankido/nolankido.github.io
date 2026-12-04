"""Native HTML components for expanded lessons; reuse existing card face renderer."""
from html import escape
import poker_foundations_rules as rules
import poker_foundations_basics as basics
import poker_foundations_table as table
import poker_foundations_preflop as preflop
import poker_foundations_postflop as postflop
import poker_foundations_math as math_questions
import poker_foundations_capstone as capstone
import poker_foundations_lesson_access as lesson_access


def amount(value):
    return f'{rules.chips(value):,} counters'


def card_group(label, cards, card_renderer):
    """Caller validates the complete deal. Existing renderer supplies card names."""
    rules.card_list(cards, {1, 2, 3, 4, 5})
    safe = escape(label, quote=True)
    return f'<div role="group" aria-label="{safe}"><p><strong>{safe}</strong></p>{card_renderer(cards)}</div>'


def seat_summary(label, position, stack, committed, status):
    rules.require(status in {'active', 'folded', 'all-in'}, 'invalid seat status')
    rules.require(all(isinstance(x, str) and x.strip() for x in (label, position)), 'invalid seat label')
    rules.require(status != 'all-in' or stack == 0, 'all-in stack must be zero')
    return ('<li><strong>' + escape(label) + '</strong> (' + escape(position) + '): '
            + status + '; behind ' + amount(stack) + '; committed ' + amount(committed) + '.</li>')


def table_summary(seats, pot):
    """Text-first diagram; pot includes all specified contributions, no hidden fees."""
    rules.require(isinstance(seats, list) and 2 <= len(seats) <= 10, 'invalid table size')
    for s in seats:
        rules.require(isinstance(s, dict) and set(s) == {'label', 'position', 'stack', 'committed', 'status'}, 'invalid seat record')
    labels = [s['label'] for s in seats]
    rules.require(all(isinstance(x, str) and x.strip() for x in labels) and len(set(labels)) == len(labels), 'duplicate seat label')
    rows = [seat_summary(**s) for s in seats]
    rules.require(sum(s['committed'] for s in seats) == rules.chips(pot), 'pot does not match committed counters')
    return '<figure class="pf-table"><figcaption><strong>Table state.</strong> Pot: ' + amount(pot) + '.</figcaption><ul>' + ''.join(rows) + '</ul></figure>'


def scenario_view(scenario, card_renderer):
    """Validate before rendering. No secret cards or hidden answer state."""
    rules.question_contract(scenario)
    if scenario['kind'] in capstone.KINDS:
        return capstone.scenario_view(scenario, card_renderer, card_group)
    if scenario['kind'] in math_questions.KINDS:
        return math_questions.scenario_view(scenario, card_renderer, card_group)
    if scenario['kind'] in postflop.KINDS:
        return postflop.scenario_view(scenario, card_renderer, card_group)
    if scenario['kind'] in preflop.KINDS:
        return preflop.scenario_view(scenario, card_renderer, card_group)
    if scenario['kind'] in table.KINDS:
        return table.scenario_view(scenario, card_renderer, card_group)
    if scenario['kind'] in basics.KINDS:
        return basics.scenario_view(scenario, card_renderer, card_group)
    if scenario['kind'] == 'fold-winner':
        return ('<p><strong>Pot:</strong> ' + amount(scenario['pot']) + '. <strong>Remaining:</strong> Player '
                + scenario['remaining'].upper() + '.</p>')
    groups = [('board', 'Shared board'), ('hero', 'Player A private cards'), ('opponent', 'Player B private cards')]
    return ('<figure class="pf-table"><figcaption>Fictional table: both private holdings are shown for this exercise.</figcaption>'
            '<div class="course-lesson-cards">' + ''.join(card_group(label, scenario[key], card_renderer) for key, label in groups) + '</div></figure>')


def choices_feedback(question, link_renderer, *, question_heading=None):
    """Readable answer choices and native closed disclosure; no JS or form required."""
    options = question['options']
    return ('<ol>' + ''.join('<li>' + escape(o['text']) + '</li>' for o in options) + '</ol>'
            '<p>Choose an answer or say your reason before opening the feedback.</p>'
            '<details class="poker-details">' + lesson_access.feedback_summary(question_heading) + '<div><p>' + escape(question['explanation']) + '</p><ul>'
            + ''.join('<li><strong>' + escape(o['text']) + ':</strong> ' + escape(o['feedback']) + '</li>' for o in options)
            + '</ul><p>' + link_renderer(question['sourceOrDerivation'], 'Review the reference') + '</p></div></details>')

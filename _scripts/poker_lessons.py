"""Native short lessons: teach, model, explain a changed case, continue."""
from html import escape
from datetime import date
import json
import re

DATA = '_source/poker/course-lessons.json'
SEATS = ('First seat', 'Next seat', 'Cutoff', 'Button', 'Small blind', 'Big blind')


def validate_table(table):
    """These maps describe a six-player initial preflop turn, without all-ins."""
    if not isinstance(table, dict) or set(table) != {'hero', 'paid', 'folded'}:
        raise ValueError('A position map needs a current seat, six payments and folds')
    hero, paid, folded = table['hero'], table['paid'], table['folded']
    if type(hero) is not int or not 0 <= hero < 5 or not isinstance(paid, list) or len(paid) != 6 or any(type(n) is not int or not 0 <= n < 100 for n in paid):
        raise ValueError('Position maps use six seats and payments below the 100-counter starting stack')
    if not isinstance(folded, list) or any(type(n) is not int or not 0 <= n < hero for n in folded) or len(set(folded)) != len(folded):
        raise ValueError('Only distinct earlier seats can have folded before this initial turn')
    if paid[4] != 1 or paid[5] != 2 or any(paid[i] != 0 for i in range(hero, 4)) or any(paid[i] != 0 for i in folded):
        raise ValueError('Seats still to act retain only their 1/2 blinds')
    wager = max(paid)
    if any(paid[i] != wager for i in range(hero) if i not in folded) or wager == 3:
        raise ValueError('Earlier live seats must have matched a legal opening wager')


def validate_retry(attempt, retry):
    def text(value):
        return isinstance(value, str) and bool(value.strip())

    if (not isinstance(retry, dict) or not text(retry.get('prompt')) or not text(retry.get('answer'))
            or retry['prompt'] in (attempt['prompt'], retry['answer'])):
        raise ValueError('Each lesson needs a changed question and a separate explanation')
    choices = retry.get('choices')
    if not isinstance(choices, list) or len(choices) != 3:
        raise ValueError('A retry needs three choices')
    for choice in choices:
        if not isinstance(choice, dict) or not text(choice.get('label')):
            raise ValueError('Each retry choice needs a label')
        if set(choice) == {'label', 'correct'} and choice['correct'] is True:
            continue
        if set(choice) != {'label', 'feedback'} or not text(choice['feedback']):
            raise ValueError('Each mistake needs its own feedback')
    if (sum('correct' in c for c in choices) != 1
            or len({c['label'].strip().casefold() for c in choices}) != 3
            or len({c.get('feedback', retry['answer']).strip().casefold() for c in choices}) != 3):
        raise ValueError('Use three distinct choices and explanations with one correct answer')
    if 'swap' in retry:
        known = [card for group in attempt['cards'] for card in group['values']]
        swap = retry['swap']
        if (not isinstance(swap, list) or len(swap) != 2 or swap[0] not in known or swap[1] in known
                or not isinstance(swap[1], str) or not re.fullmatch(r'[2-9TJQKA][shdc]', swap[1])):
            raise ValueError('Replace a visible card with a different available card')


def load(root, slugs):
    data = json.loads((root / DATA).read_text(encoding='utf-8'))
    if data.get('version') != 1 or [r['slug'] for r in data['lessons']] != list(slugs):
        raise ValueError('Short lessons must match the six canonical course lessons')
    for index, lesson in enumerate(data['lessons']):
        terms = lesson.get('terms')
        if (not isinstance(terms, dict) or not terms
                or any(not isinstance(text, str) or not text.strip() for pair in terms.items() for text in pair)):
            raise ValueError('Each lesson needs named terms with definitions')
        if not isinstance(lesson.get('idea'), str) or not lesson['idea'].strip():
            raise ValueError('Short lessons need an idea')
        for paragraphs in [lesson['teach'], lesson['worked']['setup'], lesson['worked']['answer'], lesson['attempt']['setup'], lesson['attempt']['answer']]:
            if not paragraphs or any(not isinstance(p, str) or not p.strip() for p in paragraphs):
                raise ValueError('Short lessons need teaching, examples and explained attempts')
        if not lesson['attempt']['prompt'].strip():
            raise ValueError('Each attempt needs a learner explanation prompt')
        guide = lesson['attempt'].get('guide')
        if (not isinstance(guide, list) or not 2 <= len(guide) <= 6
                or any(not isinstance(part, dict) or any(not isinstance(part.get(k), str) or not part[k].strip()
                       for k in ('label', 'question', 'answer')) for part in guide)
                or len({part['question'] for part in guide}) != len(guide)):
            raise ValueError('Each attempt needs distinct guided questions with labels and answers')
        retry = lesson['attempt'].get('retry')
        validate_retry(lesson['attempt'], retry)
        hints = lesson['attempt'].get('hints')
        if (not isinstance(hints, list) or len(hints) != 2
                or any(not isinstance(h, str) or not h.strip() for h in hints)
                or hints[0] == hints[1] or any(h in lesson['attempt']['answer'] for h in hints)):
            raise ValueError('Each practice question needs two distinct hints before the answer')
        cases = [lesson['worked'], lesson['attempt']]
        if index % 2:
            check = lesson.get('visit_check')
            if (not isinstance(check, dict) or not check.get('setup') or not check.get('cards')
                    or not isinstance(check.get('parts'), list) or len(check['parts']) != 2
                    or any(not isinstance(part, dict) or any(not isinstance(part.get(k), str) or not part[k].strip()
                           for k in ('prompt', 'answer')) for part in check['parts'])):
                raise ValueError('Each visit needs a hand and two explained questions')
            cases.append(check)
        if lesson['slug'] == 'starting-hand-decisions' and any('table' not in c for c in cases[:2]):
            raise ValueError('Both position examples need their six-seat map')
        for case in cases:
            if 'table' in case:
                if lesson['slug'] != 'starting-hand-decisions':
                    raise ValueError('The six-seat preflop maps belong to the position lesson')
                validate_table(case['table'])
            known = []
            for kind in ['cards', 'candidates']:
                for group in case.get(kind, []):
                    values = group['values']
                    if not group['label'].strip() or not 1 <= len(values) <= 5 or len(set(values)) != len(values) or any(not re.fullmatch(r'[2-9TJQKA][shdc]', c) for c in values):
                        raise ValueError('Lesson cards need distinct standard cards and a label')
                    if kind == 'cards':
                        known.extend(values)
            if len(set(known)) != len(known):
                raise ValueError('Private and shared cards must not overlap')
        route, anchor = lesson['attempt']['repair'].split('#')
        source = (root / '_source/poker' / (lesson['slug'] + '.html')).read_text()
        recall = lesson.get('recall')
        if (not isinstance(recall, dict) or len(recall) != 2
                or any(not re.fullmatch('[a-z0-9-]+', key) or f'<h2 id="{key}">' not in source
                       or not isinstance(task, str) or not task.strip() for key, task in recall.items())
                or len(set(recall.values())) != 2 or retry.get('review') not in recall):
            raise ValueError('Each self-check needs two distinct tasks linked to lesson sections and a retry topic')
        if route != '/poker/' + lesson['slug'] + '/' or 'id="' + anchor + '"' not in source:
            raise ValueError('Each explanation must repair to its own published lesson')
    return data['lessons']


def paragraphs(values):
    return ''.join('<p>' + escape(value) + '</p>' for value in values)


def teaching_table(hero, paid, folded, actor, caption, *, earlier=0, initial=False):
    """Keep the same clockwise seats as action moves. Paid is this round only."""
    if len(paid) != len(SEATS) or actor in folded or hero in folded:
        raise ValueError('Six payments and live seats for the learner and next actor are required')
    seats = []
    for i, name in enumerate(SEATS):
        classes = ['course-position-seat']
        if i == hero:
            classes.append('is-you')
        if i in folded:
            classes.append('is-folded')
            state = 'Folded'
        elif i == actor:
            classes.append('is-acting')
            state = 'You: your turn' if i == hero else 'Acts now'
        elif initial:
            state = 'Already acted' if i < hero else 'Not acted yet'
        else:
            state = 'You' if i == hero else 'In hand'
        button = '<span class="course-position-button">Dealer button</span> ' if i == 3 else ''
        chips = '<span class="seat-chips" aria-hidden="true">' + '<i></i>' * paid[i] + '</span>' if paid[i] else ''
        seats.append(f'<li class="{" ".join(classes)}"><span class="course-position-number">'
                     f'<span class="visually-hidden">Seat </span>{i + 1}</span> <strong>{name}</strong> '
                     f'{button}<span>{state}</span> <span class="seat-payment">Paid {paid[i]}</span>{chips}</li>')
    total = earlier + sum(paid)
    label = 'Your turn' if actor == hero else SEATS[actor] + ' acts'
    kind = 'course-position-map' if initial else 'course-table-step'
    return (f'<figure class="{kind}"><figcaption>{caption}</figcaption>'
            f'<div class="course-position-layout"><span class="table-pot"><b>Pot · {total} chips</b>'
            f'<span>{label} · Seat {actor + 1}</span></span>'
            '<span class="course-position-felt" aria-hidden="true"></span>'
            '<ol role="list" aria-label="Six seats clockwise. Payments this round only.">'
            + ''.join(seats) + '</ol></div></figure>')


def position_map(table):
    if table is None:
        return ''
    return teaching_table(table['hero'], table['paid'], table['folded'], table['hero'],
                          '<strong>Find your seat before reading your cards.</strong> Six seats, numbered clockwise for this hand. '
                          'Seat 1 starts preflop. The button moves for the next hand. Payments are chips on this round.',
                          initial=True)


def position_orders(table):
    if table is None:
        return ''
    def queue(indices, label):
        rows = ''.join('<li>' + SEATS[i] + (' (you)' if i == table['hero'] else '') + '</li>' for i in indices)
        return '<div><p><strong>' + label + '</strong></p><ol>' + rows + '</ol></div>'
    pending = [i for i in range(table['hero'] + 1, 6) if i not in table['folded']]
    flop = [i for i in [4, 5, 0, 1, 2, 3] if i not in table['folded']]
    return ('<div class="course-position-orders">' + queue(pending, 'Next initial turns before the flop') + queue(flop, 'First turns on the flop, if every live seat continues') + '</div>'
            '<p class="course-position-note">Skip folded seats. These are initial turns, not a complete betting round: a later bet or raise can give an earlier player another decision. The maps describe six players, not the special two-player blind rules.</p>')


def case_display(case, card_renderer):
    groups = case.get('cards', []) + case.get('candidates', [])
    cards = '<div class="course-lesson-cards">' + ''.join('<div><p class="course-state-label">' + escape(g['label']) + '</p>' + card_renderer(g['values']) + '</div>' for g in groups) + '</div>' if groups else ''
    return paragraphs(case['setup']) + position_map(case.get('table')) + cards


def visit_check(check, visit, lessons, card_renderer):
    parts = []
    for number, (part, lesson) in enumerate(zip(check['parts'], lessons, strict=True), 1):
        url = '/poker/' + lesson['slug'] + '/#course-lesson-model'
        parts.append(f'<p><strong>{number}.</strong> {escape(part["prompt"])}</p>'
                     f'<details><summary>Check part {number}</summary><div><p>{escape(part["answer"])}</p>'
                     f'<p><a href="{url}">Review the example from lesson {2 * visit - 2 + number}</a></p></div></details>')
    return ('<details class="poker-details" id="course-visit-check" data-reading-optional="true">'
            f'<summary>Visit {visit} practice · Use both lessons in one hand</summary><div>'
            + case_display(check, card_renderer) + '<p>Try both questions before opening either answer.</p>'
            + ''.join(parts) + '</div></details>')


def ranking_guide(rankings):
    if not rankings:
        return ''
    examples = rankings.replace('<h3>', '<strong>').replace('</h3>', '</strong>')
    return ('<details id="course-ranks" class="poker-details" data-reading-optional="true">'
            '<summary>What beats what? See the hands in order</summary><div>'
            '<p>Start at the top. Each example beats the one below it. For instance, a flush beats a straight. A royal flush is the highest straight flush. '
            'A ten can appear as 10 or T. Aces can be low in A–2–3–4–5 or high in T–J–Q–K–A.</p>'
            + examples + '<p>Same kind of hand? Compare the ranks. Suits never break a tie.</p></div></details>')


def best_five_practice(lesson, cards):
    """Compare the same two holdings as the worked board grows."""
    if lesson['slug'] != 'first-decisions':
        return ''
    private, flop = (group['values'] for group in lesson['worked']['cards'])
    opponent = ['Qd', 'Tc']
    turn = flop + ['8s']
    river = turn + ['8c']
    if len(set(private + opponent + river)) != 9:
        raise ValueError('The worked hand and its opponent need nine distinct cards')

    def compare(select, deciding):
        rows = []
        for label, holding in [('You', private), ('Opponent', opponent)]:
            values = select(*holding)
            rows.append('<strong>' + label + '</strong>' + cards(values))
        return f'<div class="compare-five {deciding}">' + ''.join(rows) + '</div>'

    return (
        '<section id="course-compare" class="course-best-five" aria-labelledby="compare-title">'
        '<h4 id="compare-title">You both have a pair. Who’s ahead?</h4>'
        '<p>Imagine your opponent shows the queen of diamonds and ten of clubs (T). '
        'Here are both hands on the same flop. Read each row from left to right.</p>'
        + compare(lambda queen, kicker: [queen, flop[0], kicker, flop[1], flop[2]], 'third-counts') +
        '<details><summary>Compare the pairs</summary><div>'
        '<p><strong>You’re ahead for now.</strong> Both pairs are queens. Compare the remaining cards, '
        'called kickers, starting with the highest. Your jack beats the ten. '
        'If your opponent had two pair, that would beat one pair before any kickers mattered.</p></div></details></section>'
        '<details id="course-best-five" class="poker-details course-best-five" data-reading-optional="true">'
        '<summary>Optional practice · Which five cards count on the turn and river?</summary><div>'
        '<p>Keep both hands. Each time a shared card arrives, pick the strongest five again.</p>'
        '<strong>Your cards</strong>' + cards(private) +
        '<strong>Turn · The fourth shared card is the 8 of spades.</strong>' + cards(turn) +
        '<p>Which card would you leave out? Does the jack still matter?</p>'
        '<details><summary>Check my five and deal the river</summary><div>'
        '<section class="best-five-result"><strong>Two pair · Queens and eights</strong>'
        + compare(lambda queen, kicker: [queen, turn[0], turn[1], turn[3], kicker], 'fifth-counts') +
        '<p>Leave out the 3. Both pairs match, so the fifth card decides who’s ahead. '
        'Your jack still beats the ten.</p></section>'
        '<strong>River · The last shared card is the 8 of clubs.</strong>' + cards(river) +
        '<p>Do you still need the jack? Pick five for each player. Who wins at showdown?</p>'
        '<details><summary>Check my river hand</summary><div>'
        '<section class="best-five-result"><strong>Full house · Eights full of queens</strong>'
        + compare(lambda queen, kicker: [river[1], river[3], river[4], queen, river[0]], 'same-five') +
        '<p><strong>You split the pot.</strong> Three eights and two queens fill all five spots for both players. '
        'Only your queen plays. The jack and ten are out. Neither a sixth card nor the suit of a queen can break the tie.</p></section>'
        '</div></details></div></details></div></details>'
    )


def action_practice(lesson):
    """Compare two possible endings to the same preflop sequence."""
    if lesson['slug'] != 'starting-hand-decisions':
        return ''
    table = lesson['worked']['table']
    hero = table['hero']
    paid = table['paid'].copy()
    paid[hero] = max(paid)
    folded = [*table['folded'], 4]
    before = teaching_table(hero, paid, folded, 5,
                            'Your call takes the pot from 3 to 5. The small blind’s chip stays in. Follow the seat numbers clockwise.')
    flop = teaching_table(hero, [0] * 6, folded, 5,
                          'Flop · The pot keeps all 5 chips. Payments start at zero again. Start after the button and skip seat 5.',
                          earlier=sum(paid))
    paid[5] = 8
    raised = teaching_table(hero, paid, folded, hero,
                            'Still preflop · The pot grows from 5 to 11. Compare the two rows of chips at seats 4 and 6.')
    return (
        '<details id="course-action-practice" class="poker-details" data-reading-optional="true">'
        '<summary>Optional practice · What if the big blind raises after you call?</summary><div>'
        '<p>Stay on the button with the queen and jack of spades. The first three players fold. '
        'You call 2 chips and the small blind folds. Only you and the big blind remain.</p>'
        + before + '<p>Try both endings. Choose an answer to see what happens.</p>'
        '<section><h4>1. The big blind checks</h4>'
        '<p>The dealer puts out the flop. Who acts first?</p>'
        '<details name="flop-first"><summary>You on the button</summary><div>'
        '<p>You acted before the big blind preflop. On the flop, start clockwise after the button. '
        'Skip the folded small blind. Which seat comes next?</p></div></details>'
        '<details name="flop-first"><summary>The big blind</summary><div>'
        '<p><strong>Right.</strong> Both of you put in 2, so the check ends preflop betting. '
        'The big blind is the first active seat after the button. You act last on the flop.</p>'
        + flop + '</div></details></section>'
        '<section><h4>2. The big blind raises to 8 instead</h4>'
        + raised + '<p>Go back to the same deal, before the flop. You already called 2. '
        'How many more chips would you need to call now?</p>'
        '<details name="raise-price"><summary>0 chips</summary><div>'
        '<p>Your first call matched the original 2. The raise brings the action back to you before the flop. '
        'Compare your 2 with the new total of 8.</p></div></details>'
        '<details name="raise-price"><summary>6 chips</summary><div>'
        '<p><strong>Right. 8 − 2 = 6.</strong> Your 2 still count. '
        'You can fold, call or raise. Call 6 more and the big blind acts first on the flop.</p></div></details>'
        '<details name="raise-price"><summary>8 chips</summary><div>'
        '<p>The raise is <em>to</em> 8. Adding 8 to your 2 would bring you to 10. '
        'How many chips fill the gap from 2 to 8?</p></div></details></section>'
        '</div></details>'
    )


def draw_practice(lesson, cards):
    """Compare independent turns from the same five known cards."""
    if lesson['slug'] != 'first-flop-decisions':
        return ''
    private, flop = (group['values'] for group in lesson['worked']['cards'])
    ace, ten = private
    club, seven, two = flop
    cases = [
        ('9d', 'Nine of diamonds', 'One pair · Tens', [ten, club, ace, '9d', seven],
         'The diamond is red, but you still have only four hearts. The nine replaces the two in your best five. A heart on the river would complete your flush.'),
        ('9h', 'Nine of hearts', 'Ace-high flush', [ace, ten, '9h', seven, two],
         'The nine gives you a fifth heart. Keep the two of hearts and leave out the ten of clubs. The flush beats your pair.'),
        ('Ts', 'Ten of spades', 'Three of a kind · Tens', [ten, club, 'Ts', ace, seven],
         'The new ten matches the rank of two cards you already have. You still have four hearts, so a flush is possible on the river.'),
    ]
    choices = ''.join(
        '<details><summary><span aria-hidden="true">' + cards([turn]) + '</span>' + escape(label) + '</summary>'
        '<div class="best-five-result"><strong>' + escape(hand) + '</strong>'
        + cards(values) + '<p>' + escape(reason) + '</p></div></details>'
        for turn, label, hand, values, reason in cases
    )
    return (
        '<details id="course-draw-practice" class="poker-details course-best-five" data-reading-optional="true">'
        '<summary>Optional practice · Which turn card completes your flush?</summary><div>'
        '<strong>Your cards</strong>' + cards(private) + '<strong>Shared flop</strong>' + cards(flop) +
        '<p>A ten can appear as 10 or T. You have a pair of tens and four hearts. Try each card as the only new card. '
        'Name your hand and count the hearts before opening each answer.</p>'
        + choices + '</div></details>'
    )


def river_chip_steps(start, bet):
    """Illustrate a closing river call with no prior payment and equal chip groups."""
    if start <= 0 or bet <= 0 or start % bet:
        raise ValueError('The starting pot must be a positive whole number of call-sized groups')
    current = start + bet
    final = current + bet
    parts = final // bet
    if 100 % parts:
        raise ValueError('These diagrams show exact whole percentages')
    percent = 100 // parts
    stack = '<span class="call-stack">' + '<i></i>' * bet + '</span>'
    base = stack * (start // bet)
    wager = stack.replace('call-stack', 'call-stack their-bet')
    call = stack.replace('call-stack', 'call-stack your-call')
    rows = [
        ('Before the bet', f'{start} chips', base),
        ('Add their bet', f'{start} + {bet} = {current}', base + wager),
        ('Add your call', f'{current} + {bet} = {final}', base + wager + call),
    ]
    steps = ''.join(f'<li><span>{label}</span> <b>{amount}</b>'
                    f'<span class="call-groups" aria-hidden="true">{groups}</span></li>'
                    for label, amount, groups in rows)
    return ('<figure class="call-price"><figcaption><strong>Count the final pot</strong>'
            f'Each group holds {bet} chips. Read each row as the same pot one step later.</figcaption>'
            f'<ol>{steps}</ol><p>Your call is the last group, <strong>1 of {parts}</strong> equal parts.</p>'
            f'<p><strong>{bet} ÷ {final} = {percent}%</strong> of the final pot. '
            'That’s the average share you need to break even.</p></figure>')


def break_even_example(start, bet):
    """Compare a hypothetical sequence of wins and losses with folding each time."""
    current = start + bet
    total = current + bet
    losses = current // bet
    outcomes = f'<span>+{current}</span>' + f'<span>−{bet}</span>' * losses
    return (f'<details id="break-even-{total}" class="break-even-example" data-reading-optional="true">'
            f'<summary>How can one win cover {losses} losses?</summary><div>'
            f'<p>Imagine {losses + 1} calls at this price with one win, no ties and no fees. '
            'Compare each call with folding at that moment.</p>'
            f'<p>Win once and collect {total}. Subtract the {bet} you called to get a gain of {current}. '
            f'Lose {losses} times and you give up {losses} × {bet} = {current}.</p>'
            f'<span class="call-outcomes" aria-hidden="true">{outcomes}</span>'
            f'<p><strong>{current} − {current} = 0 chips.</strong> That’s break-even. '
            'These imagined results tell you nothing about how often your hand will win. '
            'If you tie, count the share of the pot you receive.</p></div></details>')


def river_price_practice(lesson):
    """Show the call as one equal part of the final pot in each alternative."""
    if lesson['slug'] != 'turn-and-river-decisions':
        return ''
    pot = 24
    examples = []
    for bet, percent in [(6, '16⅔%'), (12, '25%'), (24, '33⅓%')]:
        current = pot + bet
        final = current + bet
        parts = final // bet
        blocks = ''.join(f'<span>{bet}</span>' for _ in range(parts))
        examples.append(
            f'<details><summary>Opponent bets {bet} chips</summary><div>'
            f'<p>There are {pot} + {bet} = {current} chips in the pot. Your call adds {bet}, making {final}.</p>'
            f'<div class="pot-parts" aria-hidden="true">{blocks}</div>'
            f'<p>Your call is the last block. It makes up 1 of {parts} equal parts.</p>'
            f'<strong>Break-even share<br>{bet} ÷ {final} = {percent}</strong>'
            '</div></details>'
        )
    return (
        '<details id="course-price-practice" class="poker-details" data-reading-optional="true">'
        '<summary>Optional practice · How does a bigger bet change the price of a call?</summary><div>'
        '<p>Keep the same river hand. Start each example with 24 chips in the pot before the bet. '
        'Only two players remain, calling ends the hand and there are no fees.</p>'
        '<p>Pick a bet. Predict the final pot and the share you need to break even, then open it to check.</p>'
        + ''.join(examples) +
        '<p>The price tells you how much of the pot you need on average. '
        'You still need to judge what your opponent could hold to estimate your actual share.</p>'
        '</div></details>'
    )


def range_practice(lesson, cards):
    """Compare independent holdings against the same known river cards."""
    if lesson['slug'] != 'ranges-for-beginners':
        return ''
    private, board = (group['values'] for group in lesson['worked']['cards'])
    ten, eight, five, three, _ = board
    cases = [
        (['8c', '8d'], 'Impossible', [],
         'The eight of clubs is already on the board. Your opponent cannot hold that exact card.'),
        (['8h', '8d'], 'You lose', ['8h', '8d', eight, ten, five],
         'Changing clubs to hearts makes this hand possible. The two private eights and the shared eight make three of a kind, beating your pair.'),
        (['8s', '7s'], 'You win', ['8s', eight, ten, '7s', five],
         'Your opponent has a pair of eights. Your pair of tens ranks higher.'),
        (['Ad', 'Th'], 'You split the pot', ['Th', ten, 'Ad', eight, five],
         'You both have two tens, an ace, an eight and a five. Different suits do not break the tie.'),
    ]
    choices = ''.join(
        '<details><summary>' + cards(holding) + f'Hand {number}</summary>'
        '<div class="best-five-result"><strong>' + escape(result) + '</strong>'
        + ('<p class="range-caption">Opponent’s best five</p>' + cards(best) if best else '') +
        '<p>' + escape(reason) + '</p></div></details>'
        for number, (holding, result, best, reason) in enumerate(cases, 1)
    )
    return (
        '<details id="course-range-practice" class="poker-details course-best-five" data-reading-optional="true">'
        '<summary>Optional practice · Which hands can your opponent hold?</summary><div>'
        '<strong>Your cards</strong>' + cards(private) + '<strong>Shared river board</strong>' + cards(board) +
        '<p>Your opponent checks. You have a pair of tens. Test each hand separately. Does it reuse an exact card you can see? '
        'If it’s possible, would you win, lose or split the pot at showdown?</p>'
        + choices +
        '<details><summary>Are the possible hands equally likely?</summary><div>'
        '<p>We can’t tell. Three possible examples don’t give each a one-in-three chance. Other hands are possible too. '
        'Seeing your opponent check once doesn’t tell you how often they check with each hand.</p>'
        '</div></details></div></details>'
    )


def bet_practice(lesson, cards):
    """Compare net chips from the river decision forward for each possible response."""
    if lesson['slug'] != 'betting-with-a-purpose':
        return ''
    pot, bet = 12, 4
    nines = lesson['worked']['candidates'][0]['values']
    examples = [
        ('Nines', nines, True, (
            ('fold', 'Checking already beats the nines. A fold wins the same pot and your bet comes back.'),
            ('call', 'This is a value bet against this caller. The pot grows to 20. Subtract your own 4 and you gain 16, four more than checking.'),
        )),
        ('Queens', ['Qs', 'Qd'], False, (
            ('call', 'The queens beat your tens. Checking costs nothing more. Betting loses the 4 you put in.'),
            ('fold', 'This bluff works because a better hand folds. You take the 12-chip pot. Checking would have given the pot to the queens.'),
        )),
    ]
    groups = []
    for name, holding, ahead, responses in examples:
        check = pot if ahead else 0
        check_label = f'{check:+d}' if check else '0'
        outcomes = []
        for action, reason in responses:
            bet_result = pot if action == 'fold' else (pot + bet if ahead else -bet)
            change = bet_result - check
            difference = (f'{abs(change)} chips {"more" if change > 0 else "fewer"} than checking'
                          if change else 'Same result as checking')
            outcomes.append(
                f'<details><summary>{name} {action}</summary><div>'
                f'<dl><div><dt>Check</dt><dd>{check_label}</dd></div>'
                f'<div><dt>Bet {bet}</dt><dd>{bet_result:+d}</dd></div></dl>'
                f'<strong>{difference}</strong><p>{escape(reason)}</p></div></details>'
            )
        groups.append('<section><h4>Against a pair of ' + name.lower() + '</h4>' + cards(holding)
                      + ''.join(outcomes) + '</section>')
    return (
        '<details id="course-bet-practice" class="poker-details" data-reading-optional="true">'
        '<summary>Optional practice · What does betting gain over checking?</summary><div>'
        '<p>Keep your pair of tens on the same river board. Your opponent checks. '
        f'There are {pot} chips in the pot. You can check for showdown or bet {bet}.</p>'
        '<p>Predict how your stack changes from this point. Try each response separately. '
        'These are hypothetical calls and folds, with no raises or fees.</p>'
        + ''.join(groups) +
        '<details><summary>Can you pick the better play now?</summary><div>'
        '<p>You still need to know how often each hand and response occurs. The four examples have no assigned probabilities. '
        'Before the final hand, name a worse hand that might call, a better hand that might fold and what checking would win.</p>'
        '</div></details></div></details>'
    )


def self_check(lesson):
    links = ''.join(f'<li><a href="#{anchor}">{escape(task)}</a></li>'
                    for anchor, task in lesson['recall'].items())
    return ('<div class="course-lesson-recall" id="lesson-self-check" tabindex="-1"><h4>Ready to move on?</h4>'
            '<p>Answer both from memory. If you get stuck, open that question to review it. '
            'Then return here for another try.</p><ul>' + links + '</ul></div>')


def retry_practice(attempt, cards):
    retry = attempt['retry']
    display = ''
    if 'swap' in retry:
        old, new = retry['swap']
        groups = [{**group, 'values': [new if card == old else card for card in group['values']]}
                  for group in attempt['cards']]
        display = case_display({'setup': [], 'cards': groups, 'candidates': attempt.get('candidates', [])}, cards)
    options = []
    for choice in retry['choices']:
        correct = choice.get('correct')
        cue = 'Correct.' if correct else 'Try again.'
        feedback = retry['answer'] if correct else choice['feedback']
        kind = 'match' if correct else 'miss'
        help_link = '' if correct else f'<a href="#{retry["review"]}">Review this step</a>'
        options.append(f'<details name="lesson-retry" class="retry-{kind}"><summary>{escape(choice["label"])}</summary>'
                       f'<div><strong>{cue}</strong> <p>{escape(feedback)}</p>{help_link}</div></details>')
    return ('<details id="course-lesson-retry" class="poker-details course-retry" data-reading-optional="true">'
            '<summary>Try again with one change · Pick an answer</summary><div>'
            '<p>' + escape(retry['prompt']) + '</p>' + display +
            '<div class="retry-options">' + ''.join(options) + '</div></div></details>')


def guided_attempt(attempt):
    guide = attempt['guide']
    rows = []
    for n, part in enumerate(guide, 1):
        opened = ' open' if n == 1 else ''
        rows.append(f'<details name="lesson-question"{opened}>'
                    f'<summary>{n} of {len(guide)} · {escape(part["label"])}</summary>'
                    f'<div><p>{escape(part["question"])}</p>'
                    f'<details><summary>Check answer {n}</summary>'
                    f'<div><p>{escape(part["answer"])}</p></div></details></div></details>')
    return ('<p>Say or write your answer before you check it. Then open the next question.</p>'
            '<div class="lesson-questions">' + ''.join(rows) +
            '<details name="lesson-question"><summary>Try the whole task at once</summary>'
            '<div><p>' + escape(attempt['prompt']) + '</p></div></details></div>')


def render(lesson, card_renderer, next_route, next_label, optional, revision, updated='2026-10-15', *, study_link, pause, rankings):
    terms = lesson['terms']
    glossary = ''.join(f'<dt><strong>{escape(term)}</strong></dt><dd>{escape(definition)}</dd>'
                       for term, definition in terms.items())
    attempt = lesson['attempt']
    model_price = attempt_price = ''
    if lesson['slug'] == 'turn-and-river-decisions':
        model_price = river_chip_steps(24, 12) + break_even_example(24, 12)
        attempt_price = (river_chip_steps(36, 12)
                         + '<p>Same 12-chip call, bigger starting pot. Your call now fills one of five groups '
                           'instead of one of four. That lowers the share you need from 25% to 20%.</p>'
                         + break_even_example(36, 12))
    revised = date.fromisoformat(updated)
    stamp = f'{revised:%B} {revised.day}, {revised.year}'
    return ('<p class="course-lesson-intro">Read straight through or choose one step at a time.</p>'
            '<details class="poker-details" id="course-lesson-terms" data-reading-optional="true">'
            '<summary>Quick definitions · ' + escape(', '.join(terms)) + '</summary>'
            '<div><dl>' + glossary + '</dl></div></details>'
            '<nav class="lesson-steps" aria-label="Choose a lesson step">'
            '<a href="#step-idea">1. Idea</a><a href="#step-example">2. Example</a>'
            '<a href="#step-practice">3. Your turn</a></nav>'
            '<div class="lesson-step" id="step-idea" tabindex="-1" role="group" aria-labelledby="course-lesson-idea">'
            '<h3 id="course-lesson-idea">1. Learn one idea</h3><p><strong>' + escape(lesson['idea']) + '</strong></p>' + paragraphs(lesson['teach']) + ranking_guide(rankings) +
            '<div class="step-links"><a href="#step-example">Next · See the example →</a>'
            '<a href="#course-first-pass-title">Show all steps</a></div></div>'
            '<div class="lesson-step" id="step-example" tabindex="-1" role="group" aria-labelledby="course-lesson-model">'
            '<section class="course-lesson-model" aria-labelledby="course-lesson-model"><h3 id="course-lesson-model">2. Follow a worked example</h3>' + case_display(lesson['worked'], card_renderer) + model_price + paragraphs(lesson['worked']['answer']) + position_orders(lesson['worked'].get('table')) + '</section>'
            + best_five_practice(lesson, card_renderer) + action_practice(lesson)
            + draw_practice(lesson, card_renderer) + river_price_practice(lesson)
            + range_practice(lesson, card_renderer) + bet_practice(lesson, card_renderer) +
            '<div class="step-links"><a href="#step-practice">Next · Try it yourself →</a>'
            '<a href="#step-idea">← Idea</a><a href="#course-first-pass-title">Show all steps</a></div></div>'
            '<div class="lesson-step" id="step-practice" tabindex="-1" role="group" aria-labelledby="course-lesson-try">'
            '<section class="course-lesson-attempt" aria-labelledby="course-lesson-try"><h3 id="course-lesson-try">3. Explain a changed situation</h3>' + case_display(attempt, card_renderer) +
            guided_attempt(attempt) +
            '<details id="course-lesson-hint" class="poker-details course-hint" data-reading-optional="true"><summary>Need a hint?</summary><div>'
            '<p>' + escape(attempt['hints'][0]) + '</p>'
            '<details><summary>Show a second hint</summary><div><p>' + escape(attempt['hints'][1]) + '</p></div></details>'
            '</div></details>'
            '<details class="poker-details" id="course-lesson-answer"><summary>Check your explanation</summary><div>' + paragraphs(attempt['answer']) + attempt_price + position_orders(attempt.get('table')) +
            '<p><a href="' + escape(attempt['repair'], quote=True) + '">Revisit the exact explanation</a> if your reason differed, then close this answer and explain what changed.</p></div></details>'
            + self_check(lesson) + retry_practice(attempt, card_renderer) + '</section>'
            + pause +
            '<div class="step-links"><a href="#step-example">← Example</a>'
            '<a href="#course-first-pass-title">Show all steps</a></div></div>'
            '<nav class="course-lesson-next" aria-label="Continue from the short lesson"><a class="button" href="' + escape(next_route, quote=True) + '">' + escape(next_label) + '</a>'
            '<a href="' + escape(study_link, quote=True) + '">Pause at this lesson · Open the Study Desk</a></nav>'
            '<details class="poker-details course-lesson-options"><summary>Optional practice and reference links</summary><div><p><a href="#lesson-reference">Read the full explanation</a></p>' + optional + '</div></details>'
            '<p class="editorial-note">Updated ' + stamp + ': ' + escape(revision) + ' Prepared with AI assistance. All scenes are fictional teaching examples. This is a self-check, not a skill score or betting recommendation.</p>')

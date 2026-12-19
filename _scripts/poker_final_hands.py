"""Connected native course-finish attempts, with the same prompts on paper."""
from fractions import Fraction
from html import escape
import json
import re

from poker_lessons import river_chip_steps, teaching_table

DATA = '_source/poker/final-hands.json'
ROUTE = '/poker/beginner-checkpoint/'
HAND_A_MINUTES = 15
CALL_PRICE_PRACTICE = '/poker/practice-room/#price-after-raise'
RIVER_SHARE_ANCHOR = 'course-hand-same-share'
RIVER_SHARE_HEADING = 'Try the same expected share in both hands'
SEATS = ['first seat', 'next seat', 'cutoff', 'button', 'small blind', 'big blind']


def round_payments(hand, stop):
    """After the flop is dealt these two fixed hands are heads-up, with no side pots."""
    hero, other = hand['hero_seat'], hand['opponent_seat']
    paid = stop['paid']
    if not stop['board_count']:
        if paid[hero] != stop['street_paid'] or max(paid) != stop['wager']:
            raise ValueError('Preflop payments must match the posted chips and wager')
        return paid
    current = [0] * len(paid)
    current[hero], current[other] = stop['street_paid'], stop['wager']
    if paid[hero] - current[hero] != paid[other] - current[other]:
        raise ValueError('The two remaining players must have matched earlier contributions')
    return current


def pot_breakdown(hand, stop, sid):
    current = round_payments(hand, stop)
    total = sum(stop['paid'])
    rows = []
    for seat, (paid, now) in enumerate(zip(stop['paid'], current, strict=True)):
        if not paid and seat != hand['hero_seat']:
            continue
        label = SEATS[seat].capitalize()
        if seat == hand['hero_seat']:
            label += ' (you)'
        elif stop['board_count'] and seat != hand['opponent_seat']:
            label += ' (folded)'
        rows.append(f'<li><strong>{label}</strong> · {paid - now} earlier + {now} this round = {paid}</li>')
    note = ('A folded player’s chips stay in the pot. Only chips you paid this round count toward matching a bet.'
            if stop['board_count'] else 'The blinds count as payments this round, even before those players act.')
    hero, other = hand['hero_seat'], hand['opponent_seat']
    if stop['board_count']:
        folded = set(range(6)) - {hero, other}
    else:
        # In both scripted openings the earlier seats fold unless they raised.
        folded = {seat for seat in range(hero) if not current[seat]}
    diagram = teaching_table(hero, current, folded, hero,
                             'Follow the seats clockwise. Paid shows this round only.',
                             earlier=total - sum(current))
    return (f'<details class="poker-details course-pot" id="{sid}-pot" data-reading-optional="true">'
            f'<summary>How did the pot reach {total}?</summary><div>'
            f'<p><strong>{total - sum(current)} from earlier rounds + {sum(current)} this round = {total}</strong></p>'
            f'<ul>{"".join(rows)}</ul><p>{note}</p>{diagram}</div></details>')


def questions(stop):
    return [stop, *stop.get('followups', [])]


def guided_questions(stop, sid):
    rows = []
    for n, part in enumerate(questions(stop), 1):
        suffix = '' if n == 1 else f'-{n}'
        rows.append(f'<li><p>{escape(part["prompt"])}</p>'
                    f'<details id="{sid}-hint{suffix}" class="step-clue"><summary>Hint for step {n}</summary>'
                    f'<div><p>{escape(part["hint"])}</p></div></details></li>')
    return ('<p><strong>Take one step at a time.</strong> Say your answer first. Open a hint only if you need it.</p>'
            '<ol class="hand-steps">' + ''.join(rows) + '</ol>'
            '<p>Close the hints and explain the whole round in your own words.</p>')


def load(root):
    data = json.loads((root / DATA).read_text(encoding='utf-8'))
    if data.get('version') != 1 or [h['id'] for h in data['hands']] != ['a', 'b']:
        raise ValueError('The final exercise needs two fixed, clearly identified hands')
    for hand in data['hands']:
        known = hand['hero'] + hand['board'] + hand['opponent']
        if [len(hand[k]) for k in ['hero', 'board', 'opponent']] != [2, 5, 2] or len(set(known)) != 9 or any(not re.fullmatch(r'[2-9TJQKA][shdc]', c) for c in known):
            raise ValueError('Each full hand needs nine distinct standard cards')
        if hand['hero_seat'] not in range(6) or hand['opponent_seat'] not in range(6) or hand['hero_seat'] == hand['opponent_seat']:
            raise ValueError('The two active seats must differ')
        if [s['board_count'] for s in hand['stops']] != [0, 3, 4, 5]:
            raise ValueError('Reveal only the board available on each betting round')
        previous = [0] * 6
        for stop in hand['stops']:
            paid = stop['paid']
            if len(paid) != 6 or any(type(n) is not int or not 0 <= n <= 100 for n in paid) or any(n < old for n, old in zip(paid, previous)):
                raise ValueError('Contributions must preserve the six original 100-chip stacks')
            previous = paid
            if any(type(stop[k]) is not int or stop[k] < 0 for k in ['street_paid', 'wager']) or stop['street_paid'] > stop['wager'] or stop['street_paid'] > paid[hand['hero_seat']]:
                raise ValueError('Current-round contributions must fit the wager and ledger')
            round_payments(hand, stop)
            for key in ['setup', 'prompt']:
                if not isinstance(stop[key], str) or not stop[key].strip():
                    raise ValueError('Every stop needs the available facts and an open prompt')
            if hand['id'] == 'a':
                extra = stop.get('followups')
                if not isinstance(extra, list) or not extra or any(
                        not isinstance(part, dict) or set(part) != {'prompt', 'hint'} for part in extra):
                    raise ValueError('Hand A needs a question and a hint for each guided step')
            elif 'followups' in stop:
                raise ValueError('Hand B is independent practice')
            seen = set(stop['answer'])
            for part in questions(stop):
                for field in ('prompt', 'hint'):
                    text = part.get(field)
                    if not isinstance(text, str) or not text.strip() or text in seen:
                        raise ValueError('Each step needs a distinct question and hint')
                    seen.add(text)
            if not stop['answer'] or any(not p.strip() for p in stop['answer']):
                raise ValueError('Each open attempt needs explained feedback')
            for index, candidate in enumerate(stop.get('candidates', [])):
                if candidate.get('label') != 'Candidate ' + chr(ord('A') + index):
                    raise ValueError('Final hands need neutral candidate labels in display order')
                cards = candidate['values']
                if len(cards) != 2 or len(set(cards)) != 2 or any(not re.fullmatch(r'[2-9TJQKA][shdc]', c) for c in cards):
                    raise ValueError('Candidate alternatives must be standard two-card holdings')
            if not stop['repairs']:
                raise ValueError('Feedback needs a precise repair')
            for url, label in stop['repairs']:
                route, anchor = url.split('#')
                source = root / '_source' / (route.strip('/') + '.html')
                if not label.strip() or not route.startswith('/poker/') or not source.is_file() or 'id="' + anchor + '"' not in source.read_text():
                    raise ValueError('Final-hand repairs must reach published lesson sections')
        final = hand['finish_paid']
        last = hand['stops'][-1]
        expected = list(last['paid'])
        expected[hand['hero_seat']] += last['wager'] - last['street_paid']
        if final != expected or any(n > 100 for n in final) or hand['winner_seat'] not in [hand['hero_seat'], hand['opponent_seat']]:
            raise ValueError('The final call and award must match the last ledger')
    return data['hands']


def paragraphs(values):
    return ''.join('<p>' + escape(value) + '</p>' for value in values)


def repeated_calls(hands):
    """Compare the original river decisions against folding under hypothetical win rates."""
    prompts = ['Imagine 20 versions of each river decision. Keep the original bets and vary the opponent’s cards. '
               'Assume no ties or fees. The win counts below are invented for practice.']
    answers = []
    for hand, wins in zip(hands, (5, 4), strict=True):
        label = 'Hand ' + hand['id'].upper()
        river = hand['stops'][-1]
        pot = sum(river['paid'])
        call = river['wager'] - river['street_paid']
        losses = 20 - wins
        net = wins * pot - losses * call
        prompts.append(f'{label} · The pot holds {pot} chips including the bet. Calling costs {call}. You win {wins} times and lose {losses}.')
        answers.append(f'{label} · {wins} wins × {pot} chips = {wins * pot} gained. '
                       f'{losses} losses × {call} chips = {losses * call} lost. '
                       f'Total versus folding = {net:+d} chips, or {net / 20:+.2f} per call.')
    prompts.append('Compared with folding every time, how many chips would each set of calls gain or lose? '
                   'How does that compare with the two scripted showdowns?')
    hint = ('Start counting at the river decision. When you win, you get your call back plus the pot already there. '
            'When you lose, only the new call costs more than folding.')
    answers.append('You lost Hand A once, yet calling gains chips in its example. You won Hand B once, yet calling loses chips in its example. '
                   'One showdown cannot tell you how often you would win. To judge the original calls, you still need evidence about which hands the opponent bets and how often.')
    return prompts, hint, answers


SPLIT_CARDS = (
    ('Your cards', ['Qh', 'Js']),
    ('Shared board', ['Kc', 'Kd', '9s', '4h', '2c']),
    ('A · 4 times', ['Qs', 'Tc']),
    ('B · 2 times', ['Qs', 'Jd']),
    ('C · 14 times', ['As', 'Ts']),
)
SPLIT_SETUP = ('Keep Hand B’s price but use these new cards. The pot holds 42 chips including the bet. '
               'Calling costs 14 and ends the hand. Two players remain, with no fees or side pots. '
               'Imagine 20 deals with this board and your cards fixed. Your opponent holds just one of A, B or C each time. '
               'The counts are invented for practice.')
SPLIT_STEPS = (
    ('Compare the cards', 'Which holding do you beat, which ties you and which beats you? Name the five cards that play.',
     'Your best five are K-K-Q-J-9. You beat A’s K-K-Q-T-9 because your jack beats the ten. '
     'B also has K-K-Q-J-9. Suits do not break the tie. C wins with K-K-A-T-9 because the ace beats your queen.'),
    ('Count the chips', 'How much do you receive in a tie? After paying for all 20 calls, are you ahead, behind or even compared with folding?',
     'The final pot is 42 + 14 = 56. A tie returns 28 chips. Subtract the 14 you paid to call and you gain 14 compared with folding. '
     'Four wins return 224 chips and two ties return 56. The other 14 calls return nothing. '
     'You receive 280 chips and pay 20 × 14 = 280. You break even. '
     'Two half pots add up to one full pot. You won outright 20% of the time but received 25% of all the chips in those pots, exactly the share needed.'),
)


def split_practice(cards):
    groups = ''.join(f'<div><p><strong>{label}</strong></p>{cards(values)}</div>'
                     for label, values in SPLIT_CARDS)
    steps = ''.join(f'<p>{question}</p><details id="split-pot-{n}"><summary>{label}</summary>'
                    f'<div><p>{answer}</p></div></details>'
                    for n, (label, question, answer) in enumerate(SPLIT_STEPS, 1))
    return ('<details class="poker-details" id="split-pot" data-reading-optional="true">'
            '<summary>Try a new river · What changes when you split the pot?</summary>'
            f'<div><p>{SPLIT_SETUP}</p><div class="course-lesson-cards">{groups}</div>{steps}</div></details>')


def outcome_review(hands):
    prompts, hint, answers = repeated_calls(hands)
    return ('<details class="poker-details" id="river-outcomes" data-reading-optional="true">'
            '<summary>After both hands · Would the same calls pay off over 20 tries?</summary><div>'
            '<div id="river-outcomes-question" tabindex="-1">' + paragraphs(prompts) + '</div>'
            '<details id="river-outcomes-hint"><summary>What counts as a gain or loss?</summary>'
            f'<div>{paragraphs([hint])}</div></details>'
            '<details id="river-outcomes-answer"><summary>Check both totals and compare the showdowns</summary>'
            f'<div>{paragraphs(answers)}</div></details></div></details>')


def compare_river_calls(hands):
    rivers = [hand['stops'][-1] for hand in hands]
    bet = rivers[0]['wager']
    pots = [sum(stop['paid']) - stop['wager'] - stop['street_paid'] for stop in rivers]
    prompt = (
        f'Start the river with {pots[0]} counters in Hand A’s pot and {pots[1]} in Hand B’s. '
        f'In this exercise the opponent bets {bet} counters in each hand, and calling ends the betting. '
        'How much of the final pot must you expect to win to break even in each hand? '
        'Explain what changes even though both calls cost the same.'
    )
    share = Fraction(18, 100)
    share_prompt = (
        f'Hand A starts the river with {pots[0]} chips in the pot and Hand B starts with {pots[1]}. '
        f'In each hand your only opponent bets {bet} chips. Calling costs {bet} chips and ends the betting. '
        'There are no fees or side pots. Assume your expected share of each '
        f'final pot is {float(share):.0%}, including any ties. How many chips does each call gain or lose '
        'on average compared with folding? Explain why the answers differ.'
    )
    workings = []
    for hand, pot in zip(hands, pots):
        label = f'Hand {hand["id"].upper()}'
        final_pot = pot + 2 * bet
        percentage = Fraction(100 * bet, final_pot)
        price = f'{percentage.numerator}%' if percentage.denominator == 1 else f'about {float(percentage):.1f}%'
        workings.append(
            f'{label}: {pot} in the pot + {bet} bet + {bet} call = {final_pot}. '
            f'The break-even share is {bet} ÷ {final_pot}, or {price}.'
        )
    return prompt, workings, share_prompt, river_share_answer(pots, bet, share)


def river_share_answer(pots, bet, share):
    facing = [pot + bet for pot in pots]
    final = [pot + bet for pot in facing]
    payouts = [pot * share for pot in final]
    gains = [f'{float(payout - bet):+.2f}'.replace('-', '−') for payout in payouts]
    rows = [
        ('Before your call', facing),
        ('After your call', final),
        (f'{float(share):.0%} of final pot', [f'{float(payout):.2f}' for payout in payouts]),
        ('Call cost', [bet, bet]),
        ('Net vs. folding', gains),
    ]
    body = ''.join(
        f'<tr><th scope="row">{label}</th><td>{a}</td><td>{b}</td></tr>'
        for label, (a, b) in rows
    )
    difference = final[1] - final[0]
    return (
        '<table class="viewer-table"><caption>Average return and cost in chips</caption>'
        '<thead><tr><th scope="col">Step</th><th scope="col">Hand A</th><th scope="col">Hand B</th></tr></thead>'
        f'<tbody>{body}</tbody></table>'
        f'<p>Subtract the {bet}-chip call from each average return. A negative result means calling '
        'loses chips compared with folding. A positive result means it gains chips.</p>'
        f'<p>Hand B has {difference} more chips in the final pot. Your share of those extra chips is '
        f'<strong>{float(share):g} × {difference} = {float(share * difference):.2f} chips</strong>. '
        f'The call costs the same in both hands, so the whole difference carries through to the result '
        f'({gains[0]} chips in Hand A and {gains[1]} chips in Hand B).</p>'
    )


HAND_A_CHECKS = {
    'Preflop': 'I counted the extra chips to call or raise and named who still acts.',
    'Flop': 'I named my best five and my draw, explained whether checking was legal and named a worse hand that might call a bet.',
    'Turn': 'I rebuilt my best five, explained what a check leaves unknown and named who acts first on the river.',
    'River': 'I named my best five and legal moves, ruled out impossible cards and divided the call by the final pot. I explained what else I need to judge the call.',
}

FINISH = 'If you can explain all four rounds on your own, you’ve finished the core course. You can stop here.'
TAKEAWAY = 'Keep one idea for your next hand. “Before I ___, I’ll check ___ because ___.”'
SKILL_PRACTICE = {
    'one': 'Count the chips I still owe',
    'two': 'Work out who acts next',
    'three': 'Tell a made hand from a draw',
    'four': 'Find the break-even price of a call',
    'five': 'Rule out impossible cards',
    'six': 'Explain why I would bet',
}


SEAT_TITLE = 'Optional practice · Take the big blind'
SEAT_SETUP = ('Start a fresh six-player hand with the same ace and ten of hearts. You posted the big blind of 2. '
              'The first three players fold, the button calls 2 and the small blind folds after posting 1. '
              'There are 5 chips in the pot. Action is on you.')
SEAT_PROMPT = ('Can you see the flop without adding chips? How much would you add to raise to 6 instead? '
               'If you check, who acts first on the flop, and why?')
SEAT_ANSWER = ('Check to see the flop. The button matched your 2, so you owe 2 − 2 = 0. '
               'Posting the blind put chips in the pot but left you a turn to act.',
               'A raise to 6 costs 6 − 2 = 4 more. In Hand A you were on the button and had paid nothing, '
               'so the same raise cost all 6.',
               'If you check, you act again first on the flop. Preflop action ends with your check. '
               'The flop starts with the first active player clockwise from the button. The small blind folded, so that’s you.')


def seat_practice():
    return (f'<details class="poker-details" id="hand-a-seat"><summary>{SEAT_TITLE}</summary>'
            f'<div><p>{SEAT_SETUP}</p><p><strong>{SEAT_PROMPT}</strong></p>'
            '<details id="hand-a-seat-answer"><summary>Check the cost and action order</summary>'
            f'<div>{paragraphs(SEAT_ANSWER)}</div></details></div></details>')


def hand_a_review(hand):
    if hand['id'] != 'a' or [stop['street'] for stop in hand['stops']] != list(HAND_A_CHECKS):
        raise ValueError('The finish check must follow the four rounds of Hand A')
    rows = ''.join(
        f'<li><strong>{street}</strong> · {escape(skill)} '
        f'<a href="{ROUTE}#course-hand-a-{street.lower()}-decision" target="_blank" rel="noopener">'
        f'Retry {street.lower()} (new tab)</a></li>'
        for street, skill in HAND_A_CHECKS.items())
    practice = ''.join(
        f'<a href="{ROUTE}#situation-{key}" target="_blank" rel="noopener">{escape(skill)} (new tab)</a>'
        for key, skill in SKILL_PRACTICE.items())
    return ('<aside class="course-stop" aria-label="End of the core course">'
            '<h3 id="course-hand-review" tabindex="-1">Can I explain Hand A on my own?</h3>'
            '<p>Cover the answers. Mark each round “on my own” or “try again” on paper. '
            'Judge your reasoning before you saw the result. You’re done when you can explain all four independently.</p>'
            f'<ol>{rows}</ol>'
            '<p><strong>Still unsure?</strong> Retry the first round that gave you trouble. '
            'Compare your reasoning with the explanation and write one correction.</p>'
            '<details id="finish-practice" data-reading-optional="true">'
            '<summary>Remember the answer? Try a different question</summary><div>'
            '<p>Pick one skill. Explain the new situation before revealing the answer. '
            'Then come back to this tab and explain the original round again.</p>'
            f'<nav aria-label="Practice one skill from Hand A">{practice}</nav></div></details>'
            f'<div class="course-wrap"><p><strong>{FINISH}</strong></p><p>{TAKEAWAY}</p>'
            f'<p>Optional for another day · <a href="{ROUTE}#course-hand-b-title" target="_blank" rel="noopener">'
            'Try Hand B from the small blind (new tab)</a>. '
            'What changes when you’ve already put chips in?</p></div></aside>')


TURN_CHANGE = 'For this exercise only, replace the five of hearts on the turn with the ace of hearts. Which candidate is now impossible? Compare your best five with the remaining candidate’s. Which card decides it?'
TURN_FEEDBACK = ('Candidate B would need the ace of hearts already on the board. '
                 'Against Candidate A, both flushes start with the shared ace. Compare the next card. '
                 'Your A-K-Q-8-3 beats A-J-T-8-3 because the king beats the jack. '
                 'With two flushes, compare the cards from highest to lowest until a rank differs.')
TURN_RESET = 'Return to the original five of hearts before continuing to the river.'


def turn_change(hand, cards):
    board = hand['board'][:3] + ['Ah']
    return ('<details class="poker-details" id="hand-b-turn-change" data-reading-optional="true">'
            '<summary>Optional · Change one turn card</summary><div>'
            f'<p>{TURN_CHANGE}</p><div class="course-lesson-cards">'
            f'<div><p><strong>Your cards</strong></p>{cards(hand["hero"])}</div>'
            f'<div><p><strong>Changed board</strong></p>{cards(board)}</div>'
            + ''.join(f'<div><p><strong>{escape(c["label"])}</strong></p>{cards(c["values"])}</div>'
                      for c in hand['stops'][2]['candidates']) +
            '</div><details id="hand-b-turn-change-answer"><summary>Check the changed turn</summary>'
            f'<div><p>{TURN_FEEDBACK}</p></div></details><p><strong>{TURN_RESET}</strong></p></div></details>')


def render(root, cards):
    hands = load(root)
    panels = []
    for hand in hands:
        hid = 'course-hand-' + hand['id']
        stops = []
        for number, stop in enumerate(hand['stops'], 1):
            sid = hid + '-' + stop['street'].lower()
            board = cards(hand['board'][:stop['board_count']]) if stop['board_count'] else '<p>No shared cards yet.</p>'
            groups = '<div class="course-lesson-cards"><div><p><strong>Your cards</strong></p>' + cards(hand['hero']) + '</div><div><p><strong>Shared board so far</strong></p>' + board + '</div></div>'
            if stop.get('candidates'):
                groups += '<p>Compare these separate candidate holdings. Their frequencies are not supplied.</p><div class="course-lesson-cards">' + ''.join('<div><p><strong>' + escape(c['label']) + '</strong></p>' + cards(c['values']) + '</div>' for c in stop['candidates']) + '</div>'
            counts = [('Pot now', sum(stop['paid'])), ('Your chips paid this round', stop['street_paid']), ('Wager to match this round', stop['wager'])]
            state = '<dl class="course-counters">' + ''.join('<div><dt>' + label + '</dt><dd>' + str(value) + '</dd></div>' for label, value in counts) + '</dl>'
            state += '<p>Counters behind: you ' + str(100 - stop['paid'][hand['hero_seat']]) + '; ' + SEATS[hand['opponent_seat']] + ' ' + str(100 - stop['paid'][hand['opponent_seat']]) + '.</p>'
            state += pot_breakdown(hand, stop, sid)
            decision = f'Hand {hand["id"].upper()} · {number}. {stop["street"]}'
            content = f'<h4 id="{sid}-decision" tabindex="-1">{escape(decision)}</h4><p>' + escape(stop['setup']) + '</p>' + groups + state
            if hand['id'] == 'a':
                content += guided_questions(stop, sid)
            else:
                content += '<p><strong>Explain before opening the feedback:</strong> ' + escape(stop['prompt']) + '</p>'
                content += (f'<details class="poker-details course-final-hint" id="{sid}-hint" data-reading-optional="true">'
                            f'<summary>Hint for the {stop["street"].lower()} decision</summary>'
                            f'<div><p>{escape(stop["hint"])}</p><p>Close the hint and try explaining the decision again.</p></div></details>')
            reviews = ' · '.join(
                f'<a href="{escape(url, quote=True)}" target="_blank" rel="noopener">{escape(label)} (new tab)</a>'
                for url, label in stop['repairs'])
            price = ''
            if stop['street'] == 'River':
                if stop['street_paid']:
                    raise ValueError('The closing call diagram assumes no earlier river payment')
                price = river_chip_steps(sum(stop['paid']) - stop['wager'], stop['wager'])
            content += (f'<details class="poker-details course-final-answer" id="{sid}-answer">'
                        f'<summary>Compare your {stop["street"].lower()} explanation</summary><div>'
                        + paragraphs(stop['answer']) + price +
                        f'<p><strong>Review a step</strong> · {reviews}</p>'
                        '<p>Close the lesson tab to return here. Then explain the same decision without looking at the feedback.</p>'
                        f'<p><a href="{ROUTE}#{sid}-decision" target="_blank" rel="noopener">'
                        f'Retry Hand {hand["id"].upper()} · {stop["street"].lower()} with answers closed (new tab)'
                        '</a></p></div></details>')
            if hand['id'] == 'b' and stop['street'] == 'Turn':
                content += turn_change(hand, cards)
            if number == 1:
                stops.append('<section class="course-final-stop" id="' + sid + '">' + content + '</section>')
            else:
                stops.append('<details class="poker-details course-final-street" id="' + sid + '"><summary>Continue to the ' + stop['street'].lower() + ' after your explanation</summary><div>' + content + '</div></details>')
        review_link = '<p><a href="#course-hand-review">Check my reasoning across all four rounds</a></p>' if hand['id'] == 'a' else '<p><a href="#river-outcomes-question">Test the original bets over 20 calls</a></p>'
        ending = '<details class="poker-details course-final-ending" id="' + hid + '-ending"><summary>After all four explanations: reveal the scripted result</summary><div>' + cards(hand['opponent']) + paragraphs(hand['ending']) + review_link + '</div></details>'
        content = '<h3 id="' + hid + '-title">' + escape(hand['title']) + '</h3>' + ''.join(stops) + ending
        if hand['id'] == 'b':
            content += outcome_review(hands) + split_practice(cards)
        panels.append(('<section aria-labelledby="' + hid + '-title">' + content + '</section>') if hand['id'] == 'a' else '<details class="poker-details course-final-return" id="' + hid + '"><summary>Optional practice · Try Hand B on a later visit</summary><div>' + content + '</div></details>')
    prompt, workings, share_prompt, share_answer = compare_river_calls(hands)
    comparison = (
        '<section class="viewer-example" aria-labelledby="course-hand-call-comparison">'
        '<h2 id="course-hand-call-comparison">Compare the two river call prices</h2>'
        '<p>Try this after Hand B.</p>' + paragraphs([prompt]) +
        '<details class="poker-details" id="course-hand-call-comparison-answer"><summary>Check both call prices</summary><div>'
        + paragraphs(workings) +
        '<p>The same call needs a smaller share of a larger final pot. To judge a call, you still need an estimate of '
        'the share your hand can win against the opponent’s possible hands, including ties.</p>'
        '<p><a href="/poker/turn-and-river-decisions/#catching-a-bluff">Revisit the river call explanation</a>, '
        f'or <a href="{CALL_PRICE_PRACTICE}">practice a river call after you’ve already bet</a>.</p></div></details>'
        f'<h3 id="{RIVER_SHARE_ANCHOR}">{RIVER_SHARE_HEADING}</h3>' + paragraphs([share_prompt]) +
        f'<details class="poker-details" id="{RIVER_SHARE_ANCHOR}-hint">'
        '<summary>Hint for choosing the right pot</summary>'
        '<div><p>Add the opponent’s bet and your call to the starting pot. Multiply that final pot by '
        'your expected share to find the average amount you get back. Subtract the cost of calling once '
        'to compare with folding.</p></div></details>'
        f'<details class="poker-details" id="{RIVER_SHARE_ANCHOR}-answer">'
        '<summary>Check what each call gains or loses</summary>'
        f'<div>{share_answer}</div></details></section>'
    )
    return ('<section class="course-final" aria-labelledby="course-hand"><h2 id="course-hand">Finish with a complete hand.</h2>'
            f'<p class="course-pace"><strong>Allow {HAND_A_MINUTES} minutes</strong> · Visit 4 of 4</p>'
            '<p>Close the lessons and try Hand A. Take a couple of minutes at each stop to say or write your reason before opening feedback. Then continue to the next street. Later cards and the result start closed so you can reason from what is known at that moment. These are fixed fictional lines, not recommended betting sequences.</p>'
            '<p>Both hands use six players, 100 counters each, blinds of 1 and 2, no antes, fees, side pots or prize effects. Clockwise preflop order: first seat, next seat, cutoff, button, small blind, big blind. Each hand starts fresh. A pot shown at a decision includes chips already wagered.</p>'
            '<p><a href="/downloads/poker-beginner-study-card.txt" download>Keep the prompts in the study card (TXT)</a> or use paper. Keep your first explanation, one correction and one question. Answers stay with you; this exercise has no form, saved progress or automatic grade. Opening a panel does not establish that you understood it.</p>'
            + panels[0] + hand_a_review(hands[0]) + seat_practice() + panels[1] +
            '<p>For more practice, use the <a href="#next-step">six-skill repair table</a> to choose a question. '
            'Once you remember both hands, try unfamiliar examples. These exercises do not establish profitable play or readiness to risk money.</p></section>'
            + comparison)


def workbook(root):
    lines = ['', 'CONNECTED FINAL HANDS', 'Attempt Hand A after the six lessons. Try Hand B on a later visit.',
             'Explain each stop before looking at feedback or later streets.',
             'Six players each start with 100 counters, blinds 1/2, no antes, fees or prize effects.',
             'Seat order: first seat, next seat, cutoff, button, small blind, big blind.',
             'Card codes: A ace, K king, Q queen, J jack, T ten; h hearts, d diamonds, c clubs, s spades.',
             'The scripted actions are teaching facts, not recommended strategy. These two hands are fixed.', '']
    hands = load(root)
    for hand in hands:
        lines += [hand['title'], 'Your cards: ' + ' '.join(hand['hero'])]
        for stop in hand['stops']:
            anchor = 'course-hand-' + hand['id'] + '-' + stop['street'].lower()
            lines += ['', stop['street'], stop['setup'], 'Board so far: ' + (' '.join(hand['board'][:stop['board_count']]) or 'none'),
                      'Pot now: ' + str(sum(stop['paid'])) + '; your chips paid this round: ' + str(stop['street_paid']) + '; wager to match: ' + str(stop['wager'])]
            for candidate in stop.get('candidates', []):
                lines.append(candidate['label'] + ': ' + ' '.join(candidate['values']))
            if hand['id'] == 'a':
                lines.extend(f'{n}. {part["prompt"]}' for n, part in enumerate(questions(stop), 1))
            else:
                lines.append(stop['prompt'])
            lines += ['My first explanation:', 'One correction after comparing:', 'Compare: https://nolankido.com' + ROUTE + '#' + anchor + '-answer']
            if hand['id'] == 'b' and stop['street'] == 'Turn':
                lines += ['', 'OPTIONAL · CHANGE ONE TURN CARD', TURN_CHANGE, 'My comparison: ________________________',
                          'Check https://nolankido.com' + ROUTE + '#hand-b-turn-change-answer', TURN_RESET]
        lines += ['', 'My explanation before the result:', 'One thing the result shows; one thing it does not establish:',
                  'Reveal only afterward: https://nolankido.com' + ROUTE + '#course-hand-' + hand['id'] + '-ending', '']
        if hand['id'] == 'a':
            lines += ['HAND A SELF-CHECK', 'Explain each round with the answers closed. Mark one box per round.']
            for street, skill in HAND_A_CHECKS.items():
                lines += [street + '    [ ] On my own    [ ] Try again', skill,
                          'Retry https://nolankido.com' + ROUTE + '#course-hand-a-' + street.lower() + '-decision', '']
            lines += ['First round to retry: __________    One correction: _________________________',
                      'For a different question, pick one skill and explain it before revealing the answer.']
            for key, skill in SKILL_PRACTICE.items():
                lines += [skill, 'https://nolankido.com' + ROUTE + '#situation-' + key]
            lines += ['', FINISH, TAKEAWAY, 'Hand B is optional. Try it another day from the small blind.', '',
                      SEAT_TITLE, SEAT_SETUP, SEAT_PROMPT,
                      'My action: ______    Extra chips to raise: ______    First on the flop: ______',
                      'My reason: ___________________________________________________________',
                      'Check https://nolankido.com' + ROUTE + '#hand-a-seat-answer', '']
    prompt, _, share_prompt, _ = compare_river_calls(hands)
    lines += ['AFTER BOTH HANDS · 20 RIVER CALLS', *repeated_calls(hands)[0],
              'Hand A    Gains ______    Losses ______    Total versus folding ______',
              'Hand B    Gains ______    Losses ______    Total versus folding ______',
              'What can one showdown tell me? ____________________________________',
              'Check https://nolankido.com' + ROUTE + '#river-outcomes-answer', '']
    lines += ['TRY A NEW RIVER · SPLIT POTS', SPLIT_SETUP,
              *[label + '    ' + ' '.join(values) for label, values in SPLIT_CARDS]]
    for n, (_, question, _) in enumerate(SPLIT_STEPS, 1):
        lines += [question, 'My reasoning: _________________________________________________',
                  'Check https://nolankido.com' + ROUTE + '#split-pot-' + str(n), '']
    lines += ['COMPARE THE TWO RIVER CALL PRICES', 'Try this after Hand B.', prompt,
              'Hand A’s break-even share:', 'Hand B’s break-even share:', 'What made the prices differ:',
              'Compare: https://nolankido.com' + ROUTE + '#course-hand-call-comparison',
              'Practice a river call after a raise at https://nolankido.com' + CALL_PRICE_PRACTICE, '',
              RIVER_SHARE_HEADING.upper(), share_prompt,
              'Hand A    Final pot ______    Average return ______    Gain or loss ______',
              'Hand B    Final pot ______    Average return ______    Gain or loss ______',
              'Why the same share leads to different answers:',
              'Compare: https://nolankido.com' + ROUTE + '#' + RIVER_SHARE_ANCHOR, '',
              'Without looking, I could explain:', 'One repair and the section to revisit:', 'On my later attempt, what changed:',
              'These are self-check notes, not a skill score. No answers are sent to the website.', '']
    return '\n'.join(lines)

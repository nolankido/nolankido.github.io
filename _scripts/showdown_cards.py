"""Optional print export. Run with Python, ReportLab and DejaVu Sans installed."""
from html.parser import HTMLParser
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://nolankido.com/poker/hand-rankings/#answer-'
HAND_TWO_RIVER = ('2♠', 'A♥ A♦ K♣ K♦ 7♥', 'A♥ A♦ K♣ K♦ 5♠')
KEY = [
    ('A wins', 'Q Q A 9 7', 'Q Q J 9 7', 'Both have queens. The ace beats the jack at the first kicker.'),
    ('Split pot', 'A A K K Q', 'A A K K Q', 'Both play the board. Q beats 7 and 5.'),
    ('A wins', 'A A A K K', 'K K K A A', 'Compare the three of a kind first. Three aces outrank three kings.'),
    ('B wins', '5 4 3 2 A', '7 6 5 4 3', 'The ace plays low. A seven-high straight beats a five-high straight.'),
    ('A wins', 'J 10 9 8 7', '10 9 8 7 6', 'A replaces the six with a jack. B’s ace cannot extend the straight.'),
    ('Split pot', 'J 10 9 8 7', 'J 10 9 8 7', 'Both improve the board. The jacks have different suits but the same rank.'),
]


class Deals(HTMLParser):
    def __init__(self):
        super().__init__()
        self.hands = []
        self.variants = []

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        if a.get('class') == 'viewer-matchup' or a.get('id') == 'board-straight-check':
            for b in ('data-b', 'data-b-variant'):
                if b in a:
                    group = self.variants if tag == 'aside' else self.hands
                    group.append((a['data-board'], a['data-a'], a[b]))


def deals():
    parser = Deals()
    parser.feed((ROOT / '_source/poker/hand-rankings.html').read_text(encoding='utf-8'))
    return parser.hands + parser.variants


def export():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor
    from reportlab.lib.utils import simpleSplit

    for font, suffix in [('body', ''), ('bold', '-Bold')]:
        pdfmetrics.registerFont(TTFont(font, 'DejaVuSans' + suffix + '.ttf'))
    c = Canvas(str(ROOT / 'downloads/poker-showdown-cards.pdf'), pagesize=(612, 792), invariant=1)
    c.setTitle('Who wins? Six Texas Hold’em showdown cards')
    c.setAuthor('Nolan Kido')
    ink, green, red = '#132821', '#12624C', '#AF2935'

    def label(x, y, text, size=10, font='body', color=ink):
        c.setFont(font, size)
        c.setFillColor(HexColor(color))
        c.drawString(x, y, text)

    def cards(x, y, hand):
        for code in hand.split():
            c.setStrokeColor(HexColor('#94A89F'))
            c.roundRect(x, y, 36, 35, 4)
            suit = '♠♥♦♣'['shdc'.index(code[1])]
            rank = '10' if code[0] == 'T' else code[0]
            text = rank + suit
            label(x + (36 - pdfmetrics.stringWidth(text, 'bold', 12))/2, y+13,
                  text, 12, 'bold', red if code[1] in 'hd' else ink)
            x += 42

    for key in (False, True):
        label(30, 753, 'NOLAN KIDO     /     TEXAS HOLD’EM                                      ' +
              ('02     ANSWER KEY' if key else '01     PRACTICE'), 10, 'bold', green)
        label(30, 717, 'Compare the best five' if key else 'Who wins the pot?', 26, 'bold')
        label(30, 696, 'Read each row from left to right. Matching ranks in the same category split the pot.'
              if key else 'Cut along the lines. Choose A, B or split, then name each player’s best five cards.', 11)
        for number, (deal, answer) in enumerate(zip(deals(), KEY, strict=True), 1):
            board, a, b = deal
            x = 30 + ((number-1) % 2) * 276
            y = 472 - ((number-1) // 2) * 211
            c.setStrokeColor(HexColor('#899990'))
            c.setLineWidth(.6)
            c.setDash(3, 3)
            c.rect(x, y, 276, 211)
            c.setDash()
            x += 16
            label(x, y+185, f'HAND   0{number}', 10, 'bold', green)
            if key:
                title, first, second, reason = answer
                label(x, y+154, title, 19, 'bold')
                for dy, player, ranks in [(128, 'A', first), (106, 'B', second)]:
                    label(x, y+dy, player, 11, 'bold', green)
                    label(x+24, y+dy, '   '.join(ranks.split()), 13, 'bold')
                for i, line in enumerate(simpleSplit(reason, 'body', 10.5, 242)):
                    label(x, y+81-i*15, line, 10.5)
                if number == 2:
                    river, hand_a, hand_b = HAND_TWO_RIVER
                    label(x, y+64, f'Change only Q♠ to {river}. A wins.', 10.5, 'bold', green)
                    label(x, y+48, 'A    ' + hand_a.replace(' ', '  '), 11, 'bold')
                    label(x, y+33, 'B    ' + hand_b.replace(' ', '  '), 11, 'bold')
            else:
                label(x, y+162, 'BOARD', 9, 'bold')
                cards(x, y+119, board)
                for offset, name, hand in [(0, 'PLAYER A', a), (130, 'PLAYER B', b)]:
                    label(x+offset, y+101, name, 9, 'bold')
                    cards(x+offset, y+59, hand)
                label(x, y+36, 'A wins     /     B wins     /     Split pot', 10, 'bold')
            label(x, y+14, (URL + str(number)).removeprefix('https://'), 9, 'body', green)
            c.linkURL(URL + str(number), (x, y+6, x+245, y+29), relative=0)
        label(30, 29, 'NOLANKIDO.COM     /     Fictional hands. One pot, two eligible players. Use away from play.', 9)
        c.showPage()
    c.save()


if __name__ == '__main__':
    export()

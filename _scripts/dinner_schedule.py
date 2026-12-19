"""Optional one-page kitchen handout. Requires ReportLab and DejaVu Sans."""
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
URL = 'https://nolankido.com/ai-in-real-life/#dinner-plan-check'


def export():
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.pdfgen.canvas import Canvas
    from reportlab.lib.colors import HexColor

    for font, suffix in [('body', ''), ('bold', '-Bold')]:
        pdfmetrics.registerFont(TTFont(font, 'DejaVuSans' + suffix + '.ttf'))
    c = Canvas(str(ROOT / 'downloads/dinner-schedule.pdf'), pagesize=(612, 792), invariant=1)
    c.setTitle('Dinner with a busy oven | AI in real life')
    c.setAuthor('Nolan Kido')
    ink, green, red = '#142820', '#0B624E', '#9E3820'

    def label(x, y, text, size=12, font='body', color=ink):
        if x + pdfmetrics.stringWidth(text, font, size) > 574:
            raise ValueError(text)
        c.setFillColor(HexColor(color))
        c.setFont(font, size)
        c.drawString(x, y, text)

    def rule(y):
        c.setStrokeColor(HexColor('#93AAA1'))
        c.line(40, y, 572, y)

    label(40, 745, 'NOLAN KIDO     /     AI IN REAL LIFE', 11, 'bold', green)
    label(443, 745, 'KITCHEN COPY', 11, 'bold', green)
    rule(731)
    label(40, 689, 'Dinner with a busy oven', 32, 'bold')
    label(40, 661, 'Fictional schedule  •  All times p.m.  •  Guests arrive at 7:30', 13)
    label(40, 623, 'For a 7:30 main, the dish must go in by 6:55.', 16, 'bold', red)
    label(40, 601, 'The oven is occupied until 7:00. Serve the salad first if that works.', 12)
    for i, (time, task) in enumerate([
        ('6:10', 'Keep the finished salad chilled. Set a 50-minute timer.'),
        ('7:00', 'If the oven is ready at recipe temperature, bake for 25 min.'),
        ('7:25', 'Check doneness. When done, start a 10-minute rest.'),
        ('7:30', 'Serve the salad. Leave the main to rest.'),
        ('7:35', 'Serve the main after its full rest.')]):
        y = 558 - 42 * i
        rule(y + 22)
        c.setStrokeColor(HexColor(ink))
        c.rect(41, y - 1, 12, 12)
        label(68, y, time, 15, 'bold', green)
        label(133, y, task)
    rule(370)
    label(40, 335, 'Still waiting at 7:00?', 20, 'bold')
    label(40, 309, 'Start from the actual oven-ready time. Keep the full bake and rest.')
    label(40, 283, '7:15 ready   +   25 min bake   =   7:40 done   +   10 min rest   =   7:50 serve', 12, 'bold', green)
    label(40, 257, 'Tell guests the new time. If the dish needs longer, move dinner later.')
    label(40, 212, 'YOUR TURN', 11, 'bold', green)
    label(40, 185, 'Oven ready __________    + bake ______ min    + rest ______ min')
    label(40, 151, 'Actual finish __________    Earliest serving __________    First course __________')
    rule(120)
    label(40, 95, 'Follow your recipe and check doneness separately. Times are estimates.', 11)
    label(40, 64, URL, 11, 'bold', green)
    c.linkURL(URL, (40, 58, 425, 80))
    c.showPage()
    c.save()


if __name__ == '__main__':
    export()

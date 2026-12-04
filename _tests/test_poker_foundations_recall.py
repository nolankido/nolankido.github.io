"""Local native recall feedback and validation tests; no website build required."""
from html.parser import HTMLParser
from pathlib import Path
import sys
import unittest

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / '_scripts'))
import poker_foundations_recall as recall


class Markup(HTMLParser):
    def __init__(self, html):
        super().__init__(convert_charrefs=True)
        self.tags = []
        self.feed(html)
        self.close()

    def handle_starttag(self, tag, attrs):
        self.tags.append((tag, dict(attrs)))


class RecallTests(unittest.TestCase):
    def test_two_to_four_distinct_points(self):
        for count in (2, 3, 4):
            points = ['Point ' + str(i) for i in range(count)]
            self.assertEqual(recall.validate(points), points)
            self.assertEqual(recall.render(points).count('<li>'), count)

    def test_invalid_feedback_is_rejected(self):
        for points in (None, 'One point', [], ['One'], ['A','B','C','D','E'],
                       ['A', 7], ['A','  '], ['A','B\nC'], ['A','a  '],
                       ['One two','  ONE  TWO  ']):
            with self.subTest(points=points), self.assertRaises(ValueError):
                recall.render(points)

    def test_native_closed_disclosure(self):
        html = recall.render(['First point','Second point'])
        parsed = Markup(html).tags
        self.assertEqual([a for t,a in parsed if t=='details'],
                         [{'class':'poker-details pf-recall-check'}])
        self.assertEqual(sum(t=='summary' for t,a in parsed), 1)
        self.assertIn('Compare your recall', html)
        self.assertNotIn('Check your explanation', html)
        self.assertFalse(any(t in {'script','form','input','iframe','button'} for t,a in parsed))
        self.assertIn('No score or completion mark is recorded here.', html)

    def test_feedback_is_escaped_and_ordered(self):
        html = recall.render(['<script>alert(1)</script>', 'A & B'])
        self.assertIn('&lt;script&gt;alert(1)&lt;/script&gt;', html)
        self.assertIn('A &amp; B', html)
        self.assertLess(html.index('&lt;script&gt;'), html.index('A &amp; B'))
        self.assertNotIn('<script>', html)


if __name__ == '__main__':
    unittest.main()

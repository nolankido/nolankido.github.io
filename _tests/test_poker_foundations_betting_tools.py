"""Validate shared-rule settlements, authored ledgers and native markup."""
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_betting_tools as p
import poker_course

class Markup(HTMLParser):
    def __init__(self,html):
        super().__init__();self.ids=[];self.bet=[];self.pots=[];self.controls=[];self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if 'data-pfb-bet' in a:self.bet.append(json.loads(a['data-pfb-bet']))
        if 'data-pfb-pot' in a:self.pots.append(json.loads(a['data-pfb-pot']))
        if 'data-pfb-controls' in a:self.controls.append(a)

class BettingToolsTests(unittest.TestCase):
    def test_settled_examples(self):
        d=p.load(ROOT)
        for c in d['settlement']:
            result,rows,ranks=p.settlement(c)
            self.assertEqual(result,c['expected'])
            self.assertEqual(sum(result['awards'])+sum(result['refunds']),sum(c['paid']))
            for row in rows:self.assertEqual(sum(row['distribution'].values()),row['amount'])
        self.assertEqual(d['settlement'][4]['expected']['awards'],[76,77,0])
        self.assertEqual(d['settlement'][9]['expected']['awards'],[52,51,52,0])
    def test_corruption(self):
        c=p.load(ROOT)['settlement'][0]
        for mutate in [lambda d:d['board'].pop(),lambda d:d['holdings'][0].__setitem__(0,d['board'][0]),lambda d:d.update(button=5),lambda d:d['paid'].__setitem__(0,-1),lambda d:d.update(folded=[True,True]),lambda d:d['expected']['awards'].__setitem__(0,999)]:
            bad=deepcopy(c);mutate(bad)
            with self.assertRaises(ValueError):p.settlement(bad)
    def test_markup_and_scope(self):
        html=p.render(ROOT,poker_course.cards);m=Markup(html)
        self.assertEqual((len(m.bet),len(m.pots),len(m.controls)),(10,10,20))
        self.assertTrue(all('hidden' in a for a in m.controls))
        self.assertEqual(len(m.ids),len(set(m.ids)))
        self.assertIn('pf-betting-simulator',m.ids);self.assertIn('pf-side-pot-simulator',m.ids)
        self.assertNotIn('<form',html);self.assertNotIn('<script',html)
        self.assertIn(p.JS,p.head({'path':p.ROUTE},ROOT))
        self.assertEqual(p.head({'path':'/poker/study/'},ROOT),'')
        for path in ('_scripts/poker_foundations_v2.py','_scripts/poker_beginner_path.py','_source/poker/beginner-practice.html'):
            s=(ROOT/path).read_text(encoding='utf-8')
            self.assertIn('#pf-betting-simulator',s);self.assertIn('#pf-side-pot-simulator',s)
if __name__=='__main__':unittest.main()

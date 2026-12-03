"""Independent build-time frame and rendering regression checks."""
import json
import sys
import unittest
from copy import deepcopy
from pathlib import Path
from html.parser import HTMLParser
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_guided_replays as p
import poker_course

class Markup(HTMLParser):
    def __init__(self,html):
        super().__init__();self.ids=[];self.frames=[];self.controls=[];self.replays=[]
        self.feed(html)
    def handle_starttag(self,tag,attrs):
        a=dict(attrs)
        if 'id' in a:self.ids.append(a['id'])
        if 'data-pfgr-frame' in a:self.frames.append(a)
        if 'data-pfgr-controls' in a:self.controls.append(a)
        if 'data-pfgr' in a:self.replays.append(a)

class GuidedReplayTests(unittest.TestCase):
    def test_ledgers_and_complete_deals(self):
        d=p.load(ROOT);hands=d['hands']+d['tournament']['hands']
        self.assertEqual(sum(len(h['frames']) for h in hands),70)
        self.assertEqual(sum(sum(len(r) for r in h['rounds']) for h in hands),40)
        for h in hands:
            self.assertEqual(p.validate_hand(h),h)
            self.assertEqual(h['frames'][-1]['behind'],h['expected']['final'])
            self.assertEqual(sum(h['frames'][-1]['behind']),sum(h['stacks']))
            self.assertEqual(p.settlement(h,h['frames'][-2])[0],h['expected'])
        self.assertEqual([h['expected']['final'] for h in d['tournament']['hands']],[[69,59,52],[125,55,0],[180,0]])
    def test_corrupt_replays(self):
        h=p.load(ROOT)['hands'][1]
        for mutate in [
          lambda x:x['holdings'][0].__setitem__(0,x['board'][0]),
          lambda x:x['frames'][1].update(actor='A'),
          lambda x:x['frames'][0].update(legal=['check']),
          lambda x:x['frames'][1]['behind'].__setitem__(0,0),
          lambda x:x['frames'][-1]['awards'].__setitem__(0,0),
          lambda x:x['frames'][0].update(visible=3),
          lambda x:x['rounds'][0][0].__setitem__(1,'check'),
          lambda x:x['frames'][2].update(terminal=None),
          lambda x:x['expected']['final'].__setitem__(0,0),
          lambda x:x['frames'].pop(1)
        ]:
            bad=deepcopy(h);mutate(bad)
            with self.assertRaises(ValueError):p.validate_hand(bad)
        d=p.load(ROOT)
        for mutate in [lambda x:x['tournament']['levels'][1].update(previousBB=8),
                       lambda x:x['tournament']['levels'][1].update(eliminated=['A'])]:
            bad=deepcopy(d);mutate(bad)
            with self.assertRaises(ValueError):p.validate(bad)
    def test_markup_and_integration(self):
        d=p.load(ROOT);h=d['hands'][0];html=p.render(ROOT,poker_course.cards);m=Markup(html)
        self.assertEqual((len(m.replays),len(m.controls),len(m.frames)),(5,5,76))
        self.assertTrue(all('hidden' in a for a in m.controls))
        self.assertTrue(all('hidden' not in a for a in m.frames))
        self.assertEqual(len(m.ids),len(set(m.ids)))
        self.assertIn('pf-guided-table',m.ids);self.assertIn('pf-tournament-simulator',m.ids)
        self.assertNotIn('<form',html);self.assertNotIn('<script',html)
        first=p.frame_view(h,h['frames'][0],lambda cards:','.join(cards))
        self.assertNotIn('Kh,Kc',first);self.assertNotIn('Ah,8s,3d',first)
        last=p.frame_view(h,h['frames'][-1],lambda cards:','.join(cards))
        self.assertNotIn('Kh,Kc',last);self.assertIn('without a showdown',last)
        self.assertIn(p.JS,p.head({'path':p.ROUTE},ROOT))
        self.assertEqual(p.head({'path':'/poker/study/'},ROOT),'')
        for path in ('_scripts/poker_foundations_v2.py','_scripts/poker_beginner_path.py','_source/poker/beginner-practice.html'):
            s=(ROOT/path).read_text(encoding='utf-8')
            self.assertIn('#pf-guided-table',s);self.assertIn('#pf-tournament-simulator',s)
if __name__=='__main__':unittest.main()

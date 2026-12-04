"""Check versioned inventory, stable question IDs, and draft review boundary."""
from copy import deepcopy
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_v2 as pf
import poker_foundations_bank_audit as audit
from poker_foundations_module1_audit import scenario_key

class BankAuditTests(unittest.TestCase):
    def test_report_matches_validated_bank(self):
        catalog,bank=pf.load(ROOT)
        report=audit.coverage(catalog,bank)
        self.assertEqual(report,json.loads((ROOT/audit.REPORT).read_text(encoding='utf-8')))
        self.assertEqual(report['summary']['allocated'],300)
        self.assertEqual(report['summary']['authored'],300)
        self.assertEqual(report['summary']['draft'],300)
        self.assertEqual(report['summary']['nonDraftRecords'],0)
        self.assertEqual([m['authored'] for m in report['modules']],[70,60,45,45,50,30])
        tags=json.loads((ROOT/'_reports/poker-foundations/t17a-review-focus.json').read_text(encoding='utf-8'))
        ids={q['id'] for l in bank['lessons'][:5] for q in l['questions']}
        self.assertEqual(len(tags),32);self.assertEqual(len(set(tags.values())),32)
        self.assertLessEqual(set(tags),ids)
        btags=json.loads((ROOT/'_reports/poker-foundations/t17b-review-focus.json').read_text(encoding='utf-8'))
        bids={q['id'] for l in bank['lessons'][5:10] for q in l['questions']}
        self.assertEqual(len(btags),26);self.assertEqual(len(set(btags.values())),26)
        self.assertLessEqual(set(btags),bids)
        self.assertFalse(set(tags)&set(btags))
        ctags=json.loads((ROOT/'_reports/poker-foundations/t17c-review-focus.json').read_text(encoding='utf-8'))
        cids={q['id'] for l in bank['lessons'][10:15] for q in l['questions']}
        self.assertEqual(len(ctags),15);self.assertEqual(len(set(ctags.values())),15)
        self.assertLessEqual(set(ctags),cids)
        self.assertFalse(set(ctags)&(set(tags)|set(btags)))
        dtags=json.loads((ROOT/'_reports/poker-foundations/t17d-review-focus.json').read_text(encoding='utf-8'))
        dids={q['id'] for l in bank['lessons'][15:20] for q in l['questions']}
        self.assertEqual(len(dtags),13);self.assertEqual(len(set(dtags.values())),13)
        self.assertLessEqual(set(dtags),dids)
        self.assertFalse(set(dtags)&(set(tags)|set(btags)|set(ctags)))
        etags=json.loads((ROOT/'_reports/poker-foundations/t17e-review-focus.json').read_text(encoding='utf-8'))
        eids={q['id'] for l in bank['lessons'][20:25] for q in l['questions']}
        self.assertEqual(len(etags),15);self.assertEqual(len(set(etags.values())),15)
        self.assertLessEqual(set(etags),eids)
        self.assertFalse(set(etags)&(set(tags)|set(btags)|set(ctags)|set(dtags)))
        self.assertEqual(report['summary']['remaining'],0)
        self.assertTrue(all(l['remaining']==0 for mod in report['modules'] for l in mod['lessons']))

    def test_module1_permutation_guard_and_intro_practice(self):
        catalog, bank = pf.load(ROOT)
        questions = [q for lesson in bank['lessons'][:5] for q in lesson['questions']]
        self.assertEqual(len({scenario_key(q['scenario']) for q in questions}), 70)
        self.assertEqual([q['id'] for q in bank['lessons'][3]['questions'] if q['difficulty']=='intro'],
                         ['q.l04.019', 'q.l04.020'])
        altered = deepcopy(bank)
        comparison = altered['lessons'][2]['questions'][11]['scenario']
        self.assertEqual(comparison['kind'], 'five-rank-compare')
        changed = deepcopy(comparison)
        changed['a'], changed['b'] = comparison['b'][::-1], comparison['a'][::-1]
        altered['lessons'][2]['questions'][12]['scenario'] = changed
        with self.assertRaisesRegex(ValueError, 'duplicate Module 1 scenario permutation'):
            pf.validate(catalog, altered, pf.routes(ROOT))

if __name__=='__main__':unittest.main()

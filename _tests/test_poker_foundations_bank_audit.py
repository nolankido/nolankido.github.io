"""Check versioned inventory, stable question IDs, and draft review boundary."""
import json
import sys
import unittest
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_v2 as pf
import poker_foundations_bank_audit as audit

class BankAuditTests(unittest.TestCase):
    def test_report_matches_validated_bank(self):
        catalog,bank=pf.load(ROOT)
        report=audit.coverage(catalog,bank)
        self.assertEqual(report,json.loads((ROOT/audit.REPORT).read_text(encoding='utf-8')))
        self.assertEqual(report['summary']['allocated'],300)
        self.assertEqual(report['summary']['authored'],257)
        self.assertEqual(report['summary']['draft'],257)
        self.assertEqual(report['summary']['nonDraftRecords'],0)
        self.assertEqual([m['authored'] for m in report['modules']],[70,60,30,32,35,30])
        tags=json.loads((ROOT/'_reports/poker-foundations/t17a-review-focus.json').read_text(encoding='utf-8'))
        ids={q['id'] for l in bank['lessons'][:5] for q in l['questions']}
        self.assertEqual(len(tags),32);self.assertEqual(len(set(tags.values())),32)
        self.assertLessEqual(set(tags),ids)
        btags=json.loads((ROOT/'_reports/poker-foundations/t17b-review-focus.json').read_text(encoding='utf-8'))
        bids={q['id'] for l in bank['lessons'][5:10] for q in l['questions']}
        self.assertEqual(len(btags),26);self.assertEqual(len(set(btags.values())),26)
        self.assertLessEqual(set(btags),bids)
        self.assertFalse(set(tags)&set(btags))

if __name__=='__main__':unittest.main()

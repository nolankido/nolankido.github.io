"""Receipt floor checks do not execute or replace the actual JavaScript tests."""
import json
from pathlib import Path
import sys
import unittest

ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_js_evidence as e


class EvidenceTests(unittest.TestCase):
    def test_all_json_baselines_and_growing_coverage(self):
        for name,floors in e.MIN_COUNTS.items():
            suite=e.PREFIX+name+'.cjs'
            self.assertTrue(e.evidence(suite,json.dumps(floors)))
            self.assertTrue(e.evidence(suite,json.dumps({k:v+1 for k,v in floors.items()})))

    def test_every_json_field_is_required_and_cannot_shrink(self):
        for name,floors in e.MIN_COUNTS.items():
            suite=e.PREFIX+name+'.cjs'
            for key,floor in floors.items():
                for value in (floor-1,0,True,str(floor)):
                    with self.subTest(name=name,key=key,value=value):
                        self.assertFalse(e.evidence(suite,json.dumps(dict(floors,**{key:value}))))
                self.assertFalse(e.evidence(suite,json.dumps({k:v for k,v in floors.items() if k!=key})))
            self.assertFalse(e.evidence(suite,json.dumps(dict(floors,extra=1))))

    def test_textual_receipts_require_both_counts(self):
        hands=e.PREFIX+'hand_trainers.cjs'
        line='{} comparisons and {} builders passed against the unchanged legacy evaluator.'
        self.assertTrue(e.evidence(hands,line.format(14,12)))
        self.assertTrue(e.evidence(hands,line.format(15,13)))
        self.assertFalse(e.evidence(hands,line.format(13,12)))
        self.assertFalse(e.evidence(hands,line.format(14,11)))
        position=e.PREFIX+'position_trainer.cjs'
        line='{} complete answer combinations passed across {} cases.'
        self.assertTrue(e.evidence(position,line.format(59400,18)))
        self.assertFalse(e.evidence(position,line.format(59399,18)))
        self.assertFalse(e.evidence(position,line.format(59400,17)))

    def test_rejects_unknown_suite_empty_and_partial_output(self):
        self.assertFalse(e.evidence('unregistered.cjs','{}'))
        for name in e.SUITES:
            for output in ('','{}','PASS','null','[]'):
                self.assertFalse(e.evidence(name,output))


if __name__=='__main__':
    unittest.main()

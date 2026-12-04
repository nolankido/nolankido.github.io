"""Draft quality report checks and negative controls; no claim of release approval."""
from copy import deepcopy
import json
from pathlib import Path
import sys
import unittest
ROOT=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(ROOT/'_scripts'))
import poker_foundations_quality_audit as qa


class QualityAuditTests(unittest.TestCase):
    def test_normalizes_only_unordered_fields(self):
        s={'kind':'showdown','hero':['As','Kd'],'opponent':['Qd','9c'],'board':['2c','7h','Js','4h','8d']}
        changed=dict(s,hero=s['opponent'][::-1],opponent=s['hero'][::-1],board=s['board'][::-1])
        self.assertEqual(qa.scenario_key(s),qa.scenario_key(changed))
        t={'kind':'prior-action','actions':['limp','raise','call']}
        self.assertNotEqual(qa.scenario_key(t),qa.scenario_key(dict(t,actions=t['actions'][::-1])))
        t={'kind':'leader-transition','hero':['As','Kd'],'opponent':['Qd','9c'],'board':['2c','7h','Js'],'next':'4h'}
        self.assertNotEqual(qa.scenario_key(t),qa.scenario_key(dict(t,hero=t['opponent'],opponent=t['hero'])))
        t={'kind':'math-target-union','known':['As','Kd','Qc','7h','2s'],'groupA':['Th','Ts'],'groupB':['3h','Th'],'choices':['2','3','4']}
        self.assertEqual(qa.scenario_key(t),qa.scenario_key(dict(t,groupA=t['groupB'][::-1],groupB=t['groupA'][::-1],choices=t['choices'][::-1])))

    def test_balance_checks_local_and_global_distributions(self):
        valid={'globalPositions':{'3':[2,2,1]},'lessonPositions':[{'positions':{'3':[1,1,1]}},{'positions':{'3':[1,1,0]}}],'longestRun':2}
        self.assertTrue(qa.balanced(valid))
        invalid=deepcopy(valid);invalid['longestRun']=3;self.assertFalse(qa.balanced(invalid))
        invalid=deepcopy(valid);invalid['globalPositions']['3']=[0,3,2];self.assertFalse(qa.balanced(invalid))
        invalid=deepcopy(valid);invalid['lessonPositions'][0]['positions']['3']=[3,0,0];self.assertFalse(qa.balanced(invalid))

    def test_feedback_repetition_is_a_quality_failure(self):
        options=[{'feedback':'Correct. This is the answer.'},
                 {'feedback':'Count the matched chips.'},
                 {'feedback':'  COUNT  THE matched chips.  '}]
        self.assertTrue(qa.repeated_feedback(options))
        options[2]['feedback']='Exclude the uncalled chips.'
        self.assertFalse(qa.repeated_feedback(options))
        report={'questions':300,'structuralIssues':[],'duplicateGroups':[],
                'repeatedFeedbackIds':[],'globalPositions':{'3':[83,83,84]},
                'lessonPositions':[{'positions':{'3':[1,1,1]}}],'longestRun':2}
        self.assertTrue(qa.passes_draft_quality(report))
        report['repeatedFeedbackIds']=['q.l10.001']
        self.assertFalse(qa.passes_draft_quality(report))

    def test_full_bank_report(self):
        import poker_foundations_v2 as pf
        report=qa.inspect(*pf.load(ROOT),pf.routes(ROOT))
        self.assertEqual(report,json.loads((ROOT/qa.REPORT).read_text(encoding='utf-8')))
        self.assertEqual(report['questions'],300)
        self.assertFalse(report['structuralIssues'])
        self.assertFalse(report['duplicateGroups'])
        self.assertTrue(qa.balanced(report))
        self.assertFalse(report['repeatedFeedbackIds'])
        self.assertTrue(qa.passes_draft_quality(report))
        self.assertEqual(report['globalPositions'],{'2':[14,14],'3':[83,83,84],'4':[4,4,4,4],'6':[1,1,1,1,1,1]})


if __name__=='__main__':unittest.main()

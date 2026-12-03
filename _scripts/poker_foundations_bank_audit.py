"""Deterministic quota and difficulty report after validated source-bank loading.

Usage: python _scripts/poker_foundations_bank_audit.py --check
       python _scripts/poker_foundations_bank_audit.py --write
The report is inventory, not release approval. Drafts remain drafts.
"""
import argparse
import json
from pathlib import Path
import poker_foundations_v2 as pf

REPORT='_reports/poker-foundations/question-bank-coverage.json'
DIFFICULTY=('intro','standard','challenge')

def difficulty(qs):
    return {k:sum(q['difficulty']==k for q in qs) for k in DIFFICULTY}

def coverage(catalog,bank):
    by_id={l['id']:l['questions'] for l in bank['lessons']}
    allq=[q for l in bank['lessons'] for q in l['questions']]
    allocated=sum(l['questionQuota'] for l in catalog['lessons'])
    result={'version':1,'course':catalog['course'],
            'summary':{'allocated':allocated,'authored':len(allq),'remaining':allocated-len(allq),
                       'difficulty':difficulty(allq),'draft':sum(q['reviewStatus']=='draft' for q in allq),
                       'retiredRecords':sum(q['reviewStatus']=='retired' for q in allq),
                       'nonDraftRecords':sum(q['reviewStatus']!='draft' for q in allq)},'modules':[]}
    for m in catalog['modules']:
        lessons=[l for l in catalog['lessons'] if l['moduleId']==m['id']]
        qs=[q for l in lessons for q in by_id.get(l['id'],[])]
        rows=[{'id':l['id'],'allocated':l['questionQuota'],'authored':len(by_id.get(l['id'],[])),
               'remaining':l['questionQuota']-len(by_id.get(l['id'],[])),
               'difficulty':difficulty(by_id.get(l['id'],[])),'skills':l['skillIds']} for l in lessons]
        result['modules'].append({'id':m['id'],'title':m['title'],
                                  'allocated':sum(l['questionQuota'] for l in lessons),'authored':len(qs),
                                  'difficulty':difficulty(qs),'lessons':rows})
    return result

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    group=parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--check',action='store_true');group.add_argument('--write',action='store_true')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    report=coverage(*pf.load(root))
    path=root/REPORT
    if args.write:path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    elif json.loads(path.read_text(encoding='utf-8'))!=report:
        raise SystemExit('Question-bank coverage report is stale.')
    print(json.dumps(report['summary'],sort_keys=True))

if __name__=='__main__':main()

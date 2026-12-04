"""Deterministic draft-bank presentation and structural audit (not release approval)."""
import argparse
import json
import re
from pathlib import Path

REPORT = '_reports/poker-foundations/question-bank-quality.json'
CARD = re.compile(r'[2-9TJQKA][cdhs]\Z')
CARD_FIELDS = ('hero','opponent','board','cards','candidate','holding','blocked','known','groupA','groupB')


def scenario_key(scenario):
    # Normalize only fields whose ordering is irrelevant for this audit.
    s = {k:v for k,v in scenario.items() if k!='choices'}
    for k in CARD_FIELDS:
        v = s.get(k)
        if isinstance(v,list) and all(isinstance(c,str) and CARD.fullmatch(c) for c in v):
            s[k] = sorted(v)
    kind = s['kind']
    if kind=='five-rank-compare':
        s['a'],s['b'] = sorted([sorted(s['a']),sorted(s['b'])])
    if kind in {'showdown','deal-validity','shared-cards'}:
        s['hero'],s['opponent'] = sorted([s['hero'],s['opponent']])
    if kind=='best-five-choice':
        s['candidates'] = sorted(sorted(h) for h in s['candidates'])
    if kind=='math-target-union':
        s['groupA'],s['groupB'] = sorted([s['groupA'],s['groupB']])
    return json.dumps(s,sort_keys=True,separators=(',',':'))


def feedback_key(value):
    """Normalize case and whitespace to catch cosmetic rewrites of repeated feedback."""
    return ' '.join(value.split()).casefold()


def repeated_feedback(options):
    return len({feedback_key(o['feedback']) for o in options}) != len(options)


def inspect(catalog, bank, public):
    metadata = {l['id']:l for l in catalog['lessons']}
    positions, lessons, duplicates, deals = {}, [], {}, {}
    feedback, references, issues, kinds, seen = [], [], [], set(), set()
    longest = total = 0
    for lesson in bank['lessons']:
        ident = lesson['id']; meta = metadata[ident]; local = {}
        previous = -1; run = maximum = 0
        if meta['questionQuota']!=len(lesson['questions']) or meta['practiceIds']!=[q['id'] for q in lesson['questions']]:
            issues.append(ident+' inventory')
        for q in lesson['questions']:
            total += 1; qid = q['id']; opts=q['options']; n=len(opts)
            correct=[i for i,o in enumerate(opts) if o['id']==q['expected']]
            if qid in seen or len(correct)!=1 or n<2:
                issues.append(qid+' identity or expected choice')
                continue
            seen.add(qid); i=correct[0]; key=str(n)
            positions.setdefault(key,[0]*n)[i]+=1; local.setdefault(key,[0]*n)[i]+=1
            run=run+1 if i==previous else 1; previous=i; maximum=max(maximum,run)
            if repeated_feedback(opts):feedback.append(qid)
            if q['sourceOrDerivation'] not in public:issues.append(qid+' reference')
            if q['sourceOrDerivation'] not in meta['referencePaths']:references.append(qid)
            if (len({o['id'] for o in opts})!=n or len({o['text'] for o in opts})!=n
                or not all(o['text'].strip() and o['feedback'].strip() for o in opts)
                or q['reviewStatus']!='draft' or q['primaryLessonId']!=ident
                or not set(q['skillIds'])<=set(meta['skillIds']) or not q['assumptions']
                or not all(x.strip() for x in q['assumptions']) or not q['prompt'].strip() or not q['explanation'].strip()):
                issues.append(qid+' invalid')
            scenario=q['scenario']; duplicates.setdefault(scenario_key(scenario),[]).append(qid); kinds.add(scenario['kind'])
            if isinstance(scenario.get('hero'),list) and isinstance(scenario.get('board'),list):
                deal=(tuple(sorted(scenario['hero'])),tuple(sorted(scenario['board'])))
                deals.setdefault(deal,[]).append(qid)
        longest=max(longest,maximum); lessons.append({'id':ident,'positions':local,'longestRun':maximum})
    return {'questions':total,'globalPositions':positions,'longestRun':longest,'lessonPositions':lessons,
            'duplicateGroups':[v for v in duplicates.values() if len(v)>1],
            'reusedDealGroups':[v for v in deals.values() if len(v)>1],
            'repeatedFeedbackIds':feedback,'supplementalReferenceIds':references,
            'structuralIssues':issues,'scenarioKinds':len(kinds)}


def balanced(report):
    groups=list(report['globalPositions'].values())+[counts for l in report['lessonPositions'] for counts in l['positions'].values()]
    return report['longestRun']<=2 and all(max(c)-min(c)<=1 for c in groups)


def passes_draft_quality(report):
    """Gate the measurable draft checks; this is not a release decision."""
    return (report['questions']==300 and not report['structuralIssues']
            and not report['duplicateGroups'] and not report['repeatedFeedbackIds']
            and balanced(report))


def main():
    import poker_foundations_v2 as pf
    parser=argparse.ArgumentParser(description=__doc__)
    mode=parser.add_mutually_exclusive_group(required=True)
    mode.add_argument('--check',action='store_true');mode.add_argument('--write',action='store_true')
    args=parser.parse_args()
    root=Path(__file__).resolve().parents[1]
    report=inspect(*pf.load(root),pf.routes(root))
    if not passes_draft_quality(report):
        raise SystemExit('Draft question bank failed structural, presentation or feedback quality checks.')
    path=root/REPORT
    if args.write:path.write_text(json.dumps(report,indent=2,ensure_ascii=False)+'\n',encoding='utf-8')
    elif json.loads(path.read_text(encoding='utf-8'))!=report:raise SystemExit('Draft bank quality report is stale.')
    print('Draft bank quality checks passed; teaching and release approval are separate.')


if __name__=='__main__':main()

"""Minimum completion evidence from the reviewed deterministic course test inventory."""
import json
import re

PREFIX = 'test_poker_foundations_'
# These are test-coverage floors, not performance targets or a replacement for
# the suite's assertions. Review changes explicitly when fixtures are removed.
MIN_COUNTS = {
    'betting_tools': {'rounds':1010,'transitions':4940,'settlements':2010,'negative':27},
    'context_tools': {'starting':12,'boards':16,'fields':176,'negative':1112,'subsets':181501,
                      'nextCards':608,'backdoorPairs':8379,'controls':28},
    'equity_tools': {'oddsCases':2056,'runouts':2203,'evaluations':92526,'predictions':120,'negative':32,'dom':11},
    'guided_replays': {'hands':7,'frames':70,'actions':40,'negative':20,'navigation':309,'tournamentSteps':33},
    'range_explorer': {'classChecks':34307,'physicalChecks':241085,'partitions':203,'weighted':2012,
                       'negative':24,'workedUI':12},
}
JSON_FIELDS = {name:set(counts) for name,counts in MIN_COUNTS.items()}
SUITES = tuple(sorted(PREFIX + name + '.cjs' for name in
                      (*MIN_COUNTS, 'hand_trainers', 'position_trainer')))


def evidence(name: str, output: str) -> bool:
    """Require the expected receipt format and at least the reviewed coverage."""
    if name not in SUITES:
        return False
    name = name[len(PREFIX):-4]
    output = output.strip()
    if name == 'hand_trainers':
        match = re.fullmatch(r'([1-9]\d*) comparisons and ([1-9]\d*) builders passed against the unchanged legacy evaluator\.', output)
        return bool(match and int(match[1]) >= 14 and int(match[2]) >= 12)
    if name == 'position_trainer':
        match = re.fullmatch(r'([1-9]\d*) complete answer combinations passed across ([1-9]\d*) cases\.', output)
        return bool(match and int(match[1]) >= 59400 and int(match[2]) >= 18)
    try:
        record = json.loads(output)
    except ValueError:
        return False
    floors = MIN_COUNTS[name]
    return (isinstance(record, dict) and set(record) == set(floors)
            and all(type(record[k]) is int and record[k] >= floor for k,floor in floors.items()))

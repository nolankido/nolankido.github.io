"""Offline audit of one private everyday-task-pilot.csv export. Python 3.10+."""
import argparse
import csv
from decimal import Decimal
from pathlib import Path
import re

HEADER = 'order,task,method,prep_s,draft_s,review_s,repair_s,total_s,quality'.split(',')
ORDER = [('A', 'Manual'), ('B', 'AI'), ('A', 'AI'), ('B', 'Manual')]


def seconds(value):
    if not re.fullmatch(r'[0-9]{1,10}(?:[.][0-9]{1,3})?', value):
        raise ValueError('Use nonnegative seconds with up to three decimal places.')
    return Decimal(value)


def audit(path, setup, upkeep):
    with path.open(encoding='utf-8-sig', newline='') as stream:
        reader = csv.reader(stream, strict=True)
        if next(reader, []) != HEADER:
            raise ValueError('Use the original timer CSV header.')
        rows = list(reader)
    if len(rows) != 4:
        raise ValueError('Keep all four attempts.')
    totals = {}
    pending = False
    for i, ((task, method), row) in enumerate(zip(ORDER, rows), 1):
        if len(row) != len(HEADER) or row[:3] != [str(i), task, method]:
            raise ValueError('Unexpected task, order or method.')
        status = row[-1]
        if status not in ('accepted', 'rejected', 'incomplete', 'missing', 'running', 'awaiting verdict'):
            raise ValueError('Unknown quality status.')
        parts = row[3:7]
        observed = sum(seconds(x) for x in parts if x)
        complete = all(parts) and bool(row[7])
        if row[7] and (not complete or seconds(row[7]) != observed):
            raise ValueError('Stage times disagree with the total.')
        if not complete or status != 'accepted' or observed == 0:
            pending = True
        totals[task, method] = observed
        print(f'{task} {method} | {status} | recorded stages {observed:.3f} s')
    if pending:
        print('PENDING | Need four complete, accepted attempts. No difference calculated.')
        return 1
    manual = totals['A', 'Manual'] + totals['B', 'Manual']
    assisted = totals['A', 'AI'] + totals['B', 'AI'] + setup + upkeep
    for task in ('A', 'B'):
        delta = totals[task, 'Manual'] - totals[task, 'AI']
        print(f'{task} before shared costs | manual minus AI {delta:.3f} s')
    print(f'AI setup {setup:.3f} s | AI upkeep {upkeep:.3f} s')
    print(f'Manual {manual:.3f} s | AI including shared costs {assisted:.3f} s')
    print(f'Two self-rated pairs | manual minus AI {manual-assisted:.3f} s')
    return 0


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('csv_file', type=Path)
    parser.add_argument('--setup', type=seconds, required=True, help='AI setup seconds outside the timer')
    parser.add_argument('--upkeep', type=seconds, required=True, help='AI upkeep seconds outside the timer')
    args = parser.parse_args()
    try:
        raise SystemExit(audit(args.csv_file, args.setup, args.upkeep))
    except (OSError, ValueError, csv.Error) as error:
        parser.error(str(error))

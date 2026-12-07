"""Reverse only the exact first-session and fourth-comic publications for old contracts."""
from copy import deepcopy
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json
import tournament_budget_history
ROOT = Path(__file__).resolve().parents[1]
OUTPUT = 'poker/getting-started/index.html'

@lru_cache(maxsize=1)
def change():
    return json.loads((ROOT / '_tests/getting-started-change.json').read_text())

def before(path, data):
    return before_release(path, tournament_budget_history.before(path, data))


def before_release(path, data):
    entry = change()['paths'].get(str(path))
    binary = isinstance(data, bytes)
    raw = data if binary else data.encode()
    if not entry or sha256(raw).hexdigest() != entry['new_sha256']:
        return data
    value = raw.decode()
    for edit in reversed(entry['edits']):
        assert value[edit['start']:edit['end']] == edit['new']
        value = value[:edit['start']] + edit['old'] + value[edit['end']:]
    assert sha256(value.encode()).hexdigest() == entry['old_sha256']
    return value.encode() if binary else value

def pages(records):
    records = tournament_budget_history.pages(records)
    c = change()
    result = []
    for record in records:
        if record == c['page']:
            continue
        pair = c['pages'].get(record['id'])
        if pair and pair['old'] is None and record == pair['new']:
            continue
        result.append(deepcopy(pair['old']) if pair and record == pair['new'] else deepcopy(record))
    return result

def outputs(records):
    records = tournament_budget_history.outputs(records)
    return {p: before(p, v) for p, v in records.items()
            if change()['new_outputs'].get(str(p)) != sha256(v.encode()).hexdigest()}


def release_outputs(records):
    return {p: before_release(p, v) for p, v in records.items()
            if change()['new_outputs'].get(str(p)) != sha256(v.encode()).hexdigest()}

def files(paths):
    paths = tournament_budget_history.files(paths)
    def original(path):
        key = Path(path).relative_to(ROOT).as_posix() if Path(path).is_absolute() else str(path)
        return change()['new_files'].get(key) != sha256(tournament_budget_history.before(key, (ROOT / path).read_bytes())).hexdigest()
    return type(paths)(p for p in paths if original(p))

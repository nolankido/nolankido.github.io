"""Exact published-parent adapter for the study-interest Contact handoff.

Recognizes full reviewed file hashes only. A changed file is restored using
the exact approved span, then checked against the previous release SHA256.
Never masks unknown edits and is not loaded by production code.
"""
from functools import lru_cache
from hashlib import sha256
from pathlib import Path
import json

ROOT=Path(__file__).resolve().parents[1]
BASE='7c8185b2660453e797f18dec2f3862aa1521f298'
PATHS={"_source/start-here.html", "start-here/index.html", "_source/contact.html", "contact/index.html", "assets/contact.js"}

@lru_cache(maxsize=1)
def change():
    record=json.loads((ROOT/'_tests/study-inquiry-change.json').read_text(encoding='utf-8'))
    if (type(record.get('version')) is not int or record['version']!=1
            or record.get('base_commit')!=BASE or set(record.get('paths',{}))!=PATHS):
        raise ValueError('Unknown study-inquiry predecessor')
    return record


def before_interview_topics(path, data):
    """Reverse only the two reviewed Contact files for historical comparisons."""
    from release_snapshot import git_archive_files
    expected = {
        '_source/contact.html': '6220741b2a1126c8f34ce15999d04932d77b09d3c9966832a946c0656a169717',
        'contact/index.html': 'd3d20aa97ca59f12570062e3d86bf184eb27c909a2da8576c9b11be0629bd502',
    }
    name = str(path)
    if name not in expected:
        return data
    raw = data if isinstance(data, bytes) else data.encode()
    if sha256(raw).hexdigest() != expected[name]:
        return data
    parent = git_archive_files('b6980c5857ddfe28ec65b0edd3848566d39ba739', [name])[name]
    return parent if isinstance(data, bytes) else parent.decode()


def before(path,data):
    data = before_interview_topics(path, data)
    import turn30_evidence_index_history
    data = turn30_evidence_index_history.before(path, data)
    # Shared predecessor for the independent full-site history chains.
    # The newest regional link turn must be reversed before older fingerprints.
    import regional_link_history
    data=regional_link_history.before(path,data)
    item=change()['paths'].get(str(path))
    if item is None:return data
    binary=isinstance(data,bytes)
    raw=data if binary else data.encode('utf-8')
    if sha256(raw).hexdigest()!=item['new_sha256']:return data
    current=raw.decode('utf-8')
    edits=item['edits']
    if type(edits) is not list or len(edits)!=1:
        raise ValueError('Invalid study-inquiry predecessor edits')
    edit=edits[0]
    if (set(edit)!={'start','old','new'} or type(edit['start']) is not int
            or not isinstance(edit['old'],str) or not isinstance(edit['new'],str)
            or not edit['new'] or not 0<=edit['start']<=len(current)
            or current[edit['start']:edit['start']+len(edit['new'])]!=edit['new']):
        raise ValueError('Corrupt study-inquiry predecessor span')
    start=edit['start']
    restored=current[:start]+edit['old']+current[start+len(edit['new']):]
    result=restored.encode('utf-8')
    if sha256(result).hexdigest()!=item['old_sha256']:
        raise ValueError('Corrupt study-inquiry parent digest')
    return result if binary else restored

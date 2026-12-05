#!/usr/bin/env python3
"""Read-only Git tree inventory: distinguish historical drift from course changes."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

BASELINE = '2e9f369d57be882cc9ffbaf983056af3f4d1e07e'
MAIN = 'b7a354a752da816b11ebf5771b25cd3417ca0f76'
CANDIDATE = '0f86971313c14a69125259a1e758731ad50162d0'
BASELINE_PATH = '_tests/course-route-baseline.json'
PREFIXES = ('_source/', '_scripts/', 'assets/', 'downloads/')
SCOPE = 'committed Git object inventory only; no site render or release authorization'
MANIFEST = Path(__file__).with_name('t19u-history-inventory.json')


def git(root, *args):
    env = dict(os.environ, GIT_NO_REPLACE_OBJECTS='1', GIT_NO_LAZY_FETCH='1', GIT_TERMINAL_PROMPT='0')
    result = subprocess.run(['git', '-C', str(root), *args], env=env,
                            capture_output=True, check=False, timeout=30)
    if result.returncode:
        raise ValueError('Git command failed: ' + ' '.join(args) + ': ' + result.stderr.decode(errors='replace').strip())
    return result.stdout


def tree(root, revision):
    if git(root, 'rev-parse', '--verify', revision + '^{commit}').decode().strip() != revision:
        raise ValueError('Expected an exact commit: ' + revision)
    oid = git(root, 'rev-parse', revision + '^{tree}').decode().strip()
    files = {}
    for entry in git(root, 'ls-tree', '-r', '-z', '--full-tree', revision).split(b'\0'):
        if not entry:
            continue
        meta, rawpath = entry.split(b'\t', 1)
        mode, kind, sha = meta.decode('ascii').split()
        path = rawpath.decode('utf-8')
        if path in files:
            raise ValueError('Duplicate tree path: ' + path)
        files[path] = mode + ':' + kind + ':' + sha
    return oid, files


def delta(before, after, paths):
    counts = dict.fromkeys(('same', 'changed', 'missing', 'added', 'absent'), 0)
    changes = []
    for path in sorted(set(paths)):
        a, b = before.get(path), after.get(path)
        status = ('absent' if a is None and b is None else 'added' if a is None
                  else 'missing' if b is None else 'same' if a == b else 'changed')
        counts[status] += 1
        if status != 'same':
            changes.append({'path': path, 'before': a, 'after': b, 'status': status})
    return {'counts': counts, 'differences': changes}


def inventory(root, baseline=BASELINE, main=MAIN, candidate=CANDIDATE):
    refs = (baseline, main, candidate)
    if len(set(refs)) != 3:
        raise ValueError('Three distinct revision pins required')
    trees = [tree(root, ref) for ref in refs]
    old, previous, current = [t[1] for t in trees]
    raw = git(root, 'show', candidate + ':' + BASELINE_PATH)
    blob = hashlib.sha1(b'blob ' + str(len(raw)).encode() + b'\0' + raw).hexdigest()
    if current.get(BASELINE_PATH) != '100644:blob:' + blob:
        raise ValueError('Frozen inventory blob does not match candidate tree')
    record = json.loads(raw)
    if record['commit'] != baseline:
        raise ValueError('Frozen inventory refers to a different predecessor')
    groups = {key: list(record[key]) for key in ('files', 'extras', 'outputs')}
    for key, paths in groups.items():
        if not paths or any(p not in old for p in paths):
            raise ValueError('Missing path from frozen predecessor: ' + key)
    source = {p for p in previous.keys() | current.keys() if p.startswith(PREFIXES)}
    pages = {p for p in previous.keys() | current.keys() if p == 'index.html' or p.endswith('/index.html')}
    return {'version': 1, 'scope': SCOPE, 'publicationApproved': False,
            'revisions': dict(zip(('baseline', 'main', 'candidate'), refs)),
            'trees': {key: {'sha': t[0], 'entries': len(t[1])} for key, t in zip(('baseline','main','candidate'), trees)},
            'frozenInventoryBlob': blob,
            'baselineToMain': {k: delta(old, previous, p) for k, p in groups.items()},
            'mainToCandidate': {k: delta(previous, current, p) for k, p in groups.items()},
            'courseBranchSource': delta(previous, current, source),
            'courseBranchIndexHtml': delta(previous, current, pages)}


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('repository', type=Path, help='Full local repository containing the three pinned commits')
    p.add_argument('--manifest', type=Path, default=MANIFEST, help='Committed T19U inventory to verify')
    args = p.parse_args(argv)
    try:
        expected = json.loads(args.manifest.read_text(encoding='utf-8'))
        actual = inventory(args.repository)
        if actual != expected:
            raise ValueError('Exact pinned inventory differs from recorded T19U evidence')
    except (OSError, ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
        print('BLOCKED: ' + str(exc), file=sys.stderr)
        return 1
    print('PASS: exact historical and course Git tree inventory matches. No full build or release approval.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

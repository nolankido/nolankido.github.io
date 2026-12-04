"""Run all course JavaScript test suites locally; progress runs in its Python wrapper."""
from __future__ import annotations

import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
PREFIX = 'test_poker_foundations_'
PROGRESS = PREFIX + 'progress.cjs'
PROGRESS_WRAPPER = PREFIX + 'progress.py'
JSON_FIELDS = {
    'betting_tools': {'rounds','transitions','settlements','negative'},
    'context_tools': {'starting','boards','fields','negative','subsets','nextCards','backdoorPairs','controls'},
    'equity_tools': {'oddsCases','runouts','evaluations','predictions','negative','dom'},
    'guided_replays': {'hands','frames','actions','negative','navigation','tournamentSteps'},
    'range_explorer': {'classChecks','physicalChecks','partitions','weighted','negative','workedUI'},
}
SUITES = tuple(sorted(PREFIX + name + '.cjs' for name in
                      (*JSON_FIELDS, 'hand_trainers', 'position_trainer')))
TIMEOUT = 90


def inventory(root: Path) -> tuple[str, ...]:
    """Require all committed/expected tests, no silent exclusions or symlinks."""
    result = subprocess.run(['git', '-C', str(root), 'ls-tree', '-z', '--name-only', 'HEAD:_tests'],
                            capture_output=True, check=False, timeout=15)
    if result.returncode:
        raise ValueError('Cannot read committed course JavaScript test inventory')
    def relevant(name):
        return name.startswith(PREFIX) and name.endswith('.cjs')
    tracked = set(result.stdout.decode('utf-8').split('\0'))
    committed = {name for name in tracked if relevant(name)}
    actual = {p.name for p in (root / '_tests').glob(PREFIX + '*.cjs')}
    required = set(SUITES) | {PROGRESS}
    if committed != required or actual != required:
        raise ValueError('Course JavaScript inventory mismatch: expected ' + repr(sorted(required))
                         + '; committed ' + repr(sorted(committed)) + '; local ' + repr(sorted(actual)))
    python_names = {name for name in tracked if name.startswith('test_poker_foundations') and name.endswith('.py')}
    actual_python = {p.name for p in (root / '_tests').glob('test_poker_foundations*.py')}
    if PROGRESS_WRAPPER not in python_names or python_names != actual_python:
        raise ValueError('Course Python inventory mismatch: committed ' + repr(sorted(python_names))
                         + '; local ' + repr(sorted(actual_python)))
    for name in required | python_names:
        path = root / '_tests' / name
        if path.is_symlink() or not path.is_file():
            raise ValueError('Course test is not a regular file: ' + name)
    return SUITES


def evidence(name: str, output: str) -> bool:
    """A zero exit without the suite's real completion evidence is not a pass."""
    if name not in SUITES:
        return False
    name = name[len(PREFIX):-4]
    output = output.strip()
    if name == 'hand_trainers':
        return re.fullmatch(r'[1-9]\d* comparisons and [1-9]\d* builders passed against the unchanged legacy evaluator\.', output) is not None
    if name == 'position_trainer':
        return re.fullmatch(r'[1-9]\d* complete answer combinations passed across [1-9]\d* cases\.', output) is not None
    try:
        record = json.loads(output)
    except ValueError:
        return False
    return (isinstance(record, dict) and set(record) == JSON_FIELDS[name]
            and all(type(v) is int and v > 0 for v in record.values()))


def run_suite(root: Path, name: str, *, timeout: int = TIMEOUT) -> bool:
    if name not in SUITES:
        raise ValueError('Unregistered course JavaScript test')
    path = root / '_tests' / name
    if path.is_symlink() or not path.is_file():
        print(name + ': FAIL (missing or unsafe test file)', flush=True)
        return False
    env = os.environ.copy()
    env.pop('NODE_OPTIONS', None)
    env.pop('NODE_PATH', None)
    try:
        result = subprocess.run(['node', str(path)], cwd=root, env=env, capture_output=True,
                                text=True, check=False, timeout=timeout)
    except (OSError, subprocess.TimeoutExpired) as exc:
        print(f'{name}: FAIL ({type(exc).__name__}: {exc})', flush=True)
        return False
    passed = result.returncode == 0 and evidence(name, result.stdout)
    print(f'{name}: {"PASS" if passed else "FAIL"} (exit {result.returncode})', flush=True)
    if result.stdout:
        print(result.stdout.rstrip()[-4000:], flush=True)
    if result.stderr:
        print(result.stderr.rstrip()[-4000:], flush=True)
    return passed


def main(root: Path = ROOT) -> int:
    try:
        suites = inventory(root)
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print('Course JavaScript gate blocked: ' + str(exc), file=sys.stderr, flush=True)
        return 2
    results = [run_suite(root, name) for name in suites]
    try:
        if inventory(root) != suites:
            raise ValueError('Course JavaScript inventory changed during checks')
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print('Course JavaScript gate blocked: ' + str(exc), file=sys.stderr, flush=True)
        return 2
    print(f'Course JavaScript: {sum(results)}/{len(suites)} suites passed. '
          'Progress is checked once by its Python test wrapper.', flush=True)
    return 0 if all(results) else 1


if __name__ == '__main__':
    raise SystemExit(main())

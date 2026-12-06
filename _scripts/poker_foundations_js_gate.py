"""Run all course JavaScript test suites locally; progress runs in its Python wrapper."""
from __future__ import annotations

import hashlib
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
from poker_foundations_js_evidence import PREFIX, SUITES, JSON_FIELDS, MIN_COUNTS, evidence

PROGRESS = PREFIX + 'progress.cjs'
PROGRESS_WRAPPER = PREFIX + 'progress.py'
TIMEOUT = 90


def inventory_snapshot(root: Path) -> tuple:
    """Require committed names, regular files and exact committed test bytes."""
    def git(*args):
        result = subprocess.run(['git', '-C', str(root), *args],
                                capture_output=True, check=False, timeout=15)
        if result.returncode:
            raise ValueError('Cannot read committed course test inventory')
        return result.stdout
    head = git('rev-parse', '--verify', 'HEAD^{commit}').decode('ascii').strip()
    tracked = {}
    for entry in git('ls-tree', '-z', head + ':_tests').split(b'\0'):
        if not entry:
            continue
        meta, rawname = entry.split(b'\t', 1)
        mode, kind, oid = meta.decode('ascii').split()
        tracked[rawname.decode('utf-8')] = (mode, kind, oid)
    def relevant(name):
        return name.startswith(PREFIX) and name.endswith('.cjs')
    folder = root / '_tests'
    if folder.is_symlink() or not folder.is_dir():
        raise ValueError('Course test directory is not a regular directory')
    committed = {name for name in tracked if relevant(name)}
    actual = {p.name for p in folder.glob(PREFIX + '*.cjs')}
    required = set(SUITES) | {PROGRESS}
    if committed != required or actual != required:
        raise ValueError('Course JavaScript inventory mismatch: expected ' + repr(sorted(required))
                         + '; committed ' + repr(sorted(committed)) + '; local ' + repr(sorted(actual)))
    python_names = {name for name in tracked if name.startswith('test_poker_foundations') and name.endswith('.py')}
    actual_python = {p.name for p in folder.glob('test_poker_foundations*.py')}
    if PROGRESS_WRAPPER not in python_names or python_names != actual_python:
        raise ValueError('Course Python inventory mismatch: committed ' + repr(sorted(python_names))
                         + '; local ' + repr(sorted(actual_python)))
    snapshot = []
    for name in sorted(required | python_names):
        path = folder / name
        mode, kind, oid = tracked[name]
        if (mode not in {'100644', '100755'} or kind != 'blob'
                or path.is_symlink() or not path.is_file()):
            raise ValueError('Course test is not a regular file: ' + name)
        raw = path.read_bytes()
        algorithm = {40: 'sha1', 64: 'sha256'}.get(len(oid))
        if algorithm is None:
            raise ValueError('Unsupported Git object ID for course test: ' + name)
        actual_oid = hashlib.new(algorithm, b'blob ' + str(len(raw)).encode('ascii') + b'\0' + raw).hexdigest()
        if actual_oid != oid:
            raise ValueError('Course test differs from committed bytes: ' + name)
        snapshot.append((name, mode, oid))
    if git('rev-parse', '--verify', 'HEAD^{commit}').decode('ascii').strip() != head:
        raise ValueError('Course test revision changed during inventory')
    return head, tuple(snapshot)


def inventory(root: Path) -> tuple[str, ...]:
    """Preserve the registered suite API after checking committed test bytes."""
    inventory_snapshot(root)
    return SUITES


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
        initial = inventory_snapshot(root)
        results = []
        for name in SUITES:
            results.append(run_suite(root, name))
            # Stop before running any later suite if a test or HEAD changed.
            if inventory_snapshot(root) != initial:
                raise ValueError('Course JavaScript revision or inventory changed during checks')
    except (OSError, ValueError, subprocess.TimeoutExpired) as exc:
        print('Course JavaScript gate blocked: ' + str(exc), file=sys.stderr, flush=True)
        return 2
    print(f'Course JavaScript: {sum(results)}/{len(SUITES)} suites passed. '
          'Progress is checked once by its Python test wrapper.', flush=True)
    return 0 if all(results) else 1


if __name__ == '__main__':
    raise SystemExit(main())

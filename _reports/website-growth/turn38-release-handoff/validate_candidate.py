#!/usr/bin/env python3
"""Validate the pinned Turn 38 release locally; never publish, push or merge."""
from __future__ import annotations

import argparse
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import re
import subprocess
import sys

PIN = '62e6c886eada3738a4259ebf563104771e74d116'
TREE = '25a0beb58d71788f546e81915c0eeea15fe8ee1e'
BLOB_COUNT = 2472
REMOTE = 'https://github.com/nolankido/nolankido.github.io.git'
VERSIONS = {'playwright': '1.55.0', 'html5lib': '1.1'}
SHA = re.compile(r'[0-9a-f]{40}')


class Blocked(RuntimeError):
    pass


def git(root, *args, allow_missing=False):
    env = {**os.environ, 'GIT_TERMINAL_PROMPT': '0', 'GIT_NO_LAZY_FETCH': '1'}
    p = subprocess.run(['git', '-C', str(root), *args], env=env,
                       stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
    if allow_missing and p.returncode == 1 and not p.stdout:
        return b''
    if p.returncode:
        raise Blocked('Git failed: ' + ' '.join(args[:2]) + ': ' + p.stderr.decode('utf-8', 'replace').strip())
    return p.stdout


def dependencies():
    problems = []
    for name, expected in VERSIONS.items():
        try:
            actual = importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:
            actual = 'not installed'
        if actual != expected:
            problems.append(f'{name}: need {expected}, found {actual}')
    if problems:
        raise Blocked('Install the pinned test dependencies in a local virtual environment: ' + '; '.join(problems))
    import html5lib
    if html5lib.__version__ != VERSIONS['html5lib']:
        raise Blocked('Imported HTML5 parser disagrees with installed version')
    good = '<!doctype html><html lang="en"><head><title>Probe</title></head><body><p>OK</p></body></html>'
    bad = good.replace('</p>', '</div></p>')
    parser = html5lib.HTMLParser(strict=False)
    parser.parse(good)
    if parser.errors:
        raise Blocked('HTML5 parser rejected valid probe')
    parser.parse(bad)
    if not parser.errors:
        raise Blocked('HTML5 parser accepted invalid probe')


def verify_checkout(root, pin=PIN, tree=TREE, count=BLOB_COUNT):
    """Verify the committed tree and actual checkout bytes, not just HEAD."""
    root = Path(root).resolve(strict=True)
    if Path(git(root, 'rev-parse', '--show-toplevel').decode().strip()).resolve() != root:
        raise Blocked('Use the exact repository root')
    if git(root, 'rev-parse', 'HEAD').decode().strip() != pin:
        raise Blocked('Checkout HEAD does not match the reviewed commit')
    if git(root, 'rev-parse', 'HEAD^{tree}').decode().strip() != tree:
        raise Blocked('Checkout tree does not match the reviewed tree')
    if git(root, 'rev-parse', '--is-shallow-repository').strip() != b'false':
        raise Blocked('Shallow clone cannot qualify historical tests')
    partial = git(root, 'config', '--get', 'extensions.partialClone', allow_missing=True)
    promisor = git(root, 'config', '--get-regexp', r'^remote\..*\.promisor$', allow_missing=True)
    if partial or any(line.rsplit(None, 1)[-1].lower() == b'true' for line in promisor.splitlines()):
        raise Blocked('Partial/promisor clone is not a complete checkout')
    # Turn off lazy fetching: missing historical objects are a blocker, not a
    # reason to silently retrieve more files during local validation.
    objects = git(root, 'rev-list', '--objects', '--missing=print', pin)
    if any(line.startswith(b'?') for line in objects.splitlines()):
        raise Blocked('Reviewed ancestry contains missing Git objects')
    raw = git(root, 'ls-tree', '-r', '-z', pin)
    records = [entry for entry in raw.split(b'\0') if entry]
    if len(records) != count:
        raise Blocked(f'Tracked inventory mismatch: {len(records)} != {count}')
    for entry in records:
        header, path_bytes = entry.split(b'\t', 1)
        mode, kind, oid = header.decode('ascii').split()
        relative = Path(path_bytes.decode('utf-8'))
        if (kind != 'blob' or mode not in {'100644', '100755'} or relative.is_absolute()
                or '..' in relative.parts):
            raise Blocked('Unsupported tracked path: ' + str(relative))
        target = root / relative
        if any((root.joinpath(*relative.parts[:i])).is_symlink() for i in range(1, len(relative.parts) + 1)) or not target.is_file():
            raise Blocked('Missing or nonregular tracked file: ' + str(relative))
        data = target.read_bytes()
        actual = hashlib.sha1(f'blob {len(data)}\0'.encode('ascii') + data).hexdigest()
        if actual != oid:
            raise Blocked('Tracked bytes disagree (including line endings): ' + str(relative))
    if git(root, 'status', '--porcelain', '--untracked-files=all'):
        raise Blocked('Checkout contains local changes; use a fresh clone')
    return {'head': pin, 'tree': tree, 'tracked_blobs': len(records)}


def verify_receipt(path, pin=PIN):
    rows = [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines()]
    if not rows or any(not isinstance(row, dict) for row in rows):
        raise Blocked('No valid release receipt')
    first, last = rows[0], rows[-1]
    expected = ['create detached worktree', '_scripts/build_books.py', '_scripts/build.py', '_scripts/prepare_local_release.py --apply']
    if (first.get('event') != 'started' or first.get('version') != 2 or first.get('head') != pin
            or last.get('event') != 'finished' or last.get('status') != 'pass' or last.get('head') != pin
            or last.get('deployment_verified') is not False
            or len([r for r in rows if r.get('event') == 'finished']) != 1
            or [r.get('step') for r in rows if r.get('event') == 'step_pass'] != expected
            or [r.get('tree') for r in rows if r.get('event') == 'acceptance_baseline'] != [last.get('pre_acceptance_tree')]
            or not SHA.fullmatch(str(last.get('pre_acceptance_tree', '')))
            or not SHA.fullmatch(str(last.get('validated_tree', '')))):
        raise Blocked('Receipt is incomplete, blocked or for another revision')
    return last['validated_tree']


def verify_build_receipt(path, pin=PIN):
    rows = [json.loads(line) for line in Path(path).read_text(encoding='utf-8').splitlines()]
    if not rows or any(not isinstance(row, dict) for row in rows):
        raise Blocked('No valid build-only receipt')
    first, last = rows[0], rows[-1]
    expected = ['create detached worktree', '_scripts/build_books.py', '_scripts/build.py',
                '_scripts/build_books.py --check', '_scripts/build.py --check']
    if (first.get('event') != 'started' or first.get('version') != 2 or first.get('head') != pin
            or first.get('scope') != 'local deterministic build only; no release acceptance'
            or last.get('event') != 'finished' or last.get('status') != 'built_not_qualified'
            or last.get('head') != pin or last.get('release_qualified') is not False
            or last.get('deployment_verified') is not False
            or len([r for r in rows if r.get('event') == 'finished']) != 1
            or [r.get('step') for r in rows if r.get('event') == 'step_pass'] != expected
            or any('validated_tree' in r or 'pre_acceptance_tree' in r
                   or r.get('event') == 'acceptance_baseline' for r in rows)
            or not SHA.fullmatch(str(last.get('generated_tree', '')))):
        raise Blocked('Receipt is not a completed unqualified build for this revision')
    return last['generated_tree']


def python(root, *args, expected_exit=0):
    env = os.environ.copy()
    env.pop('PYTHONOPTIMIZE', None)
    env.pop('PYTHONPATH', None)
    result = subprocess.run([sys.executable, *args], cwd=root, env=env, check=False)
    if result.returncode != expected_exit:
        raise Blocked(f'Local release command exited {result.returncode}, expected {expected_exit}: {args[0]}')


def validate(workspace, existing_checkout=None, *, build_only=False):
    workspace = Path(workspace).absolute()
    source = Path(existing_checkout).resolve(strict=True) if existing_checkout else workspace / 'source'
    if workspace.exists() or workspace.is_symlink() or not workspace.parent.is_dir():
        raise Blocked('Workspace must be a new directory with an existing parent')
    if existing_checkout and (workspace.resolve().is_relative_to(source) or source.is_relative_to(workspace.resolve())):
        raise Blocked('Workspace must be outside the existing checkout')
    workspace.mkdir()
    log = workspace / 'preflight.jsonl'
    stage = 'checkout' if build_only else 'dependencies'
    with log.open('x', encoding='utf-8', newline='\n') as handle:
        def event(status, **fields):
            handle.write(json.dumps({'stage': stage, 'status': status, **fields}) + '\n')
            handle.flush()
        try:
            if not build_only:
                dependencies()
                event('pass', versions=VERSIONS)
            stage = 'checkout'
            if not existing_checkout:
                git(workspace, '-c', 'core.autocrlf=false', 'clone', '--no-checkout', '--no-single-branch', '--config', 'core.autocrlf=false', REMOTE, str(source))
                git(source, 'checkout', '--detach', PIN)
            event('pass', **verify_checkout(source))
            if build_only:
                stage = 'isolated deterministic build only'
                receipt = workspace / 'build-only.jsonl'
                python(source, '_scripts/rebuild_release_candidate.py', '--worktree', str(workspace / 'candidate'), '--expected-head', PIN, '--receipt', str(receipt), '--build-only', expected_exit=2)
                generated_tree = verify_build_receipt(receipt)
                event('built_not_qualified', generated_tree=generated_tree, release_qualified=False, deployment_verified=False)
                return generated_tree
            stage = 'browser preflight'
            python(source, '_scripts/release_browser_gate.py')
            event('pass')
            stage = 'isolated rebuild and full acceptance'
            receipt = workspace / 'acceptance.jsonl'
            python(source, '_scripts/rebuild_release_candidate.py', '--worktree', str(workspace / 'candidate'), '--expected-head', PIN, '--receipt', str(receipt))
            validated_tree = verify_receipt(receipt)
            event('pass', validated_tree=validated_tree, deployment_verified=False)
        except BaseException as exc:
            event('blocked', reason=f'{type(exc).__name__}: {exc}', deployment_verified=False)
            raise
    return validated_tree


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--workspace', type=Path, required=True, help='New directory outside any existing checkout')
    parser.add_argument('--existing-checkout', type=Path, help='Optional complete clean checkout already at the pinned commit')
    parser.add_argument('--build-only', action='store_true', help='Generate and check pages only; exits 2, never release-qualified')
    args = parser.parse_args()
    try:
        tree = validate(args.workspace, args.existing_checkout, build_only=args.build_only)
    except (Blocked, OSError, ValueError) as exc:
        print(f'VALIDATION BLOCKED: {exc}', file=sys.stderr)
        return 1
    if args.build_only:
        print(f'Build-only tree {tree}. Not release-qualified. Review candidate and build-only receipt. No deployment performed.')
        return 2
    print(f'Local release acceptance passed for tree {tree}. Review candidate and receipts. No deployment performed.')
    return 0


if __name__ == '__main__':
    raise SystemExit(main())

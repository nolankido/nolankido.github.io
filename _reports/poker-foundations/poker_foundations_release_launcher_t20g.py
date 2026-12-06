#!/usr/bin/env python3
"""Run the pinned Poker Foundations release and verify its full receipt. Never deploys."""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

REPO = 'https://github.com/nolankido/nolankido.github.io.git'
BRANCH = 'poker-foundations-t01-baseline-2026-12-01'
PIN = '0d2d6f80e99cf4c4092eaf4ccd57a8eed8dfd377'


STEPS = ('_scripts/build_books.py', '_scripts/build.py',
         '_scripts/prepare_local_release.py --apply')
SCOPE = 'local release validation only; no deployment'


def validate_receipt(receipt, candidate, pin):
    """Require the exact v1 rebuild sequence, not merely its terminal status."""
    if receipt.is_symlink() or not receipt.is_file():
        raise RuntimeError('A regular rebuild receipt is required')
    rows = [json.loads(line) for line in receipt.read_text(encoding='utf-8').splitlines()]
    expected = [{'event':'started', 'version':1, 'head':pin,
                 'worktree':str(candidate.resolve()), 'scope':SCOPE},
                {'event':'step_pass', 'step':'create detached worktree'}]
    for step in STEPS:
        expected.extend([{'event':'step_started', 'step':step},
                         {'event':'step_pass', 'step':step}])
    if (len(rows) != len(expected)+1 or not all(type(row) is dict for row in rows)
            or type(rows[0].get('version')) is not int or rows[:-1] != expected):
        raise RuntimeError('Incomplete or inconsistent rebuild receipt sequence')
    final = rows[-1]
    if (set(final) != {'event','status','head','worktree_status','deployment_verified'}
            or final['event'] != 'finished' or final['status'] != 'pass'
            or final['head'] != pin or final['deployment_verified'] is not False
            or type(final['worktree_status']) is not str):
        raise RuntimeError('No matching completed release receipt')
    return final['worktree_status']


def verify_worktree(run, source, candidate, pin, expected_status):
    """Confirm the receipt refers to the actual detached candidate checkout."""
    if candidate.is_symlink() or not candidate.is_dir():
        raise RuntimeError('Rebuilt candidate worktree is missing or unsafe')
    def capture(label, cwd, *args):
        return run(label, ['git', *args], cwd, capture=True)
    if Path(capture('verify candidate root', candidate, 'rev-parse', '--show-toplevel')).resolve() != candidate.resolve():
        raise RuntimeError('Candidate is not a separate repository worktree root')
    if capture('verify candidate HEAD', candidate, 'rev-parse', '--verify', 'HEAD^{commit}') != pin:
        raise RuntimeError('Candidate HEAD differs from reviewed commit')
    if capture('verify candidate detached state', candidate, 'rev-parse', '--abbrev-ref', 'HEAD') != 'HEAD':
        raise RuntimeError('Candidate is not detached')
    src_common = Path(capture('verify source Git directory', source,
                              'rev-parse', '--path-format=absolute', '--git-common-dir')).resolve()
    dst_common = Path(capture('verify candidate Git directory', candidate,
                              'rev-parse', '--path-format=absolute', '--git-common-dir')).resolve()
    if src_common != dst_common:
        raise RuntimeError('Candidate does not belong to the reviewed repository')
    if capture('verify candidate status', candidate, 'status', '--porcelain=v1') != expected_status:
        raise RuntimeError('Candidate status differs from rebuild receipt')


def launch(workspace, repo=REPO, branch=BRANCH, pin=PIN, *, local_repo=None):
    workspace = Path(workspace).resolve()
    if not re.fullmatch(r'[0-9a-f]{40}', pin):
        raise ValueError('Expected an exact 40-character commit SHA')
    local_repo = Path(local_repo).resolve() if local_repo is not None else None
    if local_repo is not None and workspace.is_relative_to(local_repo):
        raise ValueError('Workspace must be outside the existing local repository')
    workspace.mkdir(parents=False, exist_ok=False)
    source = workspace / 'source'
    candidate = workspace / 'candidate'
    receipt = workspace / 'release-receipt.jsonl'
    log_path = workspace / 'release-console.log'
    state = {'expectedHead':pin, 'status':'blocked', 'deploymentPerformed':False,
             'sourceMode':'local-repo' if local_repo is not None else 'github'}
    with log_path.open('x', encoding='utf-8') as log:
        def run(label, args, cwd=None, *, capture=False):
            state['step'] = label
            print('\n=== '+label+' ===', flush=True)
            log.write('\n=== '+label+' ===\n'); log.flush()
            p = subprocess.Popen(args, cwd=cwd, stdout=subprocess.PIPE,
                                 stderr=subprocess.STDOUT, text=True, encoding='utf-8', errors='replace')
            lines = []
            for line in p.stdout:
                log.write(line); log.flush(); print(line, end='', flush=True)
                if capture: lines.append(line)
            if p.wait():
                raise RuntimeError(f'{label}: exit {p.returncode}')
            return ''.join(lines).strip()
        try:
            source.mkdir()
            run('initialize isolated repository', ['git','init',str(source)])
            if local_repo is None:
                # Historical release tests read exact older Git objects.
                run('fetch reviewed commit', ['git','fetch','--no-tags',repo,pin], source)
            else:
                # Read only committed objects from an existing full local repository.
                # Never switch its branch, import dirty edits, or fetch a remote URL.
                bare = run('verify local repository', ['git','rev-parse','--is-bare-repository'],
                           local_repo, capture=True)
                if bare != 'true':
                    top = run('verify local repository root', ['git','rev-parse','--show-toplevel'],
                              local_repo, capture=True)
                    if Path(top).resolve() != local_repo:
                        raise RuntimeError('Select the root of the existing repository')
                shallow = run('verify local history', ['git','rev-parse','--is-shallow-repository'],
                              local_repo, capture=True)
                if shallow != 'false':
                    raise RuntimeError('Local repository is shallow; use a full local repository')
                available = run('verify local reviewed commit',
                                ['git','rev-parse','--verify',pin+'^{commit}'], local_repo, capture=True)
                if available != pin:
                    raise RuntimeError('Reviewed commit is not available locally')
                run('fetch reviewed local commit',
                    ['git','-c','protocol.allow=never','-c','protocol.file.allow=always',
                     'fetch','--no-tags',str(local_repo),pin], source)
            if run('verify copied history', ['git','rev-parse','--is-shallow-repository'],
                   source, capture=True) != 'false':
                raise RuntimeError('Copied repository is unexpectedly shallow')
            run('checkout reviewed commit', ['git','checkout','--detach','FETCH_HEAD'], source)
            head = run('verify checkout', ['git','rev-parse','HEAD'], source, capture=True)
            state['observedHead'] = head
            if head != pin:
                raise RuntimeError('Branch head differs from reviewed pin; no build executed')
            run('isolated rebuild', [sys.executable, '_scripts/rebuild_release_candidate.py',
                '--worktree',str(candidate),'--expected-head',pin,'--receipt',str(receipt)], source)
            state['step'] = 'verify receipt sequence'
            expected_status = validate_receipt(receipt, candidate, pin)
            verify_worktree(run, source, candidate, pin, expected_status)
            state.update(status='technical-pass',step='receipt and worktree verified',
                         receiptStepsVerified=4)
        except (OSError, ValueError, RuntimeError) as exc:
            state['reason'] = str(exc)
            print('BLOCKED: '+str(exc), file=sys.stderr)
        finally:
            (workspace/'launcher-status.json').write_text(json.dumps(state,indent=2)+'\n',encoding='utf-8')
    return 0 if state['status']=='technical-pass' else 1


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('workspace', type=Path, help='New directory; parent must already exist')
    p.add_argument('--local-repo', type=Path, help='Existing full local repository containing the pinned commit')
    args=p.parse_args()
    try:
        return launch(args.workspace, local_repo=args.local_repo)
    except (OSError, ValueError) as exc:
        print('BLOCKED: '+str(exc),file=sys.stderr)
        return 1

if __name__=='__main__':
    raise SystemExit(main())

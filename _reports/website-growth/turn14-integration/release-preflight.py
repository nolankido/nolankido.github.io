#!/usr/bin/env python3
"""Read-only strategic release preflight; a hash match is not merge approval."""
import argparse
import hashlib
import json
from pathlib import Path, PurePosixPath
import re
import sys


def blob(root, name):
    p = PurePosixPath(name)
    if not name or p.is_absolute() or '..' in p.parts or '\\' in name or ':' in name:
        raise ValueError('Invalid relative path: ' + name)
    path = root
    for part in p.parts:
        path = path / part
        if path.is_symlink():
            raise ValueError('Symlink rejected: ' + name)
    if not path.exists():
        return None
    if not path.is_file():
        raise ValueError('Not a regular file: ' + name)
    data = path.read_bytes()
    return hashlib.sha1(b'blob ' + str(len(data)).encode('ascii') + b'\0' + data).hexdigest()


def inspect(manifest, staged, checkout):
    if manifest.get('schema_version') != 1:
        raise ValueError('Unsupported manifest schema')
    rows = []
    seen = set()
    def check_hash(value):
        if not isinstance(value, str) or not re.fullmatch('[0-9a-f]{40}', value):
            raise ValueError('Invalid Git blob hash')
    def reserve(target):
        if target in seen:
            raise ValueError('Duplicate target: ' + target)
        seen.add(target)
        return blob(checkout, target)
    for entry in manifest['replace_targets']:
        target = entry['target']
        actual = reserve(target)
        variants = entry['variants']
        if not variants:
            raise ValueError('No variants: ' + target)
        for v in variants:
            check_hash(v['expected_destination_blob'])
            check_hash(v['candidate_blob'])
        bad = [v['candidate'] for v in variants
               if blob(staged, v['candidate']) != v['candidate_blob']]
        matches = [v for v in variants if actual == v['expected_destination_blob']]
        applied = [v for v in variants if actual == v['candidate_blob']]
        if bad:
            status = 'candidate_missing_or_changed'
        elif applied:
            status = 'already_candidate_review'
        elif actual is None:
            status = 'destination_missing'
        elif len(matches) != 1:
            status = 'ambiguous_variant' if matches else 'destination_drift'
        else:
            status = 'exact_variant_review'
        rows.append(dict(target=target, status=status, actual_blob=actual,
                         matching_candidates=[v['candidate'] for v in matches],
                         bad_candidates=bad))
    for entry in manifest['new_assets']:
        target = entry['target']
        actual = reserve(target)
        check_hash(entry['blob'])
        source = blob(staged, entry['source'])
        if source != entry['blob']:
            status = 'candidate_missing_or_changed'
        elif actual is None:
            status = 'new_asset_review'
        elif actual == entry['blob']:
            status = 'identical_asset_review'
        else:
            status = 'asset_collision'
        rows.append(dict(target=target, status=status, actual_blob=actual))
    acceptable = {'exact_variant_review', 'already_candidate_review',
                  'new_asset_review', 'identical_asset_review'}
    blocked = [r for r in rows if r['status'] not in acceptable]
    return dict(status='blocked' if blocked else 'hash_review_only',
                checked=len(rows), blocked=len(blocked), rows=rows,
                manual_work=manifest['manual_work'], gates=manifest['gates'],
                release_qualified=False)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--manifest', required=True, type=Path)
    parser.add_argument('--staged-root', required=True, type=Path)
    parser.add_argument('--checkout', required=True, type=Path)
    args = parser.parse_args()
    try:
        if not args.staged_root.is_dir() or not args.checkout.is_dir():
            raise ValueError('Both root directories must exist')
        manifest = json.loads(args.manifest.read_text(encoding='utf-8'))
        report = inspect(manifest, args.staged_root.resolve(), args.checkout.resolve())
        print(json.dumps(report, indent=2))
        return int(report['blocked'] != 0)
    except (OSError, ValueError, KeyError, TypeError) as exc:
        print('Preflight blocked: ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    raise SystemExit(main())

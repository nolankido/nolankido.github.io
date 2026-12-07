"""Read published course snapshots and recover their exact generated inventory."""
from contextlib import contextmanager
from functools import lru_cache
from io import BytesIO
import json
from pathlib import Path
import subprocess
import sys
import tarfile
from tempfile import TemporaryDirectory

ROOT = Path(__file__).resolve().parents[1]


def git_bytes(commit, path):
    return subprocess.check_output(['git', 'show', f'{commit}:{path}'], cwd=ROOT)


def git_archive_files(commit, paths):
    raw = subprocess.check_output(
        ['git', 'archive', '--format=tar', commit, *sorted(paths)], cwd=ROOT)
    with tarfile.open(fileobj=BytesIO(raw), mode='r:') as archive:
        return {entry.name: archive.extractfile(entry).read()
                for entry in archive if entry.isfile() and '__pycache__' not in Path(entry.name).parts}


@contextmanager
def archived_directory(commit, paths):
    with TemporaryDirectory(prefix='poker-release-snapshot-') as directory:
        root = Path(directory)
        for path, raw in git_archive_files(commit, paths).items():
            target = root / path
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(raw)
        yield root


@lru_cache(maxsize=4)
def published_snapshot(commit):
    # Run the archived metadata and inventory builders against their own inputs.
    inputs = ('_source', '_scripts', 'assets', 'downloads', 'styles.css',
              '_reports/font-css-provenance.json', '_reports/local-fonts-provenance.json')
    with archived_directory(commit, inputs) as root:
        pages, paths = json.loads(subprocess.check_output(
            [sys.executable, '-c', 'import build, json; '
             'print(json.dumps([build.public_pages(), list(map(str, build.build_outputs()))]))'],
            cwd=root / '_scripts', text=True))
    outputs = git_archive_files(commit, paths)
    return pages, {Path(path): raw.decode('utf-8') for path, raw in outputs.items()}

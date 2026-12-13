"""Load exact reviewed Git blobs for offline historical tests, never for site generation."""
from hashlib import sha1
from pathlib import Path
import re
import subprocess


def read_blob(root: Path, expected: str) -> bytes:
    """Fail closed if the requested historical Git object is unavailable or differs."""
    if not isinstance(expected, str) or re.fullmatch(r'[0-9a-f]{40}', expected) is None:
        raise ValueError('A full lowercase Git SHA-1 blob identifier is required')
    try:
        raw = subprocess.check_output(
            ['git', '-C', str(root), 'cat-file', 'blob', expected], stderr=subprocess.PIPE)
    except (OSError, subprocess.CalledProcessError) as exc:
        raise ValueError('Reviewed historical Git blob unavailable: ' + expected) from exc
    actual = sha1(b'blob ' + str(len(raw)).encode('ascii') + b'\x00' + raw).hexdigest()
    if actual != expected:
        raise ValueError('Reviewed historical Git blob mismatch: ' + expected)
    return raw

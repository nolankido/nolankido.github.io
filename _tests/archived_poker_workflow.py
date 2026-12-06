"""Read only the explicitly reviewed, intentionally removed poker workflow."""
from pathlib import Path
import reviewed_release

WORKFLOW = '.github/workflows/site-checks.yml'
BLOBS = {
    '2e9f369d57be882cc9ffbaf983056af3f4d1e07e': 'cc6a4a94314c7639507ec0201933c9c85fd5bc50',
    'b55e003f43f48289ab791683ac7d1583eb79451e': 'cc6a4a94314c7639507ec0201933c9c85fd5bc50',
    'bf9a4ae8a4f6afb173ce309bd18a954718db1eca': 'cc6a4a94314c7639507ec0201933c9c85fd5bc50',
    '515ca7e2fec02ed8177d3e0aa474a7a28fce5dc6': '84aa2b9f158de6c10b613b5e9088e20ad22ce778',
    'ca0264c251f2c999a8375d9e748521fe46ef22fe': '84aa2b9f158de6c10b613b5e9088e20ad22ce778',
    '9021d4604c9427c37dc6c788753ddf9675dfc7ba': '1c589b31f3862f242ed6abe6da5d51f7fc6054b1',
}


def before(root: Path, path: str, commit: str, reverse) -> bytes:
    """Use the frozen archive for this one path; preserve every other check."""
    if path != WORKFLOW:
        return reverse(path, (root / path).read_bytes())
    active = root / WORKFLOW
    if active.exists() or active.is_symlink():
        raise AssertionError('Intentionally removed workflow must remain absent')
    if root.resolve() != reviewed_release.ROOT.resolve():
        raise ValueError('Historical archive requires the matching repository root')
    if commit not in BLOBS:
        raise ValueError('Unreviewed poker workflow archive revision')
    # The caller still compares the independently frozen SHA-256 digest.
    return reviewed_release.read(commit, WORKFLOW, BLOBS[commit])

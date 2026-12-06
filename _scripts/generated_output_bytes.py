"""Compare and write the main generator's UTF-8 outputs as exact bytes.

Validate output paths before writing any file. This is not a transaction or
concurrent-writer lock, and it does not replace the full release gate.
"""
from pathlib import Path


def checked_target(root: Path, relative: Path) -> Path:
    """Require a regular output path below root, without symlink ancestors."""
    if not isinstance(relative, Path) or relative.is_absolute() or not relative.parts or '..' in relative.parts:
        raise ValueError('Invalid generated output path: ' + str(relative))
    target = root
    for i, part in enumerate(relative.parts):
        target = target / part
        if target.is_symlink():
            raise ValueError('Symlink in generated output path: ' + str(relative))
        if target.exists():
            if i < len(relative.parts) - 1:
                if not target.is_dir():
                    raise ValueError('Non-directory generated output ancestor: ' + str(relative))
            elif not target.is_file() or target.stat().st_nlink != 1:
                raise ValueError('Nonregular or shared generated output file: ' + str(relative))
    return target


def synchronize(root: Path, outputs: dict[Path, str], *, check: bool) -> list[str]:
    """Return all differing paths in generator order; write only in build mode.

    Read and encode every candidate before writing. A later invalid path or
    encoding must not cause an earlier output to be overwritten. Missing and
    stale regular files are normal differences, including invalid UTF-8 bytes.
    """
    root = root.resolve(strict=True)
    changes = []
    for relative, content in outputs.items():
        target = checked_target(root, relative)
        if any(parent in outputs for parent in relative.parents if parent.parts):
            raise ValueError('Generated output path is also an ancestor: ' + str(relative))
        data = content.encode('utf-8')
        if not target.exists() or target.read_bytes() != data:
            changes.append((relative, target, data))
    if not check:
        for relative, target, data in changes:
            # Recheck the path immediately before writing. This reduces stale
            # path assumptions but does not promise concurrent-writer safety.
            checked_target(root, relative)
            target.parent.mkdir(parents=True, exist_ok=True)
            target.write_bytes(data)
    return [str(relative) for relative, _, _ in changes]

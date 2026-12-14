"""Non-overwriting report publication in a trusted, non-concurrent workspace.

Temporary file and destination are on the same filesystem. Hard-link support
is required (e.g. NTFS/ext4); no unsafe fallback on unsupported filesystems.
Not a defense against hostile concurrent directory changes or power loss.
"""
from __future__ import annotations
import os
import tempfile
from pathlib import Path
from .core import require


def checked_output(bundle: Path, out: Path) -> Path:
    require(not os.path.lexists(out), "output already exists")
    require(out.name not in ("", ".", "..") and ":" not in out.name,
            "invalid report filename")
    # Windows strips trailing spaces/dots in ordinary Win32 paths.
    require(out.name == out.name.rstrip(" ."), "ambiguous report filename")
    parent = out.parent.resolve(strict=True)
    target = parent / out.name
    root = bundle.resolve(strict=True)
    require(not target.is_relative_to(root), "report must be outside bundle")
    require(parent.is_dir(), "output parent is not a directory")
    require(not os.path.lexists(target), "output already exists")
    return target


def write_new_report(target: Path, raw: bytes) -> None:
    # Publish only complete content, never overwrite even if destination appears.
    # os.link is intentionally used instead of os.replace (which overwrites).
    fd, name = tempfile.mkstemp(prefix=".caiek-report-", suffix=".tmp", dir=target.parent)
    temp = Path(name)
    try:
        with os.fdopen(fd, "wb") as stream:
            stream.write(raw)
            stream.flush()
            os.fsync(stream.fileno())
        os.link(temp, target)
    finally:
        temp.unlink()

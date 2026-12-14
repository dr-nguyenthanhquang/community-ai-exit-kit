"""Verify fixed inventory and content. Trust the verifier and optional external pin."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
import stat
import sys
from pathlib import Path
from release_inventory import FILES, MANIFEST

ROOT = Path(__file__).resolve().parents[1]


def linked(path: Path) -> bool:
    return path.is_symlink() or getattr(path, 'is_junction', lambda: False)()


def safe_file(root: Path, name: str) -> Path:
    p = root
    for part in name.split('/'):
        p = p / part
        if linked(p):
            raise ValueError(f'linked inventory path: {name}')
    if not stat.S_ISREG(p.lstat().st_mode):
        raise ValueError(f'not a regular inventory file: {name}')
    return p


def digest(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError(f'duplicate manifest key: {k}')
        result[k] = v
    return result


def verify(root: Path, expected_pin: str | None = None, strict: bool = False) -> str:
    if linked(root) or not root.is_dir():
        raise ValueError('invalid candidate root')
    path = safe_file(root, MANIFEST)
    raw = path.read_bytes()
    pin = hashlib.sha256(raw).hexdigest()
    if expected_pin is not None and (not re.fullmatch('[a-fA-F0-9]{64}', expected_pin) or pin != expected_pin.lower()):
        raise ValueError('external package manifest pin mismatch')
    items = json.loads(raw.decode('utf-8'), object_pairs_hook=unique)
    if type(items) is not dict or set(items) != FILES:
        raise ValueError('manifest inventory differs from fixed candidate allowlist')
    for name in sorted(FILES):
        expected = items[name]
        if type(expected) is not str or not re.fullmatch('[a-f0-9]{64}', expected):
            raise ValueError(f'invalid digest: {name}')
        if digest(safe_file(root, name)) != expected:
            raise ValueError(f'digest mismatch: {name}')
    if strict:
        # Strict stage has neither local artifacts nor .git. Reject linked paths and
        # unexpected directories (including empty ones), not just regular files.
        allowed_dirs = {str(Path(n).parent.as_posix()) for n in FILES}
        allowed_dirs |= {q.as_posix() for n in FILES for q in Path(n).parents}
        found = set()
        for p in root.rglob('*'):
            name = p.relative_to(root).as_posix()
            if linked(p):
                raise ValueError(f'linked staged path: {name}')
            if p.is_dir():
                if name not in allowed_dirs:
                    raise ValueError(f'unexpected staged directory: {name}')
            else:
                found.add(name)
        if found != FILES | {MANIFEST}:
            raise ValueError(f'unexpected staged inventory: {sorted(found - FILES - {MANIFEST})}')
    return pin


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--root', type=Path, default=ROOT)
    p.add_argument('--expected-manifest-sha256')
    p.add_argument('--strict', action='store_true')
    a = p.parse_args()
    try:
        pin = verify(a.root.absolute(), a.expected_manifest_sha256, a.strict)
        print(f'PASS: package manifest {len(FILES)} files; SHA256={pin}')
        print('Strict inventory verified.' if a.strict else 'Local extras excluded from verification; not authorized for staging.')
        return 0
    except (ValueError, OSError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())

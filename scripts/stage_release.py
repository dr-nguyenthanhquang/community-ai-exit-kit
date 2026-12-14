"""Create a new local review-only candidate tree from the fixed allowlist.
No Git operations, upload or publication authorization. License selection is recorded separately.
"""
from __future__ import annotations
import argparse
import re
import shutil
import sys
from pathlib import Path
from release_inventory import FILES, MANIFEST
from verify_package import ROOT, safe_file, verify

# Limited pattern scan, deliberately not a claim of absence of secrets.
PATTERNS = {
    'private-key-header': r'-----BEGIN (?:[A-Z0-9]+ )*PRIVATE KEY-----',
    'github-token': r'\b(?:gh[pousr]_[A-Za-z0-9]{30,}|github_pat_[A-Za-z0-9_]{30,})\b',
    'aws-key': r'\b(?:AKIA|ASIA)[A-Z0-9]{16}\b',
    'api-key': r'\bsk-[A-Za-z0-9_-]{20,}\b',
    'credential-url': r'https?://[^\s/@:]+:[^\s/@]+@',
}


def scan(root: Path) -> None:
    for n in sorted(FILES | {MANIFEST}):
        text = safe_file(root, n).read_text(encoding='utf-8')
        for kind, pattern in PATTERNS.items():
            if re.search(pattern, text):
                raise ValueError(f'potential {kind} in {n}; review required')


def stage(root: Path, out: Path, pin: str) -> None:
    verify(root, pin)
    out = out.parent.resolve(strict=True) / out.name
    if out.is_relative_to(root.resolve()):
        raise ValueError('review staging directory must be outside source root')
    out.mkdir(exist_ok=False)
    try:
        for name in sorted(FILES | {MANIFEST}):
            dst = out / name
            dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(safe_file(root, name), dst)
        verify(out, pin, strict=True)
        scan(out)
    except BaseException:
        shutil.rmtree(out)
        raise


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--expected-manifest-sha256', required=True)
    a = p.parse_args()
    try:
        stage(ROOT, a.out, a.expected_manifest_sha256)
        print(f'PASS: review-only stage {len(FILES)+1} files; strict inventory; limited pattern scan')
        print('HOLD: no Git upload or publication authorized. Remaining owner/rights and CI gates remain open.')
        return 0
    except (OSError, ValueError) as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 2


if __name__ == '__main__':
    sys.exit(main())

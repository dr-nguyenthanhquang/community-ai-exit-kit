"""One-command candidate validation with immutable references and retained logs."""
from __future__ import annotations
import argparse
import hashlib
import json
import os
import platform
import re
import subprocess
import sys
from pathlib import Path
from verify_package import ROOT, verify


def sha(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def capture(out: Path, log: str, args: list[str]) -> str:
    proc = subprocess.run([sys.executable, '-B', '-X', 'utf8', *args], cwd=ROOT,
                          stdout=subprocess.PIPE, stderr=subprocess.STDOUT)
    (out / log).write_bytes(proc.stdout)
    text = proc.stdout.decode('utf-8', errors='replace')
    print(text, end='' if text.endswith('\n') else '\n')
    if proc.returncode:
        raise ValueError(f'{log}: exit code {proc.returncode}')
    return text


def main() -> int:
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('--out', type=Path, required=True)
    p.add_argument('--expected-manifest-sha256', default=os.environ.get('CAIEK_MANIFEST_SHA256'))
    a = p.parse_args()
    out = a.out.resolve()
    # Keep output out of source-controlled directories.
    if not out.is_relative_to(ROOT / 'local_runs') or out == ROOT / 'local_runs':
        p.error('out must be a new subdirectory of local_runs')
    if not a.expected_manifest_sha256:
        p.error('expected package manifest digest required from trusted handoff or CI variable')
    try:
        out.mkdir(parents=True, exist_ok=False)
    except OSError as exc:
        print(f'FAIL: {exc}', file=sys.stderr)
        return 2
    evidence = {'result': 'FAIL', 'python': platform.python_version(), 'platform': platform.system()}
    try:
        evidence['package_manifest_sha256'] = verify(ROOT, a.expected_manifest_sha256)
        print('PASS: fixed package inventory and external manifest pin')
        log = capture(out, 'unit_tests.txt', ['-m', 'unittest', 'discover', '-s', 'tests', '-v'])
        m = re.search(r'^Ran (\d+) tests? in ([\d.]+)s\s*$', log, re.M)
        if not m or int(m[1]) != 57:
            raise ValueError('unexpected test count; expected 57')
        skip_lines = [line for line in log.splitlines() if ' ... skipped ' in line]
        skipped = len(skip_lines)
        allowed = (skipped == 0 or (platform.system() == 'Windows' and skipped == 1
                   and skip_lines[0].startswith('test_31_symlink_rejected ')
                   and 'symlink creation not permitted on this platform' in skip_lines[0]))
        expected_summary = 'OK (skipped=1)' if skipped else 'OK'
        if not allowed or log.strip().splitlines()[-1] != expected_summary:
            raise ValueError('unexpected test skip or summary')
        evidence['tests'] = {'total': 57, 'passed': 57 - skipped, 'skipped': skipped,
                             'failed': 0, 'errors': 0, 'seconds': float(m[2]), 'skip_details': skip_lines}
        capture(out, 'demo_stdout.txt', ['scripts/run_demo.py', '--out', str(out / 'demo')])
        paths = {'recovery_report.json': 'fresh/recovery.json', 'task_acceptance.json': 'task-acceptance.json',
                 'demo_evidence.json': 'demo-evidence.json', 'manifest-pin.txt': 'manifest-pin.txt'}
        evidence['reference_comparisons'] = {}
        for name, actual in paths.items():
            h = sha(out / 'demo' / actual)
            ref = sha(ROOT / 'results' / name)
            evidence['reference_comparisons'][name] = {'actual_sha256': h, 'reference_sha256': ref, 'match': h == ref}
            if h != ref:
                raise ValueError(f'byte-level mismatch: {name}')
        demo = json.loads((out / 'demo/demo-evidence.json').read_bytes())
        evidence['metrics'] = demo['metrics']
        evidence['task_acceptance'] = {'passed': demo['task_acceptance']['passed'], 'total': demo['task_acceptance']['total']}
        verify(ROOT, a.expected_manifest_sha256)
        evidence['result'] = 'PASS_WITH_DOCUMENTED_SKIP' if skipped else 'PASS'
        print(f"PASS: 4/4 reference files match byte-for-byte; {evidence['result']}")
        return 0
    except (ValueError, OSError, KeyError) as exc:
        evidence['error'] = str(exc)
        print(f'FAIL: {exc}', file=sys.stderr)
        return 2
    finally:
        (out / 'validation_summary.json').write_bytes((json.dumps(evidence, indent=2, sort_keys=True) + '\n').encode('utf-8'))


if __name__ == '__main__':
    sys.exit(main())

"""Regressions for the Phase 2.6 findings, separate from original 35 tests."""
from __future__ import annotations
import copy
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from caiek.core import build, canonical, recover, verify, KitError
from caiek.acceptance import evaluate
from caiek.output import checked_output, write_new_report
ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / 'scripts'))
from verify_package import verify as verify_package, digest
from release_inventory import FILES, MANIFEST
from stage_release import stage


class CorrectionTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.root = Path(tmp.name)
        self.fixture = json.loads((ROOT / 'examples/community_fixture.json').read_bytes())
        self.oracle = json.loads((ROOT / 'examples/task_expectations.json').read_bytes())
        self.kit = self.root / 'kit'
        self.output = self.root / 'report.json'

    def make(self):
        src = self.root / 'input.json'
        src.write_bytes(canonical(self.fixture))
        return build(src, self.kit)

    def cli(self, pin, output):
        return subprocess.run([sys.executable, '-m', 'caiek', 'recover', '--bundle', str(self.kit), '--expected-manifest-sha256', pin, '--as-of', '2026-12-14', '--out', str(output)], cwd=ROOT, capture_output=True)

    def test_f01_inside_kit(self):
        pin = self.make()
        result = self.cli(pin, self.kit / 'report.json')
        self.assertEqual(result.returncode, 2)
        self.assertIn(b'report must be outside bundle', result.stderr)
        self.assertEqual(verify(self.kit, pin), self.fixture)

    def test_f01_normalized_inside_kit(self):
        pin = self.make()
        d = self.root / 'other'; d.mkdir()
        result = self.cli(pin, d / '..' / 'kit' / 'report.json')
        self.assertEqual(result.returncode, 2)
        self.assertEqual(verify(self.kit, pin), self.fixture)

    def test_f01_alias_guard(self):
        # Exercise resolved-parent protection without requiring symlink privileges.
        self.make()
        alias = self.root / 'alias'; alias.mkdir()
        orig = Path.resolve
        with patch.object(type(alias), 'resolve', autospec=True, side_effect=lambda p, *a, **k: self.kit if p == alias else orig(p, *a, **k)):
            with self.assertRaisesRegex(KitError, 'outside bundle'):
                checked_output(self.kit, alias / 'report.json')

    def test_f01_valid_sibling(self):
        pin = self.make()
        self.assertEqual(self.cli(pin, self.output).returncode, 0)
        self.assertEqual(verify(self.kit, pin), self.fixture)
        self.assertTrue(self.output.is_file())

    def test_f01_reject_ambiguous_name(self):
        self.make()
        with self.assertRaises(KitError):
            checked_output(self.kit, self.root / 'report.json.')

    def test_f07_failed_fsync(self):
        with patch('caiek.output.os.fsync', side_effect=OSError('injected sync failure')):
            with self.assertRaises(OSError):
                write_new_report(self.output, b'complete')
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.root.glob('.caiek-report-*')))

    def test_f07_failed_link(self):
        with patch('caiek.output.os.link', side_effect=OSError('injected publish failure')):
            with self.assertRaises(OSError):
                write_new_report(self.output, b'complete')
        self.assertFalse(self.output.exists())
        self.assertFalse(list(self.root.glob('.caiek-report-*')))

    def test_f07_existing_destination(self):
        self.output.write_bytes(b'existing')
        with self.assertRaises(FileExistsError):
            write_new_report(self.output, b'new')
        self.assertEqual(self.output.read_bytes(), b'existing')
        self.assertFalse(list(self.root.glob('.caiek-report-*')))

    def test_f07_success_exact_bytes(self):
        write_new_report(self.output, b'abc\n')
        self.assertEqual(self.output.read_bytes(), b'abc\n')
        self.assertFalse(list(self.root.glob('.caiek-report-*')))

    def test_f02_correct_fixed_oracle(self):
        report = recover(self.kit, self.make(), '2026-12-14')
        self.assertEqual(report['semantic_service_recovery'], 'NOT_ASSESSED')
        self.assertNotIn('minimum_service_coverage_percent', report['metrics'])
        self.assertEqual(evaluate(report, self.oracle)['passed'], 4)

    def test_f02_wrong_mapping_not_semantic_success(self):
        self.fixture['services'][0]['record_id'] = 'volunteer'
        report = recover(self.kit, self.make(), '2026-12-14')
        self.assertEqual(report['metrics']['weighted_source_availability_percent'], 75)
        self.assertEqual(evaluate(report, self.oracle)['result'], 'FAIL')
        self.assertEqual(evaluate(report, self.oracle)['passed'], 3)

    def test_f02_wrong_content_right_id(self):
        self.fixture['documents'][0]['content'] = 'Synthetic only: wrong opening hours.'
        report = recover(self.kit, self.make(), '2026-12-14')
        self.assertEqual(evaluate(report, self.oracle)['result'], 'FAIL')

    def test_f02_unavailable_is_expected_not_recovered(self):
        report = recover(self.kit, self.make(), '2026-12-14')
        report['services'][3]['status'] = 'SOURCE_AVAILABLE'
        self.assertEqual(evaluate(report, self.oracle)['result'], 'FAIL')

    def test_f02_duplicate_report_service(self):
        report = recover(self.kit, self.make(), '2026-12-14')
        report['services'].append(copy.deepcopy(report['services'][0]))
        with self.assertRaisesRegex(KitError, 'task inventory'):
            evaluate(report, self.oracle)

    def test_f02_wrong_date(self):
        report = recover(self.kit, self.make(), '2026-12-15')
        with self.assertRaisesRegex(KitError, 'scope mismatch'):
            evaluate(report, self.oracle)

    def copy_package(self):
        d = self.root / 'candidate'; d.mkdir()
        for n in FILES | {MANIFEST}:
            dst = d / n; dst.parent.mkdir(parents=True, exist_ok=True)
            shutil.copyfile(ROOT / n, dst)
        return d

    def test_f04_reduced_manifest(self):
        d = self.copy_package()
        m = json.loads((d / MANIFEST).read_bytes()); m.pop('README.md')
        (d / MANIFEST).write_bytes(canonical(m))
        with self.assertRaisesRegex(ValueError, 'inventory'):
            verify_package(d)

    def test_f04_wrong_external_pin(self):
        with self.assertRaisesRegex(ValueError, 'pin mismatch'):
            verify_package(ROOT, '0'*64)

    def test_f04_duplicate_key(self):
        d = self.copy_package()
        (d / MANIFEST).write_text('{"README.md":"x","README.md":"y"}', encoding='utf-8')
        with self.assertRaisesRegex(ValueError, 'duplicate'):
            verify_package(d)

    def test_f04_strict_extra(self):
        d = self.copy_package(); (d / 'unexpected.txt').write_text('extra')
        verify_package(d)
        with self.assertRaisesRegex(ValueError, 'unexpected'):
            verify_package(d, strict=True)

    def test_f08_stage_excludes_local_files(self):
        d = self.copy_package(); (d / '.idea').mkdir(); (d / '.idea/local.xml').touch()
        out = self.root / 'review'
        stage(d, out, digest(d / MANIFEST))
        self.assertFalse((out / '.idea').exists())
        verify_package(out, strict=True)

    def test_f08_stage_inside_rejected(self):
        d = self.copy_package()
        with self.assertRaisesRegex(ValueError, 'outside source'):
            stage(d, d / 'preview', digest(d / MANIFEST))
        self.assertFalse((d / 'preview').exists())

    def test_f08_tampering_blocks_stage(self):
        d = self.copy_package(); (d / 'README.md').write_text('changed')
        out = self.root / 'review'
        with self.assertRaisesRegex(ValueError, 'digest mismatch'):
            stage(d, out, digest(d / MANIFEST))
        self.assertFalse(out.exists())

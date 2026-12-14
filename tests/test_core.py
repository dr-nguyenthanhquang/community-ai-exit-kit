from __future__ import annotations

import copy
import json
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

from caiek.core import KitError, MAX_BYTES, build, canonical, recover, sha, verify

ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "examples" / "community_fixture.json"
AS_OF = "2026-12-14"


class CoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = Path(self.tmp.name)
        self.input = self.root / "input.json"
        self.fixture = json.loads(FIXTURE.read_text(encoding="utf-8"))
        self.bundle = self.root / "kit"

    def make(self, fixture=None):
        self.input.write_bytes(canonical(self.fixture if fixture is None else fixture))
        return build(self.input, self.bundle)

    def reseal(self, name=None, content=None):
        # Simulate a modified bundle and independently supply the new digest to test schema checks.
        manifest_path = self.bundle / "manifest.json"
        manifest = json.loads(manifest_path.read_bytes())
        if name is not None:
            raw = canonical(content)
            (self.bundle / name).write_bytes(raw)
            manifest["files"][name] = {"bytes": len(raw), "sha256": sha(raw)}
        manifest_path.write_bytes(canonical(manifest))
        return sha(manifest_path.read_bytes())

    def report(self, pin, as_of=AS_OF):
        return recover(self.bundle, pin, as_of)

    def test_01_build_and_verify(self):
        pin = self.make()
        self.assertEqual(verify(self.bundle, pin), self.fixture)
        self.assertEqual(len(pin), 64)

    def test_02_deterministic_bundle(self):
        pin = self.make()
        second = self.root / "second"
        self.assertEqual(build(self.input, second), pin)
        for p in self.bundle.iterdir():
            self.assertEqual(p.read_bytes(), (second / p.name).read_bytes())

    def test_03_fresh_recovery_after_input_removed(self):
        pin = self.make()
        fresh = self.root / "fresh"
        shutil.copytree(self.bundle, fresh)
        shutil.rmtree(self.bundle)
        self.input.unlink()
        report = recover(fresh, pin, AS_OF)
        self.assertEqual(report["metrics"]["available_source_count"], 3)
        self.assertEqual(report["metrics"]["weighted_source_availability_percent"], 75)
        self.assertEqual(report["services"][0]["source"]["content"], self.fixture["documents"][0]["content"])

    def test_04_ai_required_not_claimed(self):
        report = self.report(self.make())
        self.assertEqual(report["services"][3]["reason"], "AI_REQUIRED_NOT_IMPLEMENTED")
        self.assertIsNone(report["services"][3]["source"])

    def test_05_wrong_manifest_pin(self):
        self.make()
        with self.assertRaisesRegex(KitError, "manifest digest mismatch"):
            self.report("0" * 64)

    def test_06_invalid_pin_format(self):
        self.make()
        with self.assertRaises(KitError):
            self.report("not-a-digest")

    def test_07_missing_payload(self):
        pin = self.make()
        (self.bundle / "documents.json").unlink()
        with self.assertRaisesRegex(KitError, "missing or unexpected"):
            self.report(pin)

    def test_08_modified_payload(self):
        pin = self.make()
        (self.bundle / "documents.json").write_bytes(b"[]")
        with self.assertRaisesRegex(KitError, "payload integrity failure"):
            self.report(pin)

    def test_09_rehashed_payload_still_fails_original_pin(self):
        pin = self.make()
        modified = copy.deepcopy(self.fixture["documents"])
        modified[0]["content"] = "tampered"
        self.assertNotEqual(self.reseal("documents.json", modified), pin)
        with self.assertRaisesRegex(KitError, "manifest digest mismatch"):
            self.report(pin)

    def test_10_unexpected_file(self):
        pin = self.make()
        (self.bundle / "unexpected.txt").touch()
        with self.assertRaisesRegex(KitError, "missing or unexpected"):
            self.report(pin)

    def test_11_manifest_traversal_rejected_even_with_new_pin(self):
        self.make()
        path = self.bundle / "manifest.json"
        m = json.loads(path.read_bytes())
        m["files"]["../outside.json"] = m["files"].pop("documents.json")
        path.write_bytes(canonical(m))
        with self.assertRaisesRegex(KitError, "manifest file list"):
            self.report(sha(path.read_bytes()))

    def test_12_duplicate_json_key(self):
        self.input.write_text('{"policy":{},"policy":{}}', encoding="utf-8")
        with self.assertRaisesRegex(KitError, "duplicate JSON key"):
            build(self.input, self.bundle)
        self.assertFalse(self.bundle.exists())

    def test_13_invalid_date(self):
        self.fixture["documents"][0]["valid_until"] = "2027-02-30"
        with self.assertRaises(KitError):
            self.make()

    def test_14_expired_document(self):
        self.fixture["documents"][0]["valid_until"] = "2026-12-13"
        report = self.report(self.make())
        self.assertEqual(report["services"][0]["reason"], "SOURCE_EXPIRED")
        self.assertIsNone(report["services"][0]["source"])
        self.assertEqual(report["metrics"]["weighted_source_availability_percent"], 45)

    def test_15_inclusive_validity_boundary(self):
        self.fixture["documents"][0]["valid_until"] = AS_OF
        self.assertEqual(self.report(self.make())["services"][0]["status"], "SOURCE_AVAILABLE")

    def test_16_policy_denial(self):
        self.fixture["policy"]["allow_recovery"] = False
        report = self.report(self.make())
        self.assertEqual(report["metrics"]["weighted_source_availability_percent"], 0)
        self.assertTrue(all(r["reason"] == "POLICY_DENIED" and r["source"] is None for r in report["services"]))

    def test_17_policy_expired(self):
        self.fixture["policy"]["valid_until"] = "2026-12-13"
        report = self.report(self.make())
        self.assertTrue(all(r["reason"] == "POLICY_EXPIRED" and r["source"] is None for r in report["services"]))

    def test_18_export_denied(self):
        self.fixture["documents"][0]["rights"]["allow_export"] = False
        with self.assertRaisesRegex(KitError, "export rights denied"):
            self.make()
        self.assertFalse(self.bundle.exists())

    def test_19_recovery_rights_denied(self):
        self.fixture["documents"][0]["rights"]["allow_recovery"] = False
        report = self.report(self.make())
        self.assertEqual(report["services"][0]["reason"], "RECOVERY_RIGHTS_DENIED")
        self.assertIsNone(report["services"][0]["source"])
        self.assertEqual(report["metrics"]["weighted_source_availability_percent"], 45)

    def test_20_non_synthetic_rejected(self):
        self.fixture["policy"]["classification"] = "real"
        with self.assertRaisesRegex(KitError, "only synthetic"):
            self.make()

    def test_21_unknown_document_reference(self):
        self.fixture["services"][0]["record_id"] = "absent"
        with self.assertRaisesRegex(KitError, "unknown document reference"):
            self.make()

    def test_22_duplicate_service_id(self):
        self.fixture["services"][1]["id"] = self.fixture["services"][0]["id"]
        with self.assertRaisesRegex(KitError, "duplicate service id"):
            self.make()

    def test_23_duplicate_document_id(self):
        self.fixture["documents"][1]["id"] = self.fixture["documents"][0]["id"]
        with self.assertRaisesRegex(KitError, "duplicate document id"):
            self.make()

    def test_24_invalid_weights(self):
        for weight in (True, 0, -1, 1001, 1.5, "30"):
            with self.subTest(weight=weight):
                self.fixture["services"][0]["weight"] = weight
                with self.assertRaisesRegex(KitError, "invalid service weight"):
                    self.make()

    def test_25_invalid_schema_even_with_new_digest(self):
        self.make()
        modified = copy.deepcopy(self.fixture["policy"])
        modified["allow_recovery"] = "true"
        pin = self.reseal("policy.json", modified)
        with self.assertRaisesRegex(KitError, "invalid allow_recovery"):
            self.report(pin)

    def test_26_size_limit(self):
        self.input.write_bytes(b" " * (MAX_BYTES + 1))
        with self.assertRaisesRegex(KitError, "file too large"):
            build(self.input, self.bundle)

    def test_27_no_overwrite(self):
        pin = self.make()
        with self.assertRaises(FileExistsError):
            self.make()
        self.assertEqual(verify(self.bundle, pin), self.fixture)

    def test_28_bad_evaluation_date(self):
        pin = self.make()
        with self.assertRaises(KitError):
            self.report(pin, "today")

    def test_29_empty_services(self):
        self.fixture["services"] = []
        with self.assertRaisesRegex(KitError, "invalid services list"):
            self.make()

    def test_30_recovery_deterministic(self):
        pin = self.make()
        self.assertEqual(canonical(self.report(pin)), canonical(self.report(pin)))

    def test_31_symlink_rejected(self):
        pin = self.make()
        path = self.bundle / "documents.json"
        elsewhere = self.root / "elsewhere.json"
        path.rename(elsewhere)
        try:
            path.symlink_to(elsewhere)
        except (OSError, NotImplementedError):
            self.skipTest("symlink creation not permitted on this platform")
        with self.assertRaisesRegex(KitError, "linked file rejected"):
            self.report(pin)

    def test_32_cli_error_no_report(self):
        pin = self.make()
        (self.bundle / "documents.json").write_bytes(b"tampered")
        output = self.root / "report.json"
        result = subprocess.run([sys.executable, "-m", "caiek", "recover", "--bundle", str(self.bundle),
                                 "--expected-manifest-sha256", pin, "--as-of", AS_OF, "--out", str(output)],
                                cwd=ROOT, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertFalse(output.exists())

    def test_33_cli_recover_no_overwrite(self):
        pin = self.make()
        output = self.root / "report.json"
        output.write_bytes(b"existing")
        result = subprocess.run([sys.executable, "-m", "caiek", "recover", "--bundle", str(self.bundle),
                                 "--expected-manifest-sha256", pin, "--as-of", AS_OF, "--out", str(output)],
                                cwd=ROOT, capture_output=True)
        self.assertEqual(result.returncode, 2)
        self.assertEqual(output.read_bytes(), b"existing")

    def test_34_cli_verify_and_recover(self):
        pin = self.make()
        output = self.root / "report.json"
        common = ["--bundle", str(self.bundle), "--expected-manifest-sha256", pin]
        v = subprocess.run([sys.executable, "-m", "caiek", "verify", *common], cwd=ROOT, capture_output=True, check=True)
        self.assertEqual(json.loads(v.stdout)["status"], "VERIFIED")
        subprocess.run([sys.executable, "-m", "caiek", "recover", *common, "--as-of", AS_OF, "--out", str(output)],
                       cwd=ROOT, capture_output=True, check=True)
        self.assertEqual(json.loads(output.read_bytes())["metrics"]["available_source_weight"], 75)

    def test_35_end_to_end_drill(self):
        out = self.root / "drill"
        subprocess.run([sys.executable, str(ROOT / "scripts" / "run_demo.py"), "--out", str(out)],
                       cwd=ROOT, capture_output=True, check=True)
        self.assertFalse((out / "provider_side").exists())
        self.assertTrue((out / "fresh" / "kit" / "manifest.json").is_file())
        self.assertEqual(json.loads((out / "demo-evidence.json").read_bytes())["result"], "PASS")


if __name__ == "__main__":
    unittest.main()

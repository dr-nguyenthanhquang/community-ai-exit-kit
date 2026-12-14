"""Run a repeatable provider-absence simulation using a fresh working directory.

This does not enforce OS-level network isolation or remove access to a real API.
The 'provider state' is fictional, and no real provider was ever contacted.
"""
from __future__ import annotations

import argparse
import json
import shutil
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def command(cwd: Path, *args: str) -> dict:
    completed = subprocess.run([sys.executable, "-E", "-s", "-B", "-X", "utf8", "-m", "caiek", *args],
                               cwd=cwd, capture_output=True, text=True, encoding="utf-8", check=True)
    return json.loads(completed.stdout)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True, help="new output directory")
    args = parser.parse_args()
    out = args.out.resolve()
    out.mkdir(parents=True, exist_ok=False)
    staging = out / "provider_side"
    staging.mkdir()
    shutil.copyfile(ROOT / "examples" / "community_fixture.json", staging / "input.json")
    (staging / "provider_state.txt").write_text("SIMULATED PROVIDER STATE; NO SECRET", encoding="utf-8")
    built = command(ROOT, "build", "--input", str(staging / "input.json"), "--out", str(staging / "kit"))
    pin = built["manifest_sha256"]
    # Transfer the pin separately in this simulation. Real operators need a trusted channel.
    (out / "manifest-pin.txt").write_bytes((pin + "\n").encode("ascii"))
    fresh = out / "fresh"
    fresh.mkdir()
    shutil.copytree(staging / "kit", fresh / "kit")
    shutil.copytree(ROOT / "caiek", fresh / "caiek", ignore=shutil.ignore_patterns("__pycache__"))
    shutil.rmtree(staging)
    if staging.exists():
        raise RuntimeError("simulated provider directory was not removed")
    verified = command(fresh, "verify", "--bundle", "kit", "--expected-manifest-sha256", pin)
    report = command(fresh, "recover", "--bundle", "kit", "--expected-manifest-sha256", pin,
                     "--as-of", "2026-12-14", "--out", "recovery.json")
    sys.path.insert(0, str(ROOT))
    from caiek.acceptance import evaluate
    oracle = json.loads((ROOT / "examples/task_expectations.json").read_bytes())
    task_results = evaluate(report, oracle)
    if task_results["result"] != "PASS":
        raise RuntimeError("fixed task acceptance failed")
    (out / "task-acceptance.json").write_bytes((json.dumps(task_results, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    expected_status = {"library_hours": "SOURCE_AVAILABLE", "volunteer_registration": "SOURCE_AVAILABLE",
                       "resource_directory": "SOURCE_AVAILABLE", "open_ended_qa": "UNAVAILABLE"}
    actual_status = {r["service_id"]: r["status"] for r in report["services"]}
    expected_metrics = {"available_source_count": 3, "total_count": 4, "available_source_weight": 75,
                        "total_weight": 100, "weighted_source_availability_percent": 75.0}
    if actual_status != expected_status or report["metrics"] != expected_metrics:
        raise RuntimeError("demo acceptance failed")
    evidence = {"result": "PASS", "simulation": "provider-side staging removed; separate child process",
                "provider_side_removed": not staging.exists(), "verified": verified,
                "metrics": report["metrics"], "service_status": actual_status, "task_acceptance": task_results,
                "limitations": ["No real API or LLM executed.", "No OS-enforced isolation or independent operator test.",
                                "Synthetic source availability and fixed task acceptance, not an empirical effectiveness estimate."]}
    (out / "demo-evidence.json").write_bytes((json.dumps(evidence, indent=2, sort_keys=True) + "\n").encode("utf-8"))
    print(json.dumps(evidence, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()

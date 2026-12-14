"""Fixture-specific exact-match acceptance against a separate task oracle.

Not a general semantic evaluator. The oracle was authored during AI-assisted
 development and requires human review. Do not derive it from the tested kit.
"""
from __future__ import annotations
from typing import Any
from .core import require


def evaluate(report: dict[str, Any], oracle: dict[str, Any]) -> dict[str, Any]:
    require(report["format"] == "caiek-source-availability-report-2", "wrong report schema")
    require(report["dataset_id"] == oracle["dataset_id"] and report["as_of"] == oracle["as_of"], "oracle scope mismatch")
    rows = report["services"]
    actual = {r["service_id"]: r for r in rows}
    tasks = oracle["tasks"]
    expected = {t["service_id"]: t for t in tasks}
    require(len(rows) == len(actual) and len(tasks) == len(expected) and set(actual) == set(expected), "task inventory mismatch")
    checks = []
    for t in tasks:
        r = actual[t["service_id"]]
        source = r["source"]
        ok = r["weight"] == t["weight"] and r["status"] == t["status"]
        if t["status"] == "SOURCE_AVAILABLE":
            ok = ok and r["reason"] is None and isinstance(source, dict) and all(
                source.get(k) == t[v] for k, v in (("id", "source_id"), ("source_ref", "source_ref"), ("content", "expected_content")))
        else:
            ok = ok and source is None and r["reason"] == t["reason"]
        checks.append({"service_id": t["service_id"], "expected_status": t["status"], "pass": bool(ok)})
    correct = sum(c["pass"] for c in checks)
    return {"result": "PASS" if correct == len(checks) else "FAIL", "passed": correct,
            "total": len(checks), "checks": checks,
            "scope": "Fixed synthetic task oracle; exact source content and expected unavailability; not real-world semantic validation."}

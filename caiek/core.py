"""Portable synthetic exit kit. No networking, no model inference.

The caller supplies a trusted manifest digest. A digest is not a signature.
Only use in a trusted local workspace; concurrent adversarial file changes are
outside the threat model. The rights and approval fields are declarations,
not evidence of legal authority. No real or personal data are supported.
"""
from __future__ import annotations

import hashlib
import hmac
import json
import re
import shutil
import stat
from datetime import date
from pathlib import Path
from typing import Any

FORMAT = "caiek-synthetic-1"
MAX_BYTES = 2 * 1024 * 1024
MAX_ITEMS = 1000
PAYLOADS = ("documents.json", "policy.json", "services.json")
ALL_FILES = frozenset((*PAYLOADS, "manifest.json"))
ID_RE = re.compile(r"[a-z][a-z0-9_-]{0,63}")
SHA_RE = re.compile(r"[a-f0-9]{64}")


class KitError(ValueError):
    """Invalid or unsupported kit/input."""


def require(ok: bool, message: str) -> None:
    if not ok:
        raise KitError(message)


def object_keys(obj: Any, keys: set[str], label: str) -> None:
    require(type(obj) is dict and set(obj) == keys, f"invalid {label} fields")


def text(value: Any, label: str, max_len: int = 200) -> None:
    require(type(value) is str and 0 < len(value) <= max_len and bool(value.strip()),
            f"invalid {label}")
    # Reject control and surrogate characters; content may have line breaks/tabs.
    require(all((ord(c) >= 32 or c in "\n\t") and not 0xD800 <= ord(c) <= 0xDFFF
                for c in value), f"invalid characters in {label}")


def identifier(value: Any, label: str) -> None:
    require(type(value) is str and ID_RE.fullmatch(value) is not None, f"invalid {label}")


def day(value: Any, label: str = "date") -> date:
    require(type(value) is str and re.fullmatch(r"\d{4}-\d{2}-\d{2}", value) is not None,
            f"invalid {label}: expected YYYY-MM-DD")
    try:
        parsed = date.fromisoformat(value)
    except ValueError as exc:
        raise KitError(f"invalid {label}") from exc
    require(parsed.isoformat() == value, f"invalid {label}")
    return parsed


def boolean(value: Any, label: str) -> None:
    require(type(value) is bool, f"invalid {label}")


def sequence(obj: Any, label: str) -> None:
    require(type(obj) is list and 0 < len(obj) <= MAX_ITEMS, f"invalid {label} list")


def _no_duplicate(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    obj: dict[str, Any] = {}
    for key, value in pairs:
        require(key not in obj, f"duplicate JSON key: {key}")
        obj[key] = value
    return obj


def _bad_constant(value: str) -> None:
    raise KitError(f"non-finite JSON constant: {value}")


def parse(raw: bytes) -> Any:
    try:
        return json.loads(raw.decode("utf-8"), object_pairs_hook=_no_duplicate,
                          parse_constant=_bad_constant)
    except (UnicodeError, json.JSONDecodeError, RecursionError, ValueError) as exc:
        if isinstance(exc, KitError):
            raise
        raise KitError("invalid UTF-8 JSON") from exc


def canonical(obj: Any) -> bytes:
    return (json.dumps(obj, ensure_ascii=False, sort_keys=True, indent=2,
                       allow_nan=False) + "\n").encode("utf-8")


def sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _junction(path: Path) -> bool:
    return getattr(path, "is_junction", lambda: False)()


def read_regular(path: Path) -> bytes:
    require(not path.is_symlink() and not _junction(path), f"linked file rejected: {path.name}")
    try:
        metadata = path.lstat()
        require(stat.S_ISREG(metadata.st_mode), f"not a regular file: {path.name}")
        require(metadata.st_size <= MAX_BYTES, f"file too large: {path.name}")
        with path.open("rb") as f:
            raw = f.read(MAX_BYTES + 1)
        require(len(raw) <= MAX_BYTES, f"file too large: {path.name}")
        return raw
    except OSError as exc:
        raise KitError(f"cannot read {path.name}: {exc}") from exc


def validate(policy: Any, services: Any, documents: Any) -> None:
    object_keys(policy, {"dataset_id", "classification", "approved_by", "allow_recovery",
                         "valid_until"}, "policy")
    identifier(policy["dataset_id"], "dataset_id")
    require(policy["classification"] == "synthetic", "only synthetic fixtures are supported")
    text(policy["approved_by"], "declared approver")
    boolean(policy["allow_recovery"], "allow_recovery")
    day(policy["valid_until"], "policy valid_until")

    sequence(documents, "documents")
    doc_ids: set[str] = set()
    for doc in documents:
        object_keys(doc, {"id", "title", "content", "source_ref", "valid_until", "rights"}, "document")
        identifier(doc["id"], "document id")
        require(doc["id"] not in doc_ids, "duplicate document id")
        doc_ids.add(doc["id"])
        text(doc["title"], "document title")
        text(doc["content"], "document content", 20000)
        text(doc["source_ref"], "source reference", 500)
        require(doc["source_ref"].startswith("synthetic:"), "source_ref must be synthetic")
        day(doc["valid_until"], "document valid_until")
        rights = doc["rights"]
        object_keys(rights, {"allow_export", "allow_recovery"}, "rights")
        boolean(rights["allow_export"], "allow_export")
        boolean(rights["allow_recovery"], "allow_recovery")
        require(rights["allow_export"], "export rights denied")

    sequence(services, "services")
    service_ids: set[str] = set()
    for svc in services:
        object_keys(svc, {"id", "title", "weight", "mode", "record_id"}, "service")
        identifier(svc["id"], "service id")
        require(svc["id"] not in service_ids, "duplicate service id")
        service_ids.add(svc["id"])
        text(svc["title"], "service title")
        require(type(svc["weight"]) is int and 1 <= svc["weight"] <= 1000, "invalid service weight")
        require(svc["mode"] in ("source_lookup", "ai_required"), "invalid service mode")
        if svc["mode"] == "source_lookup":
            identifier(svc["record_id"], "record_id")
            require(svc["record_id"] in doc_ids, "unknown document reference")
        else:
            require(svc["record_id"] is None, "AI-only service cannot have a source-only record")


def build(source: Path, target: Path) -> str:
    data = parse(read_regular(source))
    object_keys(data, {"policy", "services", "documents"}, "input")
    validate(data["policy"], data["services"], data["documents"])
    payloads = {name: canonical(data[name[:-5]]) for name in PAYLOADS}
    require(all(len(raw) <= MAX_BYTES for raw in payloads.values()), "payload too large")
    manifest = canonical({"format": FORMAT, "files": {
        name: {"sha256": sha(raw), "bytes": len(raw)} for name, raw in payloads.items()}})
    # Only create a new directory; never overwrite an existing one.
    target.mkdir(parents=False, exist_ok=False)
    try:
        for name, raw in payloads.items():
            (target / name).write_bytes(raw)
        (target / "manifest.json").write_bytes(manifest)
    except OSError:
        shutil.rmtree(target)
        raise
    return sha(manifest)


def verify(bundle: Path, expected_manifest_sha256: str) -> dict[str, Any]:
    require(type(expected_manifest_sha256) is str and SHA_RE.fullmatch(expected_manifest_sha256) is not None,
            "expected manifest SHA-256 must be 64 lowercase hexadecimal characters")
    require(bundle.is_dir() and not bundle.is_symlink() and not _junction(bundle), "invalid bundle directory")
    require({p.name for p in bundle.iterdir()} == ALL_FILES, "missing or unexpected kit files")
    manifest_raw = read_regular(bundle / "manifest.json")
    require(hmac.compare_digest(sha(manifest_raw), expected_manifest_sha256), "manifest digest mismatch")
    manifest = parse(manifest_raw)
    object_keys(manifest, {"format", "files"}, "manifest")
    require(manifest["format"] == FORMAT, "unsupported kit format")
    object_keys(manifest["files"], set(PAYLOADS), "manifest file list")
    data = {}
    for name in PAYLOADS:  # Never open a path provided by the manifest.
        entry = manifest["files"][name]
        object_keys(entry, {"sha256", "bytes"}, "manifest entry")
        require(type(entry["bytes"]) is int and 0 <= entry["bytes"] <= MAX_BYTES,
                "invalid manifest file size")
        require(type(entry["sha256"]) is str and SHA_RE.fullmatch(entry["sha256"]) is not None,
                "invalid payload digest")
        raw = read_regular(bundle / name)
        require(len(raw) == entry["bytes"] and hmac.compare_digest(sha(raw), entry["sha256"]),
                f"payload integrity failure: {name}")
        data[name[:-5]] = parse(raw)
    validate(data["policy"], data["services"], data["documents"])
    return data


def recover(bundle: Path, expected_manifest_sha256: str, as_of: str) -> dict[str, Any]:
    """Verify first, then retrieve only mapped, policy-allowed sources.

    All dates are inclusive. The caller supplies the evaluation date. A passed
    integrity check does not imply authorization, freshness or factual truth.
    """
    evaluation_date = day(as_of, "as_of")
    data = verify(bundle, expected_manifest_sha256)
    policy = data["policy"]
    documents = {doc["id"]: doc for doc in data["documents"]}
    results = []
    for svc in data["services"]:
        result = {"service_id": svc["id"], "title": svc["title"], "weight": svc["weight"],
                  "status": "UNAVAILABLE", "reason": None, "source": None}
        if not policy["allow_recovery"]:
            result["reason"] = "POLICY_DENIED"
        elif day(policy["valid_until"]) < evaluation_date:
            result["reason"] = "POLICY_EXPIRED"
        elif svc["mode"] == "ai_required":
            result["reason"] = "AI_REQUIRED_NOT_IMPLEMENTED"
        else:
            doc = documents[svc["record_id"]]
            if not doc["rights"]["allow_recovery"]:
                result["reason"] = "RECOVERY_RIGHTS_DENIED"
            elif day(doc["valid_until"]) < evaluation_date:
                result["reason"] = "SOURCE_EXPIRED"
            else:
                result.update(status="SOURCE_AVAILABLE", reason=None,
                              source={key: doc[key] for key in ("id", "title", "content", "source_ref", "valid_until")})
        results.append(result)
    passed = [r for r in results if r["status"] == "SOURCE_AVAILABLE"]
    num = sum(r["weight"] for r in passed)
    denom = sum(r["weight"] for r in results)
    return {"format": "caiek-source-availability-report-2", "kit_format": FORMAT, "dataset_id": policy["dataset_id"], "synthetic": True,
            "manifest_sha256": expected_manifest_sha256, "as_of": as_of,
            "mode": "source_only_no_ai", "semantic_service_recovery": "NOT_ASSESSED", "services": results,
            "metrics": {"available_source_count": len(passed), "total_count": len(results),
                        "available_source_weight": num, "total_weight": denom,
                        "weighted_source_availability_percent": round(100 * num / denom, 6)},
            "limitations": ["Synthetic fixture; no real provider outage or model migration.",
                            "Source availability is not semantic task completion or minimum service coverage.",
                            "Rights and approval are declarations, not legal verification.",
                            "Digest pin must be independently trusted; no digital signature."]}

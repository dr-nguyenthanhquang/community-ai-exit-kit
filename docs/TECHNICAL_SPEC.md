# Technical specification v0.1.4

The technical behavior and fixed synthetic protocol are unchanged from v0.1.1. v0.1.2 through v0.1.4 change packaging/version metadata and documentation only.

Scope: synthetic source-only recovery. Kit format `caiek-synthetic-1` remains unchanged; the fixture service titles and report schema change. The new report format `caiek-source-availability-report-2` identifies `kit_format` separately. No backward-compatible metric aliases: consumers must migrate deliberately. A previous kit is structurally readable but the fixed task oracle applies only to the stated fixture/date.

| Requirement | Implementation |
|---|---|
| FR-01–03 | Declared service inventory, source records, dates, rights and approval; schema validation, synthetic-only data. |
| FR-04–06 | New bundle, exact four-file inventory, SHA-256 of payloads and manifest, trusted external manifest pin. |
| FR-07–10 | Evaluate policy and document dates (inclusive), rights, source lookup vs AI required; return only mapped allowed content or unavailable reason. |
| FR-11 | WSA = 100 × sum(weights of SOURCE_AVAILABLE rows) / sum(all declared weights); availability not correctness or complete service recovery. |
| FR-12 | Deterministic report with explicit semantic_service_recovery=NOT_ASSESSED, source provenance and unavailable reasons. |
| FR-13–14 | Simulated staging removal, separate subprocess, fixed task oracle, 35 adapted original and 22 additional regression test methods. |
| FR-15 | Reject output within resolved kit and existing output, publish complete temporary file via no-overwrite hard link after flush/fsync. |
| FR-16 | Separate fixed package inventory, optional externally supplied manifest pin in verifier (required by validation and staging), strict allowlisted staging. |
| FR-17 | Reproduce four output files exactly; validate expected test count, fail unexpected skips, document Windows symlink skip. |

NFR: Python 3.12+, stdlib runtime, no LLM/API/GPU, offline application logic, UTF-8 LF canonical JSON, no real data, no concurrent adversarial writes. Hard-link support in output filesystem is required; no unsafe fallback. Temporary-file cleanup is subject to filesystem availability; a failure after successful publication may leave a complete report and an orphan temp name, not a deliberately published partial file. No durability guarantee under crash/power loss. No automatic legal rights validation or authentication. `scripts/validate_candidate.py` restricts evidence to a new `local_runs` subdirectory. All handoff files are verified against the manifest; manifest pin must come from a separately trusted source.

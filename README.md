# Community AI Exit Kit (CAIEK)

**v0.1.2 — licensed publication candidate; private review only, not approved for remote deployment or public distribution.**

CAIEK is an AI-assisted research demonstrator exploring whether essential community information remains accessible when an AI provider is unavailable. This version packages declared synthetic information and policy, checks a separately trusted manifest digest, and retrieves mapped sources without calling a model. It does not restore an actual AI application, complete real transactions, or demonstrate community adoption.

## Quick start

Python 3.12+; standard library only. Use a trusted local directory on a filesystem supporting hard links (e.g. NTFS or ext4). No API key or GPU. From the extracted project root:

```sh
python -B -X utf8 -m unittest discover -s tests -v
python -B -X utf8 scripts/run_demo.py --out local_runs/demo_01
```

For the complete gated replay use `scripts/validate_candidate.py` with `--out local_runs/validation_01 --expected-manifest-sha256 <trusted-package-manifest-digest>`. Obtain the digest from the separate handoff message, not the same package. Each run needs a new output directory. See [Windows instructions](HUONG_DAN_WINDOWS.md).

## Design and evidence

- Four fictional information/service requirements, three mapped and available sources, one open-ended AI service unavailable.
- Weighted Source Availability (WSA) = 75% for this fixed fixture. This is **not** empirical Minimum Service Coverage or a measured improvement over a baseline. Report schema changed from v0.1.0.
- A separate fixed task oracle compares source identity, reference, exact expected text, weight and expected unavailability. Four matching tasks include the expected *unavailable* AI task. The oracle was authored during AI-assisted development, not independently collected from community users. See `examples/task_expectations.json` and `caiek/acceptance.py`.
- Failure cases include wrong source mapping/content, corrupted kit, denied/expired policy, path inside kit, output write/publish failures, and reduced package inventory.
- Reference artifacts in `results/` are from a synthetic run, not production evidence. The validation runner checks four files byte-for-byte, records tests/skips and compares a fixed package inventory and separately supplied manifest pin.

## Boundaries and release

No real AI provider, no LLM, no network isolation enforced by the OS, no real/personal data, no access-control guarantee, no semantic recovery measurement, no independent operator or community pilot. Hashes are not signatures; an operator must trust the reference and the software. The application policy governs report output only, not filesystem readability. Trusted non-concurrent local workspace assumed; unsupported filesystems fail closed. No security certification.

Read [architecture](docs/ARCHITECTURE.md), [specification](docs/TECHNICAL_SPEC.md), [protocol](docs/RESEARCH_PROTOCOL.md), [audit dispositions](docs/PHASE_2_REPORT.md), [provenance](docs/PROVENANCE.md), and [release gate](docs/RELEASE_GATE.md).

## Validation history and license

The applicant personally executed v0.1.0 and v0.1.1 on Windows/Python 3.12.6. For v0.1.1, the supplied record reports 56 tests passed, 1 documented symlink skip, 22/22 regression tests passed, WSA 75%, fixed-task acceptance 4/4 (including expected unavailability), and 4/4 byte-identical reference outputs compared with Linux. This is prior-version synthetic evidence; the new candidate requires a fresh Windows replay.

The project lead approved Apache-2.0 for CAIEK material he is authorized to license. See [LICENSE](LICENSE), [NOTICE](NOTICE), [third-party review](docs/THIRD_PARTY.md) and [provenance](docs/PROVENANCE.md). No third-party rights or exclusive copyright are asserted. Citation metadata is in [CITATION.cff](CITATION.cff). No release date or DOI is assigned. This version has an inactive CI example only. Full personal source/rights review and separate deployment/publication approval remain open.

Independent research; no Mozilla award, endorsement or funded deployment. AI-assisted implementation, oracle, tests and documents; no community pilot or independent operator validation. See [security scope](SECURITY.md) and [release gate](docs/RELEASE_GATE.md).

# Community AI Exit Kit (CAIEK)

**v0.1.4 — research positioning and documentation refinement of the validated v0.1.3 demonstrator. Private publication candidate; public release not authorized at preparation.**

CAIEK is a researcher-led research demonstrator exploring whether essential community information remains accessible when an AI provider is unavailable. This version packages declared synthetic information and policy, checks a separately trusted manifest digest, and retrieves mapped sources without calling a model. It does not restore an actual AI application, complete real transactions, or demonstrate community adoption.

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
- A separate fixed task oracle compares source identity, reference, exact expected text, weight and expected unavailability. Four matching tasks include the expected *unavailable* AI task. The oracle was developed for this synthetic fixture with AI assistance, not independently collected from community users. See `examples/task_expectations.json` and `caiek/acceptance.py`.
- Failure cases include wrong source mapping/content, corrupted kit, denied/expired policy, path inside kit, output write/publish failures, and reduced package inventory.
- Reference artifacts in `results/` are from a synthetic run, not production evidence. The validation runner checks four files byte-for-byte, records tests/skips and compares a fixed package inventory and separately supplied manifest pin.

## Boundaries and release

No real AI provider, no LLM, no network isolation enforced by the OS, no real/personal data, no access-control guarantee, no semantic recovery measurement, no independent operator or community pilot. Hashes are not signatures; an operator must trust the reference and the software. The application policy governs report output only, not filesystem readability. Trusted non-concurrent local workspace assumed; unsupported filesystems fail closed. No security certification.

Read [architecture](docs/ARCHITECTURE.md), [specification](docs/TECHNICAL_SPEC.md), [protocol](docs/RESEARCH_PROTOCOL.md), [audit dispositions](docs/PHASE_2_REPORT.md), [provenance](docs/PROVENANCE.md), and [release gate](docs/RELEASE_GATE.md).

## Validation history and license

The project lead personally configured Windows/Python 3.12.6 and validated v0.1.0 through v0.1.3. For v0.1.3, the supplied Windows execution record reports 56 of 57 tests passed, one documented permission-related symlink skip, 22/22 regression tests passed, zero failures/errors, and four byte-identical reference outputs compared with Linux/Python 3.13.5 (57/57 tests passed). WSA was 75% and fixed-task acceptance was 4/4 for the fictional fixture. The v0.1.3 private deployment was verified by the project lead using a fresh clone: all 38 files and Git blobs matched, with both commits preserved.

v0.1.4 refines documentation, citation/version metadata and the package manifest only. Recovery, acceptance, output and validation logic, synthetic fixture, oracle, all 57 test cases and four reference files are unchanged. These historical results refer to v0.1.3, not a new independent evaluation of v0.1.4. Re-run the gated validation for the exact candidate; retain separate evidence before deployment. Historical reports preserve their original decisions; see the current [release gate](docs/RELEASE_GATE.md) and [provenance](docs/PROVENANCE.md).

The project lead approved Apache-2.0 for CAIEK material he is authorized to license and confirmed source/rights review and private deployment on 14 December 2026. See [LICENSE](LICENSE), [NOTICE](NOTICE), [third-party review](docs/THIRD_PARTY.md) and [provenance](docs/PROVENANCE.md). These owner declarations do not establish exclusive copyright or independent legal clearance of every component. Cite the exact version using [CITATION.cff](CITATION.cff). No public release date or DOI is assigned at preparation.

CI is deliberately deferred. The example under `docs/ci/` is inert; no GitHub-hosted CI has been executed as of the 14 December 2026 audit. The project lead verified repository-level disablement during the v0.1.3 private update; recheck this setting before any further deployment. Local validation is the current alternative; no CI badge or supply-chain security certification is claimed.

CAIEK is an independent, researcher-led project integrating research software engineering, systematic testing, and reproducible validation. The project lead directs its research and technical development, reviews the source code and evaluation criteria, and personally conducts Windows validation, version governance, and repository integrity verification. Generative AI was used to support development and documentation, with detailed contributions recorded in the [development provenance](docs/PROVENANCE.md).

Independent research; no Mozilla award, endorsement or funded deployment. No community pilot or independent operator validation. See [security scope](SECURITY.md) and [release gate](docs/RELEASE_GATE.md).

# Phase 2.7.4 — licensed publication candidate

Date: 14 December 2026. Scope: prepare v0.1.2 separately from sealed v0.1.0 and v0.1.1. The project lead approved Apache-2.0 for legally distributable components and confirmed no relation to company/university contracts. These are limited declarations, not final release authorization.

Changes: add LICENSE (unmodified standard English text), NOTICE (project attribution only), CITATION.cff (project lead as citation contact, no published release date or DOI), SECURITY.md and external component review; update version, README, Windows guide, provenance, release gate, fixed inventory, and manifest. Preserve previous results and test cases. Move the unexecuted CI draft from `.github/workflows/tests.yml` to `docs/ci/tests.yml.example` byte-for-byte. Retain Phase 2.7.1 report as historical, not evidence for this version's new run.

Acceptance: exact archive and prior locked files checked; new manifest pin verified; rerun 57 tests and four reference comparisons; create strict staged preview and check exclusion of local extras. Current execution evidence is supplied separately from this sealed package so logs and approval drafts cannot be confused with release files. Review on Windows is still required. No remote GitHub storage, CI or public release is authorized by this package.

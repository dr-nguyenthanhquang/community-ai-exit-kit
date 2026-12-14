# Phase 2.7.1 corrective implementation dispositions (historical)

This archived narrative describes v0.1.1 at handoff; its pending Windows/CI/license statements are historical. See [current provenance](PROVENANCE.md) and [Phase 2.7.4](PHASE_2.7.4.md) for updates.

Date: 14 December 2026. v0.1.0 frozen (26 original file hashes and original ZIP independently checked before copying); v0.1.1 corrective candidate.

| Audit finding | Correction / residual scope |
|---|---|
| F01 | Output guard resolves parent and kit; rejects inside-kit output and ambiguous name. Regression includes direct/normalized path, simulated alias, valid sibling. |
| F02 | Renamed structural metric WSA, statuses and information-only titles; report explicitly marks semantic recovery NOT_ASSESSED; separate fixed oracle detects deliberately wrong mapping and content. General semantic acceptance and community-defined tasks remain open. |
| F03 | Documented plaintext storage and policy scope. No access-control claim; synthetic-only. |
| F04 | Exact fixed allowlist, duplicate key rejection, digest format, link checks, optional external manifest pin; strict stage checks extras. External pin required in gate scripts. |
| F05 | Full SHA action pins, no persisted checkout credentials, read-only permission, manual dispatch, Python patch matrix, enforced test/skip and reference comparisons, logs/artifact upload. Remote execution pending, checkout upstream source confirmation pending (pin corroborated in public GitHub examples). Review all pinned action versions before enablement; historical Python versions for replay, not security recommendation. |
| F06 | Prior Windows symlink skip remains possible; do not elevate privileges just for this test. Linux direct symlink test and simulated resolved-parent alias regression are not Windows real alias tests. |
| F07 | Temporary file, flush/fsync and no-overwrite hard link; injected fsync/link failures and existing destination regressions; unsupported filesystems fail. No crash, hostile concurrent path or directory-durability assurance. |
| F08 | Additional ignores, LF normalization, fixed allowlisted review-only staging, strict inventory and limited credential patterns. Git history and actual owner machine are not inspected. |

Reference hashes are in the handoff, `results/`, and separately generated validation evidence. Code and oracle changes are AI-assisted; applicant's v0.1.1 review and Windows run pending. Source-to-source comparison against all other projects, IP rights, licence and explicit release approval remain open. No GitHub deployment or public release in this phase.

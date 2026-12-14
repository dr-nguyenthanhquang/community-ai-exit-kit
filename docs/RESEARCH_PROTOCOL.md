# Preliminary research protocol v0.1.4

The technical behavior and fixed synthetic protocol are unchanged from v0.1.1. v0.1.2 through v0.1.4 change packaging/version metadata and documentation only.

Research hypothesis: portable source availability may preserve some useful community information when an AI-dependent service is unavailable. The current demonstrator tests this hypothesis only at the structural, fixed-fixture level; no causal or empirical claim.

- Fixture: four fictional tasks, weights 30/25/20/25. Three source lookup tasks and one open-ended AI-required task. Explicit evaluation date 2026-12-14. Oracle authored separately from kit and checked by exact source identity, source reference, exact expected text, weights, status, reason. Oracle is not external ground truth or an independent human assessment. Correct unavailability is a passing acceptance check, not a recovered service.
- WSA = weighted fraction of mapped, allowed, unexpired sources available after verified kit retrieval. It remains 75% in the wrong-mapping counterexample; the task oracle fails that case. No MSC or real service quality inference.
- Negative controls: wrong mapping, wrong content with correct ID, changed date, duplicate task report rows, malformed/reduced manifest, inside-kit report path, fsync and link failures, existing output, local extras excluded from stage.
- Reproducibility: same candidate bytes, fixture, date and trusted manifest pin; compare report, task acceptance, demo evidence and pin bytes. Windows symlink skip is allowed only with stated exact reason, not counted as a pass. No speed comparison across hardware.
- Future evaluation: community co-design and consent, independent task acceptance criteria, privacy and legal review, OS isolation and independently operated drill, actual service integration, then equivalent-resource comparisons against backup/restore, offline-first, gateway failover and model migration. Current baseline v0.1.0 is versioned technical evidence, not a comparator for efficacy. Preserve distinct funding and project artifacts.

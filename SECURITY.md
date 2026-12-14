# Security and responsible reporting

## Scope

CAIEK v0.1.4 is a synthetic research demonstrator, not a production or security-certified service. Use a trusted local workspace, a separately trusted manifest digest, and a filesystem supporting hard links. Do not use it with real personal, client or sensitive information. There is no authentication, encryption, signature validation, OS-enforced isolation or hostile concurrent-writer protection. Plaintext exported sources remain readable on disk regardless of report policy.

## Reporting

For private review, contact the project lead through the existing private project communication channel. Do not post credentials, sensitive data or working exploit details in public issues. For a future authorized public release, the proposed reporting route is GitHub private vulnerability reporting (Security > Report a vulnerability), if enabled and available. Confirm the route during release review; no public reporting channel is claimed to be active at preparation. If it is unavailable, use an established private contact with the project lead rather than public issues.

## Maintenance

No security-support SLA or supported production release is promised. The CI file under `docs/ci/` is an inert example, not an active GitHub Actions workflow. Three historical pins were verified against upstream tags on 14 December 2026; this is not transitive dependency clearance. Do not activate CI without a separate review and approval. Repository-level disablement was verified in the supplied v0.1.3 private-update records; recheck before further deployment.

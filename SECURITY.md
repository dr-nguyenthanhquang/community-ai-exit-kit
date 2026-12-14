# Security and responsible reporting

## Scope

CAIEK v0.1.2 is a synthetic research demonstrator, not a production or security-certified service. Use a trusted local workspace, a separately trusted manifest digest, and a filesystem supporting hard links. Do not use it with real personal, client or sensitive information. There is no authentication, encryption, signature validation, OS-enforced isolation or hostile concurrent-writer protection. Plaintext exported sources remain readable on disk regardless of report policy.

## Reporting

For this private candidate, contact the project lead through the existing project communication channel. Do not post credentials, sensitive data or working exploit details in public issues. A public vulnerability reporting channel will be designated if the project is published; none is claimed to exist yet.

## Maintenance

No security-support SLA or supported production release is promised. The CI file under `docs/ci/` is an inert example, not an active GitHub Actions workflow. Verify all upstream action pins, current advisories, runtime versions and permissions before any separate CI enablement decision.

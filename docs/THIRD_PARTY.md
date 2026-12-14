# External components and attribution — v0.1.4

The project includes the full Apache License 2.0 text copied unchanged from the Linux environment's `/usr/share/common-licenses/Apache-2.0`. The authoritative license is https://www.apache.org/licenses/LICENSE-2.0.txt (English, January 2004). This does not imply ASF affiliation.

The package declares no third-party Python runtime packages. Static imports are local modules or Python standard-library modules. Python itself is not distributed in this archive; its own license and notices apply to the runtime. No external models or datasets are bundled. The dataset, task oracle and reference outputs are fictional project artifacts, not community records. Static inspection does not establish independent copyright clearance or absence of all copied/adapted content.

The inert example `docs/ci/tests.yml.example` references these external actions, not their bundled source:

| Component | Historical version and pin | Point-in-time origin check |
|---|---|---|
| actions/checkout | v4.2.2 — `11bd71901bbe5b1630ceea73d27597364c9af683` | Tag and pin match |
| actions/setup-python | v5.6.0 — `a26af69be951a213d495a4c3e4e4022e16d87065` | Tag and pin match |
| actions/upload-artifact | v4.6.2 — `ea165f8d65b6e75b540449e92b4886f43607fa02` | Tag and pin match |

Source: applicant-provided read-only GitHub API snapshot, 14 December 2026 06:46 UTC. All three declare Node 20; the repository-level advisory responses were empty. This is not a version-specific or transitive dependency security clearance. Historical Python patch versions and moving runner images in the example are not a production security recommendation. No GitHub-hosted CI run is claimed. Repository-level disablement was verified in the supplied v0.1.3 private-update records; recheck before further deployment. Do not activate or execute the example until a separate supply-chain review and owner decision. Each upstream project retains its own terms; source code of these actions is not bundled.

Sources: https://www.apache.org/licenses/LICENSE-2.0 ; https://openai.com/policies/terms-of-use/ ; https://docs.github.com/en/actions/reference/security/secure-use ; https://docs.github.com/en/rest/actions/permissions .

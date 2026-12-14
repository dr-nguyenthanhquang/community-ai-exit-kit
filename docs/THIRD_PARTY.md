# External components and attribution — v0.1.2

The project includes the full Apache License 2.0 text copied unchanged from the Linux environment's `/usr/share/common-licenses/Apache-2.0`. The authoritative license is https://www.apache.org/licenses/LICENSE-2.0.txt (English, January 2004). This does not imply ASF affiliation.

The package declares no third-party Python runtime packages. Static imports are local modules or Python standard-library modules. Python itself is not distributed in this archive; its own license and notices apply to the runtime. No external models or datasets are bundled. The dataset, task oracle and reference outputs are fictional project artifacts, not community records. Static inspection does not establish independent copyright clearance or absence of all copied/adapted content.

The inert example `docs/ci/tests.yml.example` references these external actions, not their bundled source:

| Component | Historical pin | Status |
|---|---|---|
| actions/checkout | `11bd71901bbe5b1630ceea73d27597364c9af683` | upstream origin confirmation and advisory review pending |
| actions/setup-python | `a26af69be951a213d495a4c3e4e4022e16d87065` | upstream commit page previously accessible; advisory review pending |
| actions/upload-artifact | `ea165f8d65b6e75b540449e92b4886f43607fa02` | upstream commit page previously accessible; advisory review pending |

These are draft replay dependencies, not certified secure dependencies. Do not activate the example or automatically inherit its historical Python/runner versions. No GitHub-hosted CI execution is claimed. Each upstream project retains its own terms.

Sources: https://www.apache.org/licenses/LICENSE-2.0 ; https://openai.com/policies/terms-of-use/ ; https://docs.github.com/en/actions/reference/security/secure-use .

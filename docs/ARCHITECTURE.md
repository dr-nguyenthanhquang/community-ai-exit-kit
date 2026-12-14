# Architecture and trust boundary v0.1.4

The technical behavior and fixed synthetic protocol are unchanged from v0.1.1. v0.1.2 through v0.1.4 change packaging/version metadata and documentation only.

```mermaid
flowchart TD
 I[Declared synthetic fixture] --> B[Builder and schema checks]
 B --> K[Portable four-file kit]
 B --> P[External trusted manifest pin]
 K --> V[Integrity verifier]
 P --> V
 V -->|Invalid| X[Reject]
 V -->|Valid| R[Policy, rights and date checks]
 R --> S[Source availability report]
 O[Separate fixed task oracle] --> A[Exact task acceptance]
 S --> A
 S --> W[Resolved output guard and no-overwrite publication]
```

`core.py` owns kit validation and structural retrieval. `output.py` resolves destination parent, prevents writes inside kit, rejects existing outputs, writes a temporary file and publishes via an exclusive hard link. `acceptance.py` compares the report to task expectations separate from the tested kit, using exact identity/text matches; it cannot establish semantic correctness for arbitrary content. `run_demo.py` copies kit/code to a fresh directory, removes fictional staging and launches a separate process; no actual provider or firewall. `verify_package.py` uses explicit file inventory in `release_inventory.py`; `stage_release.py` copies only that inventory into a new local review tree. `validate_candidate.py` verifies test outcomes, checks four byte-level references, and saves evidence.

The external pin proves consistency with a trusted digest, not identity; replacement of both bundle and pin defeats that check. Operator controls fixture, software, workspace and digest. Synthetic declarations do not enforce filesystem confidentiality; recovery-denied content can be read from exported plaintext by a local user. No authentication, encryption, digital signatures, concurrent hostile path defense, OS isolation, or production security guarantee. The separate oracle is authored in the same development project (not an independent evaluator). No real model migration or integration, user interface, community trial, external validation, or comparator experiment.

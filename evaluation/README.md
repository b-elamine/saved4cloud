# Evaluation

Everything needed to reproduce the poster's evaluation.

```bash
mvn package -q                       # from the repository root
python3 evaluation/run-evaluation.py
```

Expected: `28/28 tests passed`.

## 1. Seven real systems (`systems/`)

Each system has one architecture model and one security model, written by hand from its public deployment files. No weakness was injected: the findings describe the systems' default configurations.

| System | Source format | Findings |
|---|---|---|
| Bank of Anthos | Kubernetes | 5 |
| Hotel Reservation (DeathStarBench) | Docker Compose | 5 |
| Online Boutique | Kubernetes | 4 |
| OpenTelemetry Demo | Docker Compose | 5 |
| Social Network (DeathStarBench) | Docker Compose | 15 |
| Sock Shop | Kubernetes | 8 |
| TeaStore | Kubernetes | 3 |
| **Total** (113 components) | | **45** |

The security rules follow one rubric for all systems:

- isolate the session or account store from the public entry point, except through its own service;
- `Availability medium` on the user-facing path;
- `Confidentiality` where the call graph carries payment or ledger data;
- `Authentication` only where the system has a real authentication service.

**Verdicts:** 39 confirmed, 4 partial (the entry point has a login on some routes), 1 by design (Sock Shop's frontend uses its session store directly), 1 model artifact (Bank of Anthos: the login is built into the entry point). 28 of the 45 findings are insufficient replicas. Every finding, with the file and line that make it true in the system's repository, is in [findings.md](findings.md).

## 2. Twelve vulnerable/fixed pairs (`pairs/`)

Each pair is a small model in two versions, one fact apart. The vulnerable version must raise exactly the intended check, and the fixed version must raise nothing. Together the pairs exercise all 11 checks.

| Pair | Intended check |
|---|---|
| c1-availability | insufficient replicas, no zone spread |
| c2-isolation | violated isolation |
| c3-missing-auth | unauthenticated entry point |
| c4-exposed-data | exposed data store |
| c5-accidental | unintended exposure |
| c6-authz-noauthn | access without authentication |
| c7-contradiction-iso-conf | contradictory policy |
| c8-multihop-mediator | violated isolation (mediator bypass) |
| c9-token-at-target | authentication bypass |
| c10-plaintext | plaintext channel |
| c11-weakhop-chain | violated isolation (multi-hop) |
| c12-vacuous-resolution | vacuous resolution |

## Run one case

```bash
java -jar target/sam4c-cli.jar --validate evaluation/systems/teastore.arch.yaml evaluation/systems/teastore.secdsl
java -jar target/sam4c-cli.jar --validate evaluation/pairs/c2-isolation/vuln.arch.yaml evaluation/pairs/c2-isolation/vuln.secdsl
```

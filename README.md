# Towards Model-Driven Secure Design of Cloud Architectures

Code of the poster:

> E. A. Bechorfa, E. Caron, C. Perez, O. Barais. *Towards Model-Driven Secure Design of Cloud Architectures*. Poster, 42nd ACM/SIGAPP Symposium on Applied Computing (SAC '27), Gwangju, April 2027. DOI: [10.1145/3863959.3873506](https://doi.org/10.1145/3863959.3873506)

## What the tool does

A cloud application is described by two separate files:

- an **architecture model** (`.arch.yaml`): components, the hosts they run on, how they communicate, what is exposed;
- a **security model** (`.secdsl`): what must hold (isolation, confidentiality, authentication, ...), stated over groups of components selected by attribute.

The tool merges them into a unified model and runs **11 checks** on it before deployment. Seven checks map to a CWE entry ([docs/checks.md](docs/checks.md)).

## Build

Requires Java 21 and Maven.

```bash
mvn package -q
# the tool is target/sam4c-cli.jar
```

## Run the poster's running example

```bash
java -jar target/sam4c-cli.jar --validate examples/clinic/clinic.arch.yaml examples/clinic/clinic.secdsl
```

Output, the two findings of the poster's figure:

```
! 'Frontend' is exposed (exposure: external) but no Authentication rule guards it -- unauthenticated entry point
! Confidentiality requires a protected channel but connector 'BE_to_DB' is plaintext (protocol: tcp) -- data crosses this connector unprotected
```

Full output: [examples/clinic/expected-output.txt](examples/clinic/expected-output.txt).

## Reproduce the evaluation

```bash
mvn package -q
python3 evaluation/run-evaluation.py
```

Runs the 7 open-source systems (45 findings) and the 12 vulnerable/fixed pairs. Expected: `28/28 tests passed`. Details: [evaluation/README.md](evaluation/README.md).

## Repository layout

| Path | Content |
|---|---|
| `src/` | the tool (Java) |
| `examples/clinic/` | the poster's running example |
| `docs/user-guide.md` | how to write the two models and run the tool |
| `docs/checks.md` | the 11 checks, what triggers them, CWE mapping |
| `evaluation/systems/` | models of the 7 real systems |
| `evaluation/pairs/` | the 12 vulnerable/fixed model pairs |
| `evaluation/findings.md` | every finding checked against the systems' source code |
| `evaluation/run-evaluation.py` | one-command reproduction |

## Other options

| Option | What it does |
|---|---|
| `--validate` | prints the report, writes nothing |
| `--strict` | exits non-zero if any check fires |
| `--html` | also writes an interactive graph of the unified model |
| `--inspect` | prints which components each rule resolves to |
| `--metamodel` | prints the metamodel |
| `--init-secdsl` | writes a starter `.secdsl` from the architecture's attributes |
| `--serve` | starts the browser editor (port 8080 by default) |

Without `--validate`, the tool writes the unified model to `<arch-name>.sam4c.json`.

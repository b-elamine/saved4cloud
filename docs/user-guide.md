# User guide

This guide uses the poster's running example, `examples/clinic/`: a patient-records application with a public frontend, a backend API scaled to 3 replicas, and a patient database.

## 1. The architecture model (`.arch.yaml`)

```yaml
name: clinic
components:
  - name: FrontendVM
    type: VM
  - name: Frontend
    type: App
    attributes: { Domain: frontend }
    exposure: external
    deployedOn: FrontendVM
    ports:
      - { name: web, number: 443, protocol: https }
  - name: api-pod
    type: Colocation
    scale: { replicas: 3 }
    spread: zone
    members:
      - name: SpringAPI
        type: App
        attributes: { Domain: backend }
        exposure: internal
        deployedOn: BackendVM
        ports:
          - { name: http, number: 8080, protocol: http }
  # ... BackendVM, DatabaseVM, PatientDB (see the example file)
connectors:
  - name: Internet
    external: true
    protocol: https
  - name: FE_to_BE
    protocol: http
  - name: BE_to_DB
    protocol: tcp
links:
  - { port: Frontend.web, connector: Internet, direction: in }
  - { port: Frontend.web, connector: FE_to_BE, direction: out }
  - { port: SpringAPI.http, connector: FE_to_BE, direction: in }
  - { port: SpringAPI.http, connector: BE_to_DB, direction: out }
  - { port: PatientDB.sql, connector: BE_to_DB, direction: in }
```

### Components

| `type` | Kind | Main fields |
|---|---|---|
| `App` | Deployable, stateless | see below |
| `Data` | Deployable, stateful | as App, plus `persistent: true/false`, `storage` |
| `VM`, `PM`, `Worker` | Host | `zone`, `capacity: {cpu, memory}`, `ports` |
| `Colocation` | group of Deployables placed and scaled together | `members`, `scale`, `spread` |

Fields of a Deployable (`App` or `Data`), all optional except `name`:

| Field | Values |
|---|---|
| `attributes` | `{ Key: value }`, what the security model selects on |
| `exposure` | `none`, `internal`, `external` |
| `scale` | `{ replicas: n }` (also `min`, `max`, `metric`) |
| `spread` | `none`, `host`, `zone` |
| `lifecycle` | `continuous`, `batch`, `scheduled` |
| `deployedOn` | name of a Host |
| `placement` | zone value |
| `implementation` | name of an entry in `implementations:` |
| `credentials` | list of credential names, e.g. `[jwt-key]` |
| `ports` | `{ name, number, protocol }` |

Protocols (ports and connectors): `tcp`, `udp`, `http`, `grpc`, `https`, `grpcs`. Only `https` and `grpcs` count as protected channels.

### Communication

- A **connector** is a named channel with a `protocol`. `external: true` means it reaches outside the system.
- A **link** plugs a port (`Component.port`) into a connector, with `direction: in | out | inout` (default `inout`).
- Two components communicate when they have links on the same connector.

### Implementations (optional)

```yaml
implementations:
  - name: api-build
    runtime: container        # container | process | function
    image: example/api:1.0
```

## 2. The security model (`.secdsl`)

```
#attribute Domain = (frontend, backend, database);
#attribute DataClass = (clinical);

#context feCtx       = (Domain=frontend);
#context beCtx       = (Domain=backend);
#context dbCtx       = (Domain=database);
#context clinicalCtx = (DataClass=clinical);

#property Isolation(dbCtx, feCtx);
#property Confidentiality(clinicalCtx, beCtx);
#property Availability(beCtx, high);
```

- `#attribute` declares an attribute and its allowed values.
- `#context` selects every component whose attributes match. A context can also name a component, or another context.
- `#property` states a rule over contexts. Every statement ends with `;`. `//` starts a comment.

### Rules

| Rule | Syntax | Meaning |
|---|---|---|
| Confidentiality | `Confidentiality(src [, tgt]);` | the flow must use a protected channel |
| Integrity | `Integrity(src [, tgt]);` | same check as Confidentiality |
| Isolation | `Isolation(src [, tgt [, via]]);` | no path between the two sides; with `via`, paths must cross the mediator |
| Authentication | `Authentication(src, authenticator) -> tgt;` | access from `src` to `tgt` must pass through `authenticator` |
| Authorization | `Authorization(subject, resource, action [, action ...]);` | e.g. `read`, `write` |
| Availability | `Availability(tgt, high \| medium \| low);` | `medium` and `high` need 2 copies or more; `high` also needs zone spread |

## 3. Run

```bash
java -jar target/sam4c-cli.jar --validate examples/clinic/clinic.arch.yaml examples/clinic/clinic.secdsl
```

The tool runs in three steps:

1. **Conformance**: the model must respect the metamodel (types, values, references). An error stops the run.
2. **Merge**: each context is replaced by the components it matches, so every rule is about concrete components and connectors.
3. **Checks**: the 11 checks of [checks.md](checks.md) print warnings starting with `!`.

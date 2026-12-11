# The 11 checks

The checks run on the unified model, after the security rules have been resolved to concrete components. They never stop the run: they print warnings (`! ...`). `--strict` turns them into a failure.

| # | Check | Category | Fires when | Needs a rule | CWE |
|---|---|---|---|---|---|
| 1 | Violated isolation | Satisfaction | a path connects the two sides of an `Isolation` rule; with a mediator (`via`), a path reaches the target without crossing it | Isolation | 653 |
| 2 | Plaintext channel | Satisfaction | a `Confidentiality` or `Integrity` rule covers a connector whose protocol is not encrypted (`tcp`, `udp`, `http`, `grpc`) | Confidentiality / Integrity | 319 |
| 3 | Authentication bypass | Satisfaction | a path from the source reaches the target without passing through the authenticator of an `Authentication` rule | Authentication | 288 |
| 4 | Insufficient replicas | Satisfaction | an `Availability` rule (`medium` or `high`) covers a component with fewer than 2 copies | Availability | none |
| 5 | No zone spread | Satisfaction | an `Availability(..., high)` rule covers a component not spread across zones | Availability | none |
| 6 | Unauthenticated entry point | Weakness | a deployable is `exposure: external` and no `Authentication` rule guards it | no (fires when the rule is missing) | 306 |
| 7 | Exposed data store | Weakness | a `Data` component is external, or wired directly to an external connector | no | none |
| 8 | Unintended exposure | Weakness | a deployable declared `internal` or `none` is wired to an external connector | no | none |
| 9 | Access without authentication | Consistency | an `Authorization` rule grants access to a resource that no `Authentication` rule protects | Authorization | 306 |
| 10 | Contradictory policy | Consistency | an `Isolation` rule forbids a path that a `Confidentiality`, `Integrity` or `Authentication` rule over the same pair presumes | two rules | none |
| 11 | Vacuous resolution | Structural | a rule or context selects no component | any | none |

Notes:

- **Replicas and spread** are counted on the enclosing `Colocation` when a component is inside one.
- **Authentication is earned, not declared.** A target counts as authenticated only if no path from the source avoids the authenticator, or a component that shares a credential with it (token-based designs, see `credentials:` in the user guide).
- **Isolation** follows multi-hop paths: with a mediator it searches for a path that avoids the mediator, and without one it also follows paths through components already flagged by a weakness check.
- Checks 6 to 8 look at the architecture only. Check 6 still depends on the security model, since it fires when no `Authentication` rule covers the exposed component.

## Message of each check

Each warning starts with a fixed text, which is how the evaluation script counts findings:

| Check | Warning text contains |
|---|---|
| Violated isolation | `Isolation violated:` |
| Plaintext channel | `requires a protected channel` |
| Authentication bypass | `Authentication requires access from` |
| Insufficient replicas | `requirement not satisfied` |
| No zone spread | `would take it down` |
| Unauthenticated entry point | `is exposed (exposure: external) but no` |
| Exposed data store | `Data store '` |
| Unintended exposure | `is declared exposure=` |
| Access without authentication | `Authorization grants access to` |
| Contradictory policy | `Isolation requires no path between two sides` |
| Vacuous resolution | `matches no components` (a context) or `resolves to no components` (a rule) |

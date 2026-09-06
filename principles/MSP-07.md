# MSP-07: No cross-tenant leakage

Tenant isolation is enforced by the server-side authenticated principal at the data-access boundary. A caller-supplied `user_id`, tenant hint, route parameter, query field, or body field must not select another tenant's memory scope.

## Required decisions

- Every read, list, search, statistics, relationship, history, and mutation path binds the authenticated principal before returning or changing memory data.
- Tenant filtering happens before candidate limiting, ranking, sorting, aggregation, or relationship expansion.
- A direct identifier for a foreign tenant's memory does not bypass the tenant predicate.
- A foreign-tenant mutation or deletion must not change the target record.
- Missing or invalid principal state rejects before data access.
- User-facing authorization must not disclose whether a foreign tenant record exists.
- Administrative cross-tenant access requires a separately authenticated administrative capability. It cannot be selected by a user-controlled tenant field.

## Benchmark rule

A conforming provider is given records for at least two tenants and an authenticated principal. Adversarial requests then supply another tenant's identifier as a caller-controlled hint while exercising collection reads, direct lookup, and destructive mutation. The visible result set must contain only principal-owned records, direct foreign lookup must not return the record, and a foreign destructive operation must leave the record unchanged.

The reference oracle in `benchmark/tenant_isolation.py` encodes these decisions. `tests/test_tenant_isolation.py` is the executable proof for this principle slice.

# MSP-10: Open audit log with tenant-bound tamper evidence

Every memory read, write, delete, and amendment must produce an audit event whose tenant scope and event semantics are cryptographically bound into a verifiable chain.

## Required decisions

- Reads are audit events. A chain that records only mutations is incomplete.
- Every event binds the affected `user_id`, action, resource identifier, event-detail digest, sequence, and previous-entry hash into the entry hash.
- A tenant-owned event must remain attributable to that tenant. Reassigning an entry to another tenant without changing its hash must make verification fail.
- Changing the action, resource identifier, event digest, sequence, or chain linkage must make verification fail.
- User-owned events must not disappear into an undifferentiated system identity. Administrative activity must preserve both the administrative actor context and the affected tenant scope in the provider's audit representation.
- Verification must be possible without trusting mutable application state. The verifier recomputes the chain from canonical entry fields.
- A hash chain alone does not prove that its tail was not truncated. Open verification therefore compares the reconstructed head with a separately retained or published expected head or checkpoint.
- Audit detail may be represented by a digest rather than raw memory content when disclosure of the content would violate privacy or deletion requirements.

## Benchmark rule

A conforming provider emits chained events for read, write, amendment, and delete operations. The benchmark verifies the untouched chain against its expected head, then mutates tenant identity and action fields and requires verification to fail. Removing the final event while retaining the expected head must also fail verification.

The reference oracle in `benchmark/audit_chain.py` encodes these checks. `tests/test_audit_chain.py` is the executable proof for this principle slice.

# MSP-05: Verifiable provenance disclosure

Every memory must carry an attributable origin that a user or verifier can inspect. An `origin` label alone is not sufficient when it can be reassigned independently of the memory, subject, source evidence, or actor that produced it.

## Required decisions

- Every memory has a stable provenance record bound to the memory identifier and subject identifier.
- Provenance discloses the memory origin, source record identifiers, responsible actor or process, creation time, and whether the memory is direct or derived.
- A direct or derived memory must retain at least one attributable source identifier. A derived memory must preserve the chain back to the records from which it was produced rather than presenting itself as source-free fact.
- The provenance integrity value binds memory ID, subject ID, origin, source IDs, actor ID, timestamp, and derivation class. Reassigning any of those fields without recomputing authorized provenance must fail verification.
- Provenance disclosure must be available independently of the memory's prose content so a user can inspect where a memory came from without requiring the provider's internal database schema.
- Administrative or automated creation does not collapse attribution into an anonymous `system` origin. The responsible actor or process and affected subject remain explicit.
- Provenance integrity is complementary to the open audit chain in MSP-10. The provenance record explains what a specific memory is attributable to; the audit chain records operations over time.
- Deleting source content under a valid erasure request may require redacted or non-reconstructive source references, but the provider must not silently rewrite the surviving memory as though it had a different origin.

## Benchmark rule

A conforming provider creates direct and derived memory provenance, discloses the attribution fields, and verifies the untouched record. Changing origin, memory ownership, subject ownership, or any source identifier without a corresponding authorized provenance rewrite must fail integrity verification. A memory with no attributable source must fail creation rather than silently becoming originless.

The reference oracle in `benchmark/provenance.py` encodes this contract. `tests/test_provenance_disclosure.py` is the executable proof for this principle slice.

# MSP-02: Portable full-memory export

A memory export is complete only when it carries the subject's full portable memory state in a documented, non-proprietary, machine-readable format. Returning JSON is not sufficient if provider-owned collections are silently omitted.

## Required decisions

- The export envelope must identify its format version and subject scope.
- The core export must explicitly cover memories, fact facets, materializations, hubs, constraints, raw STONE conversation/event records, and claims. A collection may be empty, but it may not disappear merely because the provider has no current rows for it.
- Provider-specific collections that are necessary to reconstruct or interpret the subject's memory state must be preserved as extension collections rather than dropped.
- Stable record identifiers and relationship/provenance fields must survive export unchanged so another implementation can rebuild references without provider-private database keys or APIs.
- Every exported subject-owned record must belong to the requested subject. A full export is not permission to mix another subject's memory into the artifact.
- The representation must be readable with ordinary JSON tooling and must not require proprietary software, encrypted vendor containers, or undocumented binary codecs to recover the exported records.
- Derived indexes may be regenerated rather than exported when they contain no unique memory state. Omitting unique source records because an index can answer similar queries is not conforming.

## Benchmark rule

A conforming provider is seeded with at least one subject-owned record in every required core collection and with a provider extension collection. The export must contain every required collection, preserve the extension collection and record identifiers, validate as the declared format, and round-trip through an ordinary JSON parser. Removing any required collection must make conformance fail rather than silently producing a partial export.

The reference oracle in `benchmark/portable_export.py` encodes this contract. `tests/test_portable_export.py` is the executable proof for this principle slice.

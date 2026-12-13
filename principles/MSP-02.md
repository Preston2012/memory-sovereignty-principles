# MSP-02: Portable full-memory export

A memory export is complete only when it carries the subject's full portable memory state in a documented, non-proprietary, machine-readable format. Returning JSON is not sufficient if provider-owned collections are silently omitted.

## Required decisions

- The export envelope must identify its format version and subject scope.
- The provider declares a catalog that maps each of its own collection names to one capability class (`benchmark/capability.py`): memory records, raw conversation or event records, derived records (facts, claims, facets, entities, relations, constraints), and materialized projections (summaries, profiles, clusters). Names are the provider's own. Completeness is judged by class, never by resemblance to any one implementation's schema.
- Every class that holds unique memory state is either covered by at least one exported collection or declared not held. Silence is never read as absence, and memory records cannot be declared away.
- Every declared collection appears in the export. A collection may be empty, but it may not disappear merely because the provider has no current rows for it.
- The export carries its catalog, so the archive explains itself to a reader who has never seen the provider.
- Provider-specific collections that are necessary to reconstruct or interpret the subject's memory state are declared under the class they belong to and exported, rather than dropped. A collection in the export that the catalog does not declare is refused, because an undeclared collection is one a reader cannot interpret.
- Stable record identifiers and relationship/provenance fields must survive export unchanged so another implementation can rebuild references without provider-private database keys or APIs.
- Every exported subject-owned record must belong to the requested subject. A full export is not permission to mix another subject's memory into the artifact.
- The representation must be readable with ordinary JSON tooling and must not require proprietary software, encrypted vendor containers, or undocumented binary codecs to recover the exported records.
- Derived indexes may be regenerated rather than exported when they contain no unique memory state. Omitting unique source records because an index can answer similar queries is not conforming.

## Benchmark rule

A conforming provider is seeded with at least one subject-owned record in every collection its catalog declares. The export must contain every declared collection under the provider's own names, carry the catalog, preserve record identifiers, validate as the declared format, and round-trip through an ordinary JSON parser. Removing a declared collection, leaving an exported class unaccounted for, or carrying an undeclared collection must each make conformance fail rather than produce a partial or uninterpretable export. A provider whose names share nothing with the reference implementation's passes on its own catalog; the test suite proves that with a catalog that shares no name.

The reference oracle in `benchmark/portable_export.py` encodes this contract. `tests/test_portable_export.py` is the executable proof for this principle slice.

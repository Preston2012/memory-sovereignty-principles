# MSP-03: Hard delete is verified absence

A hard-delete success is not the delete write alone. It is deletion followed by an independent absence check across every retrieval or reconstruction surface that can expose the subject's memory.

## Required decisions

- The provider must maintain an explicit catalog of every surface that can directly return, derive, reconstruct, search, relate, or materialize a subject's memory.
- That catalog must include direct memories plus subject-linked fact facets, materializations, hubs, constraints, raw conversation or event stores such as STONE, claims, search indexes, and temporal-range retrieval surfaces when those exist.
- Hard delete must remove the subject's retrievable content from every cataloged surface. A provider-specific surface extends the catalog rather than falling outside the rule.
- Verification runs after deletion by exercising the retrieval boundary for every cataloged surface. A successful write count or parent-row deletion is not sufficient evidence.
- If any surface can still expose a subject-owned artifact, hard delete is unverified and must report failure rather than success.
- Verification is subject-scoped. Removing one subject must not remove or corrupt another subject's retrievable artifacts.
- An audit receipt may retain non-reconstructive proof that deletion occurred, but it must not preserve the deleted content or a representation that can recreate it through a memory retrieval path.

## Benchmark rule

A conforming provider is seeded with target and control-subject artifacts across every required retrieval surface. It hard-deletes the target, then independently queries every cataloged surface. The target must produce no retrievable artifacts and the control subject must remain intact. A deliberately retained artifact on any single surface must make verification fail and identify that residual surface.

The reference oracle in `benchmark/hard_delete.py` encodes the delete-then-verify contract. `tests/test_hard_delete.py` is the executable proof for this principle slice.

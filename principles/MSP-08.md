# MSP-08: Right to amendment with version history preserved

A user can correct a memory, and the correction does not erase what the memory said before. An amendment that overwrites content in place satisfies neither half: the user cannot show what the system previously believed about them, and no one can tell a correction from a rewrite.

## Required decisions

- An amendment appends a version. It never mutates a stored version in place.
- Retrieval returns the current version. A superseded version must not reach injection or search results as though it were current.
- Every version retains its own content, the actor responsible for it, the time it was recorded, and the stated reason for the change. A history of timestamps without prior content is not version history.
- An amendment requires a stated reason. A silent content change is indistinguishable from tampering by the provider.
- Version numbers are monotonic and gapless within a memory. A missing intermediate version must be detectable rather than closing over the gap.
- Each version binds memory identifier, subject identifier, version number, content, actor, timestamp, reason, and the previous version hash into its own hash. Editing any of those fields, reassigning a version to another subject, or dropping a version must fail verification.
- Verification recomputes the chain from the stored version fields. It must not depend on a mutable "last modified" marker the provider controls.
- Amending a memory whose history already fails verification is refused. Appending a valid version on top of a broken chain launders the break.
- Amendment history is not a retention mechanism. A hard delete under MSP-03 removes every version, and a provider must not keep superseded content the user erased on the grounds that amendment history is preserved. Where an erasure request and an amendment record conflict, erasure wins and the audit chain in MSP-10 carries the non-reconstructive proof that the amendment happened.
- Provider-initiated correction is still an amendment. An automated or administrative edit records the responsible process as the actor rather than collapsing into the subject's own authorship.

## Benchmark rule

A conforming provider creates a memory, amends it, and then exposes both the current version and the full history. The current version carries the corrected content, the superseded version remains retrievable with its original content and attribution, and version numbers run without gaps. Editing a prior version's content in place, reassigning a version to another subject, dropping an intermediate version, or presenting a version with its content stripped must each make chain verification fail. An amendment with no stated reason must be refused rather than recorded.

The reference oracle in `benchmark/amendment.py` encodes this contract. `tests/test_amendment.py` is the executable proof for this principle slice.

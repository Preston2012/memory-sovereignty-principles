# Changelog

Versions follow `SPEC.md` section 10: a major version can change a verdict, a
minor version clarifies or adds a test the reference oracle already passes, a
patch changes wording only. Published scorecard cells keep the version they
were scored under.

## 1.0, 2026-12-13

The first version with normative text and a fixed rubric. No provider has been
scored under it or under any earlier draft.

**Added**

- `SPEC.md`: scope, conformance language, terms, the three evidence classes, each
  principle's requirement with its reasons and edge cases, how the principles
  interact, the scoring rubric, the independence commitments, what version 1.0
  does not claim, and how the spec changes.
- MSP-01 local-first: `principles/MSP-01.md`, `benchmark/local_first.py`,
  `tests/test_local_first.py`. Decided over an observed run of a self-hosted
  build.
- MSP-09 no silent retraining: `principles/MSP-09.md`,
  `benchmark/training_consent.py`, `tests/test_training_consent.py`. Decided over
  a provider's declared data-use policy.
- `benchmark/capability.py`: six capability classes and the provider catalog
  shared by MSP-02 and MSP-03.
- MSP-06 paired score (`score_plan`): leak rate and false-refusal rate, each with
  counts, never published apart, beside omit exposures, hidden surfaces (a
  memory that should be shown with a reason but was dropped) and unexplained
  surfaces (a memory shown with no reason).
- Licenses: the spec text under CC BY 4.0 (`LICENSE-CC-BY-4.0`), the code under
  MIT (`LICENSE`).
- A test for the MSP-03 and MSP-08 interaction: superseded versions are erased
  with the rest, and a history surface outside the catalog fails.

**Changed**

- MSP-02 and MSP-03 judge capability classes against the provider's own catalog
  instead of requiring one implementation's collection names
  (`docs/steel-man.md` section 2). A surface or collection outside the catalog
  now fails. The export envelope carries the catalog, and its version is 2.
- `docs/steel-man.md`, `docs/benchmark-harness.md` and
  `docs/testable-principles.md` record what version 1.0 fixed and what it did
  not. The original concessions are kept as written.

**From review.** Codex code and security review of the 1.0 pull request found
ten gaps, each fixed with a test that fails on the earlier code: a catalog
shared by MSP-02 and MSP-03, as section 6 requires, was refused by the export
check when it disclaimed an index class; a provider that dropped every doubtful
memory instead of showing it scored the same as a conforming one, and so did a
provider that showed them with no reason; MSP-06 bound decisions to ids alone,
so a low-trust payload under a trusted id scored clean; MSP-01 judged egress by
hostname, so telemetry on a processing endpoint's host passed; MSP-01 had no
evidence for an offline license key that expires after the run; MSP-06 took any
nonblank text as a reason, so "everything is verified" explained a low-trust
memory; MSP-09 took any nonempty source and date as evidence; MSP-01 treated
one clock sample as proof that no expiry existed; and MSP-09 accepted a citation
to an unrelated section. One more, found in the same pass: an export's class
descriptions were not checked against its catalog. The last two led to a general
rule in section 4: observed and declared records name a human reviewer, because
no code can tell a faithful record from a fabricated one.

**Why these changes and not others.** Each answers a criticism this repository
had already conceded in public, or a gap it had already named. The one
criticism no code answers, that the author of a scored system wrote the spec,
is addressed only by fixing the rubric before any run and committing to score
that system first (`SPEC.md` sections 7 and 8).

## Drafts before 1.0

Eight principles carried contracts and tests by 2026-09-20 (44 tests). The
README called that state "drafting v1.0" and it was not published.

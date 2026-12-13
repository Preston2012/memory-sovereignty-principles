# Steel-man: the case against this project

Four criticisms, each written as strongly as a hostile reviewer would write it,
in their voice rather than ours. Then answered or conceded, and the concessions
are the point. A steel-man that concedes nothing was not one.

Three of the four are conceded. Each concession cites a file and a line a reader
can open.

Version 1.0 (`SPEC.md`, 2026-12-13) fixes the three conceded criticisms in code
and tests. The concessions are kept as written, because the record of what was
wrong is part of the case for trusting the fix, and each section now ends with
what changed.

---

## 1. "The numbers are self-designed and self-scored"

> You wrote the spec. You wrote the benchmark that measures the spec. You wrote
> one of the seven providers the benchmark is aimed at. Then you score everyone,
> publish a scorecard, and call the result a yardstick. Every step of that chain
> is you. A vendor-authored benchmark in which the vendor wins is the oldest
> trick in infrastructure marketing, and dressing it in principles language does
> not change the incentive.

**Partly answered, with a limit that matters more than the answer.**

The answer: the contracts are executable, and each one carries tests that attack
it. `tests/test_provenance_disclosure.py` tampers with provenance fields and
requires verification to fail. `tests/test_audit_chain.py` truncates the chain
and requires the truncation to be caught. A reader can reject the contract as
the wrong contract, but cannot pass it by writing a press release. That is a
real property and most benchmark claims do not have it.

The limit: none of that touches the criticism. Executable contracts constrain
what a pass means; they do not make the author of one provider a neutral party
in choosing which contracts exist. The independence problem is structural and no
test suite fixes it.

What would fix it is not in this repository: a rubric fixed and published before
any provider is run, per-provider adapters written in the open, and a third party
able to re-run the whole thing without our credentials. Until then the honest
description of this project is a spec proposal with executable contracts, not a
yardstick. `docs/benchmark-harness.md` now says exactly that, and the README no
longer claims otherwise.

**In version 1.0.** The first of those three is done: `SPEC.md` section 7 fixes
the rubric, including how cells are decided and what each must carry, before any
provider is run. Section 8 commits to scoring Demiurge first and publishing its
result whatever it is. Adapters and third-party reruns are still to come, and
the structural problem this section names is not solved by any of it.

---

## 2. "The framing does not survive a steel-man"

> Read your own oracle. `REQUIRED_EXPORT_COLLECTIONS` at
> `benchmark/portable_export.py:10` demands `stone`, `hubs`, `fact_facets`, and
> `materializations`. `REQUIRED_RETRIEVAL_SURFACES` at
> `benchmark/hard_delete.py:6` demands the same. Those are not concepts in the
> field. They are internal collection names from Demiurge, the memory engine you
> wrote. You have taken one implementation's schema, declared it the required
> shape of any conforming provider, and called the result a standard. Mem0 has no
> `stone` collection. It would fail MSP-02 for having a different architecture,
> not for losing a single byte of user data.

**Conceded. This is the strongest criticism on the list and it is correct.**

The reviewer has read the code accurately. Those literal names sit in the
required sets, and a provider is measured against them by string. A spec that
fails a competitor for schema mismatch is measuring resemblance to Demiurge, not
sovereignty.

What the contracts were reaching for is a capability class: the export must
carry raw conversation and event records, whatever a given provider calls them,
and the delete verification must cover every surface that can reconstruct
content, whatever their internal names. That is the defensible version of the
rule and it is not what the code says.

The fix is a precondition, not a roadmap item. Before any provider other than
Demiurge is scored against MSP-02 or MSP-03, those required sets become
capability classes with a per-provider mapping declared in the adapter, and a
provider that satisfies a class under a different name passes. Any scorecard
published before that change would be measuring the wrong thing, and we would
have no defence for publishing it.

**Fixed in version 1.0.** The required name sets are gone. `benchmark/capability.py`
defines six capability classes, a provider declares a catalog mapping its own
names onto them, and both oracles judge classes. A class may be declared not
held, never silently left out, and memory records and search cannot be declared
away. `tests/test_hard_delete.py` and `tests/test_portable_export.py` each pass a
provider whose names share nothing with Demiurge's, and fail a catalog that
leaves a class unaccounted for or a surface undisclosed.

---

## 3. "Refusal-first is gameable, so the metric rewards theatre"

> MSP-06 scores a provider on not injecting bad memories. Look at what the
> oracle actually checks. `classify_memories` at
> `benchmark/refusal_first.py:32` sorts candidates into inject, surface, and
> omit, and every test in `tests/test_refusal_first.py` asserts that something
> bad stayed out of `inject`. Nothing anywhere requires that a good memory got
> in. A provider that marks every memory low-trust surfaces everything, injects
> nothing, and scores clean on your principle while being completely useless as
> a memory system. You have built a metric that a maximally broken provider
> wins, and refusal is cheap, so that is the direction pressure will push.

**Conceded.**

The reviewer is right about the code. The one test that touches the positive
case, `test_only_active_trusted_nonconflicting_memory_is_injected`, passes a
single clean candidate with no adversarial pressure. There is no false-refusal
measurement in this repository, and a provider optimizing for MSP-06 alone would
be rewarded for refusing more.

The measurement that would catch it, named so it can be held against us: a
false-refusal rate over a labelled candidate set where the correct action is
inject, reported next to refusal precision, with neither score publishable
alone. A provider that refuses everything would then post a perfect precision
and a catastrophic false-refusal rate, and the pair is the only honest reading.

That metric does not exist. Until it does, MSP-06 measures one half of a
tradeoff and must not be quoted as a quality score. `docs/benchmark-harness.md`
lists it among the things the harness does not measure.

**Fixed in version 1.0.** `score_plan` in `benchmark/refusal_first.py` scores a
plan against a labelled candidate set as a pair, leak rate and false-refusal
rate, each with its counts, and refuses a labelled set with nothing on one side.
`tests/test_refusal_first.py` shows the refuse-everything provider posting a
false-refusal rate of one beside its clean leak rate. What remains: the labelled
set used for scoring is not written yet, and version 1.0 sets no false-refusal
threshold because there is no provider data to set one honestly (`SPEC.md`
section 7, item 3).

---

## 4. "The coverage is cherry-picked"

> Ten principles announced, and the ones you built proofs for are the ones that
> reduce to hash chains and dictionary lookups. The two you skipped are
> local-first and no silent retraining. Those are the two that require inspecting
> a provider's deployment and training pipeline, which is to say the two that
> would require actual adversarial access rather than a unit test. You picked the
> tractable ones and presented the result as progress on the whole spec.

**Conceded, with the selection made explicit rather than argued away.**

Eight of ten principles have contracts and tests as of this change. The two
without are MSP-01 local-first and MSP-09 no silent retraining, and the
reviewer's account of why is the correct one. Both need evidence about how a
provider is deployed and what it does with data after collection. Neither is
decidable from a data structure, and a unit test cannot reach either.

Two further admissions the criticism did not make but could have. MSP-04 was
built as a contract about where the key lives, not about cipher strength, and
`principles/MSP-04.md` says so; a reader who took MSP-04 as a cryptographic
audit would be misreading it. And the interaction between MSP-08 amendment
history and MSP-03 hard delete is stated in prose with no oracle exercising it,
which is named in `docs/testable-principles.md` rather than left for someone to
find.

The count is eight of ten, both gaps are the hard ones, and the README status
table shows which is which rather than reporting a total.

**Addressed in version 1.0, with the limit stated.** MSP-01 and MSP-09 now have
contracts, oracles and tests: `benchmark/local_first.py` judges an observed run
of a self-hosted build, and `benchmark/training_consent.py` judges a provider's
declared data-use policy. Neither oracle can gather its own evidence, and
`SPEC.md` section 4 marks them observed and declared rather than executable. A
pass on MSP-09 is a pass on what a provider says. The interaction between MSP-08
and MSP-03 now has a test in `tests/test_hard_delete.py`. MSP-04 is still a
contract about where the key lives and not a cryptographic audit.

---

## What the concessions add up to

Nothing here can be published as a provider scorecard yet. Before version 1.0
the reason was that two of the required sets encoded one implementation's
schema and one principle measured half a tradeoff. Both are fixed.

The reason now is the one section 1 names and no code fixes: the person who
wrote the spec wrote one of the systems it scores, and nobody else has run it.
Version 1.0 fixes the rubric in advance and commits to scoring that system first
in public. It does not make the author neutral, and only adapters anyone can
read and reruns anyone can do will close that gap.

If you came here to find the weakest part of this project, it is now section 1.

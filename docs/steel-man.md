# Steel-man: the case against this project

Four criticisms, each written as strongly as a hostile reviewer would write it,
in their voice rather than ours. Then answered or conceded, and the concessions
are the point. A steel-man that concedes nothing was not one.

Three of the four are conceded. Each concession cites a file and a line a reader
can open.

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

---

## What the concessions add up to

Nothing here can be published as a provider scorecard yet, and the reason is not
that the harness is unfinished. It is that two of the required sets encode one
implementation's schema, and one principle measures half a tradeoff. Both are
fixable, neither is fixed, and a scorecard published before they are would be
measuring the wrong thing with a straight face.

If you came here to find the weakest part of this project, it is section 2.

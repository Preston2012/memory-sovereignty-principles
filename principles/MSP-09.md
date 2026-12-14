# MSP-09: No silent retraining

User memories are not used to train, fine-tune, evaluate or review models without consent that is explicit, granular and revocable. A memory system holds the most personal data a user produces, often the parts they would never post, and a default that quietly feeds it into a training pipeline turns a private notebook into a contribution the user never made.

## Required decisions

- Use of memory for model training, model evaluation and human review for training is off until the user turns it on. A default that is on is not consent, however easy it is to switch off.
- Each of those uses has its own control. One switch that grants every use at once is not granular.
- Consent can be withdrawn at any time, from the same place it was given, and the provider states what withdrawal does: whether it stops future training runs only, or also removes the user's data from training sets that have not yet run.
- The provider states what happens to memory already used: whether models trained on it remain in service, and whether the user's contribution can be removed from them. Silence on this point is a failure, because it is the question a user withdrawing consent is actually asking.
- Consent covers derived data. Summaries, embeddings, extracted facts and profiles built from memory are memory for this purpose, and using them without consent is using memory without consent.
- Data the provider calls anonymised or de-identified is not exempt. Personal memory is re-identifiable by its content, and an exemption for it reopens the use the consent was meant to close.
- The policy is published, dated and specific to memory. A general privacy policy that never mentions memory does not state a position on it.
- Abuse and safety review of individual conversations is a separate use, outside this principle, and must be described separately so it cannot serve as a route into training.

## Evidence rule

What happens to memory after collection takes place inside the provider's training pipeline, where no outside party can observe it. This principle is therefore scored on declared evidence: the provider's published terms, settings and data-use statements, read on a stated date and cited by an https URL, with a reference to the passage that speaks about memory and its excerpt. Evidence without a published URL, an ISO date, a memory-specific reference or an excerpt is refused, because a general privacy policy that never mentions memory states no position on it. Code cannot tell whether an excerpt is on the cited page or is about memory, so a named reviewer confirms both, and an unreviewed record does not pass.

The reference decision in `benchmark/training_consent.py` judges the declared policy. It fails a policy with any use on by default, a use the policy does not mention, a single control for every use, consent that cannot be withdrawn or whose withdrawal has no stated effect, no statement about memory already used, derived data outside the consent, or an exemption for de-identified data. `tests/test_training_consent.py` is the executable proof that the decision catches each of those.

A pass under this principle is a pass on what the provider says. The scorecard marks it as declared evidence, never as observed, and a reader should weigh it as a commitment the provider can be held to rather than a measurement of what it does.

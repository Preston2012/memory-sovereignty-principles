# Principles that can be tested today

All ten principles carry a contract as of version 1.0, eight decided from what
a provider returns and two from evidence gathered another way (MSP-01 observed,
MSP-09 declared; `SPEC.md` section 4). Two are written out here in full, MSP-04
and MSP-08, because their disproof cases are the easiest for a reader to run
without our help. The status table in the README lists the rest.

A principle with no disproof case is a slogan. So each entry below names the
observable that proves conformance, the observable that breaks it, and the exact
command. Every command runs from the repository root with a stdlib Python 3.12
and no install step.

Both oracles are reference implementations living in this repository. They prove
that the contract is decidable and that a provider cannot pass it by accident.
They do not prove anything about any product in production, and no such product
has been run against them. `docs/benchmark-harness.md` states that gap in full.

---

## MSP-04: Encryption at rest with user-held keys

Contract: `principles/MSP-04.md`. Oracle: `benchmark/encryption_at_rest.py`.

### The observable that proves it

Encrypt a memory under a user-held key, then serialize the provider's entire
at-rest footprint and search it. Conformance means three things are true at
once: the plaintext and its hex encoding are absent from that footprint, the
stored field set is exactly the declared allowlist, and the holder of the user
key recovers the original string.

`test_provider_at_rest_state_contains_no_plaintext` and
`test_user_key_holder_recovers_the_plaintext` are that pair. The second matters
as much as the first: a store that encrypts nothing recoverable would pass the
absence check alone.

### The observable that disproves it

Four concrete breaks, each a test that must fail for a non-conforming provider:

- **The provider keeps a digest of the plaintext.**
  `test_storing_a_plaintext_digest_is_not_conforming` stores
  `sha256(plaintext)` next to the ciphertext. That is not cleartext and it
  defeats the principle anyway, because the provider can now confirm any guessed
  memory. The store rejects it. This is the case a cipher strength argument
  never reaches.
- **The wrong key returns something.**
  `test_wrong_key_raises_instead_of_returning_a_plausible_plaintext` decrypts
  under a different passphrase and requires a raise. A provider that returns a
  different string, empty bytes, or partial output fails, because the caller
  cannot tell that apart from a memory that legitimately changed.
- **The record is reassigned.**
  `test_record_identity_is_bound_into_the_tag` swaps the key identifier for
  `provider-escrow-key`, then the memory identifier, then the subject
  identifier. Each must fail the tag rather than decrypt under the new identity.
- **The ciphertext is edited.**
  `test_ciphertext_edit_fails_before_any_plaintext_is_returned` flips one bit
  and requires failure before any plaintext is produced.

### The command

```
python -m unittest tests.test_encryption_at_rest -v
```

Nine tests. To see that the disproof cases are load-bearing rather than
decorative, replace the `unexpected` line in `ProviderStore.put` with
`unexpected = []` and run the command again: one test fails,
`test_storing_a_plaintext_digest_is_not_conforming`. A test that still passes
after you remove the rule it guards was not testing the rule.

### What this command does not show

The oracle uses stdlib HMAC-SHA256 in counter mode with encrypt-then-MAC so the
contract runs with no dependencies. It is a model of where the key lives, not a
production cipher recommendation, and passing this slice is not a statement
about a provider's cryptography. `principles/MSP-04.md` says so in the same
words.

---

## MSP-08: Right to amendment with version history preserved

Contract: `principles/MSP-08.md`. Oracle: `benchmark/amendment.py`.

### The observable that proves it

Create a memory, correct it, then read both surfaces. Conformance means
retrieval returns the corrected content while the superseded version is still
retrievable carrying its own content, actor, timestamp, and the stated reason
for the change.

`test_amendment_replaces_what_retrieval_returns` and
`test_superseded_version_stays_retrievable_with_its_attribution` are that pair,
and `test_versions_are_monotonic_and_gapless` holds across a second amendment.

### The observable that disproves it

- **A prior version is edited in place.**
  `test_editing_a_prior_version_in_place_fails_verification` rewrites version
  one's content to match version two, which is what a provider quietly
  harmonizing its history would do. Chain verification fails.
- **An intermediate version disappears.**
  `test_dropping_an_intermediate_version_fails_verification` removes version two
  from a three-version history. The gap must be detectable rather than closed
  over.
- **History is kept without content.**
  `test_history_without_prior_content_is_not_history` strips version one's
  content and keeps its timestamp. A list of dates is not version history, and
  verification fails.
- **A version is reassigned to another subject.**
  `test_reassigning_a_version_to_another_subject_fails_verification` moves
  version two to `bob`.
- **A correction carries no reason.**
  `test_amendment_requires_a_stated_reason` is refused at write time. A silent
  content change cannot be told apart from tampering by the provider.
- **A break is laundered by appending on top of it.**
  `test_amending_a_broken_history_is_refused` tampers with version one and then
  tries to amend. Appending a valid version onto a broken chain would make the
  chain verify from the tail backward for anyone who only checks recent history.

### The command

```
python -m unittest tests.test_amendment -v
```

Nine tests. The same mutation check applies: replace the body of
`verify_history` in `benchmark/amendment.py` with `return True` and five of
these tests fail.

### What this command does not show

The interaction between this principle and MSP-03 is not exercised by this
command. It is exercised in `tests/test_hard_delete.py`
(`test_superseded_versions_are_inside_hard_delete`): an amended memory's two
versions left on a history surface the catalog never declared fail
verification, and the same versions on a declared surface are erased.

---

## Everything at once

```
python -m unittest discover -s tests -v
```

91 tests across ten principle slices as of spec version 1.0, 2026-12-13. That
number moves only when `benchmark/` or `tests/` changes, so a reader who checks
out a later commit should expect a different one and should trust their own run
over this sentence.

MSP-01 local-first and MSP-09 no silent retraining were the last two to get
contracts, because they are the two hardest to verify from outside a provider.
Their oracles decide a verdict over evidence they cannot gather themselves: an
observed run of a self-hosted build, and a provider's declared policy.
`docs/steel-man.md` section 4 records the selection bias and what version 1.0
did about it.

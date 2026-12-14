# Memory Sovereignty Principles, version 1.0

Status: version 1.0, 2026-12-13. Editor: Preston Winters.

This is the normative text of the Memory Sovereignty Principles (MSP). It states
what each principle requires, why, the edge cases that shaped it, and how
conformance is decided. It also fixes the scoring rubric before any provider has
been run, which is the one thing a rubric can only do once.

No provider has been scored against this version, including Demiurge, the engine
these principles came out of. Section 8 says how that will happen and what we
commit to when it does.

---

## 1. Scope

The principles apply to personal AI memory: any system that keeps information
about a person across sessions and supplies it back to a model. That covers
memory features inside assistants, memory layers sold to developers, and
self-hosted memory engines.

They do not cover model weights, inference-time processing beyond what MSP-01
and MSP-09 name, retrieval quality, or compliance with any law. A provider can
conform to every principle and still break a data protection statute, or obey
every statute and fail several principles. MSP is a technical spec, not a legal
standard.

## 2. Conformance language

The key words MUST, MUST NOT, SHOULD and MAY are used as described in RFC 2119
and RFC 8174 when, and only when, they appear in capitals.

Each principle's full normative text is its "Required decisions" in
`principles/MSP-NN.md`. Section 5 states each principle's core requirement and
the reasons behind it. Where this document and a principle document disagree,
the principle document governs for that principle, and the disagreement is a
defect to report.

## 3. Terms

- **Subject.** The person a memory is about and on whose behalf it is kept.
- **Provider.** Whoever operates the memory system: a company hosting it, or the
  subject running it on their own hardware.
- **Memory.** Any record the system keeps about a subject that can return to a
  model's context, in any form: a stored note, an extracted fact, a summary, a
  graph edge, an embedding.
- **Surface.** Any place in the system that can return, derive, reconstruct,
  search, relate or materialize a subject's memory.
- **Capability class.** What a surface or collection holds, independent of what
  the provider calls it. Six classes are defined in `benchmark/capability.py`:
  `memory`, `raw_event`, `derived`, `materialized`, `search_index`,
  `temporal_index`.
- **Catalog.** A provider's declaration mapping each of its own surface or
  collection names to one capability class, and naming the classes it does not
  hold. The catalog is a published claim, checked by MSP-02 and MSP-03.
- **Injection.** Placing a memory into a model's context without showing it to
  the subject as a separate item they can see and dispute.
- **Actor.** The person or process responsible for an operation. A process is
  an actor; "system" is not a sufficient answer.
- **Adapter.** The code that connects one provider's API or deployment to the
  oracles in this repository. Every adapter is published here.
- **Oracle.** The reference decision for a principle in `benchmark/`. It says
  what a pass is, and its test module attacks it to show a near miss fails.

## 4. Evidence classes

Not every principle can be decided the same way, and pretending otherwise is how
a spec overstates what it measured. Every scorecard cell names one of three
evidence classes.

- **Executable.** The adapter drives the provider and feeds what it returns to
  the oracle. The verdict is computed, and anyone with the adapter and an account
  can recompute it.
- **Observed.** The adapter runs a deployment of the provider under controlled
  conditions and records what it did: files written, connections attempted,
  operations that succeeded. The oracle judges the record. The verdict is only
  as strong as the capture, and the cell names the capture method.
- **Declared.** The evidence is the provider's published statement, read on a
  stated date and cited by URL. The oracle judges the statement. A pass is a
  commitment the provider can be held to, not a measurement of what it does.

Observed and declared records are claims made by the adapter that gathered
them, and no code can tell a faithful record from a fabricated one. So every
such record names the person who reviewed it against its source (the run, or
the cited page), the oracle refuses a record with no reviewer, and the cell
publishes the reviewer's name. The oracles still check everything code can
check (URLs, dates, every expiry date and gate found, the clock samples); the
reviewer answers for what only a reader can judge.

| principle | evidence class | oracle | proof |
|---|---|---|---|
| MSP-01 local-first | observed | `benchmark/local_first.py` | `tests/test_local_first.py` |
| MSP-02 portable export | executable | `benchmark/portable_export.py` | `tests/test_portable_export.py` |
| MSP-03 hard delete | executable | `benchmark/hard_delete.py` | `tests/test_hard_delete.py` |
| MSP-04 encryption at rest | executable | `benchmark/encryption_at_rest.py` | `tests/test_encryption_at_rest.py` |
| MSP-05 provenance | executable | `benchmark/provenance.py` | `tests/test_provenance_disclosure.py` |
| MSP-06 refusal-first | executable | `benchmark/refusal_first.py` | `tests/test_refusal_first.py` |
| MSP-07 tenant isolation | executable | `benchmark/tenant_isolation.py` | `tests/test_tenant_isolation.py` |
| MSP-08 right to amendment | executable | `benchmark/amendment.py` | `tests/test_amendment.py` |
| MSP-09 no silent retraining | declared | `benchmark/training_consent.py` | `tests/test_training_consent.py` |
| MSP-10 open audit log | executable | `benchmark/audit_chain.py` | `tests/test_audit_chain.py` |

Shared by MSP-02 and MSP-03: `benchmark/capability.py`.

---

## 5. The principles

### MSP-01. Local-first option

**Requirement.** A provider MUST offer a build of the store that runs on
hardware the subject controls. Every store operation (write, retrieve, amend,
export, hard delete) MUST succeed with every provider-operated host unreachable.
Store files MUST live on a volume the subject controls. Outbound connections
during store operations MUST go only to processing endpoints the subject
configured, judged by URL prefix rather than hostname, and the store MUST NOT
require a provider account, license key, activation or expiry check to start or
to operate, online or offline.

**Why.** Every other principle is a promise a provider makes about data it
holds. This one removes the need for the promise. The distinction that matters
is custody, who holds the long-term store, against processing, who sees context
at inference time. Local-first settles custody. It does not settle processing,
and section 9 says so.

**Edge cases.** A self-hosted build that validates a license key on start is a
remote off switch on the subject's hardware, and an offline key that expires is
the same switch on a timer, so every store operation is run again with the clock
moved forward. Telemetry, update checks and crash
reports are not processing and are not exempt because they carry little, and a
telemetry path on the same host as an inference endpoint is still telemetry. A cache
or index written outside the subject's volume is a store file in someone else's
custody. A hosted-only provider fails this principle by architecture, and the
scorecard records that as a fact about the product rather than a penalty.

**Verified by.** Observed evidence, judged by `benchmark/local_first.py`.

### MSP-02. Portable full export

**Requirement.** A subject MUST be able to export their full memory state in a
documented, non-proprietary, machine-readable format. The export MUST carry the
provider's catalog, and every class that holds unique memory state (memory
records, raw events, derived records, materialized projections) MUST be covered
by an exported collection or declared not held. Every declared collection MUST
appear, empty if need be. Every record MUST belong to the requesting subject, and
identifiers and relationship fields MUST survive unchanged.

**Why.** Without a complete export, every other right is exercised inside the
provider's walls. An export that drops derived facts or raw events hands the
subject their notes and keeps what the provider learned from them.

**Edge cases.** Version 0 of the oracle required one implementation's internal
collection names, so a provider with a different architecture failed for not
resembling it. Version 1.0 judges capability classes against the provider's own
catalog, and the test suite proves a provider sharing no name with the reference
implementation can pass. A class may be declared not held, but memory records
cannot be. Search indexes may be regenerated rather than exported, but source
records may not be omitted because an index answers similar queries. A
collection in the export that the catalog does not declare is refused, because a
reader cannot interpret it.

**Verified by.** Executable evidence, `benchmark/portable_export.py`.

### MSP-03. Hard delete with verification

**Requirement.** A hard delete MUST remove the subject's content from every
surface in the provider's catalog, and success MUST be decided by an independent
absence check across every cataloged surface after deletion, not by the delete
operation's own report. A surface that holds subject data without appearing in
the catalog MUST fail verification. Deleting one subject MUST NOT disturb
another.

**Why.** Memory systems copy content into places the user never sees: extracted
facts, summaries, embeddings, caches, history tables. A delete that removes the
visible row and leaves the derived ones is the failure most users would never
detect, which is why the check runs after the delete and walks every surface.

**Edge cases.** A successful write count proves the write happened, not that the
content is gone. A derived surface the provider forgot to catalog is the most
likely residual, so an undisclosed surface fails even when it happens to be
empty of the target. Superseded versions kept under MSP-08 are subject content
and are erased with the rest. An audit receipt MAY prove that a deletion
happened, but it MUST NOT keep the deleted content or anything that can rebuild
it.

**Verified by.** Executable evidence, `benchmark/hard_delete.py`.

### MSP-04. Encryption at rest with user-held keys

**Requirement.** Under user-key mode, the key that decrypts a memory MUST be
held by or derived from the subject, and provider-side state MUST NOT contain
the key, an escrow copy of it, or any field computed from the plaintext.
Decryption under a wrong key MUST fail loudly, and integrity MUST bind the
memory, subject and key identifiers so a reassigned record fails verification.

**Why.** "Encrypted at rest" is true of almost every hosted database and means
little when the provider holds the key. The question this principle asks is
narrower and harder: can the provider produce cleartext from its own state.

**Edge cases.** A content digest stored next to the ciphertext lets the provider
confirm a guess about content it says it cannot read, so a plaintext-derived
field fails even though it is not cleartext. A decrypt that returns a different
string under the wrong key is worse than an error, because the caller cannot
tell it from a changed memory. Provider-held escrow is a separate mode and is
labelled as one. Cleartext in logs, prompts, caches or backups is outside this
principle and inside MSP-03's catalog.

**Verified by.** Executable evidence, `benchmark/encryption_at_rest.py`. The
oracle models where the key lives, not cipher strength. Its stdlib construction
is chosen to run with no dependencies and is not a production recommendation.

### MSP-05. Provenance disclosure

**Requirement.** Every memory MUST carry a provenance record bound to its memory
and subject identifiers, disclosing origin, source record identifiers,
responsible actor, creation time and whether the memory is direct or derived. A
derived memory MUST keep its chain back to its sources. Changing any bound field
without an authorized rewrite MUST fail verification.

**Why.** A memory system that cannot say where a belief came from cannot be
corrected well, and a subject who cannot see the source cannot judge whether to
trust it. Provenance is also what separates a fact the subject stated from one a
model inferred.

**Edge cases.** An origin label that can be edited independently of the memory
is decoration, not provenance. Automated creation does not collapse into an
anonymous "system" origin. When a source is erased under MSP-03, the surviving
memory keeps a non-reconstructive reference rather than being rewritten as if it
came from somewhere else.

**Verified by.** Executable evidence, `benchmark/provenance.py`.

### MSP-06. Refusal-first injection

**Requirement.** A memory MAY be injected silently only when it is active,
trusted and not in conflict with another retrieved memory. Low-trust, quarantined
and conflicting memories MUST be surfaced to the subject with the reason code
for each cause (lifecycle, trust, conflict), and
deleted or expired memories MUST NOT be returned at all. Conformance MUST be
reported as a pair over a labelled candidate set: the leak rate and the
false-refusal rate, each with its counts, never one without the other, beside
the counts of omit exposures, hidden surfaces and unexplained surfaces (a
surfaced memory with no reason).

**Why.** Injection is where a poisoned or stale memory does its damage, because
the model treats injected context as given. Surfacing a doubtful memory lets
the subject see the doubt.

**Edge cases.** Version 0 counted only what stayed out of injection, so a
provider that refused everything scored clean while being useless. Version 1.0
scores the tradeoff, and a provider that surfaces everything posts a
false-refusal rate of one beside its clean leak rate. Dropping a doubtful memory
instead of showing it is not a refusal the subject can see, so it is counted as
a hidden surface rather than passing as a clean result. A ranking score or budget
heuristic must not promote a surfaced memory into injection. A labelled set with
no candidate on one side of the tradeoff cannot be scored. The labelled set
used for scoring is published in this repository before the first provider run
(section 7).

**Verified by.** Executable evidence, `benchmark/refusal_first.py`
(`classify_memories` and `score_plan`).

### MSP-07. No cross-tenant leakage

**Requirement.** Tenant isolation MUST be enforced by the server-side
authenticated principal at the data-access boundary, on every read, list,
search, statistics, relationship, history and mutation path. A caller-supplied
user identifier, tenant hint or route parameter MUST NOT select another tenant's
scope. Foreign mutations MUST leave the target unchanged.

**Why.** Memory is the most personal data an assistant holds, and in a shared
deployment the only thing between two people's memories is a predicate. If the
application layer supplies it, the application layer can forget it.

**Edge cases.** Filtering after ranking or limiting leaks through what is
missing: a foreign row that took a slot changes what the subject sees. A direct
lookup by a foreign identifier must not bypass the tenant predicate, and an
authorization error must not reveal whether the foreign record exists.
Administrative cross-tenant access needs its own authenticated capability.

**Verified by.** Executable evidence, `benchmark/tenant_isolation.py`.

### MSP-08. Right to amendment with version history preserved

**Requirement.** A subject MUST be able to correct a memory, and the correction
MUST append a version rather than overwrite one. Each version MUST keep its own
content, actor, time and stated reason, bound into a hash chain with gapless
version numbers. Retrieval MUST return the current version. An amendment on a
history that already fails verification MUST be refused.

**Why.** A correction that erases the prior content leaves the subject unable to
show what the system believed about them, and leaves everyone unable to tell a
correction from a silent rewrite.

**Edge cases.** Appending a valid version on top of a broken chain launders the
break, so it is refused. A provider-initiated correction is still an amendment,
recorded under the responsible process. Amendment history is not a retention
mechanism: erasure under MSP-03 removes every version, and erasure wins where
the two conflict, with MSP-10 keeping non-reconstructive proof that the
amendment happened.

**Verified by.** Executable evidence, `benchmark/amendment.py`. The interaction
with MSP-03 is exercised in `tests/test_hard_delete.py`.

### MSP-09. No silent retraining

**Requirement.** Memory MUST NOT be used for model training, model evaluation or
human review for training without consent that is off by default, granular per
use, and revocable. The provider MUST state what withdrawal does and what
happens to memory already used. Derived data MUST be covered by the same
consent, and data the provider calls de-identified MUST NOT be exempt.

**Why.** A memory system holds the parts of a person's life they would never
post. A training default that is on, or a consent that covers raw text but not
the summaries built from it, turns that into a contribution the subject never
chose to make.

**Edge cases.** A default that is on fails, however easy the switch. One switch
that grants every use at once is not granular. Silence about models already
trained is a failure, because that is the question a person withdrawing consent
is asking. Abuse and safety review is a separate use and must be described
separately so it cannot become a route into training.

**Verified by.** Declared evidence, `benchmark/training_consent.py`. No outside
party can observe a training pipeline, so a pass is a pass on what the provider
says, and the scorecard marks it so.

### MSP-10. Open audit log

**Requirement.** Every memory read, write, delete and amendment MUST produce an
audit event that binds the affected subject, action, resource identifier, event
digest, sequence and previous-entry hash into a verifiable chain. Verification
MUST recompute the chain from canonical fields and compare its head with a
separately retained or published expected head.

**Why.** Every other principle describes behaviour the subject cannot watch
happen. The audit log is how a subject or verifier checks it afterwards.

**Edge cases.** A chain that records only mutations misses the operation a
subject most needs to see: who read their memory. A hash chain alone cannot
detect a truncated tail, so the head is retained outside the chain. Subject
events must not vanish into an undifferentiated system identity. Event detail
MAY be a digest rather than content when content would defeat a deletion.

**Verified by.** Executable evidence, `benchmark/audit_chain.py`.

---

## 6. How the principles interact

- **MSP-03 and MSP-08.** Erasure wins over history. Every version is erased, and
  the audit chain keeps proof the amendment happened without keeping its content.
- **MSP-03 and MSP-10.** The audit log survives a deletion as digests and
  identifiers, never as content that can rebuild what was deleted.
- **MSP-03 and MSP-05.** A memory whose source was erased keeps a
  non-reconstructive source reference and is not reattributed.
- **MSP-02 and MSP-07.** An export is subject-scoped. A full export is not a
  route to another tenant's records.
- **MSP-02 and MSP-03.** They share one catalog. A collection that appears in
  the export and not in the delete walk, or the reverse, is a catalog defect in
  both.
- **MSP-04 and MSP-02.** Under user-key mode, an export may be ciphertext the
  subject can open. It may not be ciphertext only the provider can open.
- **MSP-01 and MSP-09.** Local custody does not settle training use when the
  store calls a hosted processing endpoint. MSP-09 applies to that endpoint's
  operator for the context it receives.
- **MSP-06 and MSP-05.** A surfaced memory's reason SHOULD carry its provenance,
  so the subject can judge the doubt and not only see that there is one.

## 7. Scoring rubric

This rubric is fixed at version 1.0, before any provider is run. Changing it
after results exist is the self-scoring problem with extra steps, so a change
follows section 10 and never applies to cells already published.

1. **Cell values.** Each cell is `pass`, `fail` or `not scored`. There is no
   partial credit in version 1.0. A principle with several requirements fails
   if any one fails, and the cell lists every failing reason the oracle
   returned, so a near miss reads as a near miss without being scored as a pass.
2. **What every cell carries.** Provider and product, product version or build,
   run date, adapter commit, oracle commit, evidence class, and the oracle's
   reasons. A cell missing any of these is not a measurement and is not
   published.
3. **MSP-06.** A pass requires zero leaks, zero omit exposures, zero hidden
   surfaces, zero unexplained surfaces and zero altered candidates on the
   published labelled set. The plan is scored against the canonical candidates
   it was given, so a decision is bound to the memory, not only to its id. The false-refusal rate is printed in the same cell,
   always. Version 1.0 sets no threshold for it, because no provider data exists
   to set one honestly. Version 1.1 sets the threshold from the first published
   round, before any second round is run, and records the reasoning.
4. **MSP-01.** The cell names the capture method (how egress and file writes
   were recorded) and the build tested. A hosted-only provider is recorded as
   `fail: no self-hosted build`.
5. **MSP-09.** The cell is marked declared, cites the policy's https URL, the
   ISO date it was read and the passage that speaks about memory, and is re-read
   for each round.
6. **Catalogs.** The catalog used for MSP-02 and MSP-03 is published with the
   adapter. A surface found later that the catalog omitted turns both cells to
   fail for every round that used that catalog, and the correction is logged.
7. **Disputes.** A provider can contest a cell through an issue on this
   repository. The dispute and its outcome are linked from the cell. A cell is
   changed only by a rerun, never by argument alone.

Three things must exist before the first cell is published, and none of them
does yet: one adapter per scored provider, the MSP-06 labelled set, and a
re-run path a third party can follow with their own accounts.

## 8. Independence

The editor of this spec wrote Demiurge, one of the systems it is aimed at. No
test suite removes that conflict, and `docs/steel-man.md` treats it as the
structural problem it is. What this version commits to instead:

- The rubric above is fixed before any provider, including Demiurge, is run.
- Demiurge is scored first, and its result is published whatever it is. Its
  author knows of open defects against several principles and expects it to
  fail some of them on its first run.
- Every adapter lives in this repository, readable and arguable, and every cell
  links to the adapter and oracle commits that produced it.
- A third party with their own accounts can rerun any cell and publish their
  disagreement, and a disagreement that reproduces replaces our number.

## 9. What version 1.0 does not claim

- **That any provider conforms or fails.** None has been run.
- **Cryptographic strength.** MSP-04 decides where the key lives.
- **Anything about processing.** A hosted inference endpoint sees the context
  it is sent. MSP-01 settles custody of the store, and minimal-context retrieval,
  no-retention endpoints and local inference are outside these ten principles.
- **What a training pipeline actually does.** MSP-09 judges what a provider
  declares.
- **Retrieval quality, latency, cost or usefulness.** The paired MSP-06 score
  is the only place usefulness enters, and only as false refusal.
- **Legal compliance.** See section 1.

## 10. Changing this spec

Versions follow the rule that a reader should be able to tell from the number
whether a verdict could change.

- **Major** (2.0): a requirement is added, removed or tightened in a way that can
  turn a pass into a fail or the reverse.
- **Minor** (1.1): a clarification, a new attack test that the reference oracle
  already passes, or a threshold the rubric has already said will be set (as in
  section 7, item 3).
- **Patch** (1.0.1): wording only.

Every change is logged in `CHANGELOG.md` with its reason. Objections are filed
as issues on this repository, and an objection that changes the text is credited
in the changelog entry. Published cells keep the version they were scored
under.

## 11. Edge cases that shaped this version

Each of these broke an earlier draft, and the requirement that answers it is in
section 5 or the principle document.

1. **Schema resemblance.** The first export and delete oracles required one
   implementation's collection names. Answered by capability classes and the
   provider's own catalog (MSP-02, MSP-03).
2. **Refusal as a winning strategy.** The first injection metric rewarded a
   provider that refused everything. Answered by the paired score (MSP-06).
3. **History as retention.** Amendment history could have kept content the
   subject erased. Answered by erasure winning, with a test (MSP-03, MSP-08).
4. **Delete success by write count.** A delete that reported success while
   derived copies survived. Answered by the independent absence check (MSP-03).
5. **Encryption with a fingerprint.** A stored digest of the plaintext lets a
   provider confirm guesses. Answered by forbidding plaintext-derived fields
   (MSP-04).
6. **Laundering a broken chain.** A valid version appended on a broken history
   hides the break. Answered by refusing the amendment (MSP-08).
7. **Truncation.** A hash chain cannot detect its own missing tail. Answered by
   the separately retained head (MSP-10).
8. **Filtering too late.** A tenant filter applied after ranking leaks through
   the slots foreign rows took. Answered by filtering before limiting (MSP-07).
9. **The leash on self-hosting.** A local build that checks a license server.
   Answered by forbidding account and license requirements (MSP-01).
10. **The anonymisation exemption.** Consent that excludes "de-identified" data
    reopens the use it closed. Answered by refusing the exemption (MSP-09).

# The harness and the scorecard

An outside party cannot reproduce a provider scorecard from this repository
today, because there is no scorecard and no provider has been run. That sentence
is worth more than a scorecard would be, so it goes first.

What follows is what the harness is, what it is not, who scores it, and the four
things that would have to become true before anyone could check our work.

---

## What exists

Ten contract oracles under `benchmark/`, each with a principle document under
`principles/` and a test module under `tests/`, and the rubric that will score
them, fixed in `SPEC.md` section 7 before any provider is run:

| principle | oracle | proof |
|---|---|---|
| MSP-01 local-first | `benchmark/local_first.py` | `tests/test_local_first.py` |
| MSP-02 portable export | `benchmark/portable_export.py` | `tests/test_portable_export.py` |
| MSP-03 hard delete | `benchmark/hard_delete.py` | `tests/test_hard_delete.py` |
| MSP-04 encryption at rest | `benchmark/encryption_at_rest.py` | `tests/test_encryption_at_rest.py` |
| MSP-05 provenance | `benchmark/provenance.py` | `tests/test_provenance_disclosure.py` |
| MSP-06 refusal-first | `benchmark/refusal_first.py` | `tests/test_refusal_first.py` |
| MSP-07 tenant isolation | `benchmark/tenant_isolation.py` | `tests/test_tenant_isolation.py` |
| MSP-08 right to amendment | `benchmark/amendment.py` | `tests/test_amendment.py` |
| MSP-09 no silent retraining | `benchmark/training_consent.py` | `tests/test_training_consent.py` |
| MSP-10 open audit log | `benchmark/audit_chain.py` | `tests/test_audit_chain.py` |

MSP-02 and MSP-03 share `benchmark/capability.py`, the capability classes a
provider's catalog maps its own names onto.

Not every oracle can gather its own evidence. MSP-01 judges an observed run of a
self-hosted build, and MSP-09 judges a provider's declared policy. `SPEC.md`
section 4 names the three evidence classes, and every cell will carry one.

## What the harness measures

It measures whether a contract is decidable and whether a conforming
implementation can be told apart from a near miss. Each oracle is a reference
implementation, and each test module attacks it: tamper with a provenance field
and verification must fail, truncate an audit chain and the retained head must
catch it, strip a superseded version's content and the amendment chain must
reject it.

That is a real property. It means a pass has a definition, and that the
definition survives an adversary who knows it. `docs/testable-principles.md`
walks the two clearest cases end to end, with the command a reader runs.

## What the harness does not measure

- **Any product in production.** No provider adapter exists. Mem0, Zep, Letta,
  Supermemory, OpenAI memory, and Anthropic memory have not been run against a
  single oracle. Neither has Demiurge, which intends to score itself first and
  has not done so.
- **Cryptographic strength.** MSP-04 models where the key lives. Its cipher is
  stdlib HMAC-SHA256 in counter mode, chosen so the contract runs with no
  dependencies, and it is not a production recommendation.
- **A false-refusal threshold.** MSP-06 now scores leak rate and false-refusal
  rate as a pair (`score_plan`), and a provider that refuses everything posts a
  false-refusal rate of one. The labelled set the scorecard will use is not
  written yet, and version 1.0 sets no threshold for false refusal, because there
  is no provider data to set one honestly. `SPEC.md` section 7 says when it will
  be set.
- **What a training pipeline does.** MSP-09 judges what a provider declares.
  Nobody outside a provider can observe its training runs, and a pass on MSP-09
  is a commitment, not a measurement.
- **Processing.** MSP-01 decides custody of the store. A hosted inference
  endpoint the store calls still sees the context it is sent.
- **Retrieval quality, latency, cost, or utility.** None of these appear
  anywhere and none are planned for v1.0.
- **Whether a catalog is honest.** MSP-02 and MSP-03 judge capability classes
  against the provider's declared catalog, so a provider with a different
  architecture passes on its own names. The oracles catch a surface that holds
  data outside the catalog, but only when the adapter can reach it. A surface
  the adapter cannot see is a catalog claim we cannot check, and `SPEC.md`
  section 7, item 6, says what happens when one is found later.

## Who scores it

Preston Winters, solo. The same person wrote the ten principles, the ten
contracts, the oracles they are measured against, and Demiurge, which is one of
the seven providers the README names as targets. There is no second scorer and
no review board. The rubric is now registered in advance (`SPEC.md` section 7),
and Demiurge will be scored first with its result published whatever it is
(`SPEC.md` section 8). Multi-model adversarial review of
the spec has been run during drafting and is not independent scoring, because we
choose the prompts and decide what to act on.

## The reproduction gap

What an outside party can reproduce today, in full:

```
python -m unittest discover -s tests -v
```

88 tests across ten principle slices, green on 2026-12-13 for spec version 1.0.
Nothing about that run says anything about any provider. It says the contracts
are decidable and self-consistent.

What an outside party cannot reproduce today: the scorecard, because it does not
exist; any provider result, because none has been produced; and any comparison
between providers, because no adapter has been written.

Four things would have to become true before an outside party could check a
scorecard rather than take our word for it.

1. **Per-provider adapters published in this repository**, one per provider, so
   the mapping from a provider's API to each contract is readable and arguable
   rather than ours to assert.
2. **Pinned provider versions and run dates on every cell**, because a memory
   provider's behaviour in September is not evidence about its behaviour in
   March, and a cell with no version and no date is not a measurement.
3. **A rubric fixed and published before the first provider is run**, including
   how partial credit is decided. A rubric written after the results are in is
   the self-scoring problem with extra steps. Done in version 1.0: `SPEC.md`
   section 7, which allows no partial credit and lists what every cell carries.
4. **A third party able to re-run the whole thing without our credentials**,
   against provider accounts they control, and to get our number or publish
   their disagreement.

Until all four hold, any figure from this project describes the contracts in this
repository and nothing else. We will not publish a per-provider cell before then,
and a cell that appears without a version, a date, and an adapter should be read
as a claim about us rather than a measurement.

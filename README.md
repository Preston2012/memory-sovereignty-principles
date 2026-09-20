# Memory Sovereignty Principles

**A spec proposal with executable contracts, for personal AI memory.**

Status: drafting v1.0. Eight of ten principles have a runnable contract. No
provider has been scored, and there is no scorecard yet.

---

## What this is

Ten principles defining what it means for a user to have sovereignty over their
AI memory data. Eight of them now carry an executable contract and a test that
attacks it, so a pass has a definition rather than a press release.

The candidate principles, in draft:

1. **Local-first option.** User can run the memory store on hardware they control.
2. **Portable export.** User can export the full memory set in a non-proprietary, machine-readable format.
3. **Hard delete with verification.** User can delete a memory and verify deletion happened across every retrieval path.
4. **Encryption at rest with user-held keys.** Provider cannot read memories in cleartext under user-key mode.
5. **Provenance disclosure.** Every memory has an attributable origin the user can query.
6. **Refusal-first injection.** Conflicting or low-trust memories are surfaced at retrieval, not silently injected.
7. **No cross-tenant leakage.** Per-user partitioning enforced server-side, not from the application layer.
8. **Right to amendment.** User can correct a memory's content with version history preserved.
9. **No silent retraining.** User memories are not used for training without explicit, granular, revocable consent.
10. **Open audit log.** Tamper-evident hash-chained log of every read, write, delete, and amendment.

These are a draft. Multi-model adversarial review has been run during drafting,
which is not independent review, because we choose the prompts and decide what to
act on.

## Status

Run it yourself: `python -m unittest discover -s tests -v`, stdlib Python 3.12,
no install step. 44 tests green at commit `3605a19`, 2026-09-20.

| principle | executable proof | scored against a provider |
|---|---|---|
| MSP-01 local-first | none | no |
| MSP-02 portable export | `tests/test_portable_export.py` | no |
| MSP-03 hard delete | `tests/test_hard_delete.py` | no |
| MSP-04 encryption at rest | `tests/test_encryption_at_rest.py` | no |
| MSP-05 provenance | `tests/test_provenance_disclosure.py` | no |
| MSP-06 refusal-first | `tests/test_refusal_first.py` | no |
| MSP-07 tenant isolation | `tests/test_tenant_isolation.py` | no |
| MSP-08 right to amendment | `tests/test_amendment.py` | no |
| MSP-09 no silent retraining | none | no |
| MSP-10 open audit log | `tests/test_audit_chain.py` | no |

Every cell in the right column reads no because no provider adapter has been
written. A passing test says the contract is decidable, not that any product
satisfies it.

Read next:

- **[docs/testable-principles.md](docs/testable-principles.md).** MSP-04 and MSP-08 end to end: the observable that proves each one, the observable that disproves it, and the command.
- **[docs/benchmark-harness.md](docs/benchmark-harness.md).** What the harness measures, what it does not, who scores it, and the four things that would have to be true before an outside party could check our work.
- **[docs/steel-man.md](docs/steel-man.md).** The strongest case against this project, in a critic's words. Three of the four criticisms are conceded, the weakest part of the project is named, and section 2 is the one to read first.

## What is not built

- The benchmark harness that adapts to seven providers: Demiurge, Mem0, Zep, Letta, Supermemory, OpenAI ChatGPT memory, Anthropic Claude memory. No adapter exists for any of them.
- The public scorecard with pass / partial / fail per principle per provider, every cell linked to the test that produced it.
- The v1.0 spec doc, with a rationale and the edge cases that broke earlier drafts for each principle.
- Contracts for MSP-01 and MSP-09, the two that need evidence about how a provider is deployed and what it does with data after collection. A unit test cannot reach either.

## Why this exists

Memory infrastructure for AI is being built right now. The defaults that get
baked in this year will shape what user data sovereignty looks like for a decade.
There is no shared spec, no shared benchmark, and no shared yardstick. Every
provider claims user-friendly defaults; almost none expose the audit surface
needed to verify.

This is an attempt at the missing spec, published while it is still incomplete so
the gaps are arguable in public.

---

## Related work

- **[Demiurge](https://github.com/Preston2012/demi).** The open-source memory engine these principles came out of. It is intended to score itself first and has not been scored yet. Its author wrote this spec, which `docs/steel-man.md` treats as the independence problem it is.
- **[Ouroboros](https://github.com/Preston2012/ouroboros).** The governance architecture document. The personal companion privacy commitments in §III are what this spec operationalizes.
- **[AI Council](https://github.com/Preston2012/ai-council).** The multi-model orchestration methodology used to draft and audit this spec.

[Preston Winters](https://github.com/Preston2012). Solo. [preston@winterscode.com](mailto:preston@winterscode.com).

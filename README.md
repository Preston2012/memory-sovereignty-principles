# Memory Sovereignty Principles

**A spec + benchmark for personal AI memory.**

Status: drafting v1.0.

---

## What this will be

Ten principles defining what it means for a user to have sovereignty over their AI memory data. Plus a benchmark harness that scores memory providers against the principles and produces a public scorecard.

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

These are a draft. Multi-model adversarial review pending before lock.

## What's coming

- v1.0 spec doc — each principle gets a rationale, a test sketch, and the edge cases that broke earlier drafts.
- Benchmark harness adapting to seven providers: Demiurge, Mem0, Zep, Letta, Supermemory, OpenAI ChatGPT memory, Anthropic Claude memory.
- Public scorecard with pass / partial / fail per principle per provider, every cell linked to the test that produced it.

## Why this exists

Memory infrastructure for AI is being built right now. The defaults that get baked in this year will shape what user data sovereignty looks like for a decade. There is no shared spec, no shared benchmark, and no shared yardstick. Every provider claims user-friendly defaults; almost none expose the audit surface needed to verify.

This project is the yardstick.

---

## Related work

- **[Demiurge](https://github.com/Preston2012/demi).** The open-source memory engine that scores itself first against these principles.
- **[Ouroboros](https://github.com/Preston2012/ouroboros).** The governance architecture document. The personal companion privacy commitments in §III are what this spec operationalizes.
- **[AI Council](https://github.com/Preston2012/ai-council).** The multi-model orchestration methodology used to draft and audit this spec.

[Preston Winters](https://github.com/Preston2012). Solo. [preston@baseline.marketing](mailto:preston@baseline.marketing).

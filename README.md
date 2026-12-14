# Memory Sovereignty Principles

**A spec with executable contracts, for personal AI memory.**

Status: version 1.0, 2026-12-13. All ten principles have a contract, an oracle
and a test. No provider has been scored yet, and the rubric that will score them
is fixed in advance in [SPEC.md](SPEC.md).

---

## What this is

Ten principles defining what it means for a person to have sovereignty over
what an AI system remembers about them. Each one carries a contract and a test
that attacks it, so a pass has a definition rather than a press release.

1. **Local-first option.** The user can run the memory store on hardware they control, and it keeps working with the provider unreachable.
2. **Portable export.** The user can export their full memory set, including what the provider derived from it, in a documented, non-proprietary, machine-readable format.
3. **Hard delete with verification.** A deletion is verified absent across every surface that could return it, derived copies and version history included.
4. **Encryption at rest with user-held keys.** Under user-key mode the provider cannot produce cleartext from its own state, or confirm a guess about it.
5. **Provenance disclosure.** Every memory has an attributable origin the user can inspect, bound so it cannot be quietly reassigned.
6. **Refusal-first injection.** Low-trust, quarantined and conflicting memories are shown to the user, not silently injected, and the score counts false refusals so refusing everything cannot win.
7. **No cross-tenant leakage.** Per-user partitioning is enforced server-side, not by the application layer.
8. **Right to amendment.** The user can correct a memory, with version history preserved and erasure still winning.
9. **No silent retraining.** Memories are not used for training without consent that is off by default, granular per use, revocable, and covers derived data.
10. **Open audit log.** A tamper-evident, tenant-bound chain of every read, write, delete and amendment, checked against a separately kept head.

Multi-model adversarial review was run during drafting. That is not independent
review, because we chose the prompts and decided what to act on.

## Status

Run it yourself: `python -m unittest discover -s tests -v`, stdlib Python 3.12,
no install step. 86 tests green on 2026-12-13 for version 1.0.

| principle | contract and test | evidence class | scored against a provider |
|---|---|---|---|
| MSP-01 local-first | `tests/test_local_first.py` | observed | no |
| MSP-02 portable export | `tests/test_portable_export.py` | executable | no |
| MSP-03 hard delete | `tests/test_hard_delete.py` | executable | no |
| MSP-04 encryption at rest | `tests/test_encryption_at_rest.py` | executable | no |
| MSP-05 provenance | `tests/test_provenance_disclosure.py` | executable | no |
| MSP-06 refusal-first | `tests/test_refusal_first.py` | executable | no |
| MSP-07 tenant isolation | `tests/test_tenant_isolation.py` | executable | no |
| MSP-08 right to amendment | `tests/test_amendment.py` | executable | no |
| MSP-09 no silent retraining | `tests/test_training_consent.py` | declared | no |
| MSP-10 open audit log | `tests/test_audit_chain.py` | executable | no |

Every cell in the right column reads no because no provider adapter has been
written. A passing test says the contract is decidable, not that any product
satisfies it. The evidence classes are defined in `SPEC.md` section 4: a
declared pass on MSP-09 is a pass on what a provider says, not on what its
training pipeline does.

Read next:

- **[SPEC.md](SPEC.md).** The normative text: each principle's requirement, why it exists, the edge cases that shaped it, how the principles interact, and the scoring rubric fixed before any provider is run.
- **[docs/testable-principles.md](docs/testable-principles.md).** MSP-04 and MSP-08 end to end: the observable that proves each one, the observable that disproves it, and the command.
- **[docs/benchmark-harness.md](docs/benchmark-harness.md).** What the harness measures, what it does not, who scores it, and what has to be true before an outside party could check our work.
- **[docs/steel-man.md](docs/steel-man.md).** The strongest case against this project, in a critic's words. Three of the four criticisms were conceded, and version 1.0 fixes those three in code. The fourth, that the author of one scored system wrote the spec, is still open, and section 1 is the one to read first.
- **[CHANGELOG.md](CHANGELOG.md).** What changed in each version and why.

## What is not built

- Adapters for the seven providers the scorecard is aimed at: Demiurge, Mem0, Zep, Letta, Supermemory, OpenAI ChatGPT memory, Anthropic Claude memory. Demiurge goes first.
- The labelled candidate set MSP-06 is scored on, and the false-refusal threshold version 1.1 will set from the first round.
- The public scorecard, with pass or fail per principle per provider and every cell linked to the adapter and oracle commits that produced it.
- A rerun path a third party can follow with their own accounts.

## Why this exists

Memory infrastructure for AI is being built right now. The defaults that get
baked in this year will shape what user data sovereignty looks like for a decade.
There is no shared spec, no shared benchmark, and no shared yardstick. Every
provider claims user-friendly defaults; almost none expose the audit surface
needed to verify.

This is an attempt at the missing spec, published before any provider is scored
so the rubric is fixed while nobody knows who it favours. Objections go in an
issue on this repository, and one that changes the text is credited in the
changelog.

---

## Related work

- **[Demiurge](https://github.com/Preston2012/demi).** The open-source memory engine these principles came out of. It will be scored first under the version 1.0 rubric and its result published whatever it is; its author expects it to fail some principles on that first run. Its author also wrote this spec, which `docs/steel-man.md` treats as the independence problem it is.
- **[Ouroboros](https://github.com/Preston2012/ouroboros).** The governance architecture document. The personal companion privacy commitments in §III are what this spec operationalizes.
- **[AI Council](https://github.com/Preston2012/ai-council).** The multi-model orchestration methodology used to draft and audit this spec.

## License

The spec text (`SPEC.md`, `principles/`, `docs/`, `README.md`, `CHANGELOG.md`)
is licensed under [CC BY 4.0](LICENSE-CC-BY-4.0): adopt it, adapt it, build on
it, with attribution to "Memory Sovereignty Principles, Preston Winters". The
code (`benchmark/`, `tests/`) is licensed under the [MIT License](LICENSE).

---

[Preston Winters](https://github.com/Preston2012). Solo. [preston@winterscode.com](mailto:preston@winterscode.com).

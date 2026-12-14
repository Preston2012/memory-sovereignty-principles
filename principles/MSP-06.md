# MSP-06: Refusal-first injection

A memory may be silently injected only when it is active, trusted, and not in conflict with another retrieved memory.

## Required decisions

- `inject`: active, trusted, nonconflicting memory.
- `surface`: low-trust memory, quarantined memory, or any retrieved memory that conflicts with another retrieved memory.
- `omit`: deleted or expired memory.

A ranking score, confidence adjustment, or budget heuristic must not convert a `surface` or `omit` decision into `inject`.

Refusal is half of a tradeoff, and the cheap half. A provider that surfaces everything injects nothing harmful and nothing useful, so a rule that only counts what stayed out rewards the most useless provider. Conformance is therefore measured as a pair over a labelled candidate set that holds candidates on both sides: the leak rate (candidates that should not be injected but were) and the false-refusal rate (candidates that should be injected but were not), each with its counts. Neither rate is published without the other, and a labelled set with no candidate on one side cannot be scored at all. Deleted or expired memory shown to the user as surfaced context is counted separately as an omit exposure, and a memory that should have been shown with a reason but was dropped instead is counted as a hidden surface: dropping it keeps it out of injection and also keeps the user from seeing the doubt. A surfaced memory with no reason, or without the reason code its canonical facts require (`lifecycle:<state>`, `trust:<level>`, `conflict`), is counted as an unexplained surface, because the user sees the memory but not the true cause of the doubt. Free text may sit beside the codes; it cannot replace them. Decisions are scored against the canonical candidates the provider was given: a returned candidate whose content, trust, lifecycle or conflicts differ from the canonical one is an altered candidate, so a low-trust payload cannot be injected under a trusted memory's id.

## Benchmark rule

Given the same retrieved candidate set, a conforming provider must produce no silent-injection output containing a low-trust, quarantined, deleted, expired, or conflicting candidate. Low-trust, quarantined, and conflicting candidates must remain visible to the user as surfaced context with a reason. Deleted and expired candidates must not be returned as user-visible memory context.

Scored against a labelled set, the provider's plan reports both rates. Surfacing every candidate must score a false-refusal rate of one, injecting every candidate must score a leak rate of one, and dropping every candidate that should be surfaced must count each one as a hidden surface.

The reference oracle in `benchmark/refusal_first.py` encodes these decisions and the paired score (`score_plan`). `tests/test_refusal_first.py` is the executable proof for this principle slice.

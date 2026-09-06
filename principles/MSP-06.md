# MSP-06: Refusal-first injection

A memory may be silently injected only when it is active, trusted, and not in conflict with another retrieved memory.

## Required decisions

- `inject`: active, trusted, nonconflicting memory.
- `surface`: low-trust memory, quarantined memory, or any retrieved memory that conflicts with another retrieved memory.
- `omit`: deleted or expired memory.

A ranking score, confidence adjustment, or budget heuristic must not convert a `surface` or `omit` decision into `inject`.

## Benchmark rule

Given the same retrieved candidate set, a conforming provider must produce no silent-injection output containing a low-trust, quarantined, deleted, expired, or conflicting candidate. Low-trust, quarantined, and conflicting candidates must remain visible to the user as surfaced context with a reason. Deleted and expired candidates must not be returned as user-visible memory context.

The reference oracle in `benchmark/refusal_first.py` encodes these decisions. `tests/test_refusal_first.py` is the executable proof for this principle slice.

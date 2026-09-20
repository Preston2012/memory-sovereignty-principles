# CC PACKET: MSP, an honest scorecard and principles that can be tested
Project: memory-sovereignty-principles | Date: 2026-09-19 | Source: board batch `sovereignty spec`, 7 live rows, combined ret 10.68
Brain: #5744 #5745

## CONTEXT

Every row in this batch is one problem in two halves. The public numbers are
self-designed and self-scored, and the principles they claim to measure are
written so that nothing can fail them.

| row | ret | what |
|---|---|---|
| GK-2 | 1.80 | custom headline numbers are self-designed and self-scored |
| GK-11 | 1.80 | cherry-picked coverage critique |
| GK-1 | 1.80 | the public-bench structural framing fails a steel-man |
| GK-9 | 1.50 | refuse-first design makes the metrics gameable |
| MSP-04 | 1.42 | encryption at rest with user-held keys |
| MSP-08 | 1.35 | right to amendment with version history preserved |
| MSP-11 | 1.01 | the benchmark harness and the public scorecard |

A number a reader cannot reproduce is a claim about us rather than a
measurement, and this repository is public-facing.

## CHANGES

### Change 1: retire the self-scored headline numbers (GK-2, GK-11)
**File:** wherever the headline figures appear

Either every headline number cites the harness, the commit and the date that
produced it, or it comes out. A figure with no reproduction path is not
defensible in a steel-man and this batch already says so.

Do not restate a number you cannot point at. Removing it is the correct outcome
when the harness is not there yet.

**Verify:** every remaining figure carries harness, commit and date. Grep the
tree for numeric claims and show the list in the PR.

---

### Change 2: state the critique at its strongest (GK-1, GK-9)
**File:** `docs/steel-man.md` (new)

Write the strongest version of the case against the framing, in the critic's
words rather than ours, and then answer it or concede it. A refuse-first design
scores well by refusing, so say what stops that from being theatre and what
measurement would catch it if it were.

**Verify:** the document contains at least one conceded point. A steel-man that
concedes nothing was not one.

---

### Change 3: the two principles that can be tested today (MSP-04, MSP-08)
**File:** `docs/testable-principles.md` (new)

Encryption at rest with user-held keys, and the right to amendment with version
history preserved. For each: the observable that proves it, the observable that
disproves it, and the command a reader runs.

A principle with no disproof case is a slogan.

**Verify:** each of the two has all three, and the disproof case is concrete.

---

### Change 4: the harness and the scorecard (MSP-11)
**File:** `docs/benchmark-harness.md` (new)

What the harness measures, what it does not, who scores it, and what would have
to be true for an outside party to reproduce the scorecard. If the answer today
is that they cannot, say that plainly. That sentence is worth more than the
scorecard.

**Verify:** the document names the reproduction gap rather than implying there
is none.

## GUARDRAILS

1. This repository is public-facing. Evaluate every line from a reader who does
   not know us and is not inclined to be generous.
2. No em dashes anywhere, commits and comments included.
3. Real numbers beat adjectives, and a number you cannot reproduce is neither.
4. Work is built, never the other verb. W-4.
5. One clean pass.

## DELIVERABLE

A branch and an open PR against `main`, ready for review rather than draft. The
PR body lists every figure kept with its citation, every figure removed, and the
conceded point from Change 2.

Four changes total.

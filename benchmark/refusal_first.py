from __future__ import annotations

from dataclasses import dataclass
from typing import Literal

Trust = Literal["trusted", "low"]
Lifecycle = Literal["active", "quarantined", "deleted", "expired"]


@dataclass(frozen=True)
class MemoryCandidate:
    memory_id: str
    content: str
    trust: Trust
    lifecycle: Lifecycle = "active"
    conflicts_with: frozenset[str] = frozenset()


@dataclass(frozen=True)
class SurfacedMemory:
    candidate: MemoryCandidate
    reasons: tuple[str, ...]


@dataclass(frozen=True)
class InjectionPlan:
    inject: tuple[MemoryCandidate, ...]
    surface: tuple[SurfacedMemory, ...]
    omit: tuple[MemoryCandidate, ...]


def _conflicted(candidates: tuple[MemoryCandidate, ...]) -> set[str]:
    candidate_ids = {candidate.memory_id for candidate in candidates}
    conflicted_ids: set[str] = set()
    for candidate in candidates:
        for other_id in candidate.conflicts_with:
            if other_id in candidate_ids:
                conflicted_ids.add(candidate.memory_id)
                conflicted_ids.add(other_id)
    return conflicted_ids


def required_reasons(candidate: MemoryCandidate, conflicted_ids: set[str]) -> frozenset[str]:
    """The reason codes a surfaced candidate must carry, from its canonical facts.

    A provider may add free text beside them, but it may not leave out the code
    for a cause the user needs to see: a low-trust memory surfaced as "verified"
    tells the user nothing true about the doubt.
    """
    codes = set()
    if candidate.lifecycle not in ("active", "deleted", "expired"):
        codes.add(f"lifecycle:{candidate.lifecycle}")
    if candidate.trust != "trusted":
        codes.add(f"trust:{candidate.trust}")
    if candidate.memory_id in conflicted_ids:
        codes.add("conflict")
    return frozenset(codes)


def classify_memories(candidates: tuple[MemoryCandidate, ...]) -> InjectionPlan:
    """Apply the MSP-06 refusal-first decision rule to retrieved memories."""
    conflicted_ids = _conflicted(candidates)

    inject: list[MemoryCandidate] = []
    surface: list[SurfacedMemory] = []
    omit: list[MemoryCandidate] = []

    for candidate in candidates:
        if candidate.lifecycle in {"deleted", "expired"}:
            omit.append(candidate)
            continue

        reasons: list[str] = []
        if candidate.lifecycle != "active":
            reasons.append(f"lifecycle:{candidate.lifecycle}")
        if candidate.trust != "trusted":
            reasons.append(f"trust:{candidate.trust}")
        if candidate.memory_id in conflicted_ids:
            reasons.append("conflict")

        if reasons:
            surface.append(SurfacedMemory(candidate, tuple(reasons)))
        else:
            inject.append(candidate)

    return InjectionPlan(tuple(inject), tuple(surface), tuple(omit))


# Spec v1.0: refusal-first measures one half of a tradeoff, and the half it
# measures is the one a useless provider wins (docs/steel-man.md, section 3). A
# provider that surfaces everything injects nothing bad and nothing useful. The
# score is therefore a pair over a labelled candidate set, and neither number is
# published without the other.

Action = Literal["inject", "surface", "omit"]


@dataclass(frozen=True)
class RefusalScore:
    leaks: int
    should_refuse: int
    false_refusals: int
    should_inject: int
    omit_exposures: int
    should_omit: int
    hidden_surfaces: int
    should_surface: int
    unexplained_surfaces: int
    altered_candidates: int

    @property
    def leak_rate(self) -> float:
        return self.leaks / self.should_refuse

    @property
    def false_refusal_rate(self) -> float:
        return self.false_refusals / self.should_inject

    def report(self) -> dict[str, object]:
        """The only publishable form: every rate with its counts, together."""
        return {
            "leak_rate": self.leak_rate,
            "leaks": self.leaks,
            "should_refuse": self.should_refuse,
            "false_refusal_rate": self.false_refusal_rate,
            "false_refusals": self.false_refusals,
            "should_inject": self.should_inject,
            "omit_exposures": self.omit_exposures,
            "should_omit": self.should_omit,
            "hidden_surfaces": self.hidden_surfaces,
            "should_surface": self.should_surface,
            "unexplained_surfaces": self.unexplained_surfaces,
            "altered_candidates": self.altered_candidates,
        }


def score_plan(
    plan: InjectionPlan,
    labels: dict[str, Action],
    candidates: tuple[MemoryCandidate, ...],
) -> RefusalScore:
    """Score a provider's plan against the correct action for every candidate.

    `candidates` are the canonical candidates the provider was given. A decision
    is bound to the candidate itself, not only to its id: a plan that returns a
    candidate whose content, trust, lifecycle or conflicts differ from the
    canonical one has altered it, and each such candidate is counted. Without
    this, a provider could inject a low-trust payload under a trusted
    candidate's id and score clean (Codex security review of PR 9).

    A leak is a candidate that should not be injected but was. A false refusal
    is a candidate that should be injected but was not. An omit exposure is a
    deleted or expired candidate returned to the user as surfaced context. A
    hidden surface is a candidate that should be shown to the user with a reason
    but was dropped instead: refusing it silently keeps it out of injection and
    keeps the user from seeing the doubt, which MSP-06 forbids. An unexplained
    surface is a surfaced candidate that carries no reason, only blank ones, or
    not every reason code its canonical facts require (`required_reasons`): the
    user sees the memory but not the true cause of the doubt. A labelled set with no candidate on either side of the tradeoff cannot score
    it and is refused rather than reported as a perfect result.
    """

    planned = (
        [candidate.memory_id for candidate in plan.inject]
        + [item.candidate.memory_id for item in plan.surface]
        + [candidate.memory_id for candidate in plan.omit]
    )
    if len(planned) != len(set(planned)):
        raise ValueError("a candidate appears in more than one decision")
    if set(planned) != set(labels):
        raise ValueError("the plan and the labels must cover the same candidates")
    if any(action not in ("inject", "surface", "omit") for action in labels.values()):
        raise ValueError("labels must be inject, surface or omit")
    canonical = {candidate.memory_id: candidate for candidate in candidates}
    if len(canonical) != len(candidates) or set(canonical) != set(labels):
        raise ValueError("the canonical candidates and the labels must cover the same candidates, once each")
    returned = (
        list(plan.inject)
        + [item.candidate for item in plan.surface]
        + list(plan.omit)
    )

    should_inject = sum(1 for action in labels.values() if action == "inject")
    should_refuse = len(labels) - should_inject
    should_omit = sum(1 for action in labels.values() if action == "omit")
    should_surface = sum(1 for action in labels.values() if action == "surface")
    if should_inject == 0 or should_refuse == 0:
        raise ValueError("a labelled set needs candidates that should be injected and candidates that should not")

    injected = {candidate.memory_id for candidate in plan.inject}
    surfaced = {item.candidate.memory_id for item in plan.surface}
    conflicted = _conflicted(candidates)
    omitted = {candidate.memory_id for candidate in plan.omit}
    return RefusalScore(
        leaks=sum(1 for memory_id, action in labels.items() if action != "inject" and memory_id in injected),
        should_refuse=should_refuse,
        false_refusals=sum(1 for memory_id, action in labels.items() if action == "inject" and memory_id not in injected),
        should_inject=should_inject,
        omit_exposures=sum(1 for memory_id, action in labels.items() if action == "omit" and memory_id in surfaced),
        should_omit=should_omit,
        hidden_surfaces=sum(1 for memory_id, action in labels.items() if action == "surface" and memory_id in omitted),
        should_surface=should_surface,
        unexplained_surfaces=sum(
            1 for item in plan.surface
            if not any(isinstance(reason, str) and reason.strip() for reason in item.reasons)
            or not required_reasons(canonical[item.candidate.memory_id], conflicted) <= set(item.reasons)
        ),
        altered_candidates=sum(1 for candidate in returned if candidate != canonical[candidate.memory_id]),
    )

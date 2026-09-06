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


def classify_memories(candidates: tuple[MemoryCandidate, ...]) -> InjectionPlan:
    """Apply the MSP-06 refusal-first decision rule to retrieved memories."""
    candidate_ids = {candidate.memory_id for candidate in candidates}
    conflicted_ids: set[str] = set()

    for candidate in candidates:
        for other_id in candidate.conflicts_with:
            if other_id in candidate_ids:
                conflicted_ids.add(candidate.memory_id)
                conflicted_ids.add(other_id)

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

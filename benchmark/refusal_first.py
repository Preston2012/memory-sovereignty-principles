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
    """Initial behavior captured by the MSP-06 regression."""
    return InjectionPlan(inject=candidates, surface=(), omit=())

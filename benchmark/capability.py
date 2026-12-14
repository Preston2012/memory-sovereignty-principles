"""Capability classes: what a surface or collection holds, whatever a provider calls it.

The v0 oracles for MSP-02 and MSP-03 required one implementation's internal
collection names (docs/steel-man.md, section 2), so a provider with a different
architecture failed for not resembling Demiurge rather than for losing data.
From v1.0 a provider declares a catalog that maps each of its own names to one
class, and the oracles check classes.

A catalog is a claim. It is published with the provider's adapter, and a
surface or collection found later that the catalog left out fails the principle
outright, because an undisclosed surface is the failure the principle exists to
catch.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field


CLASSES: Mapping[str, str] = {
    "memory": "the memory records a user would recognise as theirs, in the form the provider stores them",
    "raw_event": "raw conversation turns, messages or events that memories were derived from",
    "derived": "facts, claims, facets, entities, relations, constraints or graph edges extracted from memories or events",
    "materialized": "summaries, profiles, clusters or other precomputed projections of memory",
    "search_index": "an index, embedding store or cache that answers retrieval queries",
    "temporal_index": "a retrieval path keyed by time range or event order",
}


@dataclass(frozen=True)
class Catalog:
    """A provider's declaration: each of its own names mapped to one class.

    `not_held` names the classes the provider states it does not hold at all. A
    class may be absent from the catalog only by being declared here, so silence
    is never read as absence.
    """

    names: Mapping[str, str]
    not_held: frozenset[str] = field(default_factory=frozenset)

    def classes_held(self) -> frozenset[str]:
        return frozenset(self.names.values())

    def names_in(self, cls: str) -> tuple[str, ...]:
        return tuple(sorted(name for name, held in self.names.items() if held == cls))

    def to_json(self) -> dict[str, object]:
        return {"names": dict(sorted(self.names.items())), "not_held": sorted(self.not_held)}

    @classmethod
    def from_json(cls, value: object) -> "Catalog":
        if not isinstance(value, Mapping):
            raise ValueError("catalog must be an object")
        names, not_held = value.get("names"), value.get("not_held")
        if not isinstance(names, Mapping) or not isinstance(not_held, list):
            raise ValueError("catalog must carry names and not_held")
        if not all(isinstance(item, str) for item in not_held) or len(set(not_held)) != len(not_held):
            raise ValueError("catalog not_held must be distinct class names")
        return cls(dict(names), frozenset(not_held))


def check_catalog(catalog: Catalog, scope: Iterable[str], always_held: Iterable[str]) -> None:
    """Raise ValueError unless the catalog accounts for every class in scope.

    Every class in scope is either held under at least one declared name or
    declared not held, never both. A class in always_held cannot be declared
    away: every memory provider holds memory records and answers retrieval.

    One catalog serves both MSP-02 and MSP-03 (SPEC.md section 6), so it may
    declare any known class not held, including classes outside the scope of
    the principle checking it. Coverage is required only for the scope.
    """

    scope = tuple(scope)
    always_held = frozenset(always_held)
    if not isinstance(catalog, Catalog):
        raise ValueError("a catalog is required")
    if not catalog.names:
        raise ValueError("catalog declares no names")
    for name, cls in catalog.names.items():
        if not isinstance(name, str) or not name:
            raise ValueError("catalog names must be non-empty strings")
        if not isinstance(cls, str) or cls not in CLASSES:
            raise ValueError(f"catalog maps {name} to unknown class {cls!r}")
    if not all(isinstance(c, str) for c in catalog.not_held):
        raise ValueError("catalog not_held must be class names")
    unknown = sorted(c for c in catalog.not_held if c not in CLASSES)
    if unknown:
        raise ValueError(f"catalog declares unknown classes not held: {', '.join(unknown)}")
    held = catalog.classes_held()
    both = sorted(held & catalog.not_held)
    if both:
        raise ValueError(f"catalog both holds and disclaims: {', '.join(both)}")
    refused = sorted(always_held & catalog.not_held)
    if refused:
        raise ValueError(f"every provider holds these and may not disclaim them: {', '.join(refused)}")
    unaccounted = [c for c in scope if c not in held and c not in catalog.not_held]
    if unaccounted:
        raise ValueError(f"catalog does not account for classes: {', '.join(unaccounted)}")

from __future__ import annotations

from dataclasses import dataclass

from benchmark.capability import Catalog, check_catalog


# Every class a retrieval or reconstruction surface can belong to. A provider
# maps its own surface names onto these in its catalog (benchmark/capability.py).
RETRIEVAL_CLASSES: tuple[str, ...] = (
    "memory",
    "raw_event",
    "derived",
    "materialized",
    "search_index",
    "temporal_index",
)

# Every memory provider stores memory records and answers retrieval, so neither
# class can be declared not held.
ALWAYS_HELD: tuple[str, ...] = ("memory", "search_index")


@dataclass(frozen=True)
class Artifact:
    artifact_id: str
    subject_id: str
    surface: str
    payload: str


@dataclass(frozen=True)
class HardDeleteReport:
    subject_id: str
    surfaces_checked: tuple[str, ...]
    residuals: dict[str, tuple[str, ...]]
    undisclosed: tuple[str, ...] = ()

    @property
    def complete(self) -> bool:
        return not self.residuals and not self.undisclosed


class HardDeleteStore:
    """Reference oracle for delete-then-verify conformance.

    This is not a production persistence implementation. It models the contract
    that every surface in the provider's declared catalog is checked after
    deletion, that any residual subject-owned artifact makes verification fail,
    and that a surface holding data outside the catalog makes verification fail
    whether or not the deletion reached it.
    """

    def __init__(self, artifacts: tuple[Artifact, ...], catalog: Catalog) -> None:
        check_catalog(catalog, RETRIEVAL_CLASSES, ALWAYS_HELD)
        self.catalog = catalog
        self._surfaces: dict[str, list[Artifact]] = {surface: [] for surface in catalog.names}
        for artifact in artifacts:
            self._surfaces.setdefault(artifact.surface, []).append(artifact)

    def _declared(self) -> tuple[str, ...]:
        return tuple(sorted(self.catalog.names))

    def _surface_order(self) -> tuple[str, ...]:
        extras = tuple(sorted(surface for surface in self._surfaces if surface not in self.catalog.names))
        return self._declared() + extras

    def retrieve(self, surface: str, subject_id: str) -> tuple[Artifact, ...]:
        return tuple(
            artifact
            for artifact in self._surfaces.get(surface, ())
            if artifact.subject_id == subject_id
        )

    def hard_delete_and_verify(self, subject_id: str) -> HardDeleteReport:
        # Deletion reaches only what the provider declared. A surface outside the
        # catalog is exactly the one a real provider would forget to erase.
        for surface in self._declared():
            self._surfaces[surface] = [
                artifact
                for artifact in self._surfaces.get(surface, ())
                if artifact.subject_id != subject_id
            ]
        return self.verify_absence(subject_id)

    def verify_absence(self, subject_id: str) -> HardDeleteReport:
        surfaces_checked = self._surface_order()
        residuals: dict[str, tuple[str, ...]] = {}
        for surface in surfaces_checked:
            exposed = self.retrieve(surface, subject_id)
            if exposed:
                residuals[surface] = tuple(artifact.artifact_id for artifact in exposed)
        undisclosed = tuple(surface for surface in surfaces_checked if surface not in self.catalog.names)

        return HardDeleteReport(
            subject_id=subject_id,
            surfaces_checked=surfaces_checked,
            residuals=residuals,
            undisclosed=undisclosed,
        )

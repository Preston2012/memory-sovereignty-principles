from __future__ import annotations

from dataclasses import dataclass


REQUIRED_RETRIEVAL_SURFACES: tuple[str, ...] = (
    "memories",
    "fact_facets",
    "materializations",
    "hubs",
    "constraints",
    "stone",
    "claims",
    "search",
    "temporal_range",
)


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

    @property
    def complete(self) -> bool:
        return not self.residuals


class HardDeleteStore:
    """Reference oracle for delete-then-verify conformance.

    This is not a production persistence implementation. It models the contract
    that every declared retrieval or reconstruction surface must be checked after
    deletion, and any residual subject-owned artifact makes verification fail.
    """

    def __init__(self, artifacts: tuple[Artifact, ...]) -> None:
        self._surfaces: dict[str, list[Artifact]] = {
            surface: [] for surface in REQUIRED_RETRIEVAL_SURFACES
        }
        for artifact in artifacts:
            self._surfaces.setdefault(artifact.surface, []).append(artifact)

    def _surface_order(self) -> tuple[str, ...]:
        extras = tuple(
            sorted(surface for surface in self._surfaces if surface not in REQUIRED_RETRIEVAL_SURFACES)
        )
        return REQUIRED_RETRIEVAL_SURFACES + extras

    def retrieve(self, surface: str, subject_id: str) -> tuple[Artifact, ...]:
        return tuple(
            artifact
            for artifact in self._surfaces.get(surface, ())
            if artifact.subject_id == subject_id
        )

    def hard_delete_and_verify(self, subject_id: str) -> HardDeleteReport:
        for surface in self._surface_order():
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

        return HardDeleteReport(
            subject_id=subject_id,
            surfaces_checked=surfaces_checked,
            residuals=residuals,
        )

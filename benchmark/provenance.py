from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import asdict, dataclass


ALLOWED_DERIVATIONS = ("direct", "derived")


@dataclass(frozen=True)
class Provenance:
    memory_id: str
    subject_id: str
    origin: str
    source_ids: tuple[str, ...]
    actor_id: str
    created_at: str
    derivation: str
    provenance_hash: str


def _canonical_payload(
    *,
    memory_id: str,
    subject_id: str,
    origin: str,
    source_ids: tuple[str, ...],
    actor_id: str,
    created_at: str,
    derivation: str,
) -> str:
    return json.dumps(
        {
            "actor_id": actor_id,
            "created_at": created_at,
            "derivation": derivation,
            "memory_id": memory_id,
            "origin": origin,
            "source_ids": list(source_ids),
            "subject_id": subject_id,
        },
        sort_keys=True,
        separators=(",", ":"),
        ensure_ascii=False,
    )


def _digest(**fields: object) -> str:
    payload = _canonical_payload(**fields)  # type: ignore[arg-type]
    return hashlib.sha256(payload.encode("utf-8")).hexdigest()


def _require_text(name: str, value: str) -> None:
    if not isinstance(value, str) or not value:
        raise ValueError(f"provenance requires a non-empty {name}")


def create_provenance(
    *,
    memory_id: str,
    subject_id: str,
    origin: str,
    source_ids: tuple[str, ...],
    actor_id: str,
    created_at: str,
    derivation: str,
) -> Provenance:
    for name, value in (
        ("memory_id", memory_id),
        ("subject_id", subject_id),
        ("origin", origin),
        ("actor_id", actor_id),
        ("created_at", created_at),
    ):
        _require_text(name, value)

    if derivation not in ALLOWED_DERIVATIONS:
        raise ValueError(f"unsupported provenance derivation: {derivation}")
    if not isinstance(source_ids, tuple) or not source_ids:
        raise ValueError("provenance requires at least one attributable source")
    for source_id in source_ids:
        _require_text("source id", source_id)

    provenance_hash = _digest(
        memory_id=memory_id,
        subject_id=subject_id,
        origin=origin,
        source_ids=source_ids,
        actor_id=actor_id,
        created_at=created_at,
        derivation=derivation,
    )
    return Provenance(
        memory_id=memory_id,
        subject_id=subject_id,
        origin=origin,
        source_ids=source_ids,
        actor_id=actor_id,
        created_at=created_at,
        derivation=derivation,
        provenance_hash=provenance_hash,
    )


def verify_provenance(provenance: Provenance) -> bool:
    try:
        expected = _digest(
            memory_id=provenance.memory_id,
            subject_id=provenance.subject_id,
            origin=provenance.origin,
            source_ids=provenance.source_ids,
            actor_id=provenance.actor_id,
            created_at=provenance.created_at,
            derivation=provenance.derivation,
        )
    except (AttributeError, TypeError, ValueError):
        return False
    return hmac.compare_digest(provenance.provenance_hash, expected)


def disclose_provenance(provenance: Provenance) -> dict[str, object]:
    if not verify_provenance(provenance):
        raise ValueError("cannot disclose provenance that fails integrity verification")

    disclosure = asdict(provenance)
    disclosure["source_ids"] = list(provenance.source_ids)
    return disclosure

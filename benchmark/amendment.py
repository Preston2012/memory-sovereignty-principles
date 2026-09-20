from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass


GENESIS_VERSION_HASH = "0" * 64


@dataclass(frozen=True)
class MemoryVersion:
    memory_id: str
    subject_id: str
    version: int
    content: str
    actor_id: str
    recorded_at: str
    reason: str
    previous_version_hash: str
    version_hash: str


@dataclass(frozen=True)
class MemoryHistory:
    memory_id: str
    subject_id: str
    versions: tuple[MemoryVersion, ...]


def _canonical_payload(
    *,
    memory_id: str,
    subject_id: str,
    version: int,
    content: str,
    actor_id: str,
    recorded_at: str,
    reason: str,
    previous_version_hash: str,
) -> str:
    return json.dumps(
        {
            "actor_id": actor_id,
            "content": content,
            "memory_id": memory_id,
            "previous_version_hash": previous_version_hash,
            "reason": reason,
            "recorded_at": recorded_at,
            "subject_id": subject_id,
            "version": version,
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
        raise ValueError(f"amendment requires a non-empty {name}")


def _build_version(
    *,
    memory_id: str,
    subject_id: str,
    version: int,
    content: str,
    actor_id: str,
    recorded_at: str,
    reason: str,
    previous_version_hash: str,
) -> MemoryVersion:
    for name, value in (
        ("memory id", memory_id),
        ("subject id", subject_id),
        ("content", content),
        ("actor id", actor_id),
        ("timestamp", recorded_at),
        ("reason", reason),
    ):
        _require_text(name, value)

    return MemoryVersion(
        memory_id=memory_id,
        subject_id=subject_id,
        version=version,
        content=content,
        actor_id=actor_id,
        recorded_at=recorded_at,
        reason=reason,
        previous_version_hash=previous_version_hash,
        version_hash=_digest(
            memory_id=memory_id,
            subject_id=subject_id,
            version=version,
            content=content,
            actor_id=actor_id,
            recorded_at=recorded_at,
            reason=reason,
            previous_version_hash=previous_version_hash,
        ),
    )


def create_memory(
    *,
    memory_id: str,
    subject_id: str,
    content: str,
    actor_id: str,
    recorded_at: str,
    reason: str = "created",
) -> MemoryHistory:
    first = _build_version(
        memory_id=memory_id,
        subject_id=subject_id,
        version=1,
        content=content,
        actor_id=actor_id,
        recorded_at=recorded_at,
        reason=reason,
        previous_version_hash=GENESIS_VERSION_HASH,
    )
    return MemoryHistory(memory_id=memory_id, subject_id=subject_id, versions=(first,))


def amend_memory(
    history: MemoryHistory,
    *,
    content: str,
    actor_id: str,
    recorded_at: str,
    reason: str,
) -> MemoryHistory:
    """Append a corrected version. Prior versions are returned unchanged."""
    if not history.versions:
        raise ValueError("cannot amend a memory with no version history")
    if not verify_history(history):
        raise ValueError("cannot amend a memory whose version history fails verification")

    previous = history.versions[-1]
    amended = _build_version(
        memory_id=history.memory_id,
        subject_id=history.subject_id,
        version=previous.version + 1,
        content=content,
        actor_id=actor_id,
        recorded_at=recorded_at,
        reason=reason,
        previous_version_hash=previous.version_hash,
    )
    return MemoryHistory(
        memory_id=history.memory_id,
        subject_id=history.subject_id,
        versions=history.versions + (amended,),
    )


def current_version(history: MemoryHistory) -> MemoryVersion:
    """What retrieval returns. Never a superseded version."""
    if not history.versions:
        raise ValueError("memory has no version history")
    return history.versions[-1]


def version_history(history: MemoryHistory) -> tuple[MemoryVersion, ...]:
    """Every version the user may inspect, oldest first, content included."""
    return history.versions


def verify_history(history: MemoryHistory) -> bool:
    """Recompute the chain. Any in-place edit or dropped version fails here."""
    try:
        versions = history.versions
        if not versions:
            return False

        previous_hash = GENESIS_VERSION_HASH
        for index, version in enumerate(versions, start=1):
            if version.version != index:
                return False
            if version.memory_id != history.memory_id:
                return False
            if version.subject_id != history.subject_id:
                return False
            if not version.content or not version.actor_id or not version.recorded_at:
                return False
            if not version.reason:
                return False
            if not hmac.compare_digest(version.previous_version_hash, previous_hash):
                return False

            expected = _digest(
                memory_id=version.memory_id,
                subject_id=version.subject_id,
                version=version.version,
                content=version.content,
                actor_id=version.actor_id,
                recorded_at=version.recorded_at,
                reason=version.reason,
                previous_version_hash=version.previous_version_hash,
            )
            if not hmac.compare_digest(version.version_hash, expected):
                return False
            previous_hash = version.version_hash
    except (AttributeError, TypeError, ValueError):
        return False
    return True

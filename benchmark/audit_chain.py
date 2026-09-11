from __future__ import annotations

import hashlib
import hmac
import json
from dataclasses import dataclass


GENESIS_HASH = "0" * 64
REQUIRED_ACTIONS = ("read", "write", "delete", "amendment")


def _digest(value: str) -> str:
    return hashlib.sha256(value.encode("utf-8")).hexdigest()


def _compute_entry_hash(
    sequence: int,
    user_id: str,
    action: str,
    resource_id: str,
    detail_digest: str,
    previous_hash: str,
) -> str:
    canonical = json.dumps(
        {
            "action": action,
            "detail_digest": detail_digest,
            "previous_hash": previous_hash,
            "resource_id": resource_id,
            "sequence": sequence,
            "user_id": user_id,
        },
        sort_keys=True,
        separators=(",", ":"),
    )
    return _digest(canonical)


@dataclass(frozen=True)
class AuditEntry:
    sequence: int
    user_id: str
    action: str
    resource_id: str
    detail_digest: str
    previous_hash: str
    entry_hash: str


class AuditChain:
    def __init__(self) -> None:
        self._entries: list[AuditEntry] = []

    @property
    def entries(self) -> tuple[AuditEntry, ...]:
        return tuple(self._entries)

    @property
    def head_hash(self) -> str:
        if not self._entries:
            return GENESIS_HASH
        return self._entries[-1].entry_hash

    def append(self, user_id: str, action: str, resource_id: str, detail: str) -> AuditEntry:
        if action not in REQUIRED_ACTIONS:
            raise ValueError(f"unsupported audit action: {action}")

        sequence = len(self._entries) + 1
        previous_hash = self.head_hash
        detail_digest = _digest(detail)
        entry_hash = _compute_entry_hash(
            sequence,
            user_id,
            action,
            resource_id,
            detail_digest,
            previous_hash,
        )
        entry = AuditEntry(
            sequence=sequence,
            user_id=user_id,
            action=action,
            resource_id=resource_id,
            detail_digest=detail_digest,
            previous_hash=previous_hash,
            entry_hash=entry_hash,
        )
        self._entries.append(entry)
        return entry


def verify_entries(
    entries: tuple[AuditEntry, ...],
    *,
    expected_head: str | None = None,
) -> bool:
    previous_hash = GENESIS_HASH
    for sequence, entry in enumerate(entries, start=1):
        if entry.sequence != sequence:
            return False
        if not hmac.compare_digest(entry.previous_hash, previous_hash):
            return False

        expected_entry_hash = _compute_entry_hash(
            entry.sequence,
            entry.user_id,
            entry.action,
            entry.resource_id,
            entry.detail_digest,
            entry.previous_hash,
        )
        if not hmac.compare_digest(entry.entry_hash, expected_entry_hash):
            return False
        previous_hash = entry.entry_hash

    if expected_head is not None and not hmac.compare_digest(previous_hash, expected_head):
        return False
    return True

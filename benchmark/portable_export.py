from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any


EXPORT_FORMAT = "memory-sovereignty/export+json"
EXPORT_VERSION = 1
REQUIRED_EXPORT_COLLECTIONS = (
    "memories",
    "fact_facets",
    "materializations",
    "hubs",
    "constraints",
    "stone",
    "claims",
)


def _record_subject(record: Mapping[str, Any]) -> str | None:
    value = record.get("user_id", record.get("subject_id"))
    return value if isinstance(value, str) else None


def _validate_collections(
    subject_id: str,
    collections: Mapping[str, Sequence[Mapping[str, Any]]],
) -> None:
    missing = [name for name in REQUIRED_EXPORT_COLLECTIONS if name not in collections]
    if missing:
        raise ValueError(f"portable export missing required collections: {', '.join(missing)}")

    for name, records in collections.items():
        if not isinstance(name, str) or not name:
            raise ValueError("portable export collection names must be non-empty strings")
        if not isinstance(records, (list, tuple)):
            raise ValueError(f"portable export collection {name} must be an array")

        for record in records:
            if not isinstance(record, Mapping):
                raise ValueError(f"portable export collection {name} contains a non-object record")
            record_subject = _record_subject(record)
            if record_subject != subject_id:
                raise ValueError(
                    f"portable export record in {name} does not belong to subject {subject_id}"
                )


def build_portable_export(
    subject_id: str,
    collections: Mapping[str, Sequence[Mapping[str, Any]]],
) -> str:
    if not isinstance(subject_id, str) or not subject_id:
        raise ValueError("portable export requires a non-empty subject id")
    if not isinstance(collections, Mapping):
        raise ValueError("portable export collections must be an object")

    _validate_collections(subject_id, collections)

    envelope = {
        "format": EXPORT_FORMAT,
        "version": EXPORT_VERSION,
        "subject_id": subject_id,
        "collections": {name: list(records) for name, records in collections.items()},
    }
    return json.dumps(envelope, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def validate_portable_export(encoded: str) -> bool:
    try:
        envelope = json.loads(encoded)
        if not isinstance(envelope, dict):
            return False
        if envelope.get("format") != EXPORT_FORMAT:
            return False
        if envelope.get("version") != EXPORT_VERSION:
            return False

        subject_id = envelope.get("subject_id")
        collections = envelope.get("collections")
        if not isinstance(subject_id, str) or not subject_id:
            return False
        if not isinstance(collections, dict):
            return False

        _validate_collections(subject_id, collections)
    except (TypeError, ValueError, json.JSONDecodeError):
        return False
    return True

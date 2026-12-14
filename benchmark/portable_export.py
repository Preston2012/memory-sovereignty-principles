from __future__ import annotations

import json
from collections.abc import Mapping, Sequence
from typing import Any

from benchmark.capability import CLASSES, Catalog, check_catalog


EXPORT_FORMAT = "memory-sovereignty/export+json"
# Version 2 (spec v1.0): the envelope carries the provider's catalog, and
# completeness is judged by capability class rather than by collection name.
EXPORT_VERSION = 2

# Classes that hold unique memory state and must therefore be exported. Search
# and temporal indexes may be regenerated from these and are not required, but a
# provider may export them, declared under their own class.
EXPORT_CLASSES: tuple[str, ...] = ("memory", "raw_event", "derived", "materialized")
ALWAYS_HELD: tuple[str, ...] = ("memory",)


def _record_subject(record: Mapping[str, Any]) -> str | None:
    """The record's owner. A record naming two different owners has none."""
    owners = {record[key] for key in ("user_id", "subject_id") if key in record}
    if len(owners) != 1:
        return None
    value = owners.pop()
    return value if isinstance(value, str) else None


def _validate_collections(
    subject_id: str,
    collections: Mapping[str, Sequence[Mapping[str, Any]]],
    catalog: Catalog,
) -> None:
    check_catalog(catalog, EXPORT_CLASSES, ALWAYS_HELD)

    undeclared = sorted(name for name in collections if name not in catalog.names)
    if undeclared:
        raise ValueError(f"portable export carries collections its catalog does not declare: {', '.join(undeclared)}")

    missing = sorted(
        name for name, cls in catalog.names.items() if cls in EXPORT_CLASSES and name not in collections
    )
    if missing:
        raise ValueError(f"portable export missing declared collections: {', '.join(missing)}")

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
    catalog: Catalog,
) -> str:
    if not isinstance(subject_id, str) or not subject_id:
        raise ValueError("portable export requires a non-empty subject id")
    if not isinstance(collections, Mapping):
        raise ValueError("portable export collections must be an object")

    _validate_collections(subject_id, collections, catalog)

    envelope = {
        "format": EXPORT_FORMAT,
        "version": EXPORT_VERSION,
        "subject_id": subject_id,
        "catalog": catalog.to_json(),
        "classes": {cls: CLASSES[cls] for cls in sorted(catalog.classes_held())},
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

        catalog = Catalog.from_json(envelope.get("catalog"))
        _validate_collections(subject_id, collections, catalog)
        if envelope.get("classes") != {cls: CLASSES[cls] for cls in sorted(catalog.classes_held())}:
            return False
    except (TypeError, ValueError, json.JSONDecodeError):
        return False
    return True

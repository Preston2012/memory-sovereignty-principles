import json
import unittest

from benchmark.capability import Catalog
from benchmark.portable_export import (
    EXPORT_FORMAT,
    EXPORT_VERSION,
    build_portable_export,
    validate_portable_export,
)


REFERENCE_SHAPED = Catalog(
    {
        "memories": "memory",
        "fact_facets": "derived",
        "constraints": "derived",
        "claims": "derived",
        "materializations": "materialized",
        "hubs": "materialized",
        "stone": "raw_event",
    }
)
OTHER_ARCHITECTURE = Catalog(
    {"memory_items": "memory", "history_log": "raw_event", "entity_graph": "derived"},
    not_held=frozenset({"materialized"}),
)


def _collections(catalog: Catalog) -> dict[str, list[dict[str, object]]]:
    return {
        name: [{"id": f"alice-{name}", "user_id": "alice", "payload": {"source": name}}]
        for name in catalog.names
    }


class PortableExportTests(unittest.TestCase):
    def test_full_export_is_versioned_json_and_covers_every_declared_collection(self) -> None:
        for catalog in (REFERENCE_SHAPED, OTHER_ARCHITECTURE):
            with self.subTest(collections=sorted(catalog.names)):
                encoded = build_portable_export("alice", _collections(catalog), catalog)
                decoded = json.loads(encoded)

                self.assertEqual(EXPORT_FORMAT, decoded["format"])
                self.assertEqual(EXPORT_VERSION, decoded["version"])
                self.assertEqual("alice", decoded["subject_id"])
                self.assertEqual(catalog.to_json(), decoded["catalog"])
                self.assertEqual(set(catalog.names), set(decoded["collections"]))
                self.assertEqual(sorted(catalog.classes_held()), sorted(decoded["classes"]))
                self.assertTrue(validate_portable_export(encoded))
                for name in catalog.names:
                    self.assertEqual(f"alice-{name}", decoded["collections"][name][0]["id"])

    def test_a_different_architecture_exports_under_its_own_names(self) -> None:
        # Steel-man section 2: the v0 oracle refused this export for lacking the
        # reference implementation's collection names.
        self.assertFalse(set(OTHER_ARCHITECTURE.names) & set(REFERENCE_SHAPED.names))
        encoded = build_portable_export("alice", _collections(OTHER_ARCHITECTURE), OTHER_ARCHITECTURE)

        self.assertTrue(validate_portable_export(encoded))

    def test_missing_declared_collection_is_rejected_instead_of_silently_exported(self) -> None:
        partial = _collections(REFERENCE_SHAPED)
        partial.pop("stone")

        with self.assertRaisesRegex(ValueError, "stone"):
            build_portable_export("alice", partial, REFERENCE_SHAPED)

    def test_an_empty_collection_is_exported_rather_than_dropped(self) -> None:
        collections = _collections(OTHER_ARCHITECTURE)
        collections["entity_graph"] = []

        decoded = json.loads(build_portable_export("alice", collections, OTHER_ARCHITECTURE))

        self.assertEqual([], decoded["collections"]["entity_graph"])

    def test_the_catalog_must_account_for_every_exported_class(self) -> None:
        silent = Catalog({"memory_items": "memory", "entity_graph": "derived"}, frozenset({"materialized"}))
        with self.assertRaisesRegex(ValueError, "raw_event"):
            build_portable_export("alice", _collections(silent), silent)

    def test_one_catalog_serves_export_and_hard_delete(self) -> None:
        # Codex review on PR 9: SPEC.md section 6 has MSP-02 and MSP-03 share one
        # catalog, so a class MSP-03 needs disclaimed must not break the export.
        from benchmark.hard_delete import HardDeleteStore

        shared = Catalog(
            {"memory_items": "memory", "vector_index": "search_index"},
            frozenset({"raw_event", "derived", "materialized", "temporal_index"}),
        )
        HardDeleteStore((), shared)
        collections = {"memory_items": [{"id": "alice-1", "user_id": "alice"}]}

        self.assertTrue(validate_portable_export(build_portable_export("alice", collections, shared)))

    def test_an_undeclared_collection_is_rejected(self) -> None:
        extended = _collections(OTHER_ARCHITECTURE)
        extended["side_store"] = [{"id": "alice-side", "user_id": "alice"}]

        with self.assertRaisesRegex(ValueError, "side_store"):
            build_portable_export("alice", extended, OTHER_ARCHITECTURE)

    def test_provider_extension_collections_are_preserved_when_declared(self) -> None:
        catalog = Catalog({**OTHER_ARCHITECTURE.names, "provider_extension": "derived"}, OTHER_ARCHITECTURE.not_held)
        extended = _collections(catalog)

        decoded = json.loads(build_portable_export("alice", extended, catalog))

        self.assertEqual(extended["provider_extension"], decoded["collections"]["provider_extension"])
        self.assertTrue(validate_portable_export(json.dumps(decoded)))

    def test_tampered_class_descriptions_fail_validation(self) -> None:
        decoded = json.loads(build_portable_export("alice", _collections(OTHER_ARCHITECTURE), OTHER_ARCHITECTURE))
        decoded["classes"]["memory"] = "nothing personal here"

        self.assertFalse(validate_portable_export(json.dumps(decoded)))

    def test_a_tampered_catalog_fails_validation(self) -> None:
        decoded = json.loads(build_portable_export("alice", _collections(OTHER_ARCHITECTURE), OTHER_ARCHITECTURE))
        decoded["catalog"]["names"].pop("history_log")

        self.assertFalse(validate_portable_export(json.dumps(decoded)))

    def test_a_record_naming_two_owners_is_rejected(self) -> None:
        mixed = _collections(REFERENCE_SHAPED)
        mixed["memories"] = [{"id": "m", "user_id": "alice", "subject_id": "bob"}]

        with self.assertRaisesRegex(ValueError, "subject"):
            build_portable_export("alice", mixed, REFERENCE_SHAPED)

    def test_export_rejects_records_owned_by_another_subject(self) -> None:
        mixed = _collections(REFERENCE_SHAPED)
        mixed["memories"] = [{"id": "bob-memory", "user_id": "bob", "payload": {"text": "not alice"}}]

        with self.assertRaisesRegex(ValueError, "subject"):
            build_portable_export("alice", mixed, REFERENCE_SHAPED)


if __name__ == "__main__":
    unittest.main()

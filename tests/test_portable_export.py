import json
import unittest

from benchmark.portable_export import (
    EXPORT_FORMAT,
    EXPORT_VERSION,
    REQUIRED_EXPORT_COLLECTIONS,
    build_portable_export,
    validate_portable_export,
)


class PortableExportTests(unittest.TestCase):
    def setUp(self) -> None:
        self.collections = {
            name: [
                {
                    "id": f"alice-{name}",
                    "user_id": "alice",
                    "payload": {"source": name},
                }
            ]
            for name in REQUIRED_EXPORT_COLLECTIONS
        }

    def test_full_export_is_versioned_json_and_covers_every_required_collection(self) -> None:
        encoded = build_portable_export("alice", self.collections)
        decoded = json.loads(encoded)

        self.assertEqual(EXPORT_FORMAT, decoded["format"])
        self.assertEqual(EXPORT_VERSION, decoded["version"])
        self.assertEqual("alice", decoded["subject_id"])
        self.assertEqual(set(REQUIRED_EXPORT_COLLECTIONS), set(decoded["collections"]))
        self.assertTrue(validate_portable_export(encoded))

        for collection in REQUIRED_EXPORT_COLLECTIONS:
            self.assertEqual(
                f"alice-{collection}",
                decoded["collections"][collection][0]["id"],
            )

    def test_missing_required_collection_is_rejected_instead_of_silently_exported(self) -> None:
        partial = dict(self.collections)
        partial.pop("stone")

        with self.assertRaisesRegex(ValueError, "stone"):
            build_portable_export("alice", partial)

    def test_provider_extension_collections_are_preserved(self) -> None:
        extended = dict(self.collections)
        extended["provider_extension"] = [
            {"id": "alice-provider-1", "user_id": "alice", "payload": {"x": 1}}
        ]

        decoded = json.loads(build_portable_export("alice", extended))

        self.assertEqual(
            extended["provider_extension"],
            decoded["collections"]["provider_extension"],
        )
        self.assertTrue(validate_portable_export(json.dumps(decoded)))

    def test_export_rejects_records_owned_by_another_subject(self) -> None:
        mixed = dict(self.collections)
        mixed["memories"] = [
            {"id": "bob-memory", "user_id": "bob", "payload": {"text": "not alice"}}
        ]

        with self.assertRaisesRegex(ValueError, "subject"):
            build_portable_export("alice", mixed)


if __name__ == "__main__":
    unittest.main()

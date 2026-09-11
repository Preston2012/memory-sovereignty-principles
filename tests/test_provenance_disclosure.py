import unittest
from dataclasses import replace

from benchmark.provenance import (
    create_provenance,
    disclose_provenance,
    verify_provenance,
)


class ProvenanceDisclosureTests(unittest.TestCase):
    def test_direct_memory_discloses_attributable_origin(self) -> None:
        provenance = create_provenance(
            memory_id="memory-1",
            subject_id="alice",
            origin="user-authored",
            source_ids=("conversation-42",),
            actor_id="alice",
            created_at="2026-09-11T13:00:00Z",
            derivation="direct",
        )

        disclosure = disclose_provenance(provenance)

        self.assertEqual("memory-1", disclosure["memory_id"])
        self.assertEqual("alice", disclosure["subject_id"])
        self.assertEqual("user-authored", disclosure["origin"])
        self.assertEqual(["conversation-42"], disclosure["source_ids"])
        self.assertEqual("alice", disclosure["actor_id"])
        self.assertEqual("direct", disclosure["derivation"])
        self.assertTrue(verify_provenance(provenance))

    def test_origin_reassignment_breaks_provenance_verification(self) -> None:
        provenance = create_provenance(
            memory_id="memory-1",
            subject_id="alice",
            origin="user-authored",
            source_ids=("conversation-42",),
            actor_id="alice",
            created_at="2026-09-11T13:00:00Z",
            derivation="direct",
        )

        tampered = replace(provenance, origin="system-generated")

        self.assertFalse(verify_provenance(tampered))

    def test_memory_or_subject_reassignment_breaks_provenance_verification(self) -> None:
        provenance = create_provenance(
            memory_id="memory-1",
            subject_id="alice",
            origin="imported",
            source_ids=("import-row-7",),
            actor_id="importer-1",
            created_at="2026-09-11T13:00:00Z",
            derivation="direct",
        )

        self.assertFalse(verify_provenance(replace(provenance, memory_id="memory-2")))
        self.assertFalse(verify_provenance(replace(provenance, subject_id="bob")))

    def test_derived_memory_requires_at_least_one_attributable_source(self) -> None:
        with self.assertRaisesRegex(ValueError, "source"):
            create_provenance(
                memory_id="memory-derived",
                subject_id="alice",
                origin="model-derived",
                source_ids=(),
                actor_id="model-worker",
                created_at="2026-09-11T13:00:00Z",
                derivation="derived",
            )

    def test_source_chain_is_bound_into_the_provenance_hash(self) -> None:
        provenance = create_provenance(
            memory_id="memory-derived",
            subject_id="alice",
            origin="model-derived",
            source_ids=("memory-1", "memory-2"),
            actor_id="model-worker",
            created_at="2026-09-11T13:00:00Z",
            derivation="derived",
        )

        tampered = replace(provenance, source_ids=("memory-1", "memory-3"))

        self.assertFalse(verify_provenance(tampered))


if __name__ == "__main__":
    unittest.main()

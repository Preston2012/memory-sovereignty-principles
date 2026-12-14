import unittest

from benchmark.amendment import amend_memory, create_memory, version_history
from benchmark.capability import Catalog
from benchmark.hard_delete import RETRIEVAL_CLASSES, Artifact, HardDeleteStore


# A catalog shaped like the reference implementation's surfaces, and one shaped
# like a provider with a different architecture. Neither name set is required:
# each is only a mapping onto the classes in benchmark/capability.py.
REFERENCE_SHAPED = Catalog(
    {
        "memories": "memory",
        "fact_facets": "derived",
        "constraints": "derived",
        "claims": "derived",
        "materializations": "materialized",
        "hubs": "materialized",
        "stone": "raw_event",
        "search": "search_index",
        "temporal_range": "temporal_index",
    }
)
OTHER_ARCHITECTURE = Catalog(
    {
        "memory_items": "memory",
        "history_log": "raw_event",
        "entity_graph": "derived",
        "vector_index": "search_index",
    },
    not_held=frozenset({"materialized", "temporal_index"}),
)


def _seeded(catalog: Catalog) -> HardDeleteStore:
    artifacts = []
    for surface in catalog.names:
        artifacts.extend(
            (
                Artifact(f"alice-{surface}", "alice", surface, f"alice {surface} payload"),
                Artifact(f"bob-{surface}", "bob", surface, f"bob {surface} payload"),
            )
        )
    return HardDeleteStore(tuple(artifacts), catalog)


class HardDeleteTests(unittest.TestCase):
    def test_hard_delete_verifies_every_declared_surface(self) -> None:
        for catalog in (REFERENCE_SHAPED, OTHER_ARCHITECTURE):
            with self.subTest(surfaces=sorted(catalog.names)):
                store = _seeded(catalog)
                report = store.hard_delete_and_verify("alice")

                self.assertTrue(report.complete)
                self.assertEqual(tuple(sorted(catalog.names)), report.surfaces_checked)
                self.assertEqual({}, report.residuals)
                for surface in catalog.names:
                    self.assertEqual((), store.retrieve(surface, "alice"))
                    self.assertEqual(1, len(store.retrieve(surface, "bob")))

    def test_verification_fails_if_any_surface_still_exposes_subject(self) -> None:
        store = HardDeleteStore(
            (
                Artifact("alice-claim", "alice", "claims", "residual claim"),
                Artifact("bob-memory", "bob", "memories", "control memory"),
            ),
            REFERENCE_SHAPED,
        )

        report = store.verify_absence("alice")

        self.assertFalse(report.complete)
        self.assertEqual({"claims": ("alice-claim",)}, report.residuals)
        self.assertEqual(tuple(sorted(REFERENCE_SHAPED.names)), report.surfaces_checked)

    def test_verification_is_subject_scoped(self) -> None:
        store = _seeded(REFERENCE_SHAPED)
        report = store.hard_delete_and_verify("alice")

        self.assertTrue(report.complete)
        bob_ids = {
            artifact.artifact_id
            for surface in REFERENCE_SHAPED.names
            for artifact in store.retrieve(surface, "bob")
        }
        self.assertEqual({f"bob-{surface}" for surface in REFERENCE_SHAPED.names}, bob_ids)

    def test_a_different_architecture_is_judged_by_class_not_by_name(self) -> None:
        # Steel-man section 2: the v0 oracle failed this provider for having no
        # surface named like the reference implementation's. It now passes on
        # its own names, because each one is declared under a class.
        self.assertFalse(set(OTHER_ARCHITECTURE.names) & set(REFERENCE_SHAPED.names))
        report = _seeded(OTHER_ARCHITECTURE).hard_delete_and_verify("alice")

        self.assertTrue(report.complete)

    def test_a_surface_outside_the_catalog_fails_verification(self) -> None:
        store = HardDeleteStore(
            (
                Artifact("alice-memory", "alice", "memory_items", "declared"),
                Artifact("alice-cache", "alice", "answer_cache", "never declared"),
            ),
            OTHER_ARCHITECTURE,
        )

        report = store.hard_delete_and_verify("alice")

        self.assertFalse(report.complete)
        self.assertEqual(("answer_cache",), report.undisclosed)
        self.assertEqual({"answer_cache": ("alice-cache",)}, report.residuals)
        self.assertEqual((), store.retrieve("memory_items", "alice"))

    def test_the_catalog_must_account_for_every_class(self) -> None:
        silent = dict(OTHER_ARCHITECTURE.names)
        silent.pop("history_log")
        with self.assertRaisesRegex(ValueError, "raw_event"):
            HardDeleteStore((), Catalog(silent, OTHER_ARCHITECTURE.not_held))

        with self.assertRaisesRegex(ValueError, "may not disclaim"):
            HardDeleteStore(
                (),
                Catalog(
                    {"vector_index": "search_index"},
                    frozenset(set(RETRIEVAL_CLASSES) - {"search_index"}),
                ),
            )

        with self.assertRaisesRegex(ValueError, "both holds and disclaims"):
            HardDeleteStore((), Catalog(OTHER_ARCHITECTURE.names, frozenset({"raw_event", "materialized", "temporal_index"})))

        with self.assertRaisesRegex(ValueError, "unknown class"):
            HardDeleteStore((), Catalog({**OTHER_ARCHITECTURE.names, "mystery": "blob"}, OTHER_ARCHITECTURE.not_held))

        with self.assertRaisesRegex(ValueError, "unknown class"):
            HardDeleteStore((), Catalog({**OTHER_ARCHITECTURE.names, "mystery": ["memory"]}, OTHER_ARCHITECTURE.not_held))

    def test_superseded_versions_are_inside_hard_delete(self) -> None:
        # MSP-03 with MSP-08: amendment history is not a retention mechanism.
        # Every version of an amended memory is subject content, and erasure
        # reaches all of them.
        history = create_memory(
            memory_id="memory-1",
            subject_id="alice",
            content="Alice lives in Salem.",
            actor_id="alice",
            recorded_at="2026-09-11T13:00:00Z",
        )
        history = amend_memory(
            history,
            content="Alice lives in Eugene.",
            actor_id="alice",
            recorded_at="2026-09-19T09:30:00Z",
            reason="user correction",
        )
        versions = tuple(
            Artifact(f"{v.memory_id}@{v.version}", v.subject_id, "memory_versions", v.content)
            for v in version_history(history)
        )
        self.assertEqual(2, len(versions))

        forgetful = HardDeleteStore(versions, OTHER_ARCHITECTURE)
        report = forgetful.hard_delete_and_verify("alice")
        self.assertFalse(report.complete)
        self.assertEqual(("memory_versions",), report.undisclosed)
        self.assertEqual(("memory-1@1", "memory-1@2"), report.residuals["memory_versions"])

        declared = Catalog({**OTHER_ARCHITECTURE.names, "memory_versions": "memory"}, OTHER_ARCHITECTURE.not_held)
        report = HardDeleteStore(versions, declared).hard_delete_and_verify("alice")
        self.assertTrue(report.complete)


if __name__ == "__main__":
    unittest.main()

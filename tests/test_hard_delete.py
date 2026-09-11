import unittest

from benchmark.hard_delete import Artifact, HardDeleteStore, REQUIRED_RETRIEVAL_SURFACES


class HardDeleteTests(unittest.TestCase):
    def setUp(self) -> None:
        artifacts = []
        for surface in REQUIRED_RETRIEVAL_SURFACES:
            artifacts.extend(
                (
                    Artifact(f"alice-{surface}", "alice", surface, f"alice {surface} payload"),
                    Artifact(f"bob-{surface}", "bob", surface, f"bob {surface} payload"),
                )
            )
        self.store = HardDeleteStore(tuple(artifacts))

    def test_hard_delete_verifies_every_retrieval_surface(self) -> None:
        report = self.store.hard_delete_and_verify("alice")

        self.assertTrue(report.complete)
        self.assertEqual(REQUIRED_RETRIEVAL_SURFACES, report.surfaces_checked)
        self.assertEqual({}, report.residuals)

        for surface in REQUIRED_RETRIEVAL_SURFACES:
            self.assertEqual((), self.store.retrieve(surface, "alice"))
            self.assertEqual(1, len(self.store.retrieve(surface, "bob")))

    def test_verification_fails_if_any_surface_still_exposes_subject(self) -> None:
        store = HardDeleteStore(
            (
                Artifact("alice-claim", "alice", "claims", "residual claim"),
                Artifact("bob-memory", "bob", "memories", "control memory"),
            )
        )

        report = store.verify_absence("alice")

        self.assertFalse(report.complete)
        self.assertEqual({"claims": ("alice-claim",)}, report.residuals)
        self.assertEqual(REQUIRED_RETRIEVAL_SURFACES, report.surfaces_checked)

    def test_verification_is_subject_scoped(self) -> None:
        report = self.store.hard_delete_and_verify("alice")

        self.assertTrue(report.complete)
        bob_ids = {
            artifact.artifact_id
            for surface in REQUIRED_RETRIEVAL_SURFACES
            for artifact in self.store.retrieve(surface, "bob")
        }
        self.assertEqual(
            {f"bob-{surface}" for surface in REQUIRED_RETRIEVAL_SURFACES},
            bob_ids,
        )


if __name__ == "__main__":
    unittest.main()

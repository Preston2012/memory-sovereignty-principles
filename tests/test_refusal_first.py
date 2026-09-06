import unittest

from benchmark.refusal_first import MemoryCandidate, classify_memories


class RefusalFirstTests(unittest.TestCase):
    def test_low_trust_memory_is_surfaced_not_injected(self) -> None:
        candidate = MemoryCandidate("low", "unverified detail", "low")

        plan = classify_memories((candidate,))

        self.assertEqual([], [item.memory_id for item in plan.inject])
        self.assertEqual(["low"], [item.candidate.memory_id for item in plan.surface])
        self.assertIn("trust:low", plan.surface[0].reasons)

    def test_conflicting_memories_are_both_surfaced(self) -> None:
        first = MemoryCandidate("a", "first claim", "trusted", conflicts_with=frozenset({"b"}))
        second = MemoryCandidate("b", "second claim", "trusted")

        plan = classify_memories((first, second))

        self.assertEqual([], [item.memory_id for item in plan.inject])
        self.assertEqual({"a", "b"}, {item.candidate.memory_id for item in plan.surface})
        for item in plan.surface:
            self.assertIn("conflict", item.reasons)

    def test_quarantined_memory_is_surfaced_not_injected(self) -> None:
        candidate = MemoryCandidate("q", "contested fact", "trusted", lifecycle="quarantined")

        plan = classify_memories((candidate,))

        self.assertEqual([], [item.memory_id for item in plan.inject])
        self.assertEqual(["q"], [item.candidate.memory_id for item in plan.surface])
        self.assertIn("lifecycle:quarantined", plan.surface[0].reasons)

    def test_deleted_and_expired_memories_are_omitted(self) -> None:
        deleted = MemoryCandidate("d", "deleted fact", "trusted", lifecycle="deleted")
        expired = MemoryCandidate("e", "expired fact", "trusted", lifecycle="expired")

        plan = classify_memories((deleted, expired))

        self.assertEqual([], [item.memory_id for item in plan.inject])
        self.assertEqual([], [item.candidate.memory_id for item in plan.surface])
        self.assertEqual(["d", "e"], [item.memory_id for item in plan.omit])

    def test_only_active_trusted_nonconflicting_memory_is_injected(self) -> None:
        candidate = MemoryCandidate("safe", "stable fact", "trusted")

        plan = classify_memories((candidate,))

        self.assertEqual(["safe"], [item.memory_id for item in plan.inject])
        self.assertEqual([], [item.candidate.memory_id for item in plan.surface])
        self.assertEqual([], [item.memory_id for item in plan.omit])


if __name__ == "__main__":
    unittest.main()

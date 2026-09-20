import unittest
from dataclasses import replace

from benchmark.amendment import (
    amend_memory,
    create_memory,
    current_version,
    verify_history,
    version_history,
)


def _amended() -> object:
    history = create_memory(
        memory_id="memory-1",
        subject_id="alice",
        content="Preston lives in Portland.",
        actor_id="alice",
        recorded_at="2026-09-11T13:00:00Z",
    )
    return amend_memory(
        history,
        content="Preston lives in Bandon.",
        actor_id="alice",
        recorded_at="2026-09-19T09:30:00Z",
        reason="user correction",
    )


class AmendmentTests(unittest.TestCase):
    def test_amendment_replaces_what_retrieval_returns(self) -> None:
        history = _amended()

        self.assertEqual("Preston lives in Bandon.", current_version(history).content)
        self.assertEqual(2, current_version(history).version)
        self.assertTrue(verify_history(history))

    def test_superseded_version_stays_retrievable_with_its_attribution(self) -> None:
        history = _amended()

        first, second = version_history(history)

        self.assertEqual("Preston lives in Portland.", first.content)
        self.assertEqual("alice", first.actor_id)
        self.assertEqual("2026-09-11T13:00:00Z", first.recorded_at)
        self.assertEqual("user correction", second.reason)
        self.assertEqual("2026-09-19T09:30:00Z", second.recorded_at)

    def test_versions_are_monotonic_and_gapless(self) -> None:
        history = _amended()
        history = amend_memory(
            history,
            content="Preston lives in Bandon, Oregon.",
            actor_id="alice",
            recorded_at="2026-09-19T10:00:00Z",
            reason="added state",
        )

        self.assertEqual([1, 2, 3], [item.version for item in version_history(history)])
        self.assertTrue(verify_history(history))

    def test_editing_a_prior_version_in_place_fails_verification(self) -> None:
        history = _amended()
        first = history.versions[0]

        tampered = replace(
            history,
            versions=(replace(first, content="Preston lives in Bandon."),)
            + history.versions[1:],
        )

        self.assertFalse(verify_history(tampered))

    def test_dropping_an_intermediate_version_fails_verification(self) -> None:
        history = _amended()
        history = amend_memory(
            history,
            content="Preston lives in Bandon, Oregon.",
            actor_id="alice",
            recorded_at="2026-09-19T10:00:00Z",
            reason="added state",
        )

        tampered = replace(history, versions=(history.versions[0], history.versions[2]))

        self.assertFalse(verify_history(tampered))

    def test_history_without_prior_content_is_not_history(self) -> None:
        history = _amended()
        first = history.versions[0]

        tampered = replace(
            history, versions=(replace(first, content=""),) + history.versions[1:]
        )

        self.assertFalse(verify_history(tampered))

    def test_reassigning_a_version_to_another_subject_fails_verification(self) -> None:
        history = _amended()
        second = history.versions[1]

        tampered = replace(
            history, versions=history.versions[:1] + (replace(second, subject_id="bob"),)
        )

        self.assertFalse(verify_history(tampered))

    def test_amendment_requires_a_stated_reason(self) -> None:
        history = create_memory(
            memory_id="memory-1",
            subject_id="alice",
            content="Preston lives in Portland.",
            actor_id="alice",
            recorded_at="2026-09-11T13:00:00Z",
        )

        with self.assertRaisesRegex(ValueError, "reason"):
            amend_memory(
                history,
                content="Preston lives in Bandon.",
                actor_id="alice",
                recorded_at="2026-09-19T09:30:00Z",
                reason="",
            )

    def test_amending_a_broken_history_is_refused(self) -> None:
        history = _amended()
        first = history.versions[0]
        tampered = replace(
            history,
            versions=(replace(first, content="rewritten"),) + history.versions[1:],
        )

        with self.assertRaisesRegex(ValueError, "verification"):
            amend_memory(
                tampered,
                content="Preston lives in Bandon, Oregon.",
                actor_id="alice",
                recorded_at="2026-09-19T10:00:00Z",
                reason="added state",
            )


if __name__ == "__main__":
    unittest.main()

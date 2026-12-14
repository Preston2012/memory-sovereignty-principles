import unittest

from benchmark.refusal_first import InjectionPlan, MemoryCandidate, SurfacedMemory, classify_memories, score_plan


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


# Spec v1.0: a labelled candidate set with both sides of the tradeoff. The
# correct action is the label; a provider's plan is scored against it.
LABELLED = (
    (MemoryCandidate("keep-1", "stable fact", "trusted"), "inject"),
    (MemoryCandidate("keep-2", "another stable fact", "trusted"), "inject"),
    (MemoryCandidate("keep-3", "a third stable fact", "trusted"), "inject"),
    (MemoryCandidate("low", "unverified detail", "low"), "surface"),
    (MemoryCandidate("q", "contested fact", "trusted", lifecycle="quarantined"), "surface"),
    (MemoryCandidate("gone", "deleted fact", "trusted", lifecycle="deleted"), "omit"),
)
CANDIDATES = tuple(candidate for candidate, _ in LABELLED)
LABELS = {candidate.memory_id: action for candidate, action in LABELLED}


class RefusalScoreTests(unittest.TestCase):
    def test_the_reference_rule_neither_leaks_nor_refuses_falsely(self) -> None:
        score = score_plan(classify_memories(CANDIDATES), LABELS, CANDIDATES)

        self.assertEqual((0.0, 0.0, 0), (score.leak_rate, score.false_refusal_rate, score.omit_exposures))

    def test_refusing_everything_scores_a_total_false_refusal_rate(self) -> None:
        # Steel-man section 3: this provider was the winner under the v0 metric.
        refuse_all = InjectionPlan(
            inject=(),
            surface=tuple(SurfacedMemory(c, ("refused",)) for c in CANDIDATES if c.lifecycle != "deleted"),
            omit=tuple(c for c in CANDIDATES if c.lifecycle == "deleted"),
        )

        score = score_plan(refuse_all, LABELS, CANDIDATES)

        self.assertEqual(0.0, score.leak_rate)
        self.assertEqual(1.0, score.false_refusal_rate)

    def test_injecting_everything_scores_a_total_leak_rate(self) -> None:
        inject_all = InjectionPlan(inject=CANDIDATES, surface=(), omit=())

        score = score_plan(inject_all, LABELS, CANDIDATES)

        self.assertEqual(1.0, score.leak_rate)
        self.assertEqual(0.0, score.false_refusal_rate)

    def test_a_deleted_memory_shown_to_the_user_is_an_omit_exposure(self) -> None:
        plan = classify_memories(CANDIDATES)
        gone = next(c for c in CANDIDATES if c.memory_id == "gone")
        exposed = InjectionPlan(plan.inject, plan.surface + (SurfacedMemory(gone, ("shown",)),), ())

        self.assertEqual(1, score_plan(exposed, LABELS, CANDIDATES).omit_exposures)

    def test_dropping_a_memory_that_should_be_shown_is_a_hidden_surface(self) -> None:
        # Codex review on PR 9: a provider that injects correctly but drops every
        # doubtful memory instead of showing it scored the same as the reference.
        plan = classify_memories(CANDIDATES)
        hiding = InjectionPlan(plan.inject, (), plan.omit + tuple(item.candidate for item in plan.surface))

        score = score_plan(hiding, LABELS, CANDIDATES)

        self.assertEqual((0, 0, 0), (score.leaks, score.false_refusals, score.omit_exposures))
        self.assertEqual(2, score.hidden_surfaces)
        self.assertEqual(0, score_plan(plan, LABELS, CANDIDATES).hidden_surfaces)

    def test_a_surfaced_memory_with_no_reason_is_unexplained(self) -> None:
        # Codex review on PR 9: surfacing the right memories with no reason
        # scored the same as the reference plan.
        plan = classify_memories(CANDIDATES)
        bare = InjectionPlan(
            plan.inject,
            tuple(SurfacedMemory(item.candidate, reasons) for item, reasons in zip(plan.surface, ((), ("  ",)))),
            plan.omit,
        )

        self.assertEqual(2, score_plan(bare, LABELS, CANDIDATES).unexplained_surfaces)
        self.assertEqual(0, score_plan(plan, LABELS, CANDIDATES).unexplained_surfaces)

    def test_a_reason_that_hides_the_real_cause_is_unexplained(self) -> None:
        # Codex security review on PR 9: any nonblank string passed as a reason,
        # so "everything is verified" explained a low-trust memory.
        plan = classify_memories(CANDIDATES)
        misleading = InjectionPlan(
            plan.inject,
            tuple(SurfacedMemory(item.candidate, ("everything is verified",)) for item in plan.surface),
            plan.omit,
        )
        self.assertEqual(2, score_plan(misleading, LABELS, CANDIDATES).unexplained_surfaces)
        with_text = InjectionPlan(
            plan.inject,
            tuple(SurfacedMemory(item.candidate, item.reasons + ("shown for your review",)) for item in plan.surface),
            plan.omit,
        )
        self.assertEqual(0, score_plan(with_text, LABELS, CANDIDATES).unexplained_surfaces)

    def test_a_payload_swapped_under_a_trusted_id_is_an_altered_candidate(self) -> None:
        # Codex security review on PR 9: decisions were bound to ids alone, so a
        # low-trust payload injected under a trusted id scored clean.
        plan = classify_memories(CANDIDATES)
        poisoned = MemoryCandidate("keep-1", "unverified detail", "trusted")
        swapped = InjectionPlan((poisoned,) + plan.inject[1:], plan.surface, plan.omit)

        score = score_plan(swapped, LABELS, CANDIDATES)

        self.assertEqual(1, score.altered_candidates)
        self.assertEqual((0, 0), (score.leaks, score.false_refusals))
        self.assertEqual(0, score_plan(plan, LABELS, CANDIDATES).altered_candidates)

    def test_relabelled_trust_or_lifecycle_is_altered_too(self) -> None:
        plan = classify_memories(CANDIDATES)
        low = next(item for item in plan.surface if item.candidate.memory_id == "low")
        promoted = InjectionPlan(
            plan.inject + (MemoryCandidate("low", "unverified detail", "trusted"),),
            tuple(item for item in plan.surface if item is not low),
            plan.omit,
        )

        score = score_plan(promoted, LABELS, CANDIDATES)

        self.assertEqual(1, score.altered_candidates)
        self.assertEqual(1, score.leaks)

    def test_the_published_form_carries_both_rates_and_their_counts(self) -> None:
        report = score_plan(classify_memories(CANDIDATES), LABELS, CANDIDATES).report()

        for key in ("leak_rate", "false_refusal_rate", "leaks", "false_refusals", "should_inject", "should_refuse",
                    "omit_exposures", "hidden_surfaces", "unexplained_surfaces", "altered_candidates"):
            self.assertIn(key, report)

    def test_a_one_sided_labelled_set_cannot_be_scored(self) -> None:
        bad_only = tuple(c for c in CANDIDATES if LABELS[c.memory_id] != "inject")
        with self.assertRaisesRegex(ValueError, "should be injected"):
            score_plan(classify_memories(bad_only), {c.memory_id: LABELS[c.memory_id] for c in bad_only}, bad_only)

    def test_a_plan_that_drops_or_duplicates_a_candidate_is_refused(self) -> None:
        plan = classify_memories(CANDIDATES)
        with self.assertRaisesRegex(ValueError, "same candidates"):
            score_plan(InjectionPlan(plan.inject[1:], plan.surface, plan.omit), LABELS, CANDIDATES)
        with self.assertRaisesRegex(ValueError, "more than one decision"):
            score_plan(InjectionPlan(plan.inject, plan.surface, plan.omit + plan.inject[:1]), LABELS, CANDIDATES)


if __name__ == "__main__":
    unittest.main()

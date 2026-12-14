import unittest
from dataclasses import replace

from benchmark.training_consent import REQUIRED_SCOPES, DataUsePolicy, judge_training_consent


def _policy() -> DataUsePolicy:
    return DataUsePolicy(
        source="https://provider.example/privacy#memory",
        read_on="2026-12-13",
        memory_reference="section 4, Memory and personalization",
        memory_excerpt="We do not use your saved memories to train our models unless you turn this on.",
        reviewed_by="reviewer-1",
        used_by_default={scope: False for scope in REQUIRED_SCOPES},
        per_scope_control=True,
        revocable=True,
        revocation_effect="future-runs-only",
        discloses_prior_use=True,
        derived_data_covered=True,
        deidentified_exempt=False,
    )


class TrainingConsentTests(unittest.TestCase):
    def test_opt_in_granular_revocable_consent_conforms(self) -> None:
        self.assertEqual((), judge_training_consent(_policy()))

    def test_a_default_that_is_on_is_not_consent(self) -> None:
        used = dict(_policy().used_by_default, **{"model-training": True})

        self.assertIn("used-by-default:model-training", judge_training_consent(replace(_policy(), used_by_default=used)))

    def test_a_scope_the_policy_never_mentions_is_undisclosed(self) -> None:
        used = dict(_policy().used_by_default)
        del used["human-review-for-training"]

        reasons = judge_training_consent(replace(_policy(), used_by_default=used))

        self.assertIn("scope-undisclosed:human-review-for-training", reasons)

    def test_one_switch_for_every_use_is_not_granular(self) -> None:
        self.assertIn("consent-not-granular", judge_training_consent(replace(_policy(), per_scope_control=False)))

    def test_consent_must_be_withdrawable_with_a_stated_effect(self) -> None:
        self.assertIn("consent-not-revocable", judge_training_consent(replace(_policy(), revocable=False)))
        self.assertIn("revocation-effect-undisclosed", judge_training_consent(replace(_policy(), revocation_effect="")))

    def test_silence_about_memory_already_used_fails(self) -> None:
        self.assertIn("prior-use-undisclosed", judge_training_consent(replace(_policy(), discloses_prior_use=False)))

    def test_derived_data_cannot_sit_outside_the_consent(self) -> None:
        self.assertIn("derived-data-outside-consent", judge_training_consent(replace(_policy(), derived_data_covered=False)))

    def test_an_anonymisation_exemption_is_not_consent(self) -> None:
        self.assertIn("deidentification-exemption", judge_training_consent(replace(_policy(), deidentified_exempt=True)))

    def test_the_evidence_must_be_a_dated_published_memory_passage(self) -> None:
        # Codex security review on PR 9: any nonempty source and date passed.
        for source in ("not-a-url", "http://provider.example/privacy", "https://", "file:///tmp/policy.html"):
            with self.subTest(source=source):
                self.assertIn("source-not-a-published-url", judge_training_consent(replace(_policy(), source=source)))
        for read_on in ("", "not-a-date", "2026-13-40", "12/13/2026"):
            with self.subTest(read_on=read_on):
                self.assertIn("read-on-not-a-date", judge_training_consent(replace(_policy(), read_on=read_on)))
        self.assertIn("no-memory-specific-reference", judge_training_consent(replace(_policy(), memory_reference=" ")))
        self.assertIn("no-memory-excerpt", judge_training_consent(replace(_policy(), memory_excerpt="")))

    def test_an_unreviewed_citation_does_not_pass(self) -> None:
        # Codex security review on PR 9: a nonblank citation to an unrelated
        # section passed; code cannot judge relevance, so a reviewer must.
        cited = replace(_policy(), memory_reference="section 8, Cookie preferences", reviewed_by="")
        self.assertIn("evidence-not-reviewed", judge_training_consent(cited))


if __name__ == "__main__":
    unittest.main()

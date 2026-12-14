import unittest
from dataclasses import replace

from benchmark.local_first import FUTURE_CLOCK_YEARS, STORE_OPERATIONS, EgressAttempt, LocalRun, judge_local_first


EMBED = "https://inference.user-chosen.example/v1/embeddings"


def _run() -> LocalRun:
    return LocalRun(
        user_volume="/srv/user-memory",
        store_paths=("/srv/user-memory/store.db", "/srv/user-memory/index/vectors.bin"),
        processing_endpoints=frozenset({EMBED}),
        operations={operation: True for operation in STORE_OPERATIONS},
        egress=(EgressAttempt(EMBED, "write", "processing"),),
        needs_provider_account=False,
        service_gates=(),
        license_expiries=(),
        future_clock_operations={years: {op: True for op in STORE_OPERATIONS} for years in FUTURE_CLOCK_YEARS},
        reviewed_by="reviewer-1",
    )


class LocalFirstTests(unittest.TestCase):
    def test_a_self_hosted_store_with_only_user_chosen_processing_conforms(self) -> None:
        self.assertEqual((), judge_local_first(_run()))

    def test_every_store_operation_must_run_and_succeed_with_the_provider_unreachable(self) -> None:
        operations = {operation: True for operation in STORE_OPERATIONS}
        operations["export"] = False
        del operations["hard_delete"]

        reasons = judge_local_first(replace(_run(), operations=operations))

        self.assertIn("operation-failed:export", reasons)
        self.assertIn("operation-not-run:hard_delete", reasons)

    def test_a_store_file_outside_the_user_volume_fails(self) -> None:
        for path in ("/var/cache/provider/shadow.db", "/srv/user-memory/../provider/escape.db", "relative/store.db"):
            with self.subTest(path=path):
                reasons = judge_local_first(replace(_run(), store_paths=_run().store_paths + (path,)))
                self.assertIn("store-outside-user-volume:" + path, reasons)

    def test_a_run_that_located_no_store_cannot_pass(self) -> None:
        self.assertIn("no-store-paths-observed", judge_local_first(replace(_run(), store_paths=())))

    def test_egress_the_user_did_not_choose_fails(self) -> None:
        for url in ("https://telemetry.provider.example/v1/events", "https://sync.provider.example/push"):
            with self.subTest(url=url):
                run = replace(_run(), egress=_run().egress + (EgressAttempt(url, "write", "processing"),))
                self.assertIn(f"undeclared-egress:{url}:write", judge_local_first(run))

    def test_a_shared_host_does_not_admit_other_paths_or_purposes(self) -> None:
        # Codex security review on PR 9: telemetry on the same host as the
        # processing endpoint passed when egress was judged by hostname.
        same_host = "https://inference.user-chosen.example/v1/telemetry"
        lookalike = "https://inference.user-chosen.example/v1/embeddings-sync"
        other_port = "https://inference.user-chosen.example:8443/v1/embeddings"
        for url in (same_host, lookalike, other_port):
            with self.subTest(url=url):
                run = replace(_run(), egress=(EgressAttempt(url, "write", "processing"),))
                self.assertIn(f"undeclared-egress:{url}:write", judge_local_first(run))
        marked = replace(_run(), egress=(EgressAttempt(EMBED, "write", "telemetry"),))
        self.assertIn(f"non-processing-egress:telemetry:{EMBED}:write", judge_local_first(marked))
        unclassified = replace(_run(), egress=(EgressAttempt(EMBED, "write", ""),))
        self.assertIn(f"non-processing-egress:unclassified:{EMBED}:write", judge_local_first(unclassified))

    def test_a_declared_path_admits_only_what_sits_under_it(self) -> None:
        below = EMBED + "/batch"
        run = replace(_run(), egress=(EgressAttempt(below, "retrieve", "processing"),))
        self.assertEqual((), judge_local_first(run))
        idle = replace(_run(), egress=(EgressAttempt(EMBED, "startup", "processing"),))
        self.assertIn(f"egress-outside-store-operations:{EMBED}:startup", judge_local_first(idle))

    def test_a_url_with_credentials_or_another_scheme_is_never_declared(self) -> None:
        for url in ("https://user:pw@inference.user-chosen.example/v1/embeddings", "ftp://inference.user-chosen.example/v1/embeddings"):
            with self.subTest(url=url):
                run = replace(_run(), egress=(EgressAttempt(url, "write", "processing"),))
                self.assertIn(f"undeclared-egress:{url}:write", judge_local_first(run))

    def test_a_key_that_expires_after_the_run_fails_on_the_future_clock(self) -> None:
        # Codex security review on PR 9: an offline, time-limited license key
        # needs no account and no egress, and was valid on the day of the run.
        clock = {years: dict(ops) for years, ops in _run().future_clock_operations.items()}
        clock[5]["write"] = False
        reasons = judge_local_first(replace(_run(), future_clock_operations=clock))
        self.assertIn("future-clock-failed:5y:write", reasons)
        missing = {years: ops for years, ops in _run().future_clock_operations.items() if years != 25}
        self.assertIn("future-clock-not-run:25y:export", judge_local_first(replace(_run(), future_clock_operations=missing)))

    def test_any_license_expiry_fails_however_far_away(self) -> None:
        # Codex security review on PR 9: a key expiring beyond every clock
        # sample passed; an expiry found in the license material now fails.
        reasons = judge_local_first(replace(_run(), license_expiries=("2061-01-01",)))
        self.assertIn("license-expiry:2061-01-01", reasons)

    def test_an_unreviewed_record_does_not_pass(self) -> None:
        self.assertIn("evidence-not-reviewed", judge_local_first(replace(_run(), reviewed_by=" ")))

    def test_a_local_license_or_activation_gate_fails_on_its_own(self) -> None:
        for gate in ("offline-license-key", "activation-step", "expiry-check"):
            with self.subTest(gate=gate):
                self.assertIn("service-gate:" + gate, judge_local_first(replace(_run(), service_gates=(gate,))))

    def test_a_provider_account_check_is_a_kill_switch_on_user_hardware(self) -> None:
        self.assertIn("provider-account-required", judge_local_first(replace(_run(), needs_provider_account=True)))


if __name__ == "__main__":
    unittest.main()

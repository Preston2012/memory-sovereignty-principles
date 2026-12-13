import unittest
from dataclasses import replace

from benchmark.local_first import STORE_OPERATIONS, EgressAttempt, LocalRun, judge_local_first


def _run() -> LocalRun:
    return LocalRun(
        user_volume="/srv/user-memory",
        store_paths=("/srv/user-memory/store.db", "/srv/user-memory/index/vectors.bin"),
        processing_endpoints=frozenset({"inference.user-chosen.example"}),
        operations={operation: True for operation in STORE_OPERATIONS},
        egress=(EgressAttempt("inference.user-chosen.example", "write"),),
        needs_provider_account=False,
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

    def test_egress_the_user_did_not_choose_fails_whatever_its_purpose(self) -> None:
        for host, operation in (("telemetry.provider.example", "retrieve"), ("sync.provider.example", "write")):
            with self.subTest(host=host):
                run = replace(_run(), egress=_run().egress + (EgressAttempt(host, operation),))
                self.assertIn(f"undeclared-egress:{host}:{operation}", judge_local_first(run))

    def test_a_provider_account_check_is_a_kill_switch_on_user_hardware(self) -> None:
        self.assertIn("provider-account-required", judge_local_first(replace(_run(), needs_provider_account=True)))


if __name__ == "__main__":
    unittest.main()

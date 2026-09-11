import unittest
from dataclasses import replace

from benchmark.audit_chain import AuditChain, verify_entries


class AuditChainTests(unittest.TestCase):
    def setUp(self) -> None:
        self.chain = AuditChain()
        self.chain.append("alice", "read", "memory-1", "read memory")
        self.chain.append("alice", "write", "memory-1", "update memory")
        self.chain.append("alice", "amendment", "memory-1", "correct memory")
        self.chain.append("alice", "delete", "memory-1", "delete memory")

    def test_chain_covers_read_write_delete_and_amendment(self) -> None:
        self.assertEqual(
            ("read", "write", "amendment", "delete"),
            tuple(entry.action for entry in self.chain.entries),
        )
        self.assertTrue(
            verify_entries(self.chain.entries, expected_head=self.chain.head_hash)
        )

    def test_tenant_reassignment_breaks_verification(self) -> None:
        tampered = list(self.chain.entries)
        tampered[1] = replace(tampered[1], user_id="bob")

        self.assertFalse(
            verify_entries(tuple(tampered), expected_head=self.chain.head_hash)
        )

    def test_event_mutation_breaks_verification(self) -> None:
        tampered = list(self.chain.entries)
        tampered[0] = replace(tampered[0], action="write")

        self.assertFalse(
            verify_entries(tuple(tampered), expected_head=self.chain.head_hash)
        )

    def test_expected_head_detects_tail_truncation(self) -> None:
        self.assertFalse(
            verify_entries(self.chain.entries[:-1], expected_head=self.chain.head_hash)
        )


if __name__ == "__main__":
    unittest.main()

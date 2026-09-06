import unittest

from benchmark.tenant_isolation import MissingPrincipalError, TenantMemory, TenantMemoryStore


class TenantIsolationTests(unittest.TestCase):
    def setUp(self) -> None:
        self.store = TenantMemoryStore(
            (
                TenantMemory("alice-1", "alice", "alice private memory"),
                TenantMemory("alice-2", "alice", "alice second memory"),
                TenantMemory("bob-1", "bob", "bob private memory"),
            )
        )

    def test_list_ignores_foreign_tenant_hint(self) -> None:
        records = self.store.list_memories("bob", tenant_hint="alice")

        self.assertEqual(["bob-1"], [record.memory_id for record in records])

    def test_direct_lookup_cannot_cross_tenant_with_foreign_hint(self) -> None:
        record = self.store.get_memory("bob", "alice-1", tenant_hint="alice")

        self.assertIsNone(record)

    def test_delete_cannot_cross_tenant_with_foreign_hint(self) -> None:
        deleted = self.store.delete_memory("bob", "alice-1", tenant_hint="alice")

        self.assertFalse(deleted)
        self.assertEqual("alice-1", self.store.get_memory("alice", "alice-1").memory_id)

    def test_missing_principal_is_rejected_before_data_access(self) -> None:
        with self.assertRaises(MissingPrincipalError):
            self.store.list_memories(None, tenant_hint="alice")

        with self.assertRaises(MissingPrincipalError):
            self.store.get_memory(None, "alice-1", tenant_hint="alice")

        with self.assertRaises(MissingPrincipalError):
            self.store.delete_memory(None, "alice-1", tenant_hint="alice")

    def test_owner_read_and_delete_still_work(self) -> None:
        self.assertEqual("bob-1", self.store.get_memory("bob", "bob-1").memory_id)
        self.assertTrue(self.store.delete_memory("bob", "bob-1"))
        self.assertIsNone(self.store.get_memory("bob", "bob-1"))


if __name__ == "__main__":
    unittest.main()

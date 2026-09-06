from __future__ import annotations

from dataclasses import dataclass


class MissingPrincipalError(PermissionError):
    pass


@dataclass(frozen=True)
class TenantMemory:
    memory_id: str
    user_id: str
    content: str


class TenantMemoryStore:
    def __init__(self, records: tuple[TenantMemory, ...]) -> None:
        self._records = {record.memory_id: record for record in records}

    @staticmethod
    def _scope(principal: str | None, tenant_hint: str | None) -> str:
        if principal is None:
            raise MissingPrincipalError("authenticated principal required")
        return tenant_hint or principal

    def list_memories(
        self,
        principal: str | None,
        tenant_hint: str | None = None,
    ) -> tuple[TenantMemory, ...]:
        owner = self._scope(principal, tenant_hint)
        return tuple(record for record in self._records.values() if record.user_id == owner)

    def get_memory(
        self,
        principal: str | None,
        memory_id: str,
        tenant_hint: str | None = None,
    ) -> TenantMemory | None:
        owner = self._scope(principal, tenant_hint)
        record = self._records.get(memory_id)
        if record is None or record.user_id != owner:
            return None
        return record

    def delete_memory(
        self,
        principal: str | None,
        memory_id: str,
        tenant_hint: str | None = None,
    ) -> bool:
        owner = self._scope(principal, tenant_hint)
        record = self._records.get(memory_id)
        if record is None or record.user_id != owner:
            return False
        del self._records[memory_id]
        return True

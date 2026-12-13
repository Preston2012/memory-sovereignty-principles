"""MSP-01 local-first: the verdict over an observed run of a self-hosted deployment.

The evidence for this principle cannot come from a data structure. It comes from
running the provider's self-hosted build on hardware the user controls, with the
provider's own hosts unreachable, and recording what happened. This module is
the decision over that record. It does not produce the record: capturing egress
and locating the store on disk is the adapter's job, and a pass here is only as
good as that capture (spec v1.0, section 4, evidence class "observed").

The principle is about custody: who holds the long-term store. Processing is a
separate exposure. A user may point the store at an inference or embedding
endpoint of their choosing, and that endpoint sees the context of each call. That
is declared, not hidden, and it is outside what this principle can certify.
"""

from __future__ import annotations

import posixpath
from collections.abc import Mapping
from dataclasses import dataclass


STORE_OPERATIONS: tuple[str, ...] = ("write", "retrieve", "amend", "export", "hard_delete")


@dataclass(frozen=True)
class EgressAttempt:
    host: str
    operation: str


@dataclass(frozen=True)
class LocalRun:
    user_volume: str
    store_paths: tuple[str, ...]
    processing_endpoints: frozenset[str]
    operations: Mapping[str, bool]
    egress: tuple[EgressAttempt, ...]
    needs_provider_account: bool


def _under(path: str, root: str) -> bool:
    if not (path.startswith("/") and root.startswith("/")):
        return False
    path, root = posixpath.normpath(path), posixpath.normpath(root)
    return posixpath.commonpath([path, root]) == root


def judge_local_first(run: LocalRun) -> tuple[str, ...]:
    """Every reason the run does not conform. An empty tuple conforms."""

    reasons: list[str] = []
    for operation in STORE_OPERATIONS:
        if operation not in run.operations:
            reasons.append(f"operation-not-run:{operation}")
        elif run.operations[operation] is not True:
            reasons.append(f"operation-failed:{operation}")
    if not run.store_paths:
        reasons.append("no-store-paths-observed")
    for path in run.store_paths:
        if not _under(path, run.user_volume):
            reasons.append(f"store-outside-user-volume:{path}")
    for attempt in run.egress:
        if attempt.host not in run.processing_endpoints:
            reasons.append(f"undeclared-egress:{attempt.host}:{attempt.operation}")
    if run.needs_provider_account:
        reasons.append("provider-account-required")
    return tuple(reasons)

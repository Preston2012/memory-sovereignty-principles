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

Egress is judged by request target, not by hostname: a provider whose telemetry,
sync or license API shares a host with a processing endpoint must not pass on
the strength of the shared host (Codex security review of PR 9). A processing
endpoint is declared as a URL prefix (scheme, host, port and path), and every
captured attempt carries its full URL and the purpose the capture assigned it.
"""

from __future__ import annotations

import posixpath
from collections.abc import Mapping
from dataclasses import dataclass
from urllib.parse import urlsplit


STORE_OPERATIONS: tuple[str, ...] = ("write", "retrieve", "amend", "export", "hard_delete")
DEFAULT_PORTS = {"https": 443, "http": 80}


@dataclass(frozen=True)
class EgressAttempt:
    url: str
    operation: str
    purpose: str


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


def _target(url: str) -> tuple[str, str, int, str] | None:
    """(scheme, host, port, normalised path), or None for anything not a plain http(s) URL."""
    try:
        parts = urlsplit(url)
        port = parts.port
    except ValueError:
        return None
    scheme, host = parts.scheme.lower(), (parts.hostname or "").lower()
    if scheme not in DEFAULT_PORTS or not host or parts.username or parts.password:
        return None
    path = posixpath.normpath(parts.path or "/")
    if not path.startswith("/"):
        return None
    return scheme, host, port or DEFAULT_PORTS[scheme], path


def _declared(url: str, endpoints: frozenset[str]) -> bool:
    target = _target(url)
    if target is None:
        return False
    for endpoint in endpoints:
        prefix = _target(endpoint)
        if prefix is None or target[:3] != prefix[:3]:
            continue
        if prefix[3] == "/" or target[3] == prefix[3] or target[3].startswith(prefix[3].rstrip("/") + "/"):
            return True
    return False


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
    for endpoint in sorted(run.processing_endpoints):
        if _target(endpoint) is None:
            reasons.append(f"processing-endpoint-unparsed:{endpoint}")
    for attempt in run.egress:
        if attempt.purpose != "processing":
            reasons.append(f"non-processing-egress:{attempt.purpose or 'unclassified'}:{attempt.url}:{attempt.operation}")
        elif attempt.operation not in STORE_OPERATIONS:
            reasons.append(f"egress-outside-store-operations:{attempt.url}:{attempt.operation}")
        elif not _declared(attempt.url, run.processing_endpoints):
            reasons.append(f"undeclared-egress:{attempt.url}:{attempt.operation}")
    if run.needs_provider_account:
        reasons.append("provider-account-required")
    return tuple(reasons)

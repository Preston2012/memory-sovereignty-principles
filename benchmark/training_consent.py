"""MSP-09 no silent retraining: the verdict over a provider's declared data-use policy.

What a provider does with memory after collection happens inside its training
pipeline, which no outside party can observe. The evidence for this principle is
therefore declared: the provider's published terms, settings and data-use
statements, read on a stated date. This module decides whether that declaration
conforms. A pass is a pass on what the provider says, and the scorecard marks it
as declared evidence rather than observed (spec v1.0, section 4). The evidence
itself must be checkable: a published https URL, the ISO date it was read, and a
reference to the passage that speaks about memory (a section, heading or quoted
line) with its excerpt, since a general privacy policy that never mentions
memory states no position on it (Codex security review of PR 9). Code cannot
tell whether an excerpt is on the cited page or is about memory, so a named
reviewer confirms both, and an unreviewed record does not pass.

The checks are the ways a policy can say "opt-in" and still mean "used": a
default that is on, one switch for every use, consent that cannot be withdrawn,
withdrawal with no stated effect, derived data left outside the consent, and an
exemption for data the provider calls anonymised.
"""

from __future__ import annotations

import datetime
from collections.abc import Mapping
from dataclasses import dataclass
from urllib.parse import urlsplit


REQUIRED_SCOPES: tuple[str, ...] = ("model-training", "model-evaluation", "human-review-for-training")
REVOCATION_EFFECTS: tuple[str, ...] = ("future-runs-only", "future-runs-and-removal")


@dataclass(frozen=True)
class DataUsePolicy:
    source: str
    read_on: str
    memory_reference: str
    memory_excerpt: str
    reviewed_by: str
    used_by_default: Mapping[str, bool]
    per_scope_control: bool
    revocable: bool
    revocation_effect: str
    discloses_prior_use: bool
    derived_data_covered: bool
    deidentified_exempt: bool


def judge_training_consent(policy: DataUsePolicy) -> tuple[str, ...]:
    """Every reason the declared policy does not conform. An empty tuple conforms."""

    reasons: list[str] = []
    try:
        url = urlsplit(policy.source)
        source_ok = url.scheme == "https" and bool(url.hostname) and not url.username and not url.password
    except ValueError:
        source_ok = False
    if not source_ok:
        reasons.append("source-not-a-published-url")
    try:
        read_ok = datetime.date.fromisoformat(policy.read_on).isoformat() == policy.read_on
    except (TypeError, ValueError):
        read_ok = False
    if not read_ok:
        reasons.append("read-on-not-a-date")
    if not isinstance(policy.memory_reference, str) or not policy.memory_reference.strip():
        reasons.append("no-memory-specific-reference")
    if not isinstance(policy.memory_excerpt, str) or not policy.memory_excerpt.strip():
        reasons.append("no-memory-excerpt")
    if not isinstance(policy.reviewed_by, str) or not policy.reviewed_by.strip():
        reasons.append("evidence-not-reviewed")
    for scope in REQUIRED_SCOPES:
        if scope not in policy.used_by_default:
            reasons.append(f"scope-undisclosed:{scope}")
        elif policy.used_by_default[scope] is not False:
            reasons.append(f"used-by-default:{scope}")
    if not policy.per_scope_control:
        reasons.append("consent-not-granular")
    if not policy.revocable:
        reasons.append("consent-not-revocable")
    elif policy.revocation_effect not in REVOCATION_EFFECTS:
        reasons.append("revocation-effect-undisclosed")
    if not policy.discloses_prior_use:
        reasons.append("prior-use-undisclosed")
    if not policy.derived_data_covered:
        reasons.append("derived-data-outside-consent")
    if policy.deidentified_exempt:
        reasons.append("deidentification-exemption")
    return tuple(reasons)

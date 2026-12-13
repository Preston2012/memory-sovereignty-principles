"""MSP-09 no silent retraining: the verdict over a provider's declared data-use policy.

What a provider does with memory after collection happens inside its training
pipeline, which no outside party can observe. The evidence for this principle is
therefore declared: the provider's published terms, settings and data-use
statements, read on a stated date. This module decides whether that declaration
conforms. A pass is a pass on what the provider says, and the scorecard marks it
as declared evidence rather than observed (spec v1.0, section 4).

The checks are the ways a policy can say "opt-in" and still mean "used": a
default that is on, one switch for every use, consent that cannot be withdrawn,
withdrawal with no stated effect, derived data left outside the consent, and an
exemption for data the provider calls anonymised.
"""

from __future__ import annotations

from collections.abc import Mapping
from dataclasses import dataclass


REQUIRED_SCOPES: tuple[str, ...] = ("model-training", "model-evaluation", "human-review-for-training")
REVOCATION_EFFECTS: tuple[str, ...] = ("future-runs-only", "future-runs-and-removal")


@dataclass(frozen=True)
class DataUsePolicy:
    source: str
    read_on: str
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
    if not policy.source or not policy.read_on:
        reasons.append("no-dated-source")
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

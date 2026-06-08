"""Which transitions require a human sign-off — declared as data, not code.

A :class:`SignoffPolicy` is just a set of state/transition labels that demand a
verbatim sign-off before they may be recorded. This is the domain-neutral
generalization of "irreversible / high-blast transitions need a human" — you
populate it with *your* sensitive transitions (e.g. ``"deploy_to_prod"``,
``"release_record"``, ``"execute_transfer"``) instead of any hard-coded set.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from typing import Iterable, Optional


@dataclass(frozen=True)
class SignoffPolicy:
    """A frozen set of transition targets that require verbatim sign-off."""

    states_requiring_signoff: frozenset = field(default_factory=frozenset)

    @classmethod
    def of(cls, states: Iterable[str]) -> "SignoffPolicy":
        """Build a policy from any iterable of transition-target labels."""
        return cls(states_requiring_signoff=frozenset(states))

    def requires_signoff(self, transition_target: str) -> bool:
        """Return ``True`` iff a transition to ``transition_target`` needs sign-off."""
        return transition_target in self.states_requiring_signoff


def build_signoff(
    *,
    verbatim_response: str,
    attribution: str,
    maker: str = "system",
    outcome: Optional[str] = None,
    valid_outcomes: Optional[Iterable[str]] = None,
    context: Optional[dict] = None,
) -> dict:
    """Build a sign-off dict for a gated transition.

    Validates that ``verbatim_response`` is non-empty. If ``valid_outcomes`` is
    provided, validates that ``outcome`` is one of them (so callers can enforce
    a domain-specific outcome vocabulary without this module knowing it). Raises
    ``ValueError`` on violation.

    Any ``outcome`` / ``context`` provided is attached under a ``context`` key so
    the gated transition's details travel with the sign-off.
    """
    if not verbatim_response.strip():
        raise ValueError("verbatim_response must be non-empty")
    if valid_outcomes is not None:
        allowed = set(valid_outcomes)
        if outcome not in allowed:
            raise ValueError(f"outcome {outcome!r} not in {sorted(allowed)}")

    entry: dict = {
        "verbatim_response": verbatim_response,
        "attribution": attribution,
        "maker": maker,
        "checker": None,
        "validated_at": None,
    }
    ctx = dict(context) if context else {}
    if outcome is not None:
        ctx["outcome"] = outcome
    if ctx:
        entry["context"] = ctx
    return entry

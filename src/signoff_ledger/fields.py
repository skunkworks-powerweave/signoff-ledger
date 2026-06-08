"""Sign-off + maker-checker fields for append-only audit / decision ledgers.

Every governed entry in an audit or decision log should record *who said what*
and *who validated it*:

* ``verbatim_response`` — the exact words of the human authorizing the action
  (not a paraphrase)
* ``attribution``       — who said it (e.g. ``"Operator"``, ``"reviewer-7"``)
* ``maker``             — the agent or human who produced the entry
* ``checker``           — who validated it (``None`` = awaiting review)
* ``validated_at``      — ISO timestamp of validation (``None`` until validated)

This module is domain-neutral: it knows nothing about *which* transitions
require sign-off (that lives in :mod:`signoff_ledger.policy`) — it only defines
the field set and validates an entry's shape.
"""
from __future__ import annotations

from dataclasses import dataclass
from typing import Callable, List, Optional, Tuple


@dataclass
class SignoffFields:
    """The five fields every governed ledger entry carries."""

    verbatim_response: str            # required
    attribution: str                  # required
    maker: str = "system"
    checker: Optional[str] = None     # None = awaiting review
    validated_at: Optional[str] = None

    def to_dict(self) -> dict:
        return {
            "verbatim_response": self.verbatim_response,
            "attribution": self.attribution,
            "maker": self.maker,
            "checker": self.checker,
            "validated_at": self.validated_at,
        }


REQUIRED_FIELDS = {"verbatim_response", "attribution", "maker"}

#: Default substance floor for verbatim text (non-whitespace characters).
DEFAULT_MIN_CHARS = 50


def _default_quality_check(text: str, *, min_chars: int = DEFAULT_MIN_CHARS) -> bool:
    """Built-in substance predicate: >= ``min_chars`` non-whitespace chars and at
    least one alphanumeric. Rejects empty / whitespace-only / punctuation-only.

    Override by passing your own ``quality_check`` callable to
    :func:`validate_entry`.
    """
    if not isinstance(text, str):
        return False
    non_ws = "".join(text.split())
    return len(non_ws) >= min_chars and any(ch.isalnum() for ch in non_ws)


def validate_entry(
    entry: dict,
    *,
    enforce_quality: bool = False,
    quality_check: Optional[Callable[[str], bool]] = None,
) -> Tuple[bool, List[str]]:
    """Return ``(ok, errors)`` for an audit / decision ledger entry.

    Required: ``verbatim_response`` (non-empty str), ``attribution`` (non-empty
    str), ``maker``. Allowed empty: ``checker``, ``validated_at`` (``None`` ==
    awaiting review).

    When ``enforce_quality=True`` the entry must ALSO pass a substance check on
    its ``verbatim_response`` — by default :func:`_default_quality_check`, or a
    caller-supplied ``quality_check`` callable. The default
    ``enforce_quality=False`` keeps the plain five-field presence contract, so
    callers opt into the stronger check explicitly. The presence check always
    fires first, so an absent/empty verbatim can never pass.
    """
    errors: List[str] = []
    for f in REQUIRED_FIELDS:
        if f not in entry:
            errors.append(f"missing required field: {f}")
        elif f in {"verbatim_response", "attribution"} and not (
            isinstance(entry[f], str) and entry[f].strip()
        ):
            errors.append(f"{f} must be non-empty string")

    if enforce_quality and not errors:
        check = quality_check or _default_quality_check
        if not check(entry.get("verbatim_response", "")):
            errors.append(
                "verbatim_response present but not substantive "
                "(quality check requires a meaningful, non-trivial response)"
            )
    return (len(errors) == 0, errors)

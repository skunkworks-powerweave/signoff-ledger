"""signoff-ledger — maker-checker sign-off fields + append-only ledger + policy.

Public API:

    from signoff_ledger import (
        SignoffFields, validate_entry, REQUIRED_FIELDS,
        append_log_entry, mark_validated,
        SignoffPolicy, build_signoff,
    )

Domain-neutral: which transitions require sign-off is a caller-supplied
``SignoffPolicy``; the outcome vocabulary is caller-supplied to ``build_signoff``.
See ``docs/API.md`` and ``examples/minimal``.
"""
from __future__ import annotations

from .fields import (
    DEFAULT_MIN_CHARS,
    REQUIRED_FIELDS,
    SignoffFields,
    validate_entry,
)
from .ledger import append_log_entry, mark_validated
from .policy import SignoffPolicy, build_signoff

__all__ = [
    "SignoffFields",
    "validate_entry",
    "REQUIRED_FIELDS",
    "DEFAULT_MIN_CHARS",
    "append_log_entry",
    "mark_validated",
    "SignoffPolicy",
    "build_signoff",
]

__version__ = "1.0.0"

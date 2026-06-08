# API reference

```python
from signoff_ledger import (
    SignoffFields, validate_entry, REQUIRED_FIELDS, DEFAULT_MIN_CHARS,
    append_log_entry, mark_validated,
    SignoffPolicy, build_signoff,
)
```

## `SignoffFields`

Dataclass: `verbatim_response: str`, `attribution: str`, `maker: str = "system"`, `checker: str | None = None`, `validated_at: str | None = None`.

| Method | Returns |
|--------|---------|
| `to_dict()` | five-key dict for persistence |

## `validate_entry(entry, *, enforce_quality=False, quality_check=None) -> (bool, list)`

Validates a ledger-entry **dict**.

- Required (non-empty): `verbatim_response`, `attribution`, `maker`.
- `enforce_quality=True`: also require `verbatim_response` to pass a substance check — the built-in `_default_quality_check` (≥ `DEFAULT_MIN_CHARS` = 50 non-whitespace chars + at least one alphanumeric) or a caller-supplied `quality_check(text) -> bool`.
- Presence is checked first, so an absent/empty verbatim never reaches the quality gate.

`REQUIRED_FIELDS == {"verbatim_response", "attribution", "maker"}`.

## `append_log_entry(log_path, payload, signoff) -> dict`

Appends `{**payload, **signoff.to_dict(), "logged_at": <utc-iso>}` to the `entries` list of the JSON file at `log_path` (creating dirs/file as needed; preserving other top-level keys; resetting corrupt JSON to `{"entries": []}`). Returns the full entry.

## `mark_validated(log_path, entry_index, checker) -> bool`

Sets `checker` + `validated_at` on `entries[entry_index]`. Returns `False` if the file is missing/corrupt or the index is out of range.

## `SignoffPolicy`

Frozen dataclass wrapping `states_requiring_signoff: frozenset`.

| Member | Description |
|--------|-------------|
| `SignoffPolicy.of(states)` *(classmethod)* | build from any iterable of transition-target labels |
| `requires_signoff(transition_target) -> bool` | is this transition gated? |

## `build_signoff(*, verbatim_response, attribution, maker="system", outcome=None, valid_outcomes=None, context=None) -> dict`

Builds a sign-off dict. Raises `ValueError` if `verbatim_response` is empty, or if `valid_outcomes` is given and `outcome` is not in it. Attaches `outcome`/`context` under a `context` key. The returned dict is shaped for `validate_entry` and for constructing `SignoffFields`.

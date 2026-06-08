# Architecture

`signoff-ledger` is a three-module, zero-dependency library. The only I/O is the JSON ledger file in `ledger.py`; everything else is pure value objects and validation.

## Module map

| Module | Responsibility |
|--------|----------------|
| `signoff_ledger/fields.py` | `SignoffFields` (the five-field record), `validate_entry()` (presence + optional substance check), `REQUIRED_FIELDS`, and the built-in `_default_quality_check`. No I/O, no domain. |
| `signoff_ledger/ledger.py` | `append_log_entry()` / `mark_validated()` over an append-only JSON file. The only stateful part; designed to be swapped for a DB. |
| `signoff_ledger/policy.py` | `SignoffPolicy` (which transitions need sign-off — caller-supplied) and `build_signoff()` (construct + validate a sign-off, with a caller-supplied outcome vocabulary). |
| `signoff_ledger/__init__.py` | Re-exports the public API and `__version__`. |

## Data flow

```
transition T ──► policy.requires_signoff(T)?
                        │ yes
                        ▼
            build_signoff(verbatim, attribution,
                          outcome, valid_outcomes=YOURS)   ──► dict
                        │
            validate_entry(dict, enforce_quality=True)     ──► (ok, errors)
                        │ ok
                        ▼
   append_log_entry(path, payload, SignoffFields(...))     ──► append-only JSON
                        │
        later: mark_validated(path, i, checker)            ──► checker + validated_at set
```

## Seams (injection points)

| Seam | How to use it |
|------|----------------|
| **Which transitions need sign-off** | `SignoffPolicy.of({...})` — your sensitive transition labels. |
| **Outcome vocabulary** | `build_signoff(..., valid_outcomes={...})` — your allowed outcomes; omit to skip outcome validation. |
| **Substance floor** | `validate_entry(..., quality_check=my_callable)` — override the default ≥50-char check (e.g. reuse `provenance_tags.verbatim_response_quality_check`). |
| **Storage** | Replace `ledger.py` with a DB-backed writer. Keep the `SignoffFields` contract so consumers don't change. |
| Runtime dependencies | **None.** |

## Design invariants

- **Append-only** — `append_log_entry` only ever appends; there is no delete/overwrite path.
- **Presence before substance** — `validate_entry` checks required fields first; an absent/empty verbatim can never pass the quality gate.
- **Domain-neutral** — no transition name or outcome value is hard-coded; both are caller-supplied.

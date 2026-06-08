# Forking this into your product

No domain code to strip — you supply your gated transitions and outcome vocabulary.

## 1. Declare your gated transitions

```python
# your_app/governance.py
from signoff_ledger import SignoffPolicy

POLICY = SignoffPolicy.of({
    "deploy_to_prod",
    "release_record",
    "execute_transfer",
    "promote_model",
})
```

Keep this in one place — it is the auditable list of "what needs a human."

## 2. Gate the action

```python
from signoff_ledger import build_signoff, validate_entry

def perform(transition: str, *, verbatim: str, who: str, outcome: str):
    if POLICY.requires_signoff(transition):
        entry = build_signoff(
            verbatim_response=verbatim,
            attribution=who,
            outcome=outcome,
            valid_outcomes={"approved", "rejected", "deferred"},  # YOURS
            context={"transition": transition},
        )
        ok, errors = validate_entry(entry, enforce_quality=True)
        if not ok:
            raise PermissionError(errors)
        _record(entry)        # see step 3
    _do(transition)
```

## 3. Choose your storage

The bundled `append_log_entry` / `mark_validated` write a transparent JSON file — perfect for getting started, a CLI tool, or a single-writer service. For concurrency/scale, replace `ledger.py` with a DB-backed writer **but keep the `SignoffFields` shape** so nothing downstream changes:

```python
def _record(entry: dict):
    db.insert("signoff_log", {**entry, "logged_at": now_iso()})  # append-only table
```

## 4. Reuse a shared substance check (optional)

If you also use `provenance-tags`, pass its checker so the substance floor is consistent across your platform:

```python
from provenance_tags import verbatim_response_quality_check
validate_entry(entry, enforce_quality=True, quality_check=verbatim_response_quality_check)
```

## What NOT to change

- The append-only property of the ledger — an editable audit trail defeats the purpose.
- The maker/checker separation — don't let the maker auto-validate their own entry.
- The field names in `SignoffFields.to_dict()` — they're your stored contract.

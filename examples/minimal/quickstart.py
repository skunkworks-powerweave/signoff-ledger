"""Minimal, runnable example — no domain dependencies.

    python examples/minimal/quickstart.py

Demonstrates: declare gated transitions, build + validate a sign-off, append it
to an append-only ledger, then validate it as a checker.
"""
import tempfile
from pathlib import Path

from signoff_ledger import (
    SignoffFields,
    SignoffPolicy,
    append_log_entry,
    build_signoff,
    mark_validated,
    validate_entry,
)

# 1) Declare which transitions need a human sign-off (YOUR list).
policy = SignoffPolicy.of({"deploy_to_prod", "release_record", "execute_transfer"})

transition = "deploy_to_prod"
print(f"{transition} requires sign-off:", policy.requires_signoff(transition))

# 2) Build a sign-off with a substantive verbatim rationale + your outcome vocab.
entry = build_signoff(
    verbatim_response="Approved the production deploy after the staging soak "
    "passed for 2 hours and the on-call engineer acknowledged.",
    attribution="Release Manager",
    outcome="approved",
    valid_outcomes={"approved", "rejected", "deferred"},
    context={"transition": transition, "build": "v7.2.1"},
)

# 3) Validate shape + substance.
ok, errors = validate_entry(entry, enforce_quality=True)
print("entry valid:", ok, errors)

# 4) Append to an append-only ledger, then a checker validates it.
with tempfile.TemporaryDirectory() as d:
    log = Path(d) / "audit_log.json"
    fields = SignoffFields(
        verbatim_response=entry["verbatim_response"],
        attribution=entry["attribution"],
        maker=entry["maker"],
    )
    full = append_log_entry(log, payload={"event": transition, "build": "v7.2.1"}, signoff=fields)
    print("appended at:", full["logged_at"])
    print("checker before validation:", full["checker"])
    mark_validated(log, 0, checker="Auditor")
    print("ledger file:\n", log.read_text())

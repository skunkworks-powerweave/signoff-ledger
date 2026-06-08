"""Append-only JSON ledger writer for governed audit / decision entries.

The file format is a JSON object with a top-level ``entries`` list. Existing
top-level keys (schema_version, description, …) are preserved untouched, and
corrupt JSON is replaced with a fresh ``{"entries": []}`` shell rather than
raising. This is deliberately a simple, transparent, human-readable store —
swap it for a database in your own deployment if you need concurrency or scale;
the :class:`~signoff_ledger.fields.SignoffFields` contract stays the same.
"""
from __future__ import annotations

import json
from datetime import datetime, timezone
from pathlib import Path

from .fields import SignoffFields


def append_log_entry(log_path: Path, payload: dict, signoff: SignoffFields) -> dict:
    """Append a new entry (payload + sign-off fields + ``logged_at``) and return it.

    Creates parent directories and the file if missing.
    """
    log_path = Path(log_path)
    log_path.parent.mkdir(parents=True, exist_ok=True)
    if log_path.exists():
        try:
            data = json.loads(log_path.read_text(encoding="utf-8"))
            if not isinstance(data, dict):
                data = {"entries": []}
        except json.JSONDecodeError:
            data = {"entries": []}
    else:
        data = {"entries": []}

    entries = data.setdefault("entries", [])
    full_entry = {
        **payload,
        **signoff.to_dict(),
        "logged_at": datetime.now(timezone.utc).isoformat(),
    }
    entries.append(full_entry)
    log_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return full_entry


def mark_validated(log_path: Path, entry_index: int, checker: str) -> bool:
    """Mark an entry as validated by ``checker`` (sets ``checker`` + ``validated_at``).

    Returns ``True`` on success, ``False`` if the file is missing, corrupt, or
    the index is out of range.
    """
    log_path = Path(log_path)
    if not log_path.exists():
        return False
    try:
        data = json.loads(log_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError:
        return False
    entries = data.get("entries", [])
    if entry_index < 0 or entry_index >= len(entries):
        return False
    entries[entry_index]["checker"] = checker
    entries[entry_index]["validated_at"] = datetime.now(timezone.utc).isoformat()
    log_path.write_text(
        json.dumps(data, indent=2, ensure_ascii=False),
        encoding="utf-8",
    )
    return True

"""Unit tests for sign-off fields, ledger, and policy."""

import json

import pytest

from signoff_ledger import (
    REQUIRED_FIELDS,
    SignoffFields,
    SignoffPolicy,
    append_log_entry,
    build_signoff,
    mark_validated,
    validate_entry,
)


def _good_entry() -> dict:
    return {
        "verbatim_response": "Approved after the second reviewer confirmed the "
        "figures against the source system and the soak test passed.",
        "attribution": "Release Manager",
        "maker": "release-bot",
    }


def test_required_fields_constant():
    assert REQUIRED_FIELDS == {"verbatim_response", "attribution", "maker"}


def test_signoff_fields_to_dict():
    d = SignoffFields(verbatim_response="v", attribution="a").to_dict()
    assert d["maker"] == "system"
    assert d["checker"] is None
    assert set(d) == {"verbatim_response", "attribution", "maker", "checker", "validated_at"}


def test_validate_entry_presence_ok():
    ok, errors = validate_entry(_good_entry())
    assert ok, errors


def test_validate_entry_flags_missing_and_empty():
    ok, errors = validate_entry({"verbatim_response": "  ", "maker": "x"})
    assert not ok
    assert any("attribution" in e for e in errors)
    assert any("verbatim_response" in e for e in errors)


def test_validate_entry_quality_rejects_trivial():
    e = _good_entry()
    e["verbatim_response"] = "ok"
    ok, errors = validate_entry(e, enforce_quality=True)
    assert not ok
    assert any("substantive" in err for err in errors)


def test_validate_entry_quality_accepts_substantive():
    ok, errors = validate_entry(_good_entry(), enforce_quality=True)
    assert ok, errors


def test_validate_entry_custom_quality_check():
    e = _good_entry()
    e["verbatim_response"] = "short"
    ok, _ = validate_entry(e, enforce_quality=True, quality_check=lambda t: len(t) >= 3)
    assert ok


def test_append_and_mark_validated(tmp_path):
    log = tmp_path / "audit_log.json"
    full = append_log_entry(
        log,
        payload={"event": "deploy_to_prod"},
        signoff=SignoffFields(verbatim_response="v" * 60, attribution="Op"),
    )
    assert full["event"] == "deploy_to_prod"
    assert "logged_at" in full

    data = json.loads(log.read_text())
    assert len(data["entries"]) == 1
    assert data["entries"][0]["checker"] is None

    assert mark_validated(log, 0, checker="Auditor") is True
    data = json.loads(log.read_text())
    assert data["entries"][0]["checker"] == "Auditor"
    assert data["entries"][0]["validated_at"] is not None


def test_append_preserves_other_top_level_keys(tmp_path):
    log = tmp_path / "log.json"
    log.write_text(json.dumps({"schema_version": "1", "entries": []}))
    append_log_entry(log, {"event": "x"}, SignoffFields("v" * 60, "Op"))
    data = json.loads(log.read_text())
    assert data["schema_version"] == "1"
    assert len(data["entries"]) == 1


def test_append_resets_corrupt_json(tmp_path):
    log = tmp_path / "corrupt.json"
    log.write_text("{not valid json")
    append_log_entry(log, {"event": "x"}, SignoffFields("v" * 60, "Op"))
    data = json.loads(log.read_text())
    assert len(data["entries"]) == 1


def test_mark_validated_out_of_range(tmp_path):
    log = tmp_path / "log.json"
    append_log_entry(log, {"e": 1}, SignoffFields("v" * 60, "Op"))
    assert mark_validated(log, 5, "Auditor") is False
    assert mark_validated(tmp_path / "missing.json", 0, "Auditor") is False


def test_policy_requires_signoff():
    policy = SignoffPolicy.of({"deploy_to_prod", "release_record"})
    assert policy.requires_signoff("deploy_to_prod")
    assert not policy.requires_signoff("read_dashboard")


def test_build_signoff_valid():
    entry = build_signoff(
        verbatim_response="Authorized the release after compliance sign-off.",
        attribution="Op",
        outcome="approved",
        valid_outcomes={"approved", "rejected"},
        context={"transition": "release_record"},
    )
    assert entry["context"]["outcome"] == "approved"
    assert entry["context"]["transition"] == "release_record"
    assert entry["checker"] is None


def test_build_signoff_rejects_empty_verbatim():
    with pytest.raises(ValueError):
        build_signoff(verbatim_response="   ", attribution="Op")


def test_build_signoff_rejects_bad_outcome():
    with pytest.raises(ValueError):
        build_signoff(
            verbatim_response="x" * 60,
            attribution="Op",
            outcome="maybe",
            valid_outcomes={"approved", "rejected"},
        )

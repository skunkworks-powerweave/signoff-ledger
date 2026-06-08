"""Smoke test: the package and every public symbol import cleanly."""


def test_package_imports():
    import signoff_ledger  # noqa: F401

    assert signoff_ledger.__version__


def test_public_symbols_present():
    import signoff_ledger as sl

    for name in (
        "SignoffFields",
        "validate_entry",
        "REQUIRED_FIELDS",
        "append_log_entry",
        "mark_validated",
        "SignoffPolicy",
        "build_signoff",
    ):
        assert hasattr(sl, name), f"missing public symbol: {name}"
        assert name in sl.__all__, f"{name} not exported in __all__"

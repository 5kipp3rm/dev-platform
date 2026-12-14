"""Unit tests for Adapter SDK."""

import pytest
from pathlib import Path
from adapters.sdk import (
    load_adapter,
    validate_adapter_schema,
    verify_runtime_compatibility,
)


def test_load_adapter_success(tmp_path):
    adapter_file = tmp_path / "adapter.toml"
    adapter_file.write_text(
        '[adapter]\nname = "test-adapter"\ntype = "database"\napi_version = 1\n',
        encoding="utf-8",
    )

    data = load_adapter(adapter_file)
    assert data["adapter"]["name"] == "test-adapter"
    assert data["adapter"]["type"] == "database"
    assert data["adapter"]["api_version"] == 1


def test_load_adapter_missing_file():
    with pytest.raises(FileNotFoundError):
        load_adapter(Path("nonexistent.toml"))


def test_validate_adapter_schema_missing_section():
    with pytest.raises(ValueError, match="Missing \\[adapter\\] section"):
        validate_adapter_schema({})


def test_validate_adapter_schema_missing_field():
    with pytest.raises(ValueError, match="Missing required adapter field"):
        validate_adapter_schema({"adapter": {"name": "test"}})


def test_verify_runtime_compatibility_unsupported_version():
    data = {"adapter": {"name": "test", "type": "database", "api_version": 99}}
    with pytest.raises(ValueError, match="Unsupported adapter api_version"):
        verify_runtime_compatibility(data)

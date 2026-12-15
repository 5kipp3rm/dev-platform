"""Contract tests for all technology catalog adapters."""

import pytest
from pathlib import Path
from adapters.sdk import load_adapter, verify_runtime_compatibility


def test_all_catalog_adapters_conform_to_sdk():
    """Discover and validate every adapter.toml in the repository."""
    repo_root = Path(__file__).resolve().parents[3]
    adapters_dir = repo_root / "adapters"

    adapter_files = list(adapters_dir.glob("**/adapter.toml"))
    assert len(adapter_files) > 0, "No adapter.toml files found in adapters/"

    for adapter_path in adapter_files:
        data = load_adapter(adapter_path)
        assert verify_runtime_compatibility(data) is True

        adapter_meta = data["adapter"]
        assert "name" in adapter_meta
        assert "type" in adapter_meta
        assert adapter_meta["api_version"] == 1

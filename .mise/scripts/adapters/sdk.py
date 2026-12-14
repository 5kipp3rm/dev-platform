"""Adapter SDK for loading, validating, and testing platform adapters."""

import tomllib
from pathlib import Path
from typing import Dict, Any


def load_adapter(adapter_path: Path) -> Dict[str, Any]:
    """Load an adapter configuration from a TOML file."""
    if not adapter_path.exists():
        raise FileNotFoundError(f"Adapter config not found: {adapter_path}")

    content = adapter_path.read_text(encoding="utf-8")
    data = tomllib.loads(content)
    validate_adapter_schema(data)
    return data


def validate_adapter_schema(data: Dict[str, Any]) -> bool:
    """Validate required schema fields in adapter configuration."""
    if "adapter" not in data:
        raise ValueError("Missing [adapter] section in adapter configuration")

    adapter_meta = data["adapter"]
    required_fields = ["name", "type", "api_version"]
    for field in required_fields:
        if field not in adapter_meta:
            raise ValueError(f"Missing required adapter field: '{field}'")

    return True


def verify_runtime_compatibility(
    data: Dict[str, Any], environment: Dict[str, Any] | None = None
) -> bool:
    """Verify runtime compatibility of the adapter."""
    _ = environment or {}
    adapter_meta = data["adapter"]
    # Ensure api_version is supported (e.g. version 1)
    if adapter_meta.get("api_version") != 1:
        raise ValueError(
            f"Unsupported adapter api_version: {adapter_meta.get('api_version')}"
        )
    return True

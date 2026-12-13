from pathlib import Path
import pytest
from database.schema.migration import generate_migration_files


def test_generate_migration(tmp_path):
    ops = ["CREATE TABLE users (id bigint);"]
    sql_path = generate_migration_files(tmp_path, "primary-db", ops, version="000001")
    assert sql_path.is_file()
    assert "CREATE TABLE users" in sql_path.read_text(encoding="utf-8")

    manifest_path = (
        tmp_path / "database" / "migrations" / "primary-db" / "migration-manifest.json"
    )
    assert manifest_path.is_file()

"""Versioned migration file generator."""

import json
from pathlib import Path
from typing import List


def generate_migration_files(
    root: Path, db_name: str, operations: List[str], version: str = "000001"
) -> Path:
    migrations_dir = root / "database" / "migrations" / db_name
    migrations_dir.mkdir(parents=True, exist_ok=True)

    sql_file = migrations_dir / f"{version}_migration.sql"
    sql_content = "\n".join(operations) + "\n"
    sql_file.write_text(sql_content, encoding="utf-8")

    manifest_file = migrations_dir / "migration-manifest.json"
    manifest = {
        "database": db_name,
        "version": version,
        "filename": sql_file.name,
    }
    manifest_file.write_text(json.dumps(manifest, indent=2), encoding="utf-8")
    return sql_file

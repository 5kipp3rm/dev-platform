import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import *

if "postgres" in services():
    migrations_dir = R / "database" / "migrations"
    executed_any = False
    if migrations_dir.exists():
        for sql_file in sorted(migrations_dir.glob("**/*_migration.sql")):
            print(f"Applying migration: {sql_file.name}")
            sql_content = sql_file.read_text(encoding="utf-8")
            db(
                "psql",
                "-U",
                "dev",
                "-d",
                "dev",
                "-v",
                "ON_ERROR_STOP=1",
                "-c",
                sql_content,
            )
            executed_any = True
    if not executed_any:
        db(
            "psql",
            "-U",
            "dev",
            "-d",
            "dev",
            "-v",
            "ON_ERROR_STOP=1",
            "-c",
            "CREATE TABLE IF NOT EXISTS local_smoke (id integer PRIMARY KEY)",
        )

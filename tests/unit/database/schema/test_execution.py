"""Unit tests for migration execution."""

from unittest.mock import MagicMock
from database.schema.execution import execute_migration_operations


def test_execute_migration_operations_normal():
    cursor = MagicMock()
    ops = [
        "ALTER TABLE users ADD COLUMN age integer;",
        "COMMENT ON COLUMN users.age IS 'User age';",
    ]

    executed = execute_migration_operations(cursor, ops, dry_run=False)

    assert len(executed) == 2
    assert cursor.execute.call_count == 2
    cursor.execute.assert_any_call("ALTER TABLE users ADD COLUMN age integer;")
    cursor.execute.assert_any_call("COMMENT ON COLUMN users.age IS 'User age';")


def test_execute_migration_operations_dry_run():
    cursor = MagicMock()
    ops = [
        "ALTER TABLE users ADD COLUMN age integer;",
    ]

    executed = execute_migration_operations(cursor, ops, dry_run=True)

    assert len(executed) == 1
    cursor.execute.assert_not_called()

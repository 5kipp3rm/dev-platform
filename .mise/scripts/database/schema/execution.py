"""Migration execution module."""

from typing import Any, List


def execute_migration_operations(
    cursor: Any, operations: List[str], dry_run: bool = False
) -> List[str]:
    """Execute a list of DDL operations against the database cursor.

    If dry_run is True, statements are collected but not executed.
    """
    executed = []
    for op in operations:
        statement = op.strip()
        if not statement:
            continue
        if not dry_run:
            cursor.execute(statement)
        executed.append(statement)
    return executed

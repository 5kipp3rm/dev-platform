"""Database schema comparison and diff engine."""

from typing import List
from database.schema.models import Table


def diff_schemas(desired: Table, actual: Table) -> List[str]:
    operations = []

    # Check columns
    for col_name, desired_col in desired.columns.items():
        if col_name not in actual.columns:
            nullable_str = "" if desired_col.nullable else " NOT NULL"
            default_str = (
                f" DEFAULT {desired_col.default}" if desired_col.default else ""
            )
            operations.append(
                f"ALTER TABLE {desired.schema}.{desired.name} ADD COLUMN {col_name} {desired_col.type}{default_str}{nullable_str};"
            )
        else:
            actual_col = actual.columns[col_name]
            if (
                actual_col.type != desired_col.type
                or actual_col.nullable != desired_col.nullable
            ):
                operations.append(
                    f"-- ALTER TABLE {desired.schema}.{desired.name} MODIFY COLUMN {col_name} (type/nullable change);"
                )

    for col_name in actual.columns:
        if col_name not in desired.columns:
            operations.append(
                f"ALTER TABLE {actual.schema}.{actual.name} DROP COLUMN {col_name};"
            )

    return operations

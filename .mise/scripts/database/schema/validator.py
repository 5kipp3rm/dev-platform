"""Database schema structure validator."""

from database.schema.models import Table


def validate_schema(table: Table) -> None:
    if not table.name:
        raise ValueError("Table must have a name")

    if not table.columns:
        raise ValueError(f"Table {table.name} must define at least one column")

    for pk_col in table.primary_key.columns if table.primary_key else []:
        if pk_col not in table.columns:
            raise ValueError(
                f"Primary key column '{pk_col}' not found in table {table.name}"
            )
        if table.columns[pk_col].nullable:
            raise ValueError(f"Primary key column '{pk_col}' cannot be nullable")

    for uq in table.unique_constraints:
        for col in uq.columns:
            if col not in table.columns:
                raise ValueError(
                    f"Unique constraint column '{col}' not found in table {table.name}"
                )

    for idx in table.indexes:
        for col in idx.columns:
            if col not in table.columns:
                raise ValueError(
                    f"Index column '{col}' not found in table {table.name}"
                )

"""Database schema introspection module."""

from typing import Any
from database.schema.models import Table, Column, PrimaryKey


def introspect_table_from_db(
    cursor: Any, table_name: str, schema_name: str = "public"
) -> Table:
    """Introspect a table schema from a live database cursor."""
    # Query columns
    cursor.execute(
        """
        SELECT column_name, data_type, character_maximum_length, is_nullable, column_default
        FROM information_schema.columns
        WHERE table_schema = %s AND table_name = %s
        ORDER BY ordinal_position;
        """,
        (schema_name, table_name),
    )
    col_rows = cursor.fetchall()
    columns = {}
    for row in col_rows:
        col_name, data_type, max_len, is_nullable, col_default = row
        nullable = is_nullable.upper() == "YES"
        columns[col_name] = Column(
            name=col_name,
            type=data_type,
            length=max_len,
            nullable=nullable,
            default=col_default,
        )

    # Query primary key
    cursor.execute(
        """
        SELECT tc.constraint_name, kcu.column_name
        FROM information_schema.table_constraints tc
        JOIN information_schema.key_column_usage kcu
          ON tc.constraint_name = kcu.constraint_name
         AND tc.table_schema = kcu.table_schema
        WHERE tc.constraint_type = 'PRIMARY KEY'
          AND tc.table_schema = %s
          AND tc.table_name = %s;
        """,
        (schema_name, table_name),
    )
    pk_rows = cursor.fetchall()
    primary_key = None
    if pk_rows:
        pk_name = pk_rows[0][0]
        pk_cols = [r[1] for r in pk_rows]
        primary_key = PrimaryKey(name=pk_name, columns=pk_cols)

    return Table(
        name=table_name,
        schema=schema_name,
        columns=columns,
        primary_key=primary_key,
    )

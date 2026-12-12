import pytest
from database.schema.models import Column, PrimaryKey, Table
from database.schema.validator import validate_schema


def test_validate_valid_table():
    table = Table(
        name="posts",
        columns={"id": Column("id", "bigint", nullable=False)},
        primary_key=PrimaryKey("pk_posts", ["id"]),
    )
    validate_schema(table)


def test_validate_invalid_pk():
    table = Table(
        name="posts",
        columns={"id": Column("id", "bigint", nullable=True)},
        primary_key=PrimaryKey("pk_posts", ["id"]),
    )
    with pytest.raises(ValueError, match="cannot be nullable"):
        validate_schema(table)

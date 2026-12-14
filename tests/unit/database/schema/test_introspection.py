"""Unit tests for database schema introspection."""

from unittest.mock import MagicMock
from database.schema.introspection import introspect_table_from_db


def test_introspect_table_from_db():
    cursor = MagicMock()
    # Mock column rows: (column_name, data_type, character_maximum_length, is_nullable, column_default)
    cursor.fetchall.side_effect = [
        [
            ("id", "integer", None, "NO", "nextval('id_seq'::regclass)"),
            ("name", "character varying", 255, "YES", None),
        ],
        [
            ("users_pkey", "id"),
        ],
    ]

    table = introspect_table_from_db(cursor, "users", "public")

    assert table.name == "users"
    assert table.schema == "public"
    assert "id" in table.columns
    assert table.columns["id"].type == "integer"
    assert table.columns["id"].nullable is False
    assert "name" in table.columns
    assert table.columns["name"].type == "character varying"
    assert table.columns["name"].length == 255
    assert table.columns["name"].nullable is True
    assert table.primary_key is not None
    assert table.primary_key.columns == ["id"]

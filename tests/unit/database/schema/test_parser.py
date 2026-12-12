from pathlib import Path
import pytest
from database.schema.parser import parse_yaml_schema

def test_parse_valid_schema(tmp_path):
    schema_file = tmp_path / "user.yaml"
    schema_file.write_text(
        """
apiVersion: dev-platform/v1
kind: Table
metadata:
  name: users
  schema: public
spec:
  columns:
    id:
      type: bigint
      identity: true
      nullable: false
    email:
      type: varchar
      length: 255
      nullable: false
  primaryKey:
    name: pk_users
    columns:
      - id
""",
        encoding="utf-8",
    )
    table = parse_yaml_schema(schema_file)
    assert table.name == "users"
    assert table.schema == "public"
    assert "id" in table.columns
    assert table.columns["id"].nullable is False
    assert table.primary_key is not None
    assert table.primary_key.columns == ["id"]

"""Safe YAML schema parser."""

import yaml
from pathlib import Path
from services.registry import valid_name
from database.schema.models import Column, Index, PrimaryKey, Table, UniqueConstraint


def parse_yaml_schema(path: Path) -> Table:
    if not path.is_file():
        raise ValueError(f"Schema file not found: {path}")
    with path.open("r", encoding="utf-8") as stream:
        data = yaml.safe_load(stream)

    if not isinstance(data, dict):
        raise ValueError("Schema root must be an object")

    if data.get("apiVersion") != "dev-platform/v1" or data.get("kind") != "Table":
        raise ValueError("Unsupported schema version or kind")

    metadata = data.get("metadata", {})
    name = metadata.get("name")
    schema_name = metadata.get("schema", "public")

    if not valid_name(name) or not valid_name(schema_name):
        raise ValueError("Invalid table or schema name")

    spec = data.get("spec", {})
    cols_data = spec.get("columns", {})
    columns = {}

    for c_name, c_spec in cols_data.items():
        if not valid_name(c_name) or not isinstance(c_spec, dict):
            raise ValueError(f"Invalid column definition: {c_name}")
        columns[c_name] = Column(
            name=c_name,
            type=c_spec.get("type", "varchar"),
            length=c_spec.get("length"),
            nullable=c_spec.get("nullable", True),
            default=c_spec.get("default"),
            default_expression=c_spec.get("defaultExpression"),
            identity=c_spec.get("identity", False),
        )

    pk_data = spec.get("primaryKey")
    pk = (
        PrimaryKey(name=pk_data["name"], columns=pk_data["columns"])
        if pk_data
        else None
    )

    uq_list = [
        UniqueConstraint(name=u["name"], columns=u["columns"])
        for u in spec.get("uniqueConstraints", [])
    ]

    idx_list = [
        Index(name=i["name"], columns=i["columns"]) for i in spec.get("indexes", [])
    ]

    return Table(
        name=name,
        schema=schema_name,
        columns=columns,
        primary_key=pk,
        unique_constraints=uq_list,
        indexes=idx_list,
    )

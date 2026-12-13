from database.schema.models import Column, Table
from database.schema.diff import diff_schemas


def test_diff_add_column():
    desired = Table(
        name="users",
        columns={
            "id": Column("id", "bigint", nullable=False),
            "email": Column("email", "varchar", length=255, nullable=False),
        },
    )
    actual = Table(
        name="users",
        columns={
            "id": Column("id", "bigint", nullable=False),
        },
    )
    ops = diff_schemas(desired, actual)
    assert len(ops) == 1
    assert "ADD COLUMN email varchar" in ops[0]

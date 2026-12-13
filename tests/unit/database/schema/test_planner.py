import pytest
from database.schema.models import Column, Table
from database.schema.planner import plan_migration


def test_plan_safe_migration():
    desired = Table(
        name="users",
        columns={"id": Column("id", "bigint"), "name": Column("name", "varchar")},
    )
    actual = Table(name="users", columns={"id": Column("id", "bigint")})
    plan = plan_migration(desired, actual)
    assert plan["risk_classification"] == "SAFE"
    assert len(plan["operations"]) == 1


def test_plan_destructive_blocked():
    desired = Table(name="users", columns={"id": Column("id", "bigint")})
    actual = Table(
        name="users",
        columns={"id": Column("id", "bigint"), "email": Column("email", "varchar")},
    )
    with pytest.raises(ValueError, match="Destructive schema change"):
        plan_migration(desired, actual, allow_destructive=False)

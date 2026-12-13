"""Migration planner combining schema diff and safety policy."""

from typing import Dict, Any
from database.schema.models import Table
from database.schema.diff import diff_schemas
from database.schema.safety import classify_risk


def plan_migration(
    desired: Table, actual: Table, allow_destructive: bool = False
) -> Dict[str, Any]:
    operations = diff_schemas(desired, actual)
    risk = classify_risk(operations, allow_destructive=allow_destructive)
    return {
        "table": desired.name,
        "schema": desired.schema,
        "operations": operations,
        "risk_classification": risk,
    }

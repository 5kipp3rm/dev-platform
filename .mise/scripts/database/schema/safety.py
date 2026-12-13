"""Migration safety policy and risk classification."""

from typing import List


def classify_risk(operations: List[str], allow_destructive: bool = False) -> str:
    destructive = any("DROP" in op for op in operations)
    if destructive:
        if not allow_destructive:
            raise ValueError(
                "Destructive schema change detected and blocked by default safety policy"
            )
        return "DESTRUCTIVE"
    return "SAFE"

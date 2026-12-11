import json
import platform
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from common import C

from system.selection import detect

print(
    json.dumps(
        {
            "detected_execution": detect(),
            "architecture": platform.machine(),
            "selected_execution": C.get("execution"),
            "container_runtime": C.get("container_runtime"),
        },
        indent=2,
    )
)
if C:
    from common import R

    from system.execution import require_execution

    require_execution(C, R)

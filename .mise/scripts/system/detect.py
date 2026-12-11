import sys
import json
import platform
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
    from system.execution import require_execution
    from common import R

    require_execution(C, R)

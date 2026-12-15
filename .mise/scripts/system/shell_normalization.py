"""Cross-platform path and shell normalization utilities."""

import os
import shutil
import platform
from pathlib import Path
from typing import List


def normalize_path(path_str: str) -> str:
    """Normalize path separators for the current operating system."""
    return str(Path(path_str))


def get_preferred_shell() -> str:
    """Determine the preferred shell executable based on the OS."""
    if platform.system() == "Windows":
        pwsh = shutil.which("pwsh") or shutil.which("powershell")
        if pwsh:
            return pwsh
        bash = shutil.which("bash")
        if bash:
            return bash
        return "cmd.exe"
    else:
        return shutil.which("bash") or shutil.which("sh") or "/bin/sh"


def wrap_command_for_shell(cmd: List[str]) -> List[str]:
    """Ensure command execution arguments are properly formatted for the host shell."""
    if not cmd:
        return []
    # Normalize paths in command arguments if they exist as local paths
    normalized = []
    for arg in cmd:
        if (
            os.path.exists(arg)
            or ("\\" in arg and platform.system() != "Windows")
            or ("/" in arg and platform.system() == "Windows")
        ):
            normalized.append(normalize_path(arg))
        else:
            normalized.append(arg)
    return normalized

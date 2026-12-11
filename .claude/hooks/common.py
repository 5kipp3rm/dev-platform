import os
import sys
from pathlib import Path

def get_repo_root():
    current = Path(__file__).resolve()
    for parent in current.parents:
        if (parent / ".git").is_dir():
            return parent
    return Path.cwd()

def validate_path(path_str):
    root = get_repo_root()
    try:
        target = (root / path_str).resolve()
        return target.is_relative_to(root)
    except Exception:
        return False

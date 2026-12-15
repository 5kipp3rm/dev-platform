"""Cross-platform container runtime auto-discovery module."""

import shutil
import platform
from typing import Dict, Any, List


def discover_container_runtimes() -> List[Dict[str, Any]]:
    """Discover available container runtimes (Docker, Colima, Podman) across platforms."""
    runtimes = []

    # Check Docker CLI
    docker_bin = shutil.which("docker")
    if docker_bin:
        runtimes.append(
            {
                "name": "docker",
                "binary": docker_bin,
                "type": "docker-engine"
                if platform.system() != "Darwin"
                else "docker-desktop",
            }
        )

    # Check Colima (macOS / Linux)
    colima_bin = shutil.which("colima")
    if colima_bin:
        runtimes.append(
            {
                "name": "colima",
                "binary": colima_bin,
                "type": "colima",
            }
        )

    # Check Podman
    podman_bin = shutil.which("podman")
    if podman_bin:
        runtimes.append(
            {
                "name": "podman",
                "binary": podman_bin,
                "type": "podman",
            }
        )

    return runtimes


def select_primary_runtime() -> Dict[str, Any] | None:
    """Select the best available primary container runtime."""
    runtimes = discover_container_runtimes()
    if not runtimes:
        return None
    # Prefer docker if available, else colima or podman
    for rt in runtimes:
        if rt["name"] == "docker":
            return rt
    return runtimes[0]

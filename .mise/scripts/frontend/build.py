import sys
from pathlib import Path

sys.path.insert(
    0,
    str(
        next(p for p in Path(__file__).resolve().parents if (p / "common.py").exists())
    ),
)
from common import M, N, compose, owned, run, services


def main():
    if "frontend" not in services():
        return
    owned()
    if M == "k3d":
        if not isinstance(N, str) or not N:
            raise RuntimeError("Project name is required for k3d image import")
        image = N + "-frontend:dev"
        run("docker", "build", "-t", image, "frontend")
        run("k3d", "image", "import", image, "-c", N)
    else:
        compose("build", "frontend")


if __name__ == "__main__":
    main()

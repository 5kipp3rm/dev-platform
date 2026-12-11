"""Compare the effective local kubeconfig with the owned k3d cluster configuration."""


def verify_kubeconfig(path, name, out):
    if not path.is_file() or path.is_symlink():
        raise RuntimeError("Missing or unsafe local kubeconfig")
    expected = out("k3d", "kubeconfig", "get", name)
    if (
        not expected.strip()
        or path.read_text(encoding="utf-8").strip() != expected.strip()
    ):
        raise RuntimeError(
            "Local kubeconfig differs from owned k3d cluster; regenerate it using create"
        )

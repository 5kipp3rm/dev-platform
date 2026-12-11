from service_common import ROOT, command, live

if __name__ == "__main__":
    project, _ = live()
    if project["runtime"] != "k3d":
        raise RuntimeError("Kubernetes requires k3d runtime")
    command(
        "kubectl",
        "--kubeconfig",
        str(ROOT / ".local/kubeconfig"),
        "get",
        "pods,services,pvc",
    )

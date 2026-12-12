import json
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[3]

def test_k3d_cluster_config():
    cluster_json = ROOT / "infrastructure/k3d/cluster.json"
    if cluster_json.is_file():
        data = json.loads(cluster_json.read_text(encoding="utf-8"))
        assert "apiVersion" in data
        assert data.get("kind") == "Simple"

def test_helm_local_dir():
    helm_dir = ROOT / "infrastructure/helm/local"
    assert helm_dir.is_dir()

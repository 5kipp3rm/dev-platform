import json
from pathlib import Path
import pytest

ROOT = Path(__file__).resolve().parents[3]

def test_helm_chart_structure():
    chart_yaml = ROOT / "infrastructure/helm/local/Chart.yaml"
    values_yaml = ROOT / "infrastructure/helm/local/values.yaml"
    resources_yaml = ROOT / "infrastructure/helm/local/templates/resources.yaml"

    assert chart_yaml.is_file()
    assert values_yaml.is_file()
    assert resources_yaml.is_file()

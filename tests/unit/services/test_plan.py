import json
import shutil
from pathlib import Path

from services.plan import main


def test_plan_read_only(tmp_path, capsys):
    root = Path(__file__).resolve().parents[3]
    shutil.copytree(root / "adapters", tmp_path / "adapters")
    p = tmp_path / "services.json"
    p.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "services": {"api": {"type": "backend", "adapter": "go"}},
            }
        )
    )
    before = p.read_bytes()
    main(tmp_path)
    assert json.loads(capsys.readouterr().out)["order"] == ["api"]
    assert p.read_bytes() == before

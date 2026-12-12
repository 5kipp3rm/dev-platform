import json
from common import get_repo_root


def main():
    root = get_repo_root()
    local_dir = root / ".local/agent"
    local_dir.mkdir(parents=True, exist_ok=True)
    state_file = local_dir / "state.json"
    if not state_file.exists():
        state_file.write_text(
            json.dumps(
                {"status": "initialized", "milestone": "multi-agent-team"}, indent=2
            )
        )
    print("Autonomous multi-agent engineering team initialized.")


if __name__ == "__main__":
    main()

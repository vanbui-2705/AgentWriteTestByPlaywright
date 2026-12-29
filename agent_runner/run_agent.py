"""Run one testing-agent session with `claude -p` and store its output in .agent-run/.

Always exits 0: whether the session counts as a success is decided by guard.
"""

from __future__ import annotations

import json
import os
import re
import shutil
import subprocess
import sys
from pathlib import Path
from typing import Mapping

from agent_runner.config import load_config

SETTINGS_PATH = Path(__file__).resolve().parent / "claude-settings.json"
TIMEOUT_S = 110 * 60
RAW_TAIL = 2000
_JSON_BLOCK = re.compile(r"```json[ \t]*\r?\n(.*?)\r?\n?```", re.DOTALL)


def build_prompt(task: dict) -> str:
    """Prompt names the mode, the run and the input files only: testcase content stays in files."""
    mode = task["mode"]
    files = ".agent-run/task.json"
    if mode == "write":
        files += " và .agent-run/testcases.md"
    return (f"Chạy lượt {mode} {task['run_id']}. Đọc {files}. "
            "Làm theo hướng dẫn trong agent testing-agent. "
            "Kết thúc bằng tóm tắt và đúng một khối ```json theo schema.")


def build_command(prompt: str, settings_path: Path, max_turns: int) -> list[str]:
    return ["claude", "-p", prompt,
            "--agent", "testing-agent",
            "--settings", str(settings_path),
            "--max-turns", str(max_turns),
            "--output-format", "json"]


def split_final_message(text: str) -> tuple[dict | None, str]:
    """Take the last ```json block as the result; return (data, text without that block)."""
    matches = list(_JSON_BLOCK.finditer(text))
    if not matches:
        return None, text
    last = matches[-1]
    try:
        data = json.loads(last.group(1))
    except json.JSONDecodeError:
        return None, text
    if not isinstance(data, dict):
        return None, text
    return data, (text[:last.start()] + text[last.end():]).strip() + "\n"


def _run_claude(cmd: list[str], cwd: Path, env: dict[str, str], timeout_s: int) -> str | None:
    """Thin wrapper so tests never start claude. None means timeout.

    Resolves the executable through PATH/PATHEXT first: npm installs claude as claude.cmd,
    which CreateProcess cannot find from the bare name.
    """
    cmd = [shutil.which(cmd[0]) or cmd[0], *cmd[1:]]
    try:
        proc = subprocess.run(cmd, cwd=cwd, env=env, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", timeout=timeout_s)
    except subprocess.TimeoutExpired:
        return None
    return proc.stdout


def _write_json(path: Path, data: dict) -> None:
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def main(argv: list[str] | None = None, env: Mapping[str, str] | None = None) -> int:
    env = dict(os.environ if env is None else env)
    cfg = load_config(env)
    run_dir = cfg.run_dir
    task = json.loads((run_dir / "task.json").read_text(encoding="utf-8"))

    cmd = build_command(build_prompt(task), SETTINGS_PATH, cfg.max_turns)
    child_env = {**env, "AGENT_RUN_ID": cfg.run_id}
    stdout = _run_claude(cmd, cfg.work_dir, child_env, TIMEOUT_S)

    if stdout is None:
        _write_json(run_dir / "session.json", {"is_error": True, "subtype": "timeout"})
        return 0
    try:
        session = json.loads(stdout)
        if not isinstance(session, dict):
            raise ValueError("not an object")
    except ValueError:
        _write_json(run_dir / "session.json",
                    {"is_error": True, "subtype": "bad_output", "raw": stdout[-RAW_TAIL:]})
        return 0

    _write_json(run_dir / "session.json", session)
    data, summary = split_final_message(str(session.get("result") or ""))
    if data is not None:
        _write_json(run_dir / "result.json", data)
    (run_dir / "summary.md").write_text(summary, encoding="utf-8")
    return 0


if __name__ == "__main__":
    sys.exit(main())

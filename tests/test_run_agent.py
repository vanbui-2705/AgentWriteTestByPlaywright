"""run_agent: build the claude command and prompt, split the agent's final message."""

import json
from pathlib import Path

from agent_runner import run_agent


def test_split_final_message_ok():
    text = 'Tóm tắt xong.\n\n```json\n{"cases": []}\n```\n'
    data, summary = run_agent.split_final_message(text)
    assert data == {"cases": []}
    assert "```" not in summary
    assert summary.strip() == "Tóm tắt xong."


def test_split_final_message_uses_last_block():
    text = 'A\n```json\n{"cases": [1]}\n```\nB\n```json\n{"cases": [2]}\n```'
    data, summary = run_agent.split_final_message(text)
    assert data == {"cases": [2]}
    assert '{"cases": [1]}' in summary


def test_split_final_message_missing_block():
    text = "Không có khối JSON nào."
    assert run_agent.split_final_message(text) == (None, text)


def test_split_final_message_malformed_json():
    text = 'Tóm tắt\n```json\n{"cases": [\n```'
    assert run_agent.split_final_message(text) == (None, text)


def test_build_command_flags():
    path = Path("C:/bot/agent_runner/claude-settings.json")
    cmd = run_agent.build_command("hello", path, 80)
    assert cmd[:3] == ["claude", "-p", "hello"]

    def pair(flag):
        i = cmd.index(flag)
        return cmd[i + 1]

    assert pair("--agent") == "testing-agent"
    assert pair("--settings") == str(path)
    assert pair("--max-turns") == "80"
    assert pair("--output-format") == "json"


def test_build_prompt_mentions_mode_and_files_only():
    write_task = {"run_id": "r1", "mode": "write",
                  "cases": [{"key": "Tab A|05", "tab": "Tab A", "stt": "05",
                             "module": "secret_module_x", "status": "Pass", "hash": "deadbeef"}],
                  "deferred": 0, "report_only": []}
    prompt = run_agent.build_prompt(write_task)
    assert ".agent-run/task.json" in prompt
    assert ".agent-run/testcases.md" in prompt
    assert "write" in prompt and "r1" in prompt
    for value in ["Tab A", "secret_module_x", "deadbeef", "05"]:
        assert value not in prompt

    regress_task = {"run_id": "r2", "mode": "regress", "failures": [
        {"nodeid": "tests/x/test_y.py::test_y", "outcome": "failed", "message": "boom"}]}
    prompt = run_agent.build_prompt(regress_task)
    assert ".agent-run/task.json" in prompt and "regress" in prompt
    assert "testcases.md" not in prompt
    assert "test_y" not in prompt and "boom" not in prompt


def _fake_run(stdout="", timeout=False):
    def run(cmd, cwd, env, timeout_s):
        if timeout:
            return None
        return stdout
    return run


def _setup(tmp_path, monkeypatch, runner):
    home = tmp_path / "home"
    work = tmp_path / "work"
    run_dir = work / ".agent-run"
    run_dir.mkdir(parents=True)
    (run_dir / "task.json").write_text(json.dumps({"run_id": "r1", "mode": "write", "cases": []}),
                                       encoding="utf-8")
    monkeypatch.setattr(run_agent, "_run_claude", runner)
    env = {"AGENT_HOME": str(home), "AGENT_WORK_DIR": str(work), "AGENT_RUN_ID": "r1"}
    return run_dir, env


def test_main_success_writes_session_result_summary(tmp_path, monkeypatch):
    final = 'Xong 1 case.\n```json\n{"cases": [{"tab": "T", "stt": "01", "outcome": "done", "reason": "", "files": []}]}\n```'
    out = json.dumps({"type": "result", "subtype": "success", "is_error": False, "result": final})
    run_dir, env = _setup(tmp_path, monkeypatch, _fake_run(out))
    assert run_agent.main([], env=env) == 0
    session = json.loads((run_dir / "session.json").read_text(encoding="utf-8"))
    assert session["subtype"] == "success"
    result = json.loads((run_dir / "result.json").read_text(encoding="utf-8"))
    assert result["cases"][0]["stt"] == "01"
    assert (run_dir / "summary.md").read_text(encoding="utf-8").strip() == "Xong 1 case."


def test_main_timeout_records_error(tmp_path, monkeypatch):
    run_dir, env = _setup(tmp_path, monkeypatch, _fake_run(timeout=True))
    assert run_agent.main([], env=env) == 0
    session = json.loads((run_dir / "session.json").read_text(encoding="utf-8"))
    assert session == {"is_error": True, "subtype": "timeout"}
    assert not (run_dir / "result.json").exists()


def test_main_bad_output_records_tail(tmp_path, monkeypatch):
    run_dir, env = _setup(tmp_path, monkeypatch, _fake_run("x" * 3000 + "not json"))
    assert run_agent.main([], env=env) == 0
    session = json.loads((run_dir / "session.json").read_text(encoding="utf-8"))
    assert session["is_error"] is True and session["subtype"] == "bad_output"
    assert len(session["raw"]) == 2000 and session["raw"].endswith("not json")
    assert not (run_dir / "result.json").exists()


def test_run_claude_resolves_cmd_shim(monkeypatch, tmp_path):
    """On Windows npm installs claude as claude.cmd; CreateProcess needs the full path."""
    seen = {}

    class Done:
        stdout = "{}"

    def fake_run(cmd, **kwargs):
        seen["cmd"] = cmd
        return Done()

    monkeypatch.setattr(run_agent.shutil, "which", lambda name: r"C:\npm\claude.CMD")
    monkeypatch.setattr(run_agent.subprocess, "run", fake_run)
    assert run_agent._run_claude(["claude", "-p", "x"], tmp_path, {}, 5) == "{}"
    assert seen["cmd"] == [r"C:\npm\claude.CMD", "-p", "x"]

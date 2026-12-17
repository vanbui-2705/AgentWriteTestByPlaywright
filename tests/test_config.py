"""config: the only place that reads environment variables."""

from pathlib import Path

import pytest

from agent_runner.config import ConfigError, load_config


def test_load_config_defaults(tmp_path):
    cfg = load_config({"AGENT_HOME": str(tmp_path)})
    assert cfg.work_dir == tmp_path / "work"
    assert cfg.max_cases == 10
    assert cfg.max_turns == 80
    assert cfg.max_attempts == 2
    assert cfg.target_branch == "develop"
    assert cfg.target_repo == "Hungprovp/sb-cyber-test"
    assert cfg.run_id.startswith("local-")
    assert cfg.run_dir == tmp_path / "work" / ".agent-run"
    assert cfg.snapshot_path == tmp_path / "state" / "snapshot.json"
    assert cfg.develop_sha_path == tmp_path / "state" / "develop_sha"
    assert cfg.runs_dir == tmp_path / "runs"


def test_load_config_missing_home_raises():
    with pytest.raises(ConfigError, match="AGENT_HOME"):
        load_config({})


def test_load_config_int_overrides(tmp_path):
    cfg = load_config({"AGENT_HOME": str(tmp_path), "AGENT_WORK_DIR": str(tmp_path / "w"),
                       "AGENT_MAX_CASES": "3", "AGENT_MAX_TURNS": "40",
                       "AGENT_MAX_ATTEMPTS": "5", "AGENT_RUN_ID": "gh-42"})
    assert cfg.work_dir == Path(tmp_path / "w")
    assert (cfg.max_cases, cfg.max_turns, cfg.max_attempts) == (3, 40, 5)
    assert cfg.run_id == "gh-42"

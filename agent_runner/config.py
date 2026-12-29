"""Runtime configuration. The only module that reads environment variables."""

from __future__ import annotations

import time
from dataclasses import dataclass
from pathlib import Path
from typing import Mapping


class ConfigError(Exception):
    pass


@dataclass(frozen=True)
class Config:
    agent_home: Path
    work_dir: Path
    sheet_id: str
    credentials: Path
    target_repo: str
    target_branch: str
    max_cases: int
    max_turns: int
    max_attempts: int
    run_id: str

    @property
    def state_dir(self) -> Path:
        return self.agent_home / "state"

    @property
    def snapshot_path(self) -> Path:
        return self.state_dir / "snapshot.json"

    @property
    def develop_sha_path(self) -> Path:
        return self.state_dir / "develop_sha"

    @property
    def run_dir(self) -> Path:
        return self.work_dir / ".agent-run"

    @property
    def runs_dir(self) -> Path:
        return self.agent_home / "runs"


def _int(env: Mapping[str, str], name: str, default: int) -> int:
    raw = env.get(name, "").strip()
    if not raw:
        return default
    try:
        return int(raw)
    except ValueError as exc:
        raise ConfigError(f"{name} phải là số nguyên, nhận '{raw}'") from exc


def load_config(env: Mapping[str, str]) -> Config:
    home = env.get("AGENT_HOME", "").strip()
    if not home:
        raise ConfigError("thiếu biến môi trường AGENT_HOME")
    agent_home = Path(home)
    work = env.get("AGENT_WORK_DIR", "").strip()
    return Config(
        agent_home=agent_home,
        work_dir=Path(work) if work else agent_home / "work",
        sheet_id=env.get("SHEET_ID", "").strip(),
        credentials=Path(env.get("GOOGLE_APPLICATION_CREDENTIALS", "").strip()),
        target_repo=env.get("TARGET_REPO", "").strip() or "Hungprovp/sb-cyber-test",
        target_branch=env.get("TARGET_BRANCH", "").strip() or "develop",
        max_cases=_int(env, "AGENT_MAX_CASES", 10),
        max_turns=_int(env, "AGENT_MAX_TURNS", 80),
        max_attempts=_int(env, "AGENT_MAX_ATTEMPTS", 2),
        run_id=env.get("AGENT_RUN_ID", "").strip() or time.strftime("local-%Y%m%d-%H%M%S"),
    )

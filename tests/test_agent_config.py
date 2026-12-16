"""agent-config/ must hold the full Claude Code config the bot copies into the work clone, and nothing secret."""

from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "agent-config"

AGENTS = ["api-explorer", "locator-scout", "report-triager", "test-healer",
          "test-planner", "test-reviewer", "test-writer"]
SKILLS = ["add-module-test", "api-client-gen", "discover-locators", "heal-failing-test",
          "i18n-sync", "testcase-to-plan", "trace-report", "triage-report"]


def test_agent_config_has_required_files():
    for a in AGENTS:
        assert (ROOT / ".claude/agents" / f"{a}.md").is_file(), a
    for s in SKILLS:
        assert (ROOT / ".claude/skills" / s / "SKILL.md").is_file(), s
    for f in [".claude/hooks/trace.py", ".claude/settings.json",
              "CLAUDE.md", "AGENTS.md", "SecurityBox-Center-MODULES.md"]:
        assert (ROOT / f).is_file(), f


def test_agent_config_has_no_secrets_or_traces():
    assert not (ROOT / ".claude/traces").exists()
    assert not (ROOT / ".claude/settings.local.json").exists()
    assert not list(ROOT.rglob(".env*"))
    assert not list(ROOT.rglob("__pycache__"))

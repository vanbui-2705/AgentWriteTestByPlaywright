### Task 1: Repo bot và `agent-config`

**Files:**
- Create: `README.md`, `.gitignore`, `pytest.ini`, `requirements.txt`, `tests/conftest.py`, `tests/test_agent_config.py`
- Create (chép từ `e:\MVS\sb-cyber-test`): `agent-config/.claude/agents/*.md` (7 file), `agent-config/.claude/skills/**` (8 thư mục), `agent-config/.claude/hooks/trace.py`, `agent-config/.claude/settings.json`, `agent-config/CLAUDE.md`, `agent-config/AGENTS.md`, `agent-config/SecurityBox-Center-MODULES.md`

**Interfaces:**
- Produces: `agent-config/` là bản gốc cấu hình agent; Task 9 chép nguyên cây này vào `AGENT_WORK_DIR`.

- [ ] **Step 1:** Tạo repo private `sb-test-agent` trên GitHub (tài khoản người phụ trách), clone về máy.
- [ ] **Step 2:** `pytest.ini`: `testpaths = tests`, `pythonpath = .`. `tests/conftest.py`: `pytest_plugins = ["pytester"]`. `requirements.txt`: `pytest`, `google-auth`, `requests` (ghim phiên bản pip cài được lúc làm). `.gitignore`: `__pycache__/`, `.pytest_cache/`, `*.pyc`, `.env`, `agent-config/.claude/traces/`, `agent-config/.claude/settings.local.json`.
- [ ] **Step 3: Viết test**

```python
AGENTS = ["api-explorer", "locator-scout", "report-triager", "test-healer",
          "test-planner", "test-reviewer", "test-writer"]
SKILLS = ["add-module-test", "api-client-gen", "discover-locators", "heal-failing-test",
          "i18n-sync", "testcase-to-plan", "trace-report", "triage-report"]

def test_agent_config_has_required_files():
    root = Path("agent-config")
    for a in AGENTS: assert (root / ".claude/agents" / f"{a}.md").is_file()
    for s in SKILLS: assert (root / ".claude/skills" / s / "SKILL.md").is_file()
    for f in [".claude/hooks/trace.py", ".claude/settings.json",
              "CLAUDE.md", "AGENTS.md", "SecurityBox-Center-MODULES.md"]:
        assert (root / f).is_file()

def test_agent_config_has_no_secrets_or_traces():
    root = Path("agent-config")
    assert not (root / ".claude/traces").exists()
    assert not (root / ".claude/settings.local.json").exists()
    assert not list(root.rglob(".env*")) and not list(root.rglob("__pycache__"))
```

- [ ] **Step 4:** Chạy `pytest -q` → FAIL (chưa có file). Chép file theo danh sách Files (không chép `traces/`, `__pycache__/`, `settings.local.json`). Chạy lại → PASS.
- [ ] **Step 5:** `README.md`: mục đích repo, sơ đồ thư mục (spec §11), cách chạy test, quy tắc "`agent-config/` là bản gốc; `.claude/` trong thư mục làm việc cá nhân đồng bộ tay theo bản này".
- [ ] **Step 6:** Commit `chore: bootstrap bot repo with agent-config`.


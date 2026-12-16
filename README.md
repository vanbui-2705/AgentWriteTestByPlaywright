# sb-test-agent

Bot kiểm thử tự động cho repo dự án `Hungprovp/sb-cyber-test` (SecurityBox Center).

- **write:** đọc các dòng testcase đã chốt (`Pass`/`Failed`) trên Google Sheet, nhờ Claude Code viết test
  Playwright Python, mở draft PR vào repo dự án.
- **regress:** khi `develop` có commit mới, chạy hồi quy; test gãy thì chữa hoặc gắn `known_bug`, mở draft PR.

Repo dự án không nhận file nào của bot, chỉ nhận draft PR. Người merge.

Tài liệu:

- `docs/TESTING_AGENT_OVERVIEW.md`: bức tranh tổng, spec từng thành phần, secret cần chuẩn bị.
- `docs/TESTING_AGENT_ARCHITECTURE.md`: kiến trúc chi tiết.
- `docs/superpowers/plans/2026-12-16-testing-agent.md`: kế hoạch thực hiện theo task.

## Cấu trúc

```text
sb-test-agent/                 repo này (private)
├── .github/workflows/         workflow GitHub Actions          (giai đoạn B)
├── agent_runner/              harness Python: workspace → prepare → run_agent → guard → publish
├── agent-config/              bản gốc cấu hình Claude Code, chép vào clone repo dự án mỗi lượt
│   ├── .claude/               agents, skills, hooks/trace.py, settings.json
│   └── CLAUDE.md  AGENTS.md  SecurityBox-Center-MODULES.md
├── apps-script/Code.gs        gửi tín hiệu từ Google Sheet      (giai đoạn B)
├── scripts/                   probe.ps1 kiểm tra máy
├── docs/
└── tests/                     test của code bot (pytest thuần, không mở browser)

AGENT_HOME (ví dụ E:\sb-agent, chỉ trên máy, không push)
├── work\            clone riêng của repo dự án, dành cho bot
├── claude-config\   đăng nhập Claude của bot
├── google-sa.json   key service account (chỉ đọc sheet)
├── state\           snapshot.json, develop_sha
├── runs\<run_id>\   lịch sử từng lượt
├── venv\
└── actions-runner\  (giai đoạn B)
```

## `agent-config/` là bản gốc

Mọi thay đổi agent, skill, hook, `CLAUDE.md`, `AGENTS.md` sửa ở `agent-config/` của repo này.
Thư mục `.claude/` trong bản làm việc cá nhân của repo dự án (đã gitignore) đồng bộ tay theo bản này.
Không chép `traces/`, `settings.local.json`, `.env`, `__pycache__/` vào `agent-config/`;
`tests/test_agent_config.py` kiểm tra điều đó.

## Chạy test của bot

```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
pip install -r requirements.txt
pytest -q
```

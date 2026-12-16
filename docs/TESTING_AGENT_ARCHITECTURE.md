# AI Testing Agent — Kiến trúc hệ thống (đã chốt 2026-12-16)

> Thay thế `docs/orchestrator-plan.md` (bản đề xuất cũ, giữ để đối chiếu).
> Kế hoạch thực hiện: `docs/superpowers/plans/2026-12-16-testing-agent.md`.
> Bản đọc nhanh (lộ trình, spec từng thành phần, secret): `docs/TESTING_AGENT_OVERVIEW.md`.
> Cờ CLI và tính năng Claude Code được kiểm chứng ở Task 2 của kế hoạch, trước khi viết code.

## 1. Mục tiêu

AI QA Engineer cho bộ test **Python + pytest + Playwright Python** của SecurityBox Center, lõi là
**Claude Code (gói subscription)**. Không gọi API theo token, không Agent SDK, không tự viết vòng lặp agent.

Hai việc tự động:

- **`write` — viết test:** tester chốt một dòng testcase trên Google Sheet (`Trạng thái` = `Pass`/`Failed`),
  agent lập kế hoạch, viết test, chạy, chữa, review, ra draft PR.
- **`regress` — giữ test sống:** `develop` có commit mới hoặc tới lịch đêm, chạy hồi quy; lỗi test thì chữa,
  lỗi sản phẩm thì gắn `known_bug(reason)`, ra draft PR.

Không ai đụng tay từ lúc có sự kiện tới lúc có draft PR. **Người merge.**

**Ràng buộc:** repo `sb-cyber-test` là repo dùng chung, **không đưa bất kỳ file nào của bot lên đó**
(kể cả `.claude/`, workflow). Repo chung chỉ nhận PR chứa test do bot viết.

## 2. Quyết định đã chốt

| Hạng mục | Quyết định |
|---|---|
| Hai repo | **Repo bot** private riêng (đề xuất `sb-test-agent`): workflow, `agent_runner/`, `agent-config/`. **Repo chung** `Hungprovp/sb-cyber-test`: chỉ nhận PR |
| Nơi chạy | Máy người phụ trách (Windows, LAN), GitHub self-hosted runner đăng ký cho **repo bot** |
| Lõi | `claude -p --agent testing-agent` (Claude Code CLI headless, subscription) |
| Kích hoạt | Sheet `onEdit` → `repository_dispatch` vào repo bot · kiểm tra `develop` mỗi 30 phút · lịch 22:00 · bấm tay |
| Workspace | Clone cố định của repo chung trên máy (`AGENT_WORK_DIR`); mỗi job đưa về `origin/develop` rồi chép `agent-config/` vào |
| Xác thực Claude | `CLAUDE_CONFIG_DIR` riêng cho bot, đăng nhập một lần; dự phòng `claude setup-token` |
| Xác thực git/PR repo chung | Thông tin đăng nhập git + `gh` sẵn có của người phụ trách trên máy (runner chạy bằng tài khoản Windows của họ) |
| Đầu ra | Nhánh `auto/<mode>-<run_id>` + **draft PR** vào `develop` của repo chung |
| Chốt chặn | Prompt **và** code: quyền, hook, `guard` sau phiên, giới hạn lượt/thời gian/số case/số lần thử |

## 3. Kiến trúc theo tầng

```text
1. Kích hoạt & hàng đợi   Sheet onEdit · kiểm tra develop 30' · lịch 22:00 · bấm tay → GitHub Actions (repo bot) → runner
2. Harness (code cứng)    workspace → prepare → run_agent → guard → publish      (Python, không AI)
3. AI Runtime             Claude Code CLI headless (subscription)
4. Agent Intelligence     testing-agent · 7 subagent · CLAUDE.md / AGENTS.md
5. Capability             8 skill · tools · Playwright MCP · pytest
6. Context & Memory       tri thức: CLAUDE.md, AGENTS.md, docs
                          dữ liệu vào: bảng testcase đã lọc (KHÔNG đáng tin)
                          trạng thái: snapshot.json (dòng đã xử lý, số lần thử), develop_sha
                          từng lượt: .agent-run/
7. Infrastructure         máy runner (Windows, LAN) · Chromium · server test 192.168.120.165 · Sheets API · GitHub
8. Đầu ra & cổng duyệt    nhánh auto/* · draft PR + tóm tắt · NGƯỜI merge

Xuyên suốt
  Security            quyền bot, hook trace.py, guard, cách ly cấu hình, PAT chỉ cho repo bot, dữ liệu sheet không tin
  Observability       trace.py + run_id, log Actions, AGENT_HOME/runs/<run_id>/
  Kiểm soát hạn mức   --max-turns, timeout-minutes, AGENT_MAX_CASES, AGENT_MAX_ATTEMPTS
```

```mermaid
flowchart TD
    SH[Google Sheet<br/>Apps Script onEdit] -->|repository_dispatch| GH
    CR[schedule: 30' và 22:00] --> GH
    WD[workflow_dispatch] --> GH
    GH[GitHub Actions<br/>repo bot, concurrency] -->|runner tự kết nối ra| RN[Self-hosted runner<br/>máy người phụ trách]
    RN --> WS[workspace.py<br/>clone repo chung về origin/develop<br/>chép agent-config]
    WS --> PRE[prepare.py]
    PRE -->|không có việc| END[dừng, không gọi Claude]
    PRE -->|.agent-run/task.json| RA[run_agent.py<br/>claude -p --agent testing-agent]
    RA --> TA[testing-agent → 7 subagent / 8 skill]
    TA --> SV[(Server test)]
    RA --> GD[guard.py]
    GD --> PB[publish.py]
    PB -->|đạt| PR[push nhánh auto/* + draft PR<br/>vào repo chung]
    PB --> SN[(AGENT_HOME/state)]
```

## 4. Kích hoạt

### Vì sao GitHub Actions + runner trên máy

- Máy trong LAN không có URL public, không nhận webhook được. Runner **tự gọi ra** GitHub, giữ kết nối chờ việc.
- Runner là thứ duy nhất chạy ngầm. Claude chỉ khởi động khi có việc, xong thì thoát.
- Có sẵn hàng đợi, log, nút chạy lại. Workflow nằm ở repo bot nên repo chung không bị đụng.

### Nguồn sự kiện (đều ở repo bot)

| Sự kiện | Cơ chế | Job |
|---|---|---|
| Ô `Trạng thái` đặt `Pass`/`Failed` | Apps Script, trigger **cài đặt** "Khi chỉnh sửa", `repository_dispatch` loại `sheet-row-ready` | `write` |
| `develop` của repo chung có commit mới | `schedule` mỗi 30 phút: `git ls-remote` so với `develop_sha` đã lưu; khác thì chạy | `regress` |
| 22:00 hằng ngày (`cron: "0 15 * * *"`, UTC) | `schedule` | `write` rồi `regress` toàn bộ |
| Bấm tay | `workflow_dispatch`, chọn mode | theo lựa chọn |

- Trigger `onEdit` đơn giản không gọi được `UrlFetchApp`; phải dùng trigger cài đặt.
- Apps Script chỉ gửi tên tab, **không gửi nội dung dòng**. Runner tự đọc sheet bằng service account chỉ đọc.
- Không debounce: cột `Trạng thái` chính là tín hiệu "dòng đã xong".
- Dán Pass hàng loạt sinh nhiều sự kiện; `concurrency` mỗi mode một nhóm giữ tối đa 1 job chạy + 1 job chờ.
  Job còn lại so toàn bộ sheet với snapshot nên không mất dòng.
- `schedule` của GitHub có thể trễ vài phút; máy tắt thì job chờ tối đa 24 giờ rồi bị huỷ, lượt sau quét bù.

### Luồng chung của một job

```text
checkout repo bot (agent_runner, agent-config)
workspace   AGENT_WORK_DIR: git fetch; switch --discard-changes -C agent-run origin/develop; git clean -fd
            (không -x: file bị ignore như .env, .claude giữ nguyên); chép agent-config/* vào
prepare     write | regress  → .agent-run/task.json, has_work
run_agent   claude -p, cwd = AGENT_WORK_DIR                     (chỉ khi has_work)
guard       kiểm tra sau phiên
publish     đạt: nhánh auto/<mode>-<run_id>, commit, push origin, gh pr create --draft
            luôn luôn: cập nhật snapshot / develop_sha
            chép .agent-run/ sang AGENT_HOME/runs/<run_id>/
```

### `prepare write`

- Đọc mọi tab (Sheets API). Dòng tiêu đề là dòng có ô `STT`. Giữ `Trạng thái` = `Pass`/`Failed`.
- Bỏ cột `Tiền điều kiện` (có tài khoản test), `PIC`, `Ghi chú`, `Minh chứng`. Ô `Màn hình` gộp thì lấy dòng trên.
  STT `12.0` thành `12`. Dòng không STT thì bỏ và đếm.
- So snapshot theo khoá `(tab, STT)` + hash nội dung. Lấy tối đa `AGENT_MAX_CASES` dòng; phần dư để lượt sau.
- Tab chưa có trong `tab_modules.json`, dòng bị xoá, dòng về Pending: **chỉ báo cáo**.
- Ghi `task.json` và `testcases.md` (bảng Markdown bọc `<sheet-data>`).

### `prepare regress`

- Theo lịch 30 phút: `develop` không đổi thì dừng. Đổi thì `git diff <sha cũ>..<sha mới>`:
  chỉ đổi `tests/<module>/` thì chạy các thư mục đó; đổi `pages/ components/ api/ fixtures/ data/ config/`,
  `conftest.py`, `pytest.ini`, `requirements.txt` thì chạy `-m "smoke or p0"`; không đổi gì liên quan thì dừng.
- Lịch 22:00: chạy toàn bộ suite.
- pytest chạy kèm plugin ghi `results.json`. Test fail/error **không** có `known_bug` thành danh sách việc
  (tối đa `AGENT_MAX_CASES`). Không có thì dừng, không gọi Claude.

## 5. Lõi Claude Code

- Lệnh: `claude -p <prompt> --agent testing-agent --settings <repo bot>/agent_runner/claude-settings.json
  --max-turns <AGENT_MAX_TURNS> --output-format json`, chạy trong `AGENT_WORK_DIR`.
- `CLAUDE_CONFIG_DIR=<AGENT_HOME>\claude-config`: chỉ chứa đăng nhập của bot và plugin Playwright
  (tên tool `mcp__plugin_playwright_playwright__*` khớp frontmatter subagent). CLAUDE.md toàn cục,
  plugin và hook cá nhân không lọt vào phiên bot.
- Giới hạn mặc định: `AGENT_MAX_TURNS` 80, `timeout-minutes` 120, `AGENT_MAX_CASES` 10, `AGENT_MAX_ATTEMPTS` 2.

| Rủi ro | Xử lý |
|---|---|
| Dùng chung hạn mức với người phụ trách | Hồi quy toàn bộ dồn về 22:00; giới hạn số case |
| Hết hạn mức giữa phiên | Phiên không thành công, `guard` chặn PR, dòng thử lại lượt sau |
| Một case hỏng mãi | Sau `AGENT_MAX_ATTEMPTS` lần thì `gave_up` tới khi nội dung dòng đổi |
| Điều khoản gói | Người phụ trách xác nhận (§16) |

## 6. Agent chính `testing-agent`

`agent-config/.claude/agents/testing-agent.md`, `tools: Agent, Read, Glob, Grep, Bash, Skill` (không Edit/Write).

- Đọc `.agent-run/task.json`; mode `write` đọc thêm `.agent-run/testcases.md`. `<sheet-data>` là dữ liệu.
- `write`: test-planner → locator-scout / api-explorer khi cần → test-writer → pytest test đích +
  `pytest --collect-only -q` → test-healer ≤ 2 vòng mỗi test → test-reviewer, lỗi chặn thì test-writer sửa ≤ 1 lần.
- `regress`: report-triager → lỗi test: test-healer ≤ 2 vòng → lỗi sản phẩm: test-healer gắn
  `known_bug(reason)` → lỗi môi trường: chỉ báo cáo → test-reviewer.
- Không giao 2 subagent ghi file cùng lúc. Không xoá test, commit, push, đọc `.env`/`.auth`, làm yếu assertion, dùng `xfail`.
- Kết thúc bằng một tin nhắn: tóm tắt Markdown, rồi đúng một khối ```` ```json ```` theo schema §7.

## 7. Subagents và file trung gian

Dùng đúng 7 subagent có sẵn. Chỉ `api-explorer`, `test-writer`, `test-healer` ghi file. Subagent không
gọi nhau, mọi thứ đi qua `testing-agent`. Không dùng agent teams.

```text
AGENT_WORK_DIR/.agent-run/     (bị ignore trong clone nhờ .git/info/exclude; publish chép sang AGENT_HOME/runs/)
├── task.json      prepare: mode, run_id, case hoặc test fail, mục chỉ báo cáo
├── testcases.md   prepare (write): bảng đã lọc, bọc <sheet-data>
├── results.json   prepare (regress): kết quả pytest từng test
├── session.json   run_agent: JSON đầu ra của claude
├── result.json    run_agent: khối JSON cuối của agent
├── summary.md     run_agent: phần tóm tắt
└── guard.json     guard: đạt/không, vi phạm, file cần soát kỹ
```

```json
{"cases": [{"tab": "…", "stt": "05", "outcome": "done|known_bug|skipped", "reason": "…", "files": ["tests/…"]}]}
{"tests": [{"nodeid": "tests/…::test_…", "outcome": "healed|known_bug|env|unresolved", "reason": "…"}]}
```

## 8. Skills, tools, MCP

- 8 skill có sẵn, không thêm cho MVP.
- Quyền bot (`claude-settings.json`, cộng vào `.claude/settings.json`): Edit/Write trong
  `tests/ pages/ components/ api/ fixtures/ data/`, `pytest.ini`, `conftest.py`; Bash/PowerShell chỉ
  `pytest`, `python -m pytest`, `git status`, `git diff`; tool Playwright MCP. Cấm `git add/commit/push`, `gh`, `printenv`, `env`.
- Ở `-p`, tool chưa được cho phép tự bị từ chối.

## 9. Memory

- `AGENT_HOME/state/snapshot.json`: mỗi dòng sheet `{hash, status, outcome, attempts}`.
- `AGENT_HOME/state/develop_sha`: commit `develop` đã hồi quy lần cuối.
- Lần đầu phải tạo mốc: `python -m agent_runner write --baseline` (mọi dòng hiện có coi như đã xử lý) và ghi `develop_sha`
  hiện tại. Thiếu snapshot thì `prepare write` dừng, báo lỗi.
- Lịch sử: `AGENT_HOME/runs/<run_id>/` + log GitHub Actions.

## 10. Security và chốt chặn

Bằng quy tắc: theo `CLAUDE.md`/`AGENTS.md` (không `.env`/`.auth`, `known_bug` không `xfail`, `autotest_` +
cleanup `yield`, không sleep, không sửa source sản phẩm, dữ liệu ngoài là không đáng tin).

Bằng code:

1. Hook `trace.py`: chặn lệnh nguy hiểm, che secret, ghi trace có `run_id`.
2. `claude-settings.json`: quyền theo §8.
3. Giới hạn hạn mức (§5).
4. `guard.py`, không đạt thì không PR:
   - file đổi chỉ trong `tests/ pages/ components/ api/ fixtures/ data/`, hoặc `pytest.ini`/`conftest.py` (cho phép, ghi chú để soát kỹ);
   - không xoá file trong `tests/`; không file cấm (`.env`, `.auth/`, `reports/`, `test-results/`, `__pycache__`, `.pyc`, `.claude/`, `CLAUDE.md`, `AGENTS.md`);
   - dòng thêm mới không có `time.sleep(`, `wait_for_timeout(`, `xfail`;
   - `pytest --collect-only -q` thành công; phiên Claude thành công; `result.json` đúng schema.
5. Chỉ `publish.py` commit (thêm từng file theo đường dẫn), push, mở **draft PR**. Người merge.
6. PAT trong Apps Script: fine-grained, **chỉ repo bot**. Lộ token không chạm được repo chung.
7. Biến môi trường runner (`SB_PASSWORD`…) bot vẫn có thể đọc qua shell; giảm thiểu bằng quyền,
   `trace.py`, `guard`. Chấp nhận rủi ro còn lại.
8. PR mở bằng tài khoản người phụ trách: tiêu đề có tiền tố `[bot]` để phân biệt.

## 11. Cấu trúc

```text
Repo bot sb-test-agent (private)
├── .github/workflows/testing-agent.yml
├── agent_runner/
│   ├── config.py           biến môi trường
│   ├── workspace.py        đưa clone về origin/develop, chép agent-config
│   ├── sheet.py            đọc, chuẩn hoá sheet
│   ├── snapshot.py         so khác, ghi kết quả, số lần thử
│   ├── prepare.py          CLI write / regress / --baseline
│   ├── pytest_results.py   plugin pytest ghi results.json
│   ├── run_agent.py        gọi claude, tách result.json + summary.md
│   ├── guard.py            kiểm tra sau phiên
│   ├── publish.py          nhánh, commit, push, draft PR, cập nhật state
│   ├── claude-settings.json
│   └── tab_modules.json
├── agent-config/           chép vào AGENT_WORK_DIR mỗi job
│   ├── .claude/            agents (7 + testing-agent), skills, hooks/trace.py, settings.json
│   ├── CLAUDE.md  AGENTS.md  SecurityBox-Center-MODULES.md
├── apps-script/Code.gs
├── tests/                  test của agent_runner
├── pytest.ini  requirements.txt  README.md

Máy runner (AGENT_HOME, ví dụ E:\sb-agent)
├── actions-runner\   (+ .env)      ├── state\snapshot.json, develop_sha
├── venv\                           ├── runs\<run_id>\
├── claude-config\                  ├── google-sa.json
└── work\             clone repo chung (AGENT_WORK_DIR)

Repo chung sb-cyber-test: không đổi gì, chỉ nhận PR.
```

`agent-config/` là bản gốc cấu hình agent. Bản `.claude/` trong thư mục làm việc của người phụ trách
đồng bộ tay theo bản này.

## 12. Hạ tầng (một lần)

1. Tạo repo bot private; chép `.claude/` (trừ `traces/`, `settings.local.json`), `CLAUDE.md`, `AGENTS.md`,
   `SecurityBox-Center-MODULES.md` vào `agent-config/`.
2. `AGENT_HOME`: venv Python 3.12 + `requirements.txt` của repo chung + của repo bot; `playwright install chromium`;
   clone repo chung vào `work\`, thêm `.agent-run/` vào `work\.git\info\exclude`.
3. `CLAUDE_CONFIG_DIR=<AGENT_HOME>\claude-config`: đăng nhập `claude`, cài plugin Playwright.
4. Runner cho repo bot, label `lan`, service chạy bằng tài khoản Windows của người phụ trách
   (có sẵn git credential + `gh auth` cho repo chung).
5. `.env` của runner: `AGENT_HOME`, `AGENT_WORK_DIR`, `CLAUDE_CONFIG_DIR`, `SHEET_ID`,
   `GOOGLE_APPLICATION_CREDENTIALS`, `BASE_URL`, `SB_USERNAME`, `SB_PASSWORD`, `TARGET_REPO`, `PYTHONUTF8=1`.
6. Google Cloud: service account, bật Sheets API, chia sẻ sheet quyền **Người xem**.
7. Apps Script: dán `Code.gs`, Script Properties `GITHUB_TOKEN` (PAT chỉ repo bot), `GITHUB_REPO`; cài trigger "Khi chỉnh sửa".

## 13. Sự cố

| Sự cố | Xử lý |
|---|---|
| Dán Pass nhiều dòng | `concurrency` gộp; mỗi lượt tối đa N dòng, phần dư lượt sau |
| Máy tắt | Job chờ ≤ 24 giờ; lịch sau quét bù |
| Hết hạn mức / lượt | `guard` chặn; tăng số lần thử; lượt sau làm lại |
| Agent không trả khối JSON | `guard` không đạt, không PR |
| Agent sửa ngoài vùng | `guard` chặn |
| Chèn chỉ dẫn vào sheet | Lọc cột, `<sheet-data>`, agent chính không ghi, `guard` |
| Người phụ trách đang sửa file trong clone `work\` | Không được: `work\` dành riêng cho bot, job ghi đè thay đổi |
| `agent-config` lệch với `.claude` local | Coi repo bot là bản gốc; đồng bộ tay |

## 14. Lộ trình

Làm agent hoàn chỉnh trước, nghe sự kiện sau. Hết giai đoạn A, agent đã dùng được bằng một lệnh chạy tay;
giai đoạn B chỉ thêm cách gọi lệnh đó tự động, không đổi logic agent.

| Giai đoạn | Nội dung | Task |
|---|---|---|
| A. Agent hoàn chỉnh (chạy tay) | Repo bot + `agent-config`; máy chạy + kiểm chứng cờ CLI | 1–2 |
| | Đọc sheet (kéo khi chạy lệnh), snapshot, prepare write/regress | 3–5 |
| | `testing-agent.md` + `run_agent.py`; chạy thử một case thật | 6 |
| | `guard.py` + `publish.py` | 7–8 |
| | `workspace.py` + lệnh `python -m agent_runner write\|regress`; chạy thử từ đầu tới cuối trên máy | 9 |
| B. Nghe sự kiện | Runner self-hosted + workflow (lịch poll, nightly, nút bấm) | 10 |
| | Apps Script bắn `repository_dispatch` khi đổi trạng thái | 11 |
| Sau MVP | Ghi kết quả ngược về sheet; sổ test chập chờn; trigger từ `sb-cyber-frontend` | — |

## 15. Nghiệm thu

- Đặt `Pass` cho một dòng mới: có draft PR trong repo chung; case có test pass, hoặc FAIL kèm `known_bug(reason)`,
  hoặc bỏ qua có lý do trong mô tả PR.
- Commit làm gãy test trên `develop`: trong ≤ 30 phút có lượt `regress`, chữa hoặc gắn `known_bug`, ra draft PR.
  Không có test gãy thì không gọi Claude.
- Repo chung không có file nào của bot ngoài nội dung PR. PR không có file ngoài vùng cho phép, secret, report.
- `pytest --collect-only -q` sạch. Mỗi lượt có `AGENT_HOME/runs/<run_id>/` và trace có `run_id`.
- Không lượt nào vượt giới hạn; một case không thử quá `AGENT_MAX_ATTEMPTS` lần khi nội dung không đổi.

## 16. Cần chốt trước khi làm

1. [ ] Tên và chủ repo bot (đề xuất `sb-test-agent`, tài khoản của người phụ trách).
2. [ ] Gói subscription cho phép bot tự động chạy bằng tài khoản người phụ trách.
3. [ ] `tab_modules.json`: tab sheet nào ứng với `tests/<module>/` nào.
4. [ ] Giới hạn: `AGENT_MAX_CASES` 10, `AGENT_MAX_TURNS` 80, `timeout-minutes` 120, lịch 30 phút và 22:00.
5. [ ] Tài khoản test SecurityBox riêng cho bot hay dùng chung (xem `TESTING_AGENT_OVERVIEW.md` §4).

## 17. Tham khảo và giả định

- Claude Code: <https://code.claude.com/docs/en/overview> (headless, subagents, skills, hooks, settings)
- Self-hosted runners: <https://docs.github.com/en/actions/hosting-your-own-runners>
- Concurrency: <https://docs.github.com/en/actions/using-jobs/using-concurrency>
- Apps Script installable triggers: <https://developers.google.com/apps-script/guides/triggers/installable>
- Sheets API: <https://developers.google.com/sheets/api>

**Kiểm chứng ở Task 2:** cờ `--agent`, `--settings`, `--max-turns`, `--output-format json` và trường
`subtype`/`is_error`/`result`; `CLAUDE_CONFIG_DIR` cách ly cấu hình cá nhân.
**Kiểm chứng ở Task 10:** đăng nhập Claude, git credential và `gh` dùng được khi runner chạy dạng service.

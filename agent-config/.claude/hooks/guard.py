"""Hook chặn các vi phạm quy tắc kiểm thử của dự án.

PreToolUse (Edit/Write/MultiEdit/NotebookEdit/Bash/PowerShell), chặn bằng exit 2, lý do in ra stderr:
  1. Ghi `xfail` vào tests/: lỗi sản phẩm dùng known_bug, test vẫn FAIL.
  2. Sửa code test khi đang có lượt bàn giao chưa niêm phong (reports/handover/.lock).
  3. Sửa/xoá bộ minh chứng reports/handover/**. Ngoại lệ: analysis.json của lượt chưa niêm phong.
  4. testcase-designer / testcase-reviewer (`guard.py designer` từ frontmatter agent, hoặc agent_type trong
     input): ghi ngoài .agent-run/testcase-drafts/, hay Bash ngoài explore_session / sheet_watch / check_drafts.
Stop: phiên đã sửa tests/ pages/ components/ api/ fixtures/ data/ mà sau lần sửa cuối chưa có
  `REVIEW: PASS` từ test-reviewer thì không cho kết thúc lượt. Đã có 2 lần `REVIEW: FAIL` kể từ lần PASS
  gần nhất thì cho qua (hết 2 vòng sửa, agent báo người dùng lỗi còn lại).

Bash/PowerShell chỉ kiểm theo dấu hiệu (lệnh có thao tác ghi/xoá + đường dẫn), không phân tích đầy đủ cú pháp.
Hook lỗi thì cho qua (exit 0) để không chặn nhầm cả phiên.
"""
from __future__ import annotations

import json
import os
import re
import sys
from pathlib import Path

ROOT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2]).resolve()
HANDOVER = "reports/handover"
LOCK = ROOT / HANDOVER / ".lock"
FROZEN = ("tests/", "pages/", "components/", "api/", "fixtures/", "data/", "config/", "conftest.py", "pytest.ini")
REVIEWED = ("tests/", "pages/", "components/", "api/", "fixtures/", "data/")
XFAIL = re.compile(r"mark\s*\.\s*xfail\b|pytest\s*\.\s*xfail\s*\(|\bxfail\s*=\s*True")
SHELL_WRITE = re.compile(
    r"(?<![-\w])rm\b|\bmv\b|\bcp\b|\bdel\b|\brmdir\b|Remove-Item|Move-Item|Copy-Item|Set-Content|Add-Content"
    r"|Out-File|New-Item|sed\s+-i|\btee\b|write_text|write_bytes|open\([^)]*['\"][wa]|unlink|rmtree|os\.replace|shutil\."
    r"|(?<![0-9&=<>-])>(?![>&=]|>?\s*/dev/null|>?\s*\$null)")
# Lệnh gọi script (đầu lệnh hoặc sau ; & |), không tính chuỗi chỉ nhắc tới tên script trong văn bản.
HANDOVER_CALL = re.compile(r"(^|[;&|]\s*)\S*python\S*\s+\S*scripts/handover\.py\s+(run|seal|verify)\b[^;&|>]*$")
UNLOCK = re.compile(r"(^|[;&|]\s*)\S*python\S*\s+\S*scripts/handover\.py\s+unlock\b")
VERDICT = re.compile(r"(?m)^\s*REVIEW: (PASS|FAIL)\b(?!\s+hoặc)")
# Agent thiết kế/duyệt testcase: chỉ ghi bản nháp, Bash chỉ ba script. Bật bằng hook trong frontmatter agent
# (`guard.py designer`) hoặc khi hook input có agent_type.
DESIGN_AGENTS = {"testcase-designer", "testcase-reviewer"}
DRAFTS = ".agent-run/testcase-drafts/"
DESIGN_CMD = re.compile(r"^\s*\S*python(\.exe)?\s+\S*scripts/(explore_session\.py|sheet_watch\.py\s+--dump|check_drafts\.py)\b[^;&|>`$]*$")


def rel(path: str) -> str:
    p = Path(path)
    if not p.is_absolute():
        p = ROOT / p
    try:
        return p.resolve().relative_to(ROOT).as_posix()
    except ValueError:
        return ""


def norm_cmd(cmd: str) -> str:
    return cmd.replace("\\\\", "/").replace("\\", "/")


def block(reason: str) -> None:
    print(reason, file=sys.stderr)
    sys.exit(2)


def written_text(tool: str, inp: dict) -> str:
    if tool == "Write":
        return inp.get("content") or ""
    if tool == "Edit":
        return inp.get("new_string") or ""
    if tool == "MultiEdit":
        return "\n".join(e.get("new_string") or "" for e in inp.get("edits") or [])
    if tool == "NotebookEdit":
        return inp.get("new_source") or ""
    return ""


def check_handover_path(path: str) -> None:
    if not path.startswith(HANDOVER + "/"):
        return
    parts = path.split("/")
    if len(parts) == 4 and parts[3] == "analysis.json" and not (ROOT / HANDOVER / parts[2] / "SEAL").exists():
        return
    block(f"Chặn: {path} thuộc bộ minh chứng bàn giao, không được sửa/xoá. Chỉ scripts/handover.py ghi ở đây "
          "(agent chỉ ghi analysis.json trước khi seal). Cần xoá lượt thử thì người dùng tự xoá.")


def design_agent(data: dict) -> None:
    tool, inp = data.get("tool_name", ""), data.get("tool_input") or {}
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = rel(inp.get("file_path") or inp.get("notebook_path") or "")
        if not path.startswith(DRAFTS):
            block(f"Chặn: agent thiết kế testcase chỉ ghi vào {DRAFTS} (đang ghi: {path or 'ngoài repo'}).")
    elif tool in ("Bash", "PowerShell"):
        if not DESIGN_CMD.search(norm_cmd(inp.get("command") or "")):
            block("Chặn: agent thiết kế testcase chỉ chạy một lệnh mỗi lần, một trong "
                  "scripts/explore_session.py, scripts/sheet_watch.py --dump, scripts/check_drafts.py.")


def pre_tool(data: dict) -> None:
    tool, inp = data.get("tool_name", ""), data.get("tool_input") or {}
    if "designer" in sys.argv[1:] or data.get("agent_type") in DESIGN_AGENTS:
        design_agent(data)
    if tool in ("Edit", "Write", "MultiEdit", "NotebookEdit"):
        path = rel(inp.get("file_path") or inp.get("notebook_path") or "")
        if not path:
            return
        check_handover_path(path)
        if path.startswith("tests/") and XFAIL.search(written_text(tool, inp)):
            block("Chặn: không dùng xfail trong tests/. Lỗi sản phẩm đã biết: để test FAIL và gắn "
                  "@pytest.mark.known_bug(<HẰNG trong data/>) theo mẫu '<MÃ-LỖI> | <backend|frontend>: <sai gì> | <YYYY-MM-DD>'.")
        if LOCK.exists() and path.startswith(FROZEN):
            block(f"Chặn: đang có lượt bàn giao chưa niêm phong ({LOCK.read_text(encoding='utf-8').strip()}), "
                  "code test bị khoá. Seal lượt đó trước, hoặc người dùng bỏ lượt bằng `scripts/handover.py unlock`.")
        return
    if tool in ("Bash", "PowerShell"):
        cmd = norm_cmd(inp.get("command") or "")
        if UNLOCK.search(cmd):
            block("Chặn: bỏ khoá lượt bàn giao là quyết định của người dùng, người dùng tự chạy `handover.py unlock`.")
        if HANDOVER_CALL.search(cmd):
            return
        if not SHELL_WRITE.search(cmd):
            return
        if HANDOVER in cmd:
            block("Chặn: lệnh ghi/xoá trong reports/handover/. Bộ minh chứng bàn giao chỉ do scripts/handover.py "
                  "ghi; cần xoá lượt thử thì người dùng tự xoá.")
        if "tests/" in cmd and XFAIL.search(cmd):
            block("Chặn: không ghi xfail vào tests/ (dùng known_bug, test vẫn FAIL).")
        if LOCK.exists() and any(re.search(rf"(^|[\s'\"=(]){re.escape(p)}", cmd) for p in FROZEN):
            block("Chặn: đang có lượt bàn giao chưa niêm phong, không sửa code test bằng lệnh shell.")


def strings(node):
    if isinstance(node, str):
        yield node
    elif isinstance(node, dict):
        for v in node.values():
            yield from strings(v)
    elif isinstance(node, list):
        for v in node:
            yield from strings(v)


def edits_review_code(item: dict) -> bool:
    if item.get("type") != "tool_use":
        return False
    tool, inp = item.get("name", ""), item.get("input") or {}
    if tool in ("Edit", "Write", "MultiEdit"):
        return rel(inp.get("file_path") or "").startswith(REVIEWED)
    if tool in ("Bash", "PowerShell"):
        cmd = norm_cmd(inp.get("command") or "")
        return bool(SHELL_WRITE.search(cmd)) and any(p in cmd for p in REVIEWED) and "pytest" not in cmd
    return False


def stop(data: dict) -> None:
    if data.get("stop_hook_active"):
        return
    path = data.get("transcript_path")
    if not path or not Path(path).exists():
        return
    edits, failed, verdicts = [], set(), []
    with open(path, encoding="utf-8") as fh:
        for i, line in enumerate(fh):
            try:
                entry = json.loads(line)
            except ValueError:
                continue
            content = (entry.get("message") or {}).get("content")
            if entry.get("type") == "assistant" and isinstance(content, list):
                edits += [(i, c.get("id")) for c in content if isinstance(c, dict) and edits_review_code(c)]
            elif entry.get("type") == "user":
                if isinstance(content, list):  # lệnh bị chặn/lỗi không tính là đã sửa
                    failed |= {c.get("tool_use_id") for c in content
                               if isinstance(c, dict) and c.get("type") == "tool_result" and c.get("is_error")}
                for text in strings(content):
                    for m in VERDICT.finditer(text):
                        verdicts.append((i, m.group(1)))
    done = [i for i, tool_id in edits if tool_id not in failed]
    if not done:
        return
    last_edit = done[-1]
    after = [v for i, v in verdicts if i > last_edit]
    if after and after[-1] == "PASS":
        return
    # Đã review đủ 2 vòng FAIL kể từ lần PASS gần nhất: hết lượt sửa, lỗi còn lại đã phải báo người dùng.
    last_pass = max((i for i, v in verdicts if v == "PASS"), default=-1)
    if sum(1 for i, v in verdicts if v == "FAIL" and i > last_pass) >= 2:
        return
    reason = ("Đã sửa code test (tests/ pages/ components/ api/ fixtures/ data/) nhưng sau lần sửa cuối "
              + ("test-reviewer trả REVIEW: FAIL" if after else "chưa có REVIEW: PASS từ test-reviewer")
              + ". Gọi agent test-reviewer với danh sách file + nguồn testcase, sửa tới khi PASS "
                "(tối đa 2 vòng); vẫn FAIL thì báo người dùng lỗi còn lại, không báo là xong.")
    print(json.dumps({"decision": "block", "reason": reason}, ensure_ascii=False))


def main() -> None:
    try:
        data = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    except ValueError:
        return
    event = data.get("hook_event_name")
    if event == "PreToolUse":
        pre_tool(data)
    elif event == "Stop":
        stop(data)


if __name__ == "__main__":
    try:
        main()
    except SystemExit:
        raise
    except Exception:  # noqa: BLE001 - hook lỗi không được chặn cả phiên
        sys.exit(0)

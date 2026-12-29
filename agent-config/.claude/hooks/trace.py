"""Claude Code hook: ghi vết (tracing) + chốt chặn bảo mật cho sb-cyber-test.

Đăng ký trong .claude/settings.json cho các sự kiện UserPromptSubmit, PreToolUse, PostToolUse,
SubagentStop và Stop. Claude Code chạy script này mỗi khi sự kiện xảy ra và đưa JSON mô tả
sự kiện qua stdin.

Bốn việc chính:
- Ghi mọi sự kiện (đã che bí mật) vào .claude/traces/<session_id>.jsonl, mỗi dòng một JSON.
- Ghép cặp PreToolUse/PostToolUse để đo thời gian chạy (latency) của từng lần gọi tool.
- Ở Stop/SubagentStop: đọc transcript, cộng số token đã dùng và ước tính chi phí USD.
- Ở PreToolUse: chặn (exit code 2) lệnh shell chạm vào bí mật, git nguy hiểm, và thao tác
  ghi bí mật / time.sleep vào file.

Chỉ dùng thư viện chuẩn. Mọi lỗi nội bộ đều bị nuốt: ghi vết không bao giờ được làm hỏng agent.
Dữ liệu ghi ra được skill trace-report đọc để làm báo cáo phiên làm việc.
"""
from __future__ import annotations

import hashlib
import json
import os
import re
import sys
import time
from pathlib import Path

# Thư mục gốc dự án: lấy từ biến môi trường Claude Code cung cấp; nếu không có thì suy ra từ vị trí
# file này (.claude/hooks/trace.py -> lùi 2 cấp).
PROJECT = Path(os.environ.get("CLAUDE_PROJECT_DIR") or Path(__file__).resolve().parents[2])
TRACE_DIR = PROJECT / ".claude" / "traces"  # nơi chứa file <session>.jsonl
STATE_DIR = TRACE_DIR / ".state"  # trạng thái tạm giữa các lần gọi hook (giờ bắt đầu tool, offset transcript)
MAX_VALUE = 500  # số ký tự tối đa giữ lại cho mỗi chuỗi khi ghi log (tránh file trace phình to)

# Giá USD cho 1 triệu token, theo họ model (khớp theo chuỗi con trong tên model).
# Chỉ là giá tham khảo, cần đối chiếu anthropic.com/pricing trước khi báo cáo chi phí.
PRICING = {
    "opus": {"in": 4.0, "out": 20.0, "cache_read": 0.20},
    "sonnet": {"in": 2.0, "out": 10.0, "cache_read": 0.10},
    "haiku": {"in": 0.10, "out": 0.50, "cache_read": 0.01},
    "fable": {"in": 8.0, "out": 40.0, "cache_read": 0.20},
}

# ---------------------------------------------------------------- che bí mật (redaction)

# Danh sách (regex, chuỗi thay thế) áp lần lượt lên mọi chuỗi trước khi ghi log.
_REDACT = [
    # Header Authorization: "Token xxx" / "Bearer xxx" -> giữ tiền tố, che giá trị
    (re.compile(r"(?i)(authorization\s*[:=]\s*[\"']?(?:token|bearer)\s+)[^\s\"']+"), r"\1***"),
    # Cặp khoá-giá trị kiểu password=..., "token": "...", refresh: ...
    (re.compile(r"(?i)([\"']?(?:password|passwd|secret|api_key|apikey|token|access|refresh)[\"']?\s*[:=]\s*[\"']?)[^\s\"',}]+"), r"\1***"),
    # Biến môi trường của dự án và của Anthropic gán trực tiếp trong lệnh
    (re.compile(r"(?i)\b((?:SB_PASSWORD|SB_USERNAME|ANTHROPIC_[A-Z_]+)\s*=\s*)\S+"), r"\1***"),
    # API key Anthropic
    (re.compile(r"sk-ant-[A-Za-z0-9_\-]+"), "sk-ant-***"),
    # Chuỗi hex 64 ký tự: dạng token knox mà sb-cyber-service trả về khi login
    (re.compile(r"\b[a-f0-9]{64}\b"), "<hex64>"),
]


# Tên khoá trong dict mà giá trị luôn bị thay bằng "***", bất kể nội dung.
SECRET_KEY = re.compile(r"(?i)password|passwd|secret|api_?key|^token$|authorization|cookie")


def redact(text: str) -> str:
    """Áp lần lượt các mẫu trong _REDACT để che bí mật trong một chuỗi."""
    for pattern, repl in _REDACT:
        text = pattern.sub(repl, text)
    return text


def clean(value):
    """Che bí mật và cắt ngắn mọi chuỗi bên trong một giá trị dạng JSON (đệ quy).

    - str: redact rồi cắt còn MAX_VALUE ký tự, ghi chú số ký tự bị bỏ.
    - dict: khoá nhạy cảm (SECRET_KEY) -> "***"; khoá khác thì clean giá trị.
    - list: chỉ giữ 50 phần tử đầu.
    - Kiểu khác (số, bool, None): giữ nguyên.
    """
    if isinstance(value, str):
        value = redact(value)
        return value if len(value) <= MAX_VALUE else value[:MAX_VALUE] + f"...(+{len(value) - MAX_VALUE})"
    if isinstance(value, dict):
        return {k: "***" if SECRET_KEY.search(str(k)) else clean(v) for k, v in value.items()}
    if isinstance(value, list):
        return [clean(v) for v in value[:50]]
    return value

# ---------------------------------------------------------------- chốt chặn bảo mật (security guard)

# Đường dẫn tới .env (trừ .env.example) hoặc thư mục .auth/ (storage state đăng nhập).
SECRET_PATH = re.compile(r"(^|[\s/\\\"'=])\.env(?!\.example)\b|\.auth[/\\]|(^|[\s/\\])\.auth\b")
# Lệnh in biến môi trường / mật khẩu ra màn hình (bash và PowerShell).
SECRET_CMD = re.compile(r"(?i)\b(printenv|env\s*$|Get-ChildItem\s+env:|gci\s+env:|\$env:SB_PASSWORD|\$SB_PASSWORD|echo\s+\$\w*(PASSWORD|TOKEN))")
# git add/commit kèm file không được đưa lên repo (bí mật, report, artifact).
GIT_ADD_FORBIDDEN = re.compile(r"git\s+(add|commit)\b.*(\.env\b|\.auth|reports/|test-results/|__pycache__)")
# git add hàng loạt: dễ vô tình add bí mật/artifact -> bắt add từng file.
GIT_ADD_ALL = re.compile(r"git\s+add\s+(-A|--all|\.)(\s|$)")
# Lệnh git không đảo ngược được: push --force, reset --hard, clean -f.
DESTRUCTIVE = re.compile(r"git\s+(push\s+.*(--force|-f\b)|reset\s+--hard|clean\s+-[a-z]*f)")
# Nội dung chứa bí mật thật: API key Anthropic, token knox (hex64), SB_PASSWORD gán giá trị thật
# (giá trị kiểu ***, <...> hay để trống được cho qua để vẫn viết được tài liệu hướng dẫn).
SECRET_CONTENT = re.compile(r"sk-ant-[A-Za-z0-9_\-]{10,}|\b[a-f0-9]{64}\b|SB_PASSWORD\s*=\s*[\"']?[^\s`'\"*<>]+", re.IGNORECASE)
# Chờ cố định trong test: CLAUDE.md cấm, phải dùng expect() tự chờ.
SLEEP_IN_TEST = re.compile(r"\btime\.sleep\(|\bwait_for_timeout\(")


def guard(event: dict) -> str | None:
    """Kiểm tra một lần gọi tool trước khi chạy. Trả lý do chặn (str), hoặc None để cho phép.

    - Bash/PowerShell: chặn lệnh chạm .env/.auth, in biến bí mật, add/commit file cấm,
      `git add .`/`-A`, và lệnh git phá huỷ.
    - Read/Grep/Glob: chặn đọc .env/.auth.
    - Write/Edit/MultiEdit/NotebookEdit: chặn sửa .env/.auth, ghi bí mật vào file,
      và dùng time.sleep / wait_for_timeout trong file test Python dưới tests/.
    """
    tool = event.get("tool_name", "")
    data = event.get("tool_input") or {}

    if tool in ("Bash", "PowerShell"):
        cmd = data.get("command", "")
        if SECRET_PATH.search(cmd) or SECRET_CMD.search(cmd):
            return "Lệnh chạm .env/.auth hoặc biến bí mật: bị chặn theo CLAUDE.md."
        if GIT_ADD_FORBIDDEN.search(cmd):
            return "Không add/commit .env, .auth, reports/, test-results/, __pycache__."
        if GIT_ADD_ALL.search(cmd):
            return "Không dùng 'git add .' / '-A': add từng file cụ thể."
        if DESTRUCTIVE.search(cmd):
            return "Lệnh git không đảo ngược được: cần người dùng tự chạy."

    if tool in ("Read", "Grep", "Glob"):
        # Grep/Glob dùng "path" hoặc "pattern"; thêm dấu cách đầu để SECRET_PATH khớp được ở đầu chuỗi
        target = str(data.get("file_path") or data.get("path") or data.get("pattern") or "")
        if SECRET_PATH.search(" " + target.replace("\\", "/")):
            return "Không đọc .env/.auth."

    if tool in ("Write", "Edit", "MultiEdit", "NotebookEdit"):
        path = str(data.get("file_path", "")).replace("\\", "/")
        # Gom mọi nội dung sắp ghi: Write (content), Edit (new_string), MultiEdit (edits[].new_string)
        content = data.get("content") or data.get("new_string") or ""
        content += "".join(e.get("new_string", "") for e in data.get("edits", []) or [])
        if SECRET_PATH.search(" " + path):
            return "Không sửa .env/.auth."
        if SECRET_CONTENT.search(content):
            return "Nội dung có token/khoá/mật khẩu: không ghi bí mật vào file."
        if "/tests/" in path and path.endswith(".py") and SLEEP_IN_TEST.search(content):
            return "Không dùng time.sleep / wait_for_timeout trong test: dùng expect() tự chờ."
    return None

# ---------------------------------------------------------------- hàm hỗ trợ ghi vết


def now_ms() -> int:
    """Thời điểm hiện tại tính bằng mili giây (epoch)."""
    return int(time.time() * 1000)


def write(session: str, record: dict) -> None:
    """Nối một bản ghi (kèm thời điểm) vào .claude/traces/<session>.jsonl."""
    TRACE_DIR.mkdir(parents=True, exist_ok=True)
    record.setdefault("run_id", os.environ.get("AGENT_RUN_ID"))
    record = {"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "ts_ms": now_ms(), **record}
    with open(TRACE_DIR / f"{session}.jsonl", "a", encoding="utf-8") as f:
        f.write(json.dumps(record, ensure_ascii=False) + "\n")


def tool_key(event: dict) -> str:
    """Khoá nhận diện một lần gọi tool, dùng để ghép PreToolUse với PostToolUse.

    Ưu tiên tool_use_id; nếu sự kiện không có thì băm SHA-1 (tên tool + input).
    """
    if event.get("tool_use_id"):
        return event["tool_use_id"]
    raw = json.dumps([event.get("tool_name"), event.get("tool_input")], sort_keys=True, default=str)
    return hashlib.sha1(raw.encode()).hexdigest()


def price_for(model: str) -> dict:
    """Bảng giá theo tên model (khớp chuỗi con "opus"/"sonnet"/...); không khớp thì tính theo opus."""
    for family, price in PRICING.items():
        if family in (model or ""):
            return price
    return PRICING["opus"]


def transcript_age_ms(transcript: str | None) -> int | None:
    """Thời gian chạy thật của subagent: hiện tại trừ timestamp đầu tiên trong transcript của nó.

    Khi subagent chạy nền, tool Agent trả về ngay, nên latency đo ở tool_end chỉ là thời gian
    khởi chạy chứ không phải thời gian làm việc.
    """
    from datetime import datetime

    if not transcript or not Path(transcript).is_file():
        return None
    with open(transcript, encoding="utf-8") as f:
        for raw in f:
            try:
                stamp = json.loads(raw).get("timestamp")
            except ValueError:  # dòng hỏng / không phải JSON -> bỏ qua
                continue
            if stamp:
                started = datetime.fromisoformat(stamp.replace("Z", "+00:00")).timestamp()
                return int(time.time() * 1000 - started * 1000)
    return None


def usage_since_last(transcript: str, state_name: str) -> dict | None:
    """Cộng token của các tin nhắn assistant được thêm vào transcript kể từ lần gọi trước.

    - Lưu vị trí byte đã đọc (offset) vào STATE_DIR/<state_name>.offset để lần sau chỉ đọc phần mới,
      nhờ vậy mỗi lượt (turn) chỉ tính token của chính lượt đó.
    - Một message có thể xuất hiện nhiều dòng (mỗi content block một dòng) -> lọc trùng theo message.id.
    - Gom theo model: số lần gọi, input, output, cache_read, cache_write 5 phút / 1 giờ.
    - Chi phí: cache ghi 5 phút = 1.25 x giá input, cache ghi 1 giờ = 2 x giá input.
    Trả {"models": {...}, "cost_usd": tổng}, hoặc None nếu không có transcript / không có dữ liệu mới.
    """
    path = Path(transcript or "")
    if not path.is_file():
        return None
    STATE_DIR.mkdir(parents=True, exist_ok=True)
    state_file = STATE_DIR / f"{state_name}.offset"
    offset = int(state_file.read_text()) if state_file.exists() else 0

    seen, models = set(), {}
    with open(path, "rb") as f:
        f.seek(offset)  # bỏ qua phần đã tính ở lần trước
        for raw in f:
            try:
                entry = json.loads(raw)
            except ValueError:
                continue
            msg = entry.get("message") or {}
            usage = msg.get("usage")
            if entry.get("type") != "assistant" or not usage or msg.get("id") in seen:
                continue
            seen.add(msg.get("id"))
            m = models.setdefault(msg.get("model", "unknown"), {"calls": 0, "input": 0, "output": 0,
                                                                  "cache_read": 0, "cache_write_5m": 0,
                                                                  "cache_write_1h": 0})
            m["calls"] += 1
            m["input"] += usage.get("input_tokens", 0)
            m["output"] += usage.get("output_tokens", 0)
            m["cache_read"] += usage.get("cache_read_input_tokens", 0)
            # Token ghi cache: lấy chi tiết 1h/5m nếu có; không có thì coi toàn bộ là 5 phút
            cc = usage.get("cache_creation") or {}
            w1h = cc.get("ephemeral_1h_input_tokens", 0)
            w5m = cc.get("ephemeral_5m_input_tokens", usage.get("cache_creation_input_tokens", 0) - w1h)
            m["cache_write_5m"] += w5m
            m["cache_write_1h"] += w1h
        state_file.write_text(str(f.tell()))  # nhớ vị trí cuối cho lần sau

    if not models:
        return None
    total = 0.0
    for model, m in models.items():
        p = price_for(model)
        cost = (m["input"] * p["in"] + m["output"] * p["out"] + m["cache_read"] * p["cache_read"]
                + m["cache_write_5m"] * p["in"] * 1.25 + m["cache_write_1h"] * p["in"] * 2) / 1_000_000
        m["cost_usd"] = round(cost, 6)
        total += cost
    return {"models": models, "cost_usd": round(total, 6)}

# ---------------------------------------------------------------- main


def main() -> int:
    """Đọc sự kiện từ stdin, xử lý theo hook_event_name. Trả exit code (0 = cho qua, 2 = chặn tool)."""
    event = json.loads(sys.stdin.buffer.read().decode("utf-8") or "{}")
    name = event.get("hook_event_name", "")
    session = event.get("session_id", "unknown")

    if name == "PreToolUse":
        # 1) Kiểm tra bảo mật: vi phạm thì ghi "blocked" và trả 2 để Claude Code huỷ lần gọi tool
        reason = guard(event)
        if reason:
            write(session, {"event": "blocked", "tool": event.get("tool_name"),
                            "input": clean(event.get("tool_input")), "reason": reason})
            print(reason, file=sys.stderr)
            return 2  # exit 2 = chặn tool, nội dung stderr được đưa lại cho Claude đọc
        # 2) Lưu thời điểm bắt đầu để PostToolUse tính latency
        STATE_DIR.mkdir(parents=True, exist_ok=True)
        (STATE_DIR / f"{tool_key(event)}.start").write_text(str(now_ms()))
        # 3) Ghi bản ghi tool_start (input đã che bí mật)
        data = event.get("tool_input") or {}
        record = {"event": "tool_start", "tool": event.get("tool_name"),
                  "tool_use_id": event.get("tool_use_id"), "input": clean(data)}
        if event.get("tool_name") == "Skill":
            record["skill"] = data.get("skill")  # skill nào được gọi
        if event.get("tool_name") in ("Agent", "Task"):
            record["subagent"] = data.get("subagent_type") or "general-purpose"  # loại subagent được tạo
        if event.get("agent_id"):  # tool được gọi từ bên trong một subagent
            record["agent_id"] = event.get("agent_id")
            record["agent_type"] = event.get("agent_type")
        write(session, record)

    elif name == "PostToolUse":
        # Lấy giờ bắt đầu đã lưu ở PreToolUse -> latency, rồi xoá file trạng thái
        start_file = STATE_DIR / f"{tool_key(event)}.start"
        latency = None
        if start_file.exists():
            latency = now_ms() - int(start_file.read_text())
            start_file.unlink(missing_ok=True)
        # Ghi kết quả: có lỗi không, độ dài output (không ghi nội dung output để tránh lộ dữ liệu)
        resp = event.get("tool_response")
        is_error = isinstance(resp, dict) and bool(resp.get("is_error") or resp.get("error"))
        record = {"event": "tool_end", "tool": event.get("tool_name"),
                  "tool_use_id": event.get("tool_use_id"), "latency_ms": latency,
                  "error": is_error, "output_chars": len(json.dumps(resp, default=str)) if resp else 0}
        if event.get("agent_id"):
            record["agent_id"] = event.get("agent_id")
            record["agent_type"] = event.get("agent_type")
        write(session, record)

    elif name == "UserPromptSubmit":
        # Ghi prompt; phân biệt prompt người dùng gõ với thông báo hệ thống (task-notification của subagent)
        prompt = event.get("prompt", "")
        source = "system" if prompt.lstrip().startswith("<task-notification>") else "user"
        write(session, {"event": "prompt", "source": source, "prompt": clean(prompt)})

    elif name == "SubagentStop":
        # Tìm transcript riêng của subagent; sự kiện không có đường dẫn thì đoán theo cấu trúc thư mục:
        # <transcript chính bỏ .jsonl>/subagents/agent-<agent_id>.jsonl
        agent_tx = event.get("agent_transcript_path")
        if not agent_tx and event.get("agent_id") and event.get("transcript_path"):
            main_tx = Path(event["transcript_path"])
            guess = main_tx.parent / main_tx.stem / "subagents" / f"agent-{event['agent_id']}.jsonl"
            agent_tx = str(guess) if guess.exists() else None
        # Token + chi phí của subagent (offset riêng theo tên file transcript) và thời gian chạy thật
        usage = usage_since_last(agent_tx, f"agent-{Path(agent_tx).stem}") if agent_tx else None
        write(session, {"event": "subagent_stop", "agent_id": event.get("agent_id"),
                        "agent_type": event.get("agent_type"),
                        "duration_ms": transcript_age_ms(agent_tx), "usage": usage})

    elif name == "Stop":
        # Hết một lượt trả lời của agent chính: ghi token + chi phí của lượt đó
        usage = usage_since_last(event.get("transcript_path"), session)
        write(session, {"event": "turn_end", "usage": usage})

    return 0


if __name__ == "__main__":
    try:
        sys.exit(main())
    except SystemExit:
        raise  # giữ nguyên exit code (đặc biệt là 2 = chặn tool)
    except Exception as exc:  # lỗi của hook không bao giờ được làm hỏng agent
        try:
            # Ghi lỗi vào hook-errors.log để debug, rồi vẫn thoát 0 (cho tool chạy bình thường)
            TRACE_DIR.mkdir(parents=True, exist_ok=True)
            with open(TRACE_DIR / "hook-errors.log", "a", encoding="utf-8") as f:
                f.write(f"{time.strftime('%Y-%m-%dT%H:%M:%S')} {type(exc).__name__}: {exc}\n")
        except Exception:
            pass
        sys.exit(0)

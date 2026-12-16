---
name: trace-report
description: Dùng khi cần xem lại một phiên làm việc của agent: đã gửi prompt gì, gọi tool nào với tham số gì, mất bao lâu, tốn bao nhiêu token và tiền; hoặc khi team lead hỏi báo cáo quan sát/truy vết, chi phí AI.
argument-hint: [session id | last] [--prompts]
---

# Báo cáo truy vết phiên: $ARGUMENTS

## Nguồn dữ liệu

| Nguồn | Chứa gì |
|---|---|
| `.claude/traces/<session>.jsonl` (hook ghi) | mỗi bước: `ts`, `event` = `prompt` · `tool_start` (tham số **đã che bí mật**) · `tool_end` (`latency_ms`, `error`, `output_chars`) · `blocked` (lệnh bị hook chặn, `reason`) · `subagent_stop` · `turn_end` (`usage`: token + `cost_usd` theo model, tính sẵn mỗi lượt) |
| Transcript Claude Code `~/.claude/projects/E--MVS-sb-cyber-test/<session>.jsonl` | `message.usage` mỗi lượt gọi model: `input_tokens`, `output_tokens`, `cache_creation_input_tokens`, `cache_read_input_tokens`, `model` |
| `<session>/subagents/*.jsonl` | như trên, cho từng subagent |

Không có `.claude/traces/` nghĩa là hook truy vết chưa bật: báo người dùng, chỉ làm phần token từ transcript.

## Cách làm

1. Chọn phiên: `last` = file `.jsonl` mới nhất trong thư mục transcript (Glob, sắp theo thời gian).
2. Bước và tool: đọc trace log của hook. Đếm số lần gọi, số lỗi, latency trung bình / lớn nhất theo tool; liệt kê 5 bước chậm nhất.
3. Token: cộng `usage` của các dòng `turn_end`/`subagent_stop` trong trace log. Không có thì Grep `"usage"` trong transcript. Một `message.id` có thể lặp nhiều dòng, chỉ tính một lần. Tổng theo model và loại token.
4. Chi phí (USD / 1M token, giá tham khảo, kiểm lại trên trang giá Anthropic trước khi báo cáo chính thức):

   | Model | Input | Output | Cache đọc | Cache ghi 5m / 1h |
   |---|---|---|---|---|
   | claude-opus-5-5 | 4 | 20 | 0.20 | 1.25× / 2× input |
   | claude-sonnet-5-5 | 2 | 10 | 0.10 | 1.25× / 2× input |
   | claude-haiku-5-5 | 0.10 | 0.50 | 0.01 | 1.25× / 2× input |

   Tổng nhanh toàn phiên có thể đối chiếu bằng skill `caveman:caveman-stats`.
5. `--prompts`: in prompt người dùng của phiên, cắt 200 ký tự mỗi prompt.

## Bảo mật

Trước khi in bất cứ thứ gì từ trace/transcript: che token knox (64 ký tự hex), `Authorization: Token ...`, giá trị `password`/`secret`/`token` trong JSON, nội dung `.env`. Không in nguyên văn kết quả tool dài; tóm tắt.

## Đầu ra

1. Tổng quan: thời lượng, số lượt prompt, số lần gọi model, số tool call, số lỗi.
2. Bảng token và chi phí theo model.
3. Bảng tool: lần gọi | lỗi | trung bình ms | lớn nhất ms.
4. Bước chậm nhất và lỗi (tham số đã che).
5. Subagent: tên, số lần gọi model, token.

---
name: i18n-sync
description: Dùng khi Page Object hoặc test cần chuỗi giao diện (VI/EN) chưa có trong data/i18n.py, khi t("key") báo KeyError, hoặc giao diện đổi chữ làm test fail.
argument-hint: <key hoặc chuỗi hiển thị> [đường dẫn sb-cyber-frontend]
---

# Đồng bộ chuỗi giao diện: $ARGUMENTS

`data/i18n.py` có `_STRINGS = {"vi": {...}, "en": {...}}` và hàm `t(key, locale=None)`. Key phải khớp key frontend.

## 1. Tìm nguồn

Ưu tiên theo thứ tự:

1. **Repo frontend** `sb-cyber-frontend/src/locales/{vi,en}.json`. Repo không nằm trong workspace: hỏi người dùng đường dẫn (thường `../sb-cyber-frontend`). Grep giá trị hoặc key trong 2 file JSON; key lồng nhau viết dạng chấm `menu.tenant.title`.
2. **Giao diện thật** khi không có repo: skill `discover-locators` (Playwright MCP snapshot) ở cả 2 ngôn ngữ (đổi `locale` trong localStorage hoặc menu ngôn ngữ). Đặt key theo dạng frontend và ghi comment `# chép từ giao diện thật <ngày>`.

## 2. Tìm key còn thiếu

Grep `t\("([^"]+)"` trong `pages/`, `components/`, `tests/`; so với key trong `_STRINGS`. Liệt kê key thiếu ở một hoặc cả hai ngôn ngữ.

## 3. Thêm vào `data/i18n.py`

- Thêm cả `vi` và `en`, giữ nhóm theo màn hình như file hiện có.
- Không đổi giá trị key đã có trừ khi giao diện thật đã đổi; nếu đổi, Grep các test dùng key đó và báo người dùng.
- Không hard-code chuỗi trong `pages/` hay `tests/`.

## 4. Kiểm tra

`.venv\Scripts\python.exe -c "from data.i18n import t; print(t('<key>','vi'), '|', t('<key>','en'))"` rồi `pytest --collect-only -q`.

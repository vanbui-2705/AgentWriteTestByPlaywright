---
name: discover-locators
description: Dùng khi cần locator cho một route/màn hình SecurityBox Center chưa có Page Object, hoặc locator hiện tại sai, DOM thay đổi, không biết phần tử tên gì trên giao diện.
argument-hint: <route, ví dụ /tenants> [tên khối giao diện]
---

# Khảo sát locator cho: $ARGUMENTS

Dùng Playwright MCP `sb-browser` (`mcp__sb-browser__*`, khai báo ở `.mcp.json`) để nhìn giao diện thật, rồi đề xuất
locator cho `pages/<module>_page.py`.

## 1. Đăng nhập

Mục này là cách đăng nhập chung cho mọi agent dùng `sb-browser` (locator-scout, test-healer, api-explorer,
testcase-designer).

1. Chạy `.venv/Scripts/python.exe scripts/explore_session.py`. Script đăng nhập bằng tài khoản trong `.env` (qua
   `config.settings`, không in ra), dùng lại phiên cũ nếu token còn hạn, ghi phiên vào `.auth/explore.json`.
   - `EXPLORE_READY {"base_url": ..., "reused": ...}`: lấy `base_url`.
   - Mã 2 (thiếu tài khoản) hoặc 1 (đăng nhập lỗi, server không lên): dừng, báo người gọi đúng dòng lỗi (lỗi môi
     trường).
2. `browser_close` (trình duyệt chỉ nạp phiên khi mở mới), rồi `browser_navigate` tới `base_url` + route.
3. Trang chuyển về `/login` giữa chừng: làm lại bước 1–2 một lần; vẫn bị thì dừng, báo lỗi môi trường.

**Không đọc `.env`, `.auth/`, không gõ mật khẩu vào trang.** `sb-browser` là một trình duyệt dùng chung cho cả
phiên: mỗi lúc chỉ một agent dùng.

## 2. Chụp cấu trúc

- `browser_snapshot` lấy cây accessibility (role + name). Đây là nguồn chính.
- `browser_wait_for` chờ bảng/dữ liệu tải xong trước khi snapshot; không dùng chờ cố định.
- Mở dialog, dropdown, tab cần khảo sát bằng `browser_click`, snapshot lại. **Chỉ thao tác chỉ-đọc**: không bấm Lưu/Xoá/Tạo trên dữ liệu thật.
- `browser_take_screenshot` khi cần xác nhận vị trí.

## 3. Chọn locator (thứ tự ưu tiên AGENTS.md)

1. `get_by_role(role, name=t("key"))`
2. `get_by_placeholder(t("key"))`, `get_by_text(t("key"))`, `get_by_label`
3. class Element Plus ổn định: `.el-table`, `.el-dialog`, `.el-message-box`, `.el-pagination`, `.el-select-dropdown`
4. cấu trúc DOM — chỉ khi không còn cách, ghi chú lý do

Mọi chuỗi giao diện đi qua `t()`. Key chưa có trong `data/i18n.py` thì dùng skill `i18n-sync`.

## 4. Đối chiếu code hiện có

- `pages/`, `components/`: phần tử đã có locator chưa? Phần tử xuất hiện ở nhiều route thì đặt vào `components/`.
- Mẫu tham khảo: `pages/tenant_page.py` (docstring module ghi lại kết quả khảo sát).

## 5. Đầu ra

1. Bảng: phần tử | locator đề xuất | key i18n | ghi chú.
2. Đoạn code Page Object (kế thừa `BasePage`, có `PATH`) sẵn để dán.
3. Docstring module ghi ngày khảo sát và điểm bất thường (ví dụ: nút không có accessible name).

Đóng trình duyệt bằng `browser_close` khi xong.

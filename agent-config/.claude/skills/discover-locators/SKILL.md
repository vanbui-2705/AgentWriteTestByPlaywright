---
name: discover-locators
description: Dùng khi cần locator cho một route/màn hình SecurityBox Center chưa có Page Object, hoặc locator hiện tại sai, DOM thay đổi, không biết phần tử tên gì trên giao diện.
argument-hint: <route, ví dụ /tenants> [tên khối giao diện]
---

# Khảo sát locator cho: $ARGUMENTS

Dùng Playwright MCP (`mcp__plugin_playwright_playwright__*`) để nhìn giao diện thật, rồi đề xuất locator cho `pages/<module>_page.py`.

## 1. Đăng nhập

- Mở `browser_navigate` tới `<BASE_URL>/login` (lấy BASE_URL trong `config/settings.py` hoặc hỏi người dùng; server nội bộ, chứng chỉ tự ký).
- **Không đọc `.env`, không gõ mật khẩu hộ.** Nhờ người dùng tự đăng nhập trên cửa sổ trình duyệt MCP, hoặc tự điền nếu người dùng dán thông tin vào chat và đồng ý.
- Sau khi vào được, `browser_navigate` tới route cần khảo sát.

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

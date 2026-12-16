---
name: api-client-gen
description: Dùng khi cần gọi API của sb-cyber-service trong test (chuẩn bị dữ liệu, cleanup, test API) mà api/ chưa có client cho module đó, hoặc không biết endpoint/payload.
argument-hint: <module> [route giao diện] [đường dẫn sb-cyber-service]
---

# Tạo API client cho: $ARGUMENTS

## 1. Tìm endpoint

Ưu tiên theo thứ tự:

1. **Repo backend** `sb-cyber-service` (Django + DRF + knox). Không có trong workspace: hỏi đường dẫn. Grep `urls.py` (`path(`, `router.register`) và ViewSet/serializer tương ứng để biết method, field bắt buộc, phân trang.
2. **Bắt request từ giao diện**: Playwright MCP mở route (đăng nhập như skill `discover-locators`), thao tác chỉ-đọc, rồi `browser_network_requests` để lấy method, path, status. Xem body bằng `browser_network_request`. **Không chép header `Authorization`, token, cookie vào code hay chat.**
3. `SecurityBox-Center-MODULES.md` mục API liên quan.

Ghi chú: path thay số id bằng `<id>`; query lọc/phân trang; khoá JSON trả về (`results`, `count`…).

## 2. Viết `api/<module>_api.py`

Theo mẫu `api/tenant_api.py`:

- kế thừa `BaseApi` (`api/base_api.py`), header `Token` có sẵn;
- helper `_json(resp)` assert status rồi trả JSON;
- phương thức đọc trước (`list_*`, `get_*`), phương thức ghi (`create_*`, `delete_*`) chỉ khi test cần;
- tham số tên rõ ràng, không nhận dict thô nếu tránh được;
- export trong `api/__init__.py`.

## 3. Fixture (nếu tạo dữ liệu)

`fixtures/<module>.py`: tạo dữ liệu tên `autotest_<...>`, `yield`, xoá trong cleanup kể cả khi test fail. Đăng ký trong `pytest_plugins` của `conftest.py`.

## 4. Kiểm tra

- Test api nhỏ với marker `[pytest.mark.<module>, pytest.mark.api, pytest.mark.p2]`, chạy `pytest -m api tests/<module>`.
- `pytest --collect-only -q`.

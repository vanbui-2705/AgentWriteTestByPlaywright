---
name: heal-failing-test
description: Dùng khi một test pytest/Playwright trong sb-cyber-test bị fail, timeout, locator không tìm thấy, hoặc người dùng hỏi "sao test này đỏ" và muốn sửa.
argument-hint: <nodeid, ví dụ tests/tenants/test_tao_don_vi_03.py>
---

# Chữa test fail: $ARGUMENTS

Mục tiêu: chỉ ra test fail **ở bước nào** và **lỗi nằm ở đâu**: test (locator, timing, dữ liệu), frontend, backend hay môi trường. Không sửa assertion cho xanh.

## 1. Tái hiện

```powershell
.venv\Scripts\python.exe -m pytest <nodeid> --tracing retain-on-failure --screenshot only-on-failure -x
```

- Test bị skip vì thiếu `SB_PASSWORD` thì dừng, báo người dùng. Không đọc `.env`.
- Ghi lại dòng lỗi ngắn nhất quyết định (message + file:line).

## 2. Thu bằng chứng

- `Glob test-results/**/test-failed-*.png` rồi Read ảnh để xem màn hình lúc fail.
- Trace: `test-results/<test>/trace.zip`. Giải nén vào scratchpad, Grep `"error"` / `"apiName"` trong file `*.trace` để thấy action cuối và lỗi; hoặc nhờ người dùng mở `playwright show-trace <zip>`.
- So với giao diện hiện tại: dùng skill `discover-locators` (Playwright MCP snapshot) cho route đó.

## 3. Khoanh vùng: lỗi nằm ở đâu

Trả lời theo thứ tự, dừng ở câu đầu tiên có bằng chứng:

1. **Request API của bước fail** — trong trace (file `*.network` sau khi giải nén: URL, method, status, body) hoặc `browser_network_requests` khi tái hiện bằng MCP. Gọi lại endpoint đó bằng client trong `api/` (fixture `auth_token`) để có dữ liệu đối chiếu. Không in header `Authorization`, token, mật khẩu.
2. **Console trình duyệt** — `browser_console_messages`: lỗi JS, `TypeError`, lỗi render Vue.
3. **Giao diện** — ảnh fail + snapshot hiện tại.

| Bằng chứng | Nơi lỗi | Sửa |
| --- | --- | --- |
| API trả 5xx; 4xx với request hợp lệ; body sai so với testcase (thiếu trường, số liệu sai, sort/filter không áp dụng ở server); request treo quá lâu | **backend** (`sb-cyber-service`) | không sửa test; để FAIL, gắn `known_bug("backend: <endpoint> <status/sai gì>, <ngày>")` |
| API trả đúng nhưng giao diện hiển thị sai (số khác body, cột sai, sort/filter/phân trang phía client sai); lỗi JS trong console; nút không gửi request; gửi sai tham số | **frontend** (`sb-cyber-frontend`) | không sửa test; để FAIL, gắn `known_bug("frontend: <màn hình> <sai gì>, <ngày>")` |
| Locator không khớp, đổi tên/role, strict mode nhiều phần tử | **test – locator** | sửa trong `pages/`/`components/`, không sửa trong test |
| Phần tử xuất hiện muộn, chưa chờ response | **test – timing** | `expect(...)` hoặc `page.expect_response`; **cấm** `time.sleep`, `wait_for_timeout` |
| Phụ thuộc dữ liệu test khác, thiếu cleanup, server không có dữ liệu cần thiết | **dữ liệu** | sửa fixture `yield` + tiền tố `autotest_`; thiếu dữ liệu nền thì `skip` kèm lý do |
| Chuỗi giao diện đổi | **i18n** | skill `i18n-sync` |
| Không kết nối được `192.168.120.165`, lỗi chứng chỉ, đăng nhập lỗi cho mọi test | **môi trường** | không sửa gì; báo người dùng |

Assertion sai so với cột "Mục tiêu" của testcase là **lỗi test**, sửa assertion theo testcase; không sửa assertion chỉ để cho xanh. Không chắc frontend hay backend thì ghi cả hai bằng chứng và hỏi người dùng trước khi gắn known_bug. Không dùng `xfail`: lỗi sản phẩm phải hiện FAIL kèm ảnh trong báo cáo.

## 4. Kiểm lại

- Chạy lại nodeid 2 lần liền (bắt flaky).
- `.venv\Scripts\python.exe -m pytest --collect-only -q` để chắc không vỡ import.
- Báo cáo mỗi test một dòng:

  | Test | Bước fail (file:line) | Nơi lỗi | Bằng chứng | Đã làm | Chạy lại |
  | --- | --- | --- | --- | --- | --- |
  | `test_tim_kiem_duong_dan_126` | `pages/tenant_page.py:210` chờ bảng | backend | `GET /api/v1/urls/?search=a` 500 | gắn known_bug | fail ×2 (lỗi sản phẩm) |

  Lỗi frontend/backend: thêm một đoạn mô tả đủ để dán vào ticket (màn hình, bước tái hiện, mong đợi theo testcase, thực tế, endpoint/status).

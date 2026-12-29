---
name: heal-failing-test
description: Dùng khi một test pytest/Playwright trong sb-cyber-test bị fail, timeout, locator không tìm thấy, hoặc người dùng hỏi "sao test này đỏ" và muốn sửa.
argument-hint: <nodeid, ví dụ tests/tenants/test_tao_don_vi_03.py>
---

# Chữa test fail: $ARGUMENTS

Mục tiêu: chỉ ra test fail **ở bước nào** và **lỗi nằm ở đâu**: test (locator, timing, dữ liệu), frontend, backend hay môi trường. Không sửa assertion cho xanh.

**Không dùng trong lượt bàn giao** (skill `handover`): lượt đó code đã chốt, chỉ ghi nhận. Test fail trong bàn giao được chữa ở lượt regress sau, rồi bàn giao lại.

## 1. Tái hiện

```powershell
.venv\Scripts\python.exe -m pytest <nodeid> --tracing retain-on-failure --screenshot only-on-failure -x
```

- Test bị skip vì thiếu `SB_PASSWORD` thì dừng, báo người dùng. Không đọc `.env`.
- Ghi lại dòng lỗi ngắn nhất quyết định (message + file:line).

## 2. Thu bằng chứng

- Fail đến từ lượt bàn giao: minh chứng có sẵn ở `reports/handover/<run_id>/evidence/<module>/<stt>/` (ảnh từng bước, video, trace, `result.json`). Đọc ở đó trước, rồi mới tái hiện.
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
| API trả 5xx; 4xx với request hợp lệ; body sai so với testcase (thiếu trường, số liệu sai, sort/filter không áp dụng ở server); request treo quá lâu | **backend** (`sb-cyber-service`) | không sửa test; để FAIL, gắn `known_bug` (mẫu bên dưới) |
| API trả đúng nhưng giao diện hiển thị sai (số khác body, cột sai, sort/filter/phân trang phía client sai); lỗi JS trong console; nút không gửi request; gửi sai tham số | **frontend** (`sb-cyber-frontend`) | không sửa test; để FAIL, gắn `known_bug` (mẫu bên dưới) |
| Locator không khớp, đổi tên/role, strict mode nhiều phần tử | **test – locator** | sửa trong `pages/`/`components/`, không sửa trong test |
| Phần tử xuất hiện muộn, chưa chờ response | **test – timing** | `expect(...)` hoặc `page.expect_response`; **cấm** `time.sleep`, `wait_for_timeout` |
| Phụ thuộc dữ liệu test khác, thiếu cleanup, server không có dữ liệu cần thiết | **dữ liệu** | sửa fixture `yield` + tiền tố `autotest_`; thiếu dữ liệu nền thì `skip` kèm lý do |
| Chuỗi giao diện đổi | **i18n** | skill `i18n-sync` |
| Không kết nối được server (`BASE_URL`), lỗi chứng chỉ, đăng nhập lỗi cho mọi test | **môi trường** | không sửa gì; báo người dùng |

Lý do `known_bug` theo một mẫu để biên bản bàn giao tách được cột:

```text
<MÃ-LỖI> | <backend|frontend>: <endpoint status hoặc màn hình> <sai gì> | <YYYY-MM-DD>
```

- `MÃ-LỖI`: mã ticket; chưa có ticket thì ghi `chưa có ticket`.
- Ví dụ: `chưa có ticket | backend: GET /api/v1/urls/?search=a trả 500 | 2026-12-18`.
- Đặt lý do thành hằng số trong `data/<module>_data.py`, test gọi `known_bug(<HẰNG_SỐ>)`.

Assertion sai so với cột "Mục tiêu" của testcase là **lỗi test**, sửa assertion theo testcase; không sửa assertion chỉ để cho xanh. Không chắc frontend hay backend thì ghi cả hai bằng chứng và hỏi người dùng trước khi gắn known_bug. Không dùng `xfail`: lỗi sản phẩm phải hiện FAIL kèm ảnh trong báo cáo.

## 4. Kiểm lại

- Chạy lại nodeid 2 lần liền (bắt flaky).
- Có sửa file: tự gọi Agent `test-reviewer` với file đã sửa, lý do sửa và dòng testcase (nếu có) để kiểm assertion
  không bị nới. `REVIEW: FAIL` thì chưa báo xong. Đang chạy trong vai `test-healer` (không gọi được Agent): ghi dòng
  `REVIEW_NEEDED: <file> | lý do sửa: ...` cho người gọi.
- `.venv\Scripts\python.exe -m pytest --collect-only -q` để chắc không vỡ import.
- Báo cáo mỗi test một dòng:

  | Test | Bước fail (file:line) | Nơi lỗi | Bằng chứng | Đã làm | Chạy lại |
  | --- | --- | --- | --- | --- | --- |
  | `test_tim_kiem_duong_dan_126` | `pages/tenant_page.py:210` chờ bảng | backend | `GET /api/v1/urls/?search=a` 500 | gắn known_bug | fail ×2 (lỗi sản phẩm) |

  Lỗi frontend/backend: thêm một đoạn mô tả đủ để dán vào ticket (màn hình, bước tái hiện, mong đợi theo testcase, thực tế, endpoint/status).

---
name: add-module-test
description: Thêm test tự động cho một module SecurityBox Center (UI và/hoặc API) theo đúng cấu trúc pages/components/api/fixtures/data/tests. Dùng khi người dùng yêu cầu viết test cho module, route hoặc tính năng mới.
argument-hint: <tên module hoặc route> [ui|api|both]
---

# Thêm test cho module: $ARGUMENTS

Làm theo thứ tự. Không bỏ bước.

## 1. Xác định phạm vi

- Tra `SecurityBox-Center-MODULES.md`: route, nhóm sidebar, mức ưu tiên (P0/P1/P2), API liên quan.
- Đặt tên module dạng `snake_case` (ví dụ `users`, `network_risk`). Đây là tên thư mục test, tên marker và hậu tố file hỗ trợ.
- Nếu chưa rõ test case cần viết, liệt kê danh sách đề xuất và hỏi người dùng trước khi code.

## 2. Tìm thứ đã có

Tìm trước khi tạo mới:

- `pages/` — đã có Page Object cho route chưa?
- `components/` — dialog, toast, user menu, bảng/phân trang dùng chung.
- `api/` — client cho module; `BaseApi` cung cấp `get/post/put/patch/delete` và header `Token`.
- `fixtures/` — `authed_page`, `auth_token`, `auth_api`, `api_request`.
- `data/i18n.py` — key chuỗi giao diện đã có.

## 3. Tạo lớp hỗ trợ (chỉ phần còn thiếu)

| Thành phần | File | Ghi chú |
|---|---|---|
| Page Object | `pages/<module>_page.py` | kế thừa `BasePage`, có `PATH`, chứa toàn bộ locator; export trong `pages/__init__.py` |
| Component dùng chung | `components/<tên>.py` | chỉ khi phần tử xuất hiện ở nhiều route |
| API client | `api/<module>_api.py` | kế thừa `BaseApi`; export trong `api/__init__.py` |
| Fixture | `fixtures/<module>.py` | fixture tạo dữ liệu dùng `yield` + cleanup; thêm `"fixtures.<module>"` vào `pytest_plugins` trong `conftest.py` |
| Dữ liệu | `data/<module>_data.py` | giá trị nhập, URL, pattern; tên dữ liệu tạo ra bắt đầu bằng `autotest_` |
| Chuỗi UI | `data/i18n.py` | key chép đúng từ `sb-cyber-frontend/src/locales/*.json` |

## 4. Viết test

- Mỗi dòng bảng testcase = một file, một hàm: `tests/<module>/test_<ten_testcase>_<stt>.py` với `def test_<ten_testcase>_<stt>`. Tên testcase tiếng Việt bỏ dấu, `snake_case`; STT 2 chữ số. Tên file phải duy nhất trong `tests/` (trùng thì thêm `<module>_` sau `test_`). Mẫu: `tests/inspection_statistics/`.
- Đầu file: docstring `"""Case <stt>: <mục tiêu>."""` + `pytestmark = [pytest.mark.<module>, pytest.mark.<ui|api>, pytest.mark.<p0|p1|p2>]`, thêm `pytest.mark.smoke` nếu đúng loại.
- Khai báo marker mới trong `pytest.ini` **trước** khi dùng.
- UI dùng `authed_page`; chỉ login qua UI khi đang test chính luồng login.
- Assertion UI dùng `expect(...)`. Không `sleep`, không selector trong file test.
- Test UI chụp minh chứng từng bước bằng fixture `evidence`: mỗi dòng trong cột "Các bước" của testcase là một lời gọi, đặt **sau** thao tác và `expect` của bước đó, nhãn chép theo testcase:

  ```python
  def test_tao_don_vi_03(authed_page, evidence):
      tenants = TenantPage(authed_page).open()
      evidence.step("Bước 1: Mở trang Đơn vị")
      tenants.open_create_dialog()
      evidence.step("Bước 2: Bấm Thêm mới")
      ...
  ```

  Ảnh vào `evidence/<module>/<stt>/step-NN.png` của lượt bàn giao; chạy thường (không có `EVIDENCE_DIR`) thì `step` không làm gì. Không chụp ảnh bằng `page.screenshot` trong test. Test API không dùng `evidence`.
  (`fixtures/evidence.py` chưa có: thiếu thì vẫn viết lời gọi, báo người dùng là cần fixture.)
- Test độc lập thứ tự chạy.
- Lỗi sản phẩm đã biết: để test FAIL, gắn `@pytest.mark.known_bug(<HẰNG_SỐ>)`, hằng số đặt trong `data/<module>_data.py` theo mẫu `<MÃ-LỖI> | <backend|frontend>: <sai gì> | <YYYY-MM-DD>` (chưa có ticket thì ghi `chưa có ticket`). Không dùng `xfail`, kể cả `request.applymarker(pytest.mark.xfail(...))`; ảnh chụp lúc fail do hook `conftest.py` tự nhúng vào báo cáo.
- `skip` chỉ khi không chạy được: thiếu dữ liệu nền, tài khoản thiếu quyền, thao tác sẽ thay đổi dữ liệu thật. Lý do skip ghi rõ điều kiện thiếu.

## 5. Kiểm tra

```powershell
pytest tests/<module> -v
pytest --collect-only -q
```

- Test skip vì thiếu `SB_PASSWORD` → báo rõ cho người dùng, không coi là pass.
- `git status`: không có `.env`, `.auth/`, `reports/`, `test-results/`.
- Cập nhật `README.md` (mục test hiện có / marker) nếu thêm fixture dùng chung, marker hoặc quy ước mới.

## 5b. Review tự động (bắt buộc, không chờ người dùng yêu cầu)

Ngay sau khi test chạy xong, tự gọi Agent `subagent_type: "test-reviewer"` với: danh sách file đã tạo/sửa và nguồn
testcase (đường dẫn bảng Excel/MD, `.agent-run/testcases.md`, hoặc dán nguyên dòng testcase người dùng đưa).

- `REVIEW: FAIL`: sửa đúng các lỗi reviewer liệt kê, chạy lại test, gọi reviewer lần nữa. Tối đa 2 vòng; vẫn FAIL thì
  báo người dùng nguyên văn các dòng lỗi, không báo là xong.
- Đang chạy trong vai `test-writer` (không gọi được Agent): bỏ qua mục này, trả dòng `REVIEW_NEEDED` cho người gọi.

## 6. Báo cáo

Tóm tắt: file đã tạo/sửa, số test, kết quả chạy (pass / fail kèm lỗi sản phẩm / skip kèm lý do), kết quả review
(`REVIEW: PASS`/`REVIEW: FAIL` + lỗi còn lại + bảng đối chiếu bước/kết quả mong muốn), test case còn thiếu.

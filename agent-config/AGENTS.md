# Quy tắc làm việc cho agent

## Phạm vi

Các quy tắc này áp dụng cho toàn bộ repository. Đây là bộ test tự động Python dùng `pytest` và Playwright. Các file Playwright TypeScript được tạo mặc định không thuộc test suite chính; chỉ sửa chúng khi người dùng yêu cầu rõ ràng.

## Tổ chức theo module nghiệp vụ

- Lấy module nghiệp vụ làm trục tổ chức chính: mọi test của module nằm trong `tests/<module>/`, cả UI lẫn API.
- Không tạo thư mục dùng chung như `tests/api/` cho các test thuộc một module cụ thể.
- Tên file test phải duy nhất trong toàn bộ `tests/` (thư mục test không có `__init__.py`, trùng tên là lỗi thu thập).

### Đặt tên theo bảng testcase

Mỗi dòng trong bảng testcase (cột STT, Màn hình, Tên testcase…) tương ứng **một file, một hàm test**:

```text
tests/<module>/test_<ten_testcase>_<stt>.py   →   def test_<ten_testcase>_<stt>(...)
```

- `<ten_testcase>`: tên testcase hoặc tên khối giao diện được kiểm tra, viết tiếng Việt **bỏ dấu**, chữ thường, `snake_case` (`đ` → `d`). Rút gọn còn các từ chính, bỏ phần lặp lại tên màn hình.
- `<stt>`: số thứ tự trong bảng testcase, luôn 2 chữ số (`01`, `05`, `11`). STT giúp đối chiếu ngược với bảng; số bị bỏ qua nghĩa là testcase đó chưa tự động hoá.
- Tên hàm test trùng tên file (không có `.py`).
- Dòng đầu file là docstring `"""Case <stt>: <mục tiêu ngắn gọn>."""`.
- Loại test xác định bằng marker `ui` hoặc `api`, không dùng hậu tố tên file.
- Nếu tên file trùng với module khác, thêm tên module vào sau `test_`: `test_<module>_<ten_testcase>_<stt>.py`.

Ví dụ (module `inspection_statistics`):

```text
tests/inspection_statistics/
├── test_lo_hong_thiet_bi_theo_dot_01.py         # Case 01: biểu đồ lỗ hổng thiết bị theo đợt
├── test_bao_cao_11.py                           # Case 11: tạo báo cáo
└── test_thong_ke_nguy_co_an_toan_thong_tin_14.py
```

```python
"""Case 11: create an inspection statistics report and verify it exists."""

import pytest

pytestmark = [pytest.mark.inspection_statistics, pytest.mark.ui, pytest.mark.p2]


def test_bao_cao_11(inspection_dashboard, ...):
    ...
```

Các module viết trước quy tắc này (`auth`, `network_risk`, `website_risk`) đang dùng dạng cũ `test_<feature>_{ui,api}.py`; giữ nguyên cho tới khi có bảng testcase để đổi tên, không trộn hai kiểu trong cùng một module.

## Trách nhiệm của từng thư mục

- `tests/`: chỉ chứa kịch bản, hành vi cần kiểm tra và assertion.
- `pages/`: Page Object và locator gắn với một route.
- `components/`: locator và thao tác UI dùng lại trên nhiều trang.
- `api/`: client HTTP theo module, kế thừa `BaseApi` khi phù hợp.
- `fixtures/`: chuẩn bị và dọn dẹp trạng thái test; fixture tạo dữ liệu phải dùng `yield` để cleanup.
- `data/`: dữ liệu đầu vào, URL, mẫu và chuỗi giao diện; tránh hard-code chúng trong test.
- `config/`: nguồn cấu hình runtime duy nhất; đọc cấu hình qua `config.settings`, không đọc `.env` trực tiếp ở module khác.

## Quy tắc viết test

1. Tìm Page Object, component, API client, fixture và dữ liệu có sẵn trước khi tạo mới.
2. Đặt locator trong `pages/` hoặc `components/`, không đặt CSS/XPath trực tiếp trong test.
3. Ưu tiên locator theo thứ tự: role, placeholder/text qua `data.i18n.t()`, class ổn định, cuối cùng mới dùng cấu trúc DOM.
4. Dùng Playwright `expect(...)` để tự chờ; không dùng sleep cố định.
5. Chỉ đăng nhập bằng UI khi kiểm tra chính luồng đăng nhập. Module khác dùng `authed_page` hoặc chuẩn bị trạng thái qua API.
6. Dữ liệu do test tạo phải có tiền tố `autotest_` và được dọn dẹp kể cả khi test thất bại.
7. Mỗi file khai báo marker module, loại test (`ui` hoặc `api`) và mức ưu tiên, ví dụ `[pytest.mark.auth, pytest.mark.ui, pytest.mark.p0]`; thêm `smoke` khi phù hợp.
8. Fixture mới được đặt trong `fixtures/<module>.py` và đăng ký trong `conftest.py`. Fixture ghi đè `pytest-playwright` phải được import trực tiếp trong `conftest.py`.
9. Giữ test độc lập về thứ tự chạy; một test không được dựa vào dữ liệu hoặc side effect của test trước.

## Quy trình thêm module

1. Đọc `SecurityBox-Center-MODULES.md` để xác định route, mức ưu tiên và phạm vi module.
2. Tạo hoặc mở rộng các lớp hỗ trợ cần thiết trong `pages/`, `components/`, `api/`, `fixtures/` và `data/`.
3. Viết test trong `tests/<module>/`, mỗi testcase một file đặt tên theo mục "Đặt tên theo bảng testcase".
4. Khai báo marker mới trong `pytest.ini` trước khi sử dụng.
5. Chạy test đích trước, sau đó thu thập toàn bộ suite để phát hiện lỗi import hoặc trùng tên.

## Tiêu chí hoàn thành

Một thay đổi test chỉ hoàn thành khi:

- Test nằm đúng module và không làm rò rỉ locator, cấu hình hoặc logic chuẩn bị vào file test.
- Test đích chạy pass, skip có lý do rõ ràng (thiếu dữ liệu, thiếu quyền, thao tác phá dữ liệu thật), hoặc FAIL do lỗi sản phẩm đã gắn `known_bug(reason)`. Không dùng `xfail`.
- `pytest --collect-only` thu thập được toàn bộ suite.
- Đã qua agent `test-reviewer` (đối chiếu bảng testcase khi có) với kết quả `REVIEW: PASS`. Agent tự gọi reviewer sau khi
  viết/sửa test, không chờ người dùng yêu cầu.
- Không phát sinh bí mật, token, `.auth/`, report hoặc test artifact trong thay đổi Git.
- Tài liệu được cập nhật nếu thay đổi quy ước, fixture dùng chung hoặc cách chạy test.

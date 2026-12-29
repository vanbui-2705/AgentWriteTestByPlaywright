# CLAUDE.md

Bộ test tự động E2E + API cho **SecurityBox Center** (`sb-cyber-frontend` Vue 3 + Element Plus, `sb-cyber-service` Django + knox).
Stack: Python 3.12 · pytest 9 · pytest-playwright · Playwright 1.65 · pytest-html.

Quy tắc chung cho mọi agent (tổ chức module, locator, fixture, tiêu chí hoàn thành) nằm trong AGENTS.md — **bắt buộc tuân theo**:

@AGENTS.md

Danh sách module, route, mức ưu tiên: @SecurityBox-Center-MODULES.md
Chi tiết cài đặt, fixture có sẵn, test hiện có: `README.md`.

## Lệnh thường dùng

```powershell
.\.venv\Scripts\Activate.ps1             # kích hoạt venv (Windows)
pytest --collect-only -q                 # kiểm tra import / trùng tên — chạy sau mọi thay đổi
pytest tests/<module>                    # chạy test đích
pytest -m api                            # chỉ API, không mở browser
pytest -m "smoke and not api"            # smoke UI
pytest tests/<module> -k <tên> --headed --slowmo 300   # debug trực quan
playwright show-trace test-results/<thư mục test>/trace.zip
docker compose run --rm tests pytest -m api            # chạy trong container
```

Báo cáo: `reports/report.html`. Artifact khi fail: `test-results/<test>/` (screenshot + trace).

## Bản đồ nhanh

| Cần | Ở đâu |
|---|---|
| Cấu hình runtime | `config/settings.py` → `from config import settings` |
| Đăng nhập sẵn cho UI | fixture `authed_page` (`fixtures/auth.py`) |
| Token gọi API | fixture `auth_token`; client kế thừa `api/base_api.py::BaseApi` |
| Chuỗi giao diện VI/EN | `data/i18n.py` → `t("key")`, key chép từ `sb-cyber-frontend/src/locales/*.json` |
| Dialog xác nhận, toast, menu user | `components/` |
| Marker hợp lệ | `pytest.ini` (`smoke`, `auth`, `network_risk`, `website_risk`, `api`, `p0`–`p2`) |

## Lưu ý dễ sai

- Fixture **ghi đè** pytest-playwright (`base_url`, `browser_context_args`, `context`) phải import trực tiếp trong `conftest.py`; fixture mới chỉ cần thêm vào `pytest_plugins`.
- Thiếu `SB_PASSWORD` trong `.env` → test cần đăng nhập tự **skip**, không phải fail. Kiểm tra trước khi kết luận "test pass".
- knox: mỗi lần login sinh token mới, logout chỉ huỷ token đó → test logout phải tự login riêng, không dùng `auth_token` chung.
- DOM chưa có `data-testid`; ưu tiên `get_by_role`/`get_by_placeholder` với chuỗi từ `t()`, sau đó class Element Plus (`.el-table`, `.el-message-box`…).
- Server dùng chứng chỉ tự ký (`IGNORE_HTTPS_ERRORS=true`), URL server lấy từ `BASE_URL` trong `.env` (agent không đọc `.env`, không ghi cứng IP vào code/tài liệu).
- Lỗi sản phẩm đã biết → test vẫn **FAIL**, gắn `@pytest.mark.known_bug(reason)`; **không dùng `xfail`**. Hook trong `conftest.py` nhúng lý do + ảnh chụp lúc fail vào `reports/report.html`. Không sửa assertion cho "xanh".
- `package.json`, `playwright.config.ts`, `tests/example.spec.ts`, `.github/workflows/playwright.yml` là scaffold Playwright JS mặc định — không thuộc suite, chỉ sửa khi được yêu cầu.
- Tên file test: `tests/<module>/test_<ten_testcase_bo_dau>_<stt>.py`, hàm test cùng tên, loại test qua marker `ui`/`api` (chi tiết: AGENTS.md › "Đặt tên theo bảng testcase"). Mẫu: `tests/inspection_statistics/`.
- `tests/api/test_auth_api.py` và dạng `test_<feature>_{ui,api}.py` ở `auth`, `network_risk`, `website_risk` là di sản trước quy tắc trên; test mới không theo dạng này.

## Không được

- Đọc, in hoặc commit `.env`, `.auth/`, token, mật khẩu.
- Commit `reports/`, `test-results/`, `__pycache__/`.
- Dùng `time.sleep` / `wait_for_timeout`.
- Tạo dữ liệu trên server mà không có tiền tố `autotest_` và cleanup trong fixture `yield`.

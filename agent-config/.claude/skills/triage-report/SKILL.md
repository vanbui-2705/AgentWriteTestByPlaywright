---
name: triage-report
description: Dùng sau một lượt chạy pytest khi có nhiều test fail/skip và cần phân loại nguyên nhân, ưu tiên sửa, hoặc viết phần "Phân tích lỗi" cho biên bản bàn giao từ reports/handover/<run_id>/ hoặc reports/report.html.
argument-hint: [thư mục lượt bàn giao reports/handover/<run_id> | đường dẫn report, mặc định reports/report.html]
---

# Phân loại kết quả chạy: $ARGUMENTS

## 1. Lấy dữ liệu

Theo thứ tự, dùng nguồn đầu tiên có:

1. **Lượt bàn giao** `reports/handover/<run_id>/`:
   - `junit.xml`: kết quả, message, thời gian từng test; property `playwright_video`/`playwright_trace`/`playwright_screenshot` là đường dẫn minh chứng.
   - `evidence/<module>/<stt>/result.json`: outcome, message, ảnh từng bước, `known_bug`, `detail` (fail: `loi`, `mong_doi`, `thuc_te`, `thao_tac`, `vi_tri_test`, `vi_tri_loi`, `buoc_cuoi_xong`; skip: `ly_do`, `vi_tri`). Phân tích phải dựa trên `detail`, nêu đúng mong đợi/thực tế/vị trí, không viết chung chung.
   - Ảnh lúc fail: Read file `.png` cuối trong thư mục evidence của test đó.
2. **Lượt thường** `reports/report.html` (pytest-html 4): JSON trong `data-jsonblob` của `#data-container`. File lớn: Grep, không Read cả file.
3. Chạy lại được (không phải lượt bàn giao): `.venv\Scripts\python.exe -m pytest <phạm vi> -q -rA`, đọc short summary.

## 2. Phân nhóm

| Nhóm | Dấu hiệu | Loại (biên bản) | Hướng xử lý |
|---|---|---|---|
| thiếu thông tin đăng nhập | skip "SB_PASSWORD" | env | báo người dùng, không tính là pass; lượt bàn giao lẽ ra đã bị huỷ |
| locator / timing | `TimeoutError`, `strict mode violation`, `waiting for locator` | test | skill `heal-failing-test` ở lượt regress |
| assertion giao diện | `AssertionError` trên text/visible | test hoặc product | kiểm tra i18n hoặc lỗi sản phẩm |
| assertion dữ liệu / API | status code sai, JSON thiếu khoá | product | đối chiếu API, có thể lỗi backend |
| môi trường | `net::ERR_`, `ECONNREFUSED`, SSL, 502/503 | env | kiểm tra server, chạy lại sau |
| lỗi sản phẩm đã biết | fail có mục "Lỗi đã biết" / `known_bug` trong result.json | product | báo team, không sửa test |
| known_bug hết tái hiện | pass có mục "Lỗi đã biết: Không còn tái hiện" | — | lỗi đã sửa: gỡ `known_bug` ở lượt regress |
| còn `xfail` / `xpass` | outcome `xfailed`/`xpassed` | test | vi phạm quy tắc: đổi sang `known_bug`, test phải FAIL |
| lỗi fixture | `ERROR at setup/teardown` | test hoặc env | xem fixture, cleanup dữ liệu `autotest_` |

Chỉ kết luận `product` khi có bằng chứng (endpoint + status, hoặc ảnh giao diện sai so với testcase). Không chắc thì ghi `test` và nói thiếu bằng chứng gì.

## 3. Đầu ra

**Lượt bàn giao**: ghi `reports/handover/<run_id>/analysis.json`, chỉ test FAILED/ERROR:

```json
{"tests": [{"nodeid": "tests/tenants/test_tao_don_vi_03.py::test_tao_don_vi_03",
            "loai": "product",
            "phan_tich": "POST /api/v1/tenants/ trả 500 khi tên có dấu. Ảnh step-04 hiện toast lỗi. Đã gắn known_bug."}]}
```

- `phan_tich`: 1–3 câu, tiếng Việt, có bằng chứng cụ thể. Không đếm, không tổng hợp số liệu: script làm.
- Không sửa test, không chạy lại, không đổi file nào khác trong thư mục lượt.
- Sau đó quay lại skill `handover` bước 4 (`seal`).

**Lượt thường**:

1. Bảng: nhóm | số lượng | nodeid | dòng lỗi ngắn nhất.
2. Thứ tự sửa: môi trường → fixture → locator → assertion.
3. Cần minh chứng cho khách/team: chạy lượt bàn giao bằng skill `handover` với phạm vi các test đó (có video + ảnh, biên bản). Không còn dùng `scripts/export_fail_cases.py` cho việc này.
4. Cập nhật bảng mapping trong `reports-md/` nếu người dùng yêu cầu.

Không commit `reports/`, `test-results/`.

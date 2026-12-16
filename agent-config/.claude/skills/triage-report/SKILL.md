---
name: triage-report
description: Dùng sau một lượt chạy pytest khi có nhiều test fail/skip/xpass và cần phân loại nguyên nhân, ưu tiên sửa, hoặc chuẩn bị bằng chứng lỗi cho team từ reports/report.html.
argument-hint: [đường dẫn report, mặc định reports/report.html]
---

# Phân loại kết quả chạy: $ARGUMENTS

## 1. Lấy dữ liệu

- `reports/report.html` (pytest-html 4) chứa JSON trong thuộc tính `data-jsonblob` của `#data-container`. File lớn: dùng Grep để lấy, không Read cả file.
- Cách nhanh hơn khi chạy lại được: `.venv\Scripts\python.exe -m pytest <phạm vi> -q -rA` và đọc phần short summary.

## 2. Phân nhóm

| Nhóm | Dấu hiệu | Hướng xử lý |
|---|---|---|
| thiếu thông tin đăng nhập | skip "SB_PASSWORD" | báo người dùng, không tính là pass |
| locator / timing | `TimeoutError`, `strict mode violation`, `waiting for locator` | skill `heal-failing-test` |
| assertion giao diện | `AssertionError` trên text/visible | kiểm tra i18n hoặc lỗi sản phẩm |
| assertion dữ liệu / API | status code sai, JSON thiếu khoá | đối chiếu API, có thể lỗi backend |
| môi trường | `net::ERR_`, `ECONNREFUSED`, SSL, 502/503 | kiểm tra server `192.168.120.165`, chạy lại sau |
| lỗi sản phẩm đã biết | fail có mục "Lỗi đã biết" trong log | báo team, không sửa test |
| known_bug hết tái hiện | pass có mục "Lỗi đã biết: Không còn tái hiện" | lỗi đã sửa: gỡ `known_bug` |
| lỗi fixture | `ERROR at setup/teardown` | xem fixture, cleanup dữ liệu `autotest_` |

## 3. Đầu ra

1. Bảng: nhóm | số lượng | nodeid | dòng lỗi ngắn nhất.
2. Thứ tự sửa: môi trường → fixture → locator → assertion.
3. Fail cần bằng chứng cho team: thêm vào danh sách `CASES` trong `scripts/export_fail_cases.py` rồi chạy script đó (quay video + ảnh vào `reports/bang-chung`).
4. Cập nhật bảng mapping trong `reports-md/` nếu người dùng yêu cầu.

Không commit `reports/`, `test-results/`.

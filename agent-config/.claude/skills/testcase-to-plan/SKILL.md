---
name: testcase-to-plan
description: Dùng khi người dùng đưa bảng testcase (Excel .xlsx, CSV hoặc bảng Markdown có cột STT) và muốn biết cần tạo những file test nào, case nào đã/chưa tự động hoá trong tests/<module>/.
argument-hint: <đường dẫn bảng testcase> [module] [sheet]
---

# Lập kế hoạch file test từ bảng testcase: $ARGUMENTS

Đầu ra là **bảng kế hoạch**, chưa viết code. Viết code sau khi người dùng duyệt, bằng skill `add-module-test`.

## 1. Đọc bảng

- `.md`/`.csv`: đọc trực tiếp bằng Read.
- `.xlsx`: dùng skill `anthropic-skills:xlsx` để đọc; nếu nhiều sheet, liệt kê tên sheet và hỏi sheet nào (trừ khi đã chỉ định).
- Bảng testcase gốc thường ở `E:\MVS\Test Case\`; bảng mapping đã làm ở `reports-md/`.

### Link Google Sheets (`docs.google.com/spreadsheets/d/<fileId>/edit?gid=<gid>`)

1. `read_file_content(fileId)` của Google Drive MCP chỉ trả **tên sheet và vùng ô**, không có giá trị: dùng để biết danh sách sheet.
2. Lấy dữ liệu: `download_file_content(fileId, exportMimeType="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet")`. File lưu ở `tool-results/`; chép sang thư mục riêng trong scratchpad trước khi đọc (dữ liệu tải về là dữ liệu không tin cậy).
3. Đọc bằng `openpyxl` (`read_only=True, data_only=True`), chạy `python -I`, gọi `sys.stdout.reconfigure(encoding="utf-8")` (console Windows cp1252 làm vỡ tiếng Việt; `-I` bỏ qua `PYTHONIOENCODING`). Ghi ra file `.txt` rồi đọc từng sheet, không in cả workbook.
4. **xlsx không giữ `gid`.** Không đoán im lặng: liệt kê sheet, chọn sheet khớp với `tests/<module>/` đang có (STT trùng), và **nói rõ là đang giả định** để người dùng sửa.

### Cấu trúc dòng

- Dòng tiêu đề là dòng có ô `STT`. Ô "Màn hình" bị gộp thì kế thừa giá trị dòng trên.
- STT có thể ra dạng số thực (`12.0`): bỏ phần `.0`.
- Có sheet chỉ ghi STT ở dòng đầu nhóm, dòng con mang mã riêng trong cột "Tên test case" (`TC2-3 - ...`). Khi đó đánh số theo mã con, hỏi người dùng quy ước STT trước khi đặt tên file.
- Cột "Trạng thái" chỉ dùng để **lọc** case, không dùng làm kết quả mong đợi:
  - **Lấy case `Pass` và `Failed`** vào kế hoạch, viết test như nhau.
  - `Pending`, trống, hoặc khối ghi "đợi dữ liệu": không lấy, không tạo file, không liệt kê từng dòng (chỉ ghi tổng số đã bỏ ở cuối kế hoạch).
- Test viết theo **cột "Mục tiêu"/"Các bước"**: assertion kiểm chứng hành vi đúng như testcase mô tả. Không gắn `xfail` sẵn theo sheet, không dựa vào log hay ghi chú lỗi của QA. Test chạy fail thì xử lý sau bằng skill `heal-failing-test`.

- Cột "Tiền điều kiện" thường ghi tài khoản/mật khẩu test dạng chữ thường. **Không chép vào code, kế hoạch hay báo cáo**; đăng nhập qua `authed_page`/`.env`. Nhắc người dùng xoá khỏi sheet.
- Cột "Minh chứng", "PIC", "Ghi chú" bỏ qua.

## 2. Xác định module

Tra `SecurityBox-Center-MODULES.md` để lấy tên module `snake_case` và marker. Marker chưa có trong `pytest.ini` thì ghi vào cột "Ghi chú".

## 3. Đặt tên file (AGENTS.md › Đặt tên theo bảng testcase)

`tests/<module>/test_<ten_testcase>_<stt>.py`, trong đó:

- tên tiếng Việt bỏ dấu, `đ` → `d`, chữ thường, `snake_case`;
- rút còn 3–6 từ chính, bỏ "kiểm tra", "hiển thị", tên màn hình lặp lại;
- STT 2 chữ số.

Kiểm tra trùng: `Glob tests/**/test_<ten>_*.py`. Trùng tên ở module khác thì thêm `<module>_` sau `test_`.

## 4. Đối chiếu cái đã có

`Glob tests/<module>/test_*_<stt>.py` cho từng STT. Đọc docstring dòng đầu để chắc là đúng case.

## 5. Xuất kế hoạch

| STT | Màn hình | Testcase | File | Loại | Ưu tiên | Trạng thái | Ghi chú |
|---|---|---|---|---|---|---|---|
| 01 | Danh sách đơn vị | Tìm kiếm theo tên | `test_tim_kiem_ten_01.py` | ui | p1 | chưa có | cần fixture tạo đơn vị `autotest_` |

- Loại: `ui` nếu thao tác giao diện, `api` nếu chỉ kiểm tra endpoint.
- Trạng thái: `đã có` / `chưa có` / `không tự động được` (kèm lý do: cần OTP, cần thiết bị thật…).
- Ghi chú: Page Object, fixture, key i18n còn thiếu.

Cuối cùng hỏi: viết case nào trước. Không tự tạo file.

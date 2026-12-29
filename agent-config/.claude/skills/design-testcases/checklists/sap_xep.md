# Checklist: cột sắp xếp

Căn cứ chính: cột có biểu tượng sắp xếp trong kiểm kê, tham số `ordering`/`sort` trong API khi bấm tiêu đề cột.
Mỗi cột sắp xếp được là một case riêng (tên cột trong Tên testcase).

## Từng cột

- **Tăng dần**: bấm tiêu đề lần 1, dữ liệu xếp tăng (A→Z, cũ→mới, nhỏ→lớn). Mục tiêu nêu cách kiểm: so giá trị
  dòng đầu và dòng cuối, hoặc từng cặp dòng liền nhau.
- **Giảm dần**: bấm lần 2.
- **Bỏ sắp xếp**: bấm lần 3 về thứ tự mặc định (Element Plus mặc định có ba trạng thái; B nếu trang khác).
- **Kiểu dữ liệu**:
  - chuỗi: chữ có dấu tiếng Việt, hoa thường xếp thế nào (B);
  - số/kích thước: xếp theo giá trị số, không theo chuỗi (`9 KB` trước `10 KB`; `1 MB` sau `900 KB`);
  - ngày giờ: xếp theo thời gian thực, không theo chuỗi hiển thị.
- **Giá trị rỗng**: dòng có cột rỗng nằm đầu hay cuối, ở cả hai chiều (B).
- **Giá trị bằng nhau**: thứ tự ổn định khi bấm lại hoặc đổi trang (B).

## Trạng thái và kết hợp

- **Thứ tự mặc định** khi mở trang: theo cột nào, chiều nào (A nếu API có `ordering` mặc định).
- **Chỉ một cột được sắp xếp** tại một thời điểm: sắp cột khác thì biểu tượng cột cũ trở về trung tính.
- **Sắp xếp toàn bộ dữ liệu**, không chỉ trang hiện tại: dòng đầu trang 2 tiếp nối thứ tự dòng cuối trang 1.
- **Kết hợp lọc/tìm kiếm**: sắp xếp áp lên tập kết quả đã lọc; Tổng không đổi.
- **Cặp cột liên quan** (thời gian phát hiện / thời gian xử lý): sắp theo cột này không làm sai lệch cột kia của
  cùng dòng.
- **Giữ sắp xếp** khi đổi trang, đổi số dòng mỗi trang.

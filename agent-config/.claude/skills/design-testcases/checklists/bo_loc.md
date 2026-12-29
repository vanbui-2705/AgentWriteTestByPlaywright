# Checklist: bộ lọc, chip điều kiện

Căn cứ chính: danh sách giá trị lọc trong i18n hoặc API trả về (ví dụ danh sách phòng ban, loại), tham số lọc
trong API. Mỗi bộ lọc trong kiểm kê đi hết các mục dưới.

## Một bộ lọc

- **Danh sách giá trị**: dropdown hiện đủ giá trị, đúng nhãn; danh sách động (phòng ban, thiết bị) khớp dữ liệu
  của lượt/đơn vị hiện tại, không lẫn dữ liệu nơi khác.
- **Chọn một giá trị**: chỉ còn dòng thoả giá trị đó; Tổng cập nhật.
- **Chọn nhiều giá trị** (nếu cho chọn nhiều): kết quả là hợp (HOẶC) của các giá trị; số dòng = tổng từng giá trị.
- **Bỏ một giá trị** trong nhiều giá trị đã chọn: dòng của giá trị đó biến mất, dòng khác giữ nguyên.
- **Giá trị không có dữ liệu**: thông báo trống, Tổng 0.
- **Tìm trong dropdown** (nếu có ô tìm): lọc danh sách giá trị đúng.

## Lọc theo thời gian

- **Khoảng có sẵn** (hôm nay, 7 ngày…): kết quả nằm trong khoảng; chip hiện đúng nhãn.
- **Khoảng tự chọn**: ngày bắt đầu và kết thúc tính bao gồm hai đầu (B nếu không rõ).
- **Ngày bắt đầu sau ngày kết thúc**: không cho chọn hoặc báo lỗi.

## Kết hợp và bỏ lọc

- **Hai bộ lọc khác nhau**: kết quả là giao (VÀ) của hai điều kiện.
- **Lọc + tìm kiếm + sắp xếp**: thoả đồng thời, Tổng đúng.
- **Chip điều kiện**: mỗi điều kiện đang áp dụng có chip; bấm X trên chip bỏ đúng điều kiện đó.
- **Xoá tất cả / Đặt lại**: về trạng thái mặc định, Tổng bằng ban đầu.
- **Về trang 1** khi đổi điều kiện lọc.
- **Giữ điều kiện** khi chuyển tab rồi quay lại, khi vào chi tiết rồi quay lại (thường B).

## Đối chiếu dữ liệu

- Lọc theo trạng thái (ví dụ đã diệt / chưa diệt) thì cột liên quan khớp (thời gian xử lý có / trống).
- Tổng các giá trị của một bộ lọc chọn lần lượt cộng lại bằng Tổng khi không lọc (khi giá trị loại trừ nhau).

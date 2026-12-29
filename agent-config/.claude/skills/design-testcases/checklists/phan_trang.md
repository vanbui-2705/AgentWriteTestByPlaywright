# Checklist: phân trang

Căn cứ chính: tham số `page`/`page_size` (hoặc `limit`/`offset`) và `count` trong API, các lựa chọn số dòng mỗi
trang trong kiểm kê. Case phân trang cần dữ liệu nhiều hơn một trang: bước chọn bản ghi ghi rõ số lượng tối thiểu
("lượt kiểm tra có từ 21 mã độc trở lên").

## Điều hướng

- **Mặc định**: mở trang ở trang 1, số dòng mặc định (A nếu `page_size` có trong API/source).
- **Trang sau / trang trước**: dữ liệu đổi, không trùng dòng giữa hai trang, STT tiếp nối.
- **Chọn số trang**: bấm số trang bất kỳ, nút trang đó được đánh dấu.
- **Trang đầu**: nút "trang trước" bị vô hiệu.
- **Trang cuối**: nút "trang sau" bị vô hiệu; số dòng trang cuối = Tổng − (số trang − 1) × số dòng mỗi trang.
- **Nhảy tới trang** (ô "Đi đến", nếu có): số hợp lệ tới đúng trang; số 0, âm, lớn hơn số trang, chữ thì bị chặn
  hoặc đưa về trang gần nhất.

## Số dòng mỗi trang

- **Đổi số dòng** (10/20/50/100): mỗi trang hiện đúng số dòng, số trang tính lại.
- **Đổi khi đang ở trang cuối**: về trang hợp lệ, không hiện trang trống.

## Tổng và biên

- **Tổng bản ghi** khớp `count` của API, không đổi khi chuyển trang.
- **Đúng bằng một trang** (Tổng = số dòng mỗi trang): chỉ có 1 trang.
- **Ít hơn một trang**: phân trang ẩn hoặc chỉ 1 trang (B).
- **Không có dữ liệu**: không hiện phân trang hoặc Tổng 0.

## Giữ trạng thái

- **Giữ điều kiện**: tìm kiếm, lọc, sắp xếp giữ nguyên khi chuyển trang.
- **Đổi điều kiện thì về trang 1**.
- **Quay lại từ trang chi tiết**: về đúng trang đang xem hay về trang 1 (B).
- **Bấm nhanh liên tiếp** nhiều trang: bảng hiện dữ liệu của trang bấm cuối, không lẫn dữ liệu trang trước.

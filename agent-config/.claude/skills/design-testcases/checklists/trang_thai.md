# Checklist: trạng thái hệ thống (rỗng, đang tải, lỗi, hết phiên)

Căn cứ chính: chuỗi trống / lỗi trong i18n (`noData`, `error`…), mã HTTP và thông báo lỗi API trả về.
Chỉ trạng thái rỗng thường quan sát được trên dữ liệu thật; các trạng thái còn lại chỉ thiết kế, không tự gây ra
(không chặn mạng, không sửa localStorage, không đăng xuất).

## Không có dữ liệu

- **Rỗng ban đầu**: bản ghi chưa có dữ liệu (lượt kiểm tra mới, đơn vị chưa có thiết bị) thì bảng hiện thông báo
  trống đúng chuỗi i18n, Tổng 0, phân trang ẩn hoặc chỉ 1 trang, biểu đồ hiện trạng thái trống thay vì trục rỗng.
- **Rỗng do điều kiện**: tìm / lọc không ra kết quả thì thông báo có thể khác rỗng ban đầu (B nếu không rõ).
- **Nút phụ thuộc dữ liệu**: Xuất, chọn tất cả, thao tác hàng loạt bị vô hiệu hoá hoặc ẩn khi rỗng (thường B).

## Đang tải

- **Chỉ báo tải**: bảng / biểu đồ có loading (`.el-loading-mask`, skeleton) khi chờ API; không hiện "không có dữ
  liệu" trước khi API trả về.
- **Thao tác lặp**: bấm tìm / lọc liên tục, kết quả cuối khớp điều kiện cuối (không bị kết quả cũ ghi đè).

## Lỗi tải dữ liệu

- **API lỗi (5xx, timeout)**: có thông báo lỗi (toast hoặc vùng lỗi), trang không trắng, phần khác của trang vẫn
  dùng được.
- **Không tìm thấy (404)**: mở trang chi tiết bằng id không tồn tại thì báo không tìm thấy hoặc quay về danh sách,
  không hiện khung rỗng không giải thích (thường B).

## Hết phiên đăng nhập

- **Token hết hạn / bị huỷ** (đăng xuất ở tab khác, admin huỷ phiên): thao tác tiếp theo đưa về trang đăng nhập,
  không treo loading, không hiện lỗi kỹ thuật.
- **Đăng nhập lại**: quay về đúng trang đang xem trước đó (B nếu không rõ).

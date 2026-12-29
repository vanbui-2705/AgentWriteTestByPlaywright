# Checklist: bảng, danh sách

Căn cứ chính: tiêu đề cột trong i18n, tên trường và `count`/`total` trong API danh sách.

## Hiển thị

- **Cột mặc định**: đủ cột, đúng thứ tự và nhãn. Mục tiêu liệt kê tên cột theo đúng giao diện (A nếu nhãn có
  trong i18n).
- **Thông tin từng dòng**: mỗi cột hiển thị đúng trường dữ liệu; đối chiếu một dòng với chi tiết bản ghi hoặc API.
- **Định dạng**: ngày giờ (`dd/MM/yyyy HH:mm`…), kích thước (KB/MB), số lớn, trạng thái dạng nhãn màu. Định dạng
  chỉ thấy trên giao diện, không có trong i18n/source → B.
- **Cột STT**: đánh liên tục, tiếp nối khi sang trang 2.
- **Tổng số bản ghi**: số "Tổng" khớp API và số dòng thực tế khi dữ liệu ít hơn một trang.
- **Giá trị rỗng**: trường null hiện `-`, để trống hay ẩn (thường B).

## Dữ liệu biên

- **Không có dữ liệu**: thông báo trống (lấy chuỗi i18n), không hiện phân trang hoặc Tổng 0.
- **Một bản ghi**: bảng và Tổng hiển thị đúng 1.
- **Chuỗi dài**: tên/đường dẫn dài bị rút gọn bằng dấu `…`, hover hoặc tooltip hiện đủ.
- **Ký tự đặc biệt, Unicode**: tên có dấu tiếng Việt, ký tự `<>&"'`, khoảng trắng đầu cuối hiển thị nguyên văn,
  không vỡ bố cục.
- **Bản ghi trùng tên**: hai dòng cùng tên vẫn phân biệt được (thiết bị, MD5, thời gian), mở đúng bản ghi.

## Bố cục và tương tác

- **Cuộn ngang**: nhiều cột hơn chiều rộng màn hình thì có thanh cuộn ngang; cột cố định (nếu có) giữ nguyên khi
  cuộn.
- **Màn hình hẹp**: thu cửa sổ, bảng không tràn ra ngoài khung.
- **Hành động trên dòng**: icon sao chép sao chép đúng giá trị (thông báo "Đã sao chép"); nút xem chi tiết mở đúng
  bản ghi; nút thay đổi dữ liệu chỉ thiết kế case, không bấm khi rà.
- **Click vào dòng/link**: điều hướng tới đúng trang chi tiết, quay lại giữ trạng thái bảng (B nếu chưa rõ).
- **Tải lại trang**: F5 giữ hay mất điều kiện tìm kiếm/lọc/trang (thường B).
- **Đang tải**: hiện trạng thái loading, không hiện dữ liệu cũ của lượt/đơn vị khác.

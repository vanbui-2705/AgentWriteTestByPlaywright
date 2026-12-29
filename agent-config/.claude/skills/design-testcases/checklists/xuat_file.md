# Checklist: xuất file (Excel, PDF, CSV)

Căn cứ chính: tham số API xuất file (`browser_network_requests` khi trang đã gọi sẵn), tiêu đề cột của bảng,
chuỗi i18n tên file / tiêu đề báo cáo.

Rà an toàn: **không bấm** Xuất / Tải về / Tạo báo cáo khi rà, vì có nút tạo tác vụ hoặc bản ghi báo cáo trên
server. Case vẫn thiết kế dựa trên bảng đang hiện; nội dung file mong đợi là loại A khi cột và số dòng suy từ API
danh sách, loại B khi phụ thuộc định dạng file chưa biết.

## Phạm vi dữ liệu

- **Theo điều kiện hiện tại**: file chứa đúng các dòng thoả từ khoá + bộ lọc + sắp xếp đang áp dụng; số dòng bằng
  Tổng trên giao diện (không chỉ trang đang xem, trừ khi BA quy định khác: B).
- **Không điều kiện**: file chứa toàn bộ bản ghi của lượt / đơn vị đang chọn, không lẫn đơn vị khác.
- **Rỗng**: nút vô hiệu hoá hoặc file chỉ có dòng tiêu đề (B).
- **Nhiều dữ liệu**: số bản ghi lớn (hàng nghìn) vẫn xuất đủ, không cắt ở giới hạn trang API.

## Nội dung

- **Cột**: tên và thứ tự cột khớp bảng trên giao diện (hoặc theo mẫu BA quy định); tiêu đề cột theo ngôn ngữ đang
  chọn.
- **Giá trị**: từng ô khớp giá trị trên giao diện của cùng bản ghi (đối chiếu 2–3 dòng cụ thể); nhãn trạng thái là
  chữ, không phải mã số.
- **Định dạng**: ngày giờ cùng định dạng giao diện, số không mất số 0 đầu, tiếng Việt có dấu đọc đúng khi mở bằng
  Excel (UTF-8).
- **Ký tự đặc biệt** trong dữ liệu (dấu phẩy, xuống dòng, bắt đầu bằng `=`) không làm lệch cột hay thành công thức.

## Tên file và thao tác

- **Tên file**: theo quy ước (tên màn hình + ngày giờ…), không chứa ký tự lỗi (B nếu chưa có quy ước).
- **Phản hồi**: có thông báo đang xuất / xuất xong / lỗi; bấm nhiều lần không sinh nhiều file trùng.

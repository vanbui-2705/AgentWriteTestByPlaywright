# Checklist: ngày giờ, múi giờ

Căn cứ chính: giá trị thời gian API trả về (ISO 8601, có / không múi giờ, epoch), định dạng hiển thị trên giao
diện. Đối chiếu ít nhất một giá trị giữa API và giao diện để biết frontend có đổi múi giờ không.

## Hiển thị

- **Định dạng**: mọi cột / trường thời gian của trang cùng một định dạng (ví dụ `DD/MM/YYYY HH:mm:ss`), đồng nhất
  với trang khác của sản phẩm (B nếu chưa có quy ước).
- **Đúng giá trị**: giờ hiển thị = giờ API đổi sang múi giờ hiển thị (thường UTC+7); không lệch 7 tiếng. Đây là
  case loại A khi API có múi giờ rõ ràng.
- **Giá trị trống**: bản ghi chưa có thời gian (chưa xử lý) hiện `-` hoặc trống, không hiện `01/01/1970` hay
  `Invalid date`.
- **Thời gian tương đối** ("5 phút trước") nếu có: tooltip hoặc chi tiết có thời gian tuyệt đối (B).

## Lọc và sắp xếp theo thời gian

- **Biên ngày**: bản ghi lúc `00:00:00` và `23:59:59` của ngày biên nằm trong khoảng lọc (bao gồm hai đầu: B nếu
  không rõ).
- **Biên múi giờ**: bản ghi lúc 00:00–07:00 giờ Việt Nam (còn là ngày hôm trước theo UTC) lọc theo đúng ngày giờ
  Việt Nam.
- **Sắp xếp**: theo thời gian thật, không theo chuỗi (`10/01` sau `09/12` của năm trước). Xem [sap_xep.md](sap_xep.md).
- **Khoảng sẵn** ("Hôm nay", "7 ngày qua"): tính theo ngày giờ Việt Nam.

## Ô chọn ngày

- **Nhập tay** sai định dạng hoặc ngày không có thật (`31/02`): không nhận hoặc báo lỗi.
- **Giới hạn**: không cho chọn ngày tương lai nếu nghiệp vụ không cho (B); ngày bắt đầu sau ngày kết thúc: xem
  [bo_loc.md](bo_loc.md).
- **Xoá giá trị** bằng nút X: về không lọc theo thời gian.

# Case mẫu

Lấy từ tab "Danh sách mã độc lượt kiểm tra" (đã bỏ thông tin tài khoản). Dùng để căn văn phong, độ chi tiết của
bước và cách viết mục tiêu đo được.

## Đạt

**Hiển thị mặc định trang**

- Tiền điều kiện:
  1) Đăng nhập hệ thống với tài khoản Admin
  2) Tại menu bên trái, chọn Vận hành → Cơ động → Lượt kiểm tra
  3) Click vào lượt kiểm tra mẫu (tên cụ thể, có dữ liệu mã độc) để vào trang chi tiết
  4) Chọn tab Danh sách mã độc
- Mục tiêu: Trang hiển thị bảng các mã độc với đầy đủ cột: STT, Tên, Thiết bị, Phòng ban, Lượt kiểm tra, Đường dẫn
  mã độc, Loại, Trạng thái diệt, Thời gian phát hiện, Thời gian xử lý mã độc, Kích thước. Tab Danh sách mã độc đang
  active. Mặc định sắp xếp Thời gian phát hiện: Mới nhất.
- Vì sao đạt: liệt kê cột theo thứ tự, nêu trạng thái tab và sắp xếp mặc định: người khác kiểm được từng ý.

**Xoá từ khoá bằng backspace, giữ bộ lọc khác**

- Tiền điều kiện:
  1) Đăng nhập hệ thống với tài khoản Admin
  2) Vào Vận hành → Cơ động → Lượt kiểm tra, mở lượt mẫu và chọn Mã độc
  3) Chọn Loại nguồn có dữ liệu và ghi Tổng của bộ lọc
  4) Nhập một từ khoá chắc chắn không khớp dữ liệu của nguồn đã chọn và đợi bảng rỗng
  5) Bấm backspace trong ô tìm kiếm, rồi đối chiếu ô tìm kiếm, bộ lọc và Tổng
- Mục tiêu: Ô tìm kiếm trống. Loại nguồn vẫn có hiệu lực, bảng hiển thị lại dữ liệu đúng phạm vi và Tổng khớp số
  đã ghi.
- Vì sao đạt: bước 3 ghi lại mốc (Tổng) để mục tiêu so sánh; kiểm cả tác dụng phụ (bộ lọc khác không bị mất).

**Lọc một trạng thái và đối chiếu thời gian xử lý**

- Tiền điều kiện:
  1) Đăng nhập hệ thống với tài khoản Admin
  2) Vào Vận hành → Cơ động → Lượt kiểm tra, mở lượt mẫu và chọn Mã độc
  3) Chọn hai bản ghi khác Trạng thái diệt, một có thời gian xử lý và một để trống
  4) Lọc theo một trạng thái. Mở lại kiểm tra dấu tích rồi đối chiếu cột Trạng thái diệt và Thời gian xử lý mã độc
- Mục tiêu: Dấu tích đúng lựa chọn. Các dòng cùng trạng thái đã lọc. Thời gian xử lý hiển thị theo bản ghi gốc,
  không tự điền cho dòng chưa có thời gian.
- Vì sao đạt: dữ liệu được chọn có chủ đích (một dòng có, một dòng trống) để lộ lỗi biên.

## Chưa đạt, và cách sửa

**Hiển thị Kích thước đúng định dạng**

- Mục tiêu gốc: "Cột Kích thước hiển thị đúng dung lượng kèm đơn vị (KB)".
- Thiếu: "đúng" là so với gì; giá trị lớn có đổi sang MB không; số lẻ làm tròn mấy chữ số.
- Sửa: "Cột Kích thước bằng `size` của API đổi theo 1 KB = 1024 B, làm tròn 2 chữ số, kèm đơn vị KB; giá trị
  ≥ 1024 KB hiện MB" (loại A nếu có căn cứ quy tắc đổi đơn vị, không thì loại B kèm câu hỏi BA về quy tắc).

**Tìm kiếm theo tên mã độc**

- Bước gốc: "Nhập tên mã độc vào ô tìm kiếm".
- Thiếu: nhập tên nào, nhập đủ hay một phần; không lặp lại được.
- Sửa: "Nhập 'Troj' (3 ký tự đầu của mã độc 'Trojan.Agent' trong lượt mẫu)"; mục tiêu "Mọi dòng có Tên chứa
  'Troj' (không phân biệt hoa thường), Tổng bằng `count` API trả về".

**Nhập số trang vượt tổng** (loại B)

- Mục tiêu gốc: "Hệ thống xử lý theo quy tắc BA chốt: về trang cuối, giữ trang hiện tại hoặc báo lỗi".
- Thiếu: ba kết quả đều được chấp nhận, tester không có gì để so; designer không làm thử dù thao tác an toàn.
- Sửa: làm thử trên trang, ghi "Hiện quan sát: bảng chuyển về trang 3 (trang cuối), ô 'đến' hiện 3, không có
  thông báo lỗi". Ghi chú: "B – cần BA xác nhận: nhập trang vượt tổng thì chuyển về trang cuối như trên có đúng
  không?".

**Sắp xếp theo cột Lỗ hổng** (loại B)

- Bước gốc: "Ghi lại 5 số của dòng 1 và dòng 2 trang 1".
- Thiếu: mai dữ liệu đổi thì dòng 1 là lượt khác.
- Sửa: "Ghi 5 số của lượt 'A' và lượt 'B' (tên cụ thể, 5 số khác nhau)", mục tiêu "Hiện quan sát: lượt 'A' đứng
  trên lượt 'B', thẻ 'Lỗ hổng: Tăng dần'".

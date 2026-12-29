# Checklist: form, ô nhập

Căn cứ chính: `rules` của `el-form` trong component (bắt buộc, độ dài, pattern), thông báo lỗi trong i18n, ràng
buộc serializer backend nếu đọc được. Không có source thì quy tắc chỉ suy từ thuộc tính nhìn thấy (`maxlength`,
dấu `*`) và thông báo lỗi khi nhập sai: phần còn lại là B.

Khi rà: được gõ, xoá, chuyển ô (blur) để xem thông báo lỗi; **không bấm nút Lưu/Thêm/Gửi**. Case "lưu thành công"
vẫn thiết kế; bước tạo dữ liệu ghi tiền tố `autotest_` và bước dọn dữ liệu cuối case.

## Từng trường

- **Bắt buộc**: để trống rồi lưu hoặc blur thì báo lỗi đúng chuỗi i18n tại trường đó; dấu `*` trên nhãn.
- **Chỉ khoảng trắng** ở trường bắt buộc: bị coi là trống.
- **Độ dài**: tại biên tối thiểu, tối đa (hợp lệ); tối thiểu − 1, tối đa + 1 (bị chặn hoặc báo lỗi). Mỗi biên là
  một bước trong cùng case hoặc case riêng nếu thông báo khác nhau.
- **Định dạng**: email, IP, domain/URL, số điện thoại, MD5, cổng (1–65535)… giá trị hợp lệ và từng kiểu sai điển
  hình (thiếu phần, ký tự lạ, ngoài khoảng).
- **Số**: âm, 0, thập phân, chữ, vượt giới hạn.
- **Ký tự đặc biệt và Unicode**: tiếng Việt có dấu, emoji, `<script>` được lưu và hiển thị nguyên văn.
- **Trường chọn** (select, radio, checkbox): giá trị mặc định, phụ thuộc giữa các trường (chọn A thì B mới hiện).
- **Ngày giờ**: định dạng, ngày quá khứ/tương lai, khoảng ngày ngược.

## Cả form

- **Lưu hợp lệ**: thông báo thành công, dữ liệu xuất hiện ở danh sách với đúng giá trị đã nhập.
- **Trùng**: giá trị phải duy nhất (tên, mã) đã tồn tại thì báo lỗi trùng.
- **Nhiều lỗi cùng lúc**: báo lỗi tại mọi trường sai, không chỉ trường đầu.
- **Huỷ / đóng**: không lưu gì; mở lại form thì trống (hoặc giữ giá trị cũ, B).
- **Bấm Lưu hai lần nhanh**: chỉ tạo một bản ghi; nút bị khoá khi đang gửi.
- **Sửa**: form sửa nạp đúng giá trị hiện tại; sửa rồi huỷ không đổi dữ liệu.
- **Lỗi máy chủ**: API lỗi thì hiện thông báo, dữ liệu đã nhập còn nguyên.
- **Phím Enter**: gửi form hay không (B).

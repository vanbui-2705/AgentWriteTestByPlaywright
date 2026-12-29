# Checklist: dialog, drawer, xác nhận

Căn cứ chính: tiêu đề, nội dung, nhãn nút trong i18n.

Khi rà: dialog **xem** (chi tiết, thông tin) mở tự do. Dialog **xác nhận thay đổi dữ liệu** (xoá, diệt, khôi
phục…) chỉ mở để quan sát nội dung rồi đóng bằng Huỷ hoặc Esc. Case cho nút xác nhận vẫn thiết kế, bước thực hiện
dùng dữ liệu `autotest_` và có bước dọn dữ liệu.

## Mở và nội dung

- **Mở từ đúng chỗ**: nút/biểu tượng trên dòng mở dialog của đúng bản ghi; tiêu đề nêu bản ghi đó.
- **Nội dung**: các trường hiển thị khớp dòng trong bảng hoặc API chi tiết.
- **Nội dung dài**: cuộn bên trong dialog, nút vẫn nhìn thấy.
- **Mở dialog cho bản ghi B sau khi đóng A**: không còn dữ liệu của A.
- **Đang tải**: hiện loading, không hiện dữ liệu cũ.

## Đóng

- **Nút X**, **nút Huỷ/Đóng**, **phím Esc**, **bấm ra ngoài** (overlay): mỗi cách đóng hay không (overlay thường B).
- **Đóng không thay đổi dữ liệu**: Huỷ ở dialog xác nhận thì bản ghi còn nguyên, bảng không đổi.
- **Focus** trở về phần tử đã mở dialog (B).

## Dialog xác nhận

- **Nội dung cảnh báo**: nêu rõ hành động và đối tượng (tên bản ghi, số bản ghi đã chọn).
- **Xác nhận**: hành động thực hiện, thông báo thành công, bảng và Tổng cập nhật.
- **Xác nhận khi API lỗi**: thông báo lỗi, dữ liệu không đổi.
- **Bấm Xác nhận hai lần nhanh**: chỉ thực hiện một lần.
- **Thao tác hàng loạt**: chọn nhiều dòng rồi xác nhận, đúng số bản ghi bị tác động.

## Drawer, popover, tooltip

- **Drawer chi tiết**: mở đúng bản ghi, đóng bằng X/Esc, giữ vị trí bảng phía sau.
- **Tooltip** khi hover giá trị bị rút gọn hiện đủ nội dung.
- **Popover xác nhận nhỏ** (`el-popconfirm`): cùng các mục của dialog xác nhận.

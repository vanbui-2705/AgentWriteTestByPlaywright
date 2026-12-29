# Checklist: ô tìm kiếm

Căn cứ chính: placeholder trong i18n (cho biết tìm theo trường nào, ví dụ "Tìm kiếm tên, đường dẫn, md5..."), tham
số `search`/`keyword` trong API. Mỗi trường mà placeholder nhắc tới là một case riêng.

## Kết quả

- **Khớp đúng từng trường**: tìm theo tên, theo đường dẫn, theo MD5… Mục tiêu: chỉ còn dòng có trường đó chứa từ
  khoá, Tổng cập nhật theo kết quả.
- **Khớp một phần**: nhập một đoạn ở giữa tên. Có tìm theo chuỗi con không (B nếu API không cho biết).
- **Không phân biệt hoa thường**: `ABC` và `abc` cho cùng kết quả.
- **Có dấu / không dấu**: `ma doc` có tìm ra `mã độc` không. Hành vi này hay khác nhau giữa các trang → B, hỏi BA.
- **Không có kết quả**: thông báo trống đúng chuỗi i18n, Tổng 0.
- **Trùng nhiều dòng**: từ khoá khớp nhiều bản ghi (cùng MD5, cùng tên) thì hiện đủ các dòng.

## Dữ liệu nhập

- **Khoảng trắng**: khoảng trắng đầu/cuối bị bỏ qua; chỉ nhập khoảng trắng thì coi như ô trống.
- **Ký tự đặc biệt**: `%`, `_`, `\`, `'`, `"`, `<script>` không gây lỗi, không trả toàn bộ dữ liệu, hiển thị
  nguyên văn trong ô.
- **Chuỗi rất dài**: 255+ ký tự không làm vỡ giao diện; có giới hạn độ dài không (B nếu không có `maxlength`).
- **Dán (paste)** chuỗi có xuống dòng hoặc tab.

## Kích hoạt và xoá

- **Cách kích hoạt**: tìm khi gõ (debounce) hay khi Enter. Gõ nhanh nhiều ký tự chỉ hiện kết quả của từ khoá cuối.
- **Xoá bằng nút X**: ô trống, bảng hiện lại dữ liệu đầy đủ trong phạm vi lọc hiện tại, Tổng khớp.
- **Xoá bằng Backspace** đến hết: kết quả như nút X.
- **Giữ điều kiện khác**: xoá từ khoá không làm mất bộ lọc, sắp xếp đang chọn.
- **Về trang 1**: đang ở trang 3 mà tìm kiếm thì kết quả bắt đầu từ trang 1.

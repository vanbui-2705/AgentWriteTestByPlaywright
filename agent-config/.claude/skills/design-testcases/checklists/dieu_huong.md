# Checklist: URL, tải lại trang, điều hướng

Căn cứ chính: route trong `SecurityBox-Center-MODULES.md`, query string trên URL sau mỗi thao tác (đọc từ
snapshot hoặc `browser_tabs`), tham số API tương ứng. Mọi thao tác ở đây đều an toàn khi rà.

## Đường vào trang

- **Từ menu**: menu trái mở đúng route, mục menu được đánh dấu đang chọn, breadcrumb đúng thứ bậc.
- **Từ trang liên quan**: bấm vào bản ghi / số liệu ở trang khác (dashboard, danh sách cha) mở đúng trang với đúng
  bản ghi hoặc điều kiện lọc mang theo.
- **Link trực tiếp**: dán URL trang (kể cả trang chi tiết có id) vào tab mới khi đã đăng nhập thì mở đúng nội dung;
  khi chưa đăng nhập thì về trang đăng nhập.
- **Breadcrumb**: bấm từng cấp về đúng trang cấp đó.

## Tải lại (F5)

- **Giữ vị trí**: tab đang chọn, trang chi tiết đang xem vẫn đúng sau F5.
- **Giữ điều kiện**: từ khoá, bộ lọc, sắp xếp, số trang, số dòng mỗi trang sau F5. URL có query thì giữ; URL không
  có query thì thường về mặc định (B: hỏi BA điều nào là đúng).

## Back / Forward

- **Từ chi tiết về danh sách** bằng nút Back trình duyệt: danh sách giữ điều kiện lọc và trang đang xem (B).
- **Giữa các tab** của trang: Back quay về tab trước hay trang trước (B).
- **Không vòng lặp**: Back không kẹt ở trang chuyển hướng.

## URL sai

- **Route không tồn tại**: trang 404 hoặc về trang chủ, không trắng trang.
- **Query sai** (`page=abc`, `page=9999`, giá trị lọc lạ): trang về mặc định hoặc trang cuối, không lỗi.
- **id không tồn tại**: xem [trang_thai.md](trang_thai.md) mục lỗi 404.

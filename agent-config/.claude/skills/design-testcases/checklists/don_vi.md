# Checklist: đơn vị (tenant)

Căn cứ chính: danh sách đơn vị API trả về cho tài khoản, tham số đơn vị trong các API của trang (header hoặc
query), localStorage `selectedTenant`. Đổi đơn vị chỉ là đổi phạm vi xem, được phép khi rà.

## Phạm vi dữ liệu

- **Chỉ dữ liệu của đơn vị đang chọn**: bảng, Tổng, biểu đồ, dropdown lọc động (phòng ban, thiết bị) khớp đơn vị
  đang chọn; đối chiếu số liệu với API gọi kèm đơn vị đó.
- **Đơn vị cha / con** (nếu có phân cấp): chọn đơn vị cha thì có gộp dữ liệu đơn vị con không (B nếu không rõ).
- **Đơn vị không có dữ liệu**: trạng thái trống đúng, không hiện dữ liệu của đơn vị trước.

## Đổi đơn vị

- **Đang ở danh sách**: dữ liệu tải lại theo đơn vị mới, về trang 1, điều kiện lọc phụ thuộc đơn vị (phòng ban…)
  bị xoá hoặc kiểm tra lại.
- **Đang ở trang chi tiết** của bản ghi thuộc đơn vị cũ: chuyển về danh sách hoặc báo không thuộc đơn vị (B).
- **Giữ đơn vị** sau F5 và khi mở trang trong tab mới.
- **Hai tab khác đơn vị**: đổi đơn vị ở tab này thì tab kia ra sao khi thao tác tiếp (thường B).

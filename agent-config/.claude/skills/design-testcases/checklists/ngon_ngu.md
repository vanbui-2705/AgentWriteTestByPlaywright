# Checklist: ngôn ngữ VI / EN

Căn cứ chính: `data/i18n.py` (`t("key")`, hai bộ VI và EN) và `src/locales/*.json` của frontend nếu có.
Case loại A khi chuỗi mong đợi tra được trong cả hai bộ ngôn ngữ.

Rà an toàn: chuyển ngôn ngữ bằng nút trên giao diện, sau đó xem `browser_network_requests`. Có request ghi
(POST / PUT / PATCH) nghĩa là ngôn ngữ lưu vào hồ sơ người dùng trên server: chuyển lại ngôn ngữ ban đầu ngay và
ghi vào báo cáo.

## Chuyển ngôn ngữ

- **Nhãn tĩnh**: tiêu đề trang, menu, breadcrumb, tab, tiêu đề cột, nút, placeholder, tooltip đổi theo ngôn ngữ;
  không còn chuỗi ngôn ngữ cũ, không hiện key thô (`inspection.malware.title`).
- **Thông báo**: toast, nội dung dialog xác nhận, lỗi validate form, thông báo trống hiện đúng ngôn ngữ.
- **Giá trị danh mục**: nhãn trạng thái, mức độ, loại trong bảng và trong dropdown lọc đổi theo ngôn ngữ (dữ liệu
  người dùng nhập như tên thiết bị giữ nguyên).
- **Định dạng**: ngày giờ, số (phân cách nghìn) theo ngôn ngữ nếu frontend có quy định (thường B). Xem thêm
  [ngay_gio.md](ngay_gio.md).

## Giữ trạng thái

- **Giữ ngôn ngữ** sau F5, sau đăng xuất rồi đăng nhập lại (theo nơi lưu: localStorage `locale` hay hồ sơ).
- **Giữ điều kiện**: đang tìm / lọc / ở trang 2 thì đổi ngôn ngữ không mất điều kiện, chip lọc đổi nhãn (B).

## Bố cục

- **Chuỗi dài hơn** (EN thường dài hơn VI hoặc ngược lại): nút, cột, tab không vỡ dòng làm che chữ, không tràn
  khung; chữ bị cắt có tooltip đầy đủ.

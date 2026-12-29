---
name: design-testcases
description: Viết testcase test tay (văn bản, không phải code test) cho một trang SecurityBox Center bằng cách rà giao diện thật với Playwright, xuất bản nháp CSV đúng cột Google Sheet để BA duyệt và tester làm theo. Dùng khi được giao viết/bổ sung testcase cho route, màn hình hoặc module.
argument-hint: <route hoặc module> [tab Sheet]
---

# Viết testcase test tay cho: $ARGUMENTS

Người đọc là **tester test tay**: một người khác, chưa từng mở trang này, làm theo từng bước rồi so kết quả trên
màn hình với cột Mục tiêu và ghi Pass hoặc Failed. Mọi quy tắc dưới đây phục vụ người đó: bước đủ cụ thể để làm
không cần hỏi, và mục tiêu chỉ có **một** kết quả đúng để so. Bản nháp qua BA duyệt rồi mới vào Sheet; luồng
`sheet_watch` → `testing-agent` dùng chính các case đó để viết test tự động sau.

Hai khái niệm dùng suốt skill:

- **Kiểm kê**: danh sách mọi phần tử tương tác và trạng thái của trang (bảng, ô tìm kiếm, bộ lọc, sắp xếp, phân
  trang, tab, breadcrumb, dialog, form, nút hành động, trạng thái rỗng, trạng thái lỗi).
- **Căn cứ**: nguồn cho biết thế nào là đúng, độc lập với việc giao diện đang hiện gì.
  - **Loại A**: mục tiêu lấy từ căn cứ (chuỗi i18n, dữ liệu API trả về, quy tắc validate trong source, tài liệu
    module).
  - **Loại B**: chưa có căn cứ, mục tiêu là điều đã **quan sát** khi làm thao tác đó trên trang. Giao diện có thể
    đang sai, nên case loại B luôn kèm câu hỏi cho BA; BA chỉ việc trả lời "đúng" hoặc nêu giá trị đúng.

## 1. Chuẩn bị

1. Xác định route, module, tên tab trên Sheet từ `SecurityBox-Center-MODULES.md`.
2. Lấy testcase Sheet đã có của tab:
   `.venv\Scripts\python.exe scripts\sheet_watch.py --dump "<tên tab>"`. Dòng đầu `COLUMNS: ...` là header của
   tab (bản nháp dùng đúng header này), tiếp theo `STT | Tên testcase | Tiền điều kiện | Mục tiêu` (tài khoản đã
   che). Mã 4 = không có tab: danh sách in ra stderr; tab mới thật thì danh sách rỗng, STT bắt đầu từ 1.
3. Liệt kê test tự động đã có ở `tests/<module>/` (tên file mang tên testcase và STT).
4. Đọc [examples.md](examples.md) (case mẫu đạt và chưa đạt) và [lessons.md](lessons.md) (lý do BA từng trả
   case). Mỗi bài học trong lessons.md là một quy tắc bắt buộc ở bước 5.

Xong khi: biết route, tab, header, STT lớn nhất hiện có, danh sách case đã có, các bài học.

## 2. Rà giao diện (kiểm kê)

1. Đăng nhập theo mục 1 của skill `discover-locators` (`explore_session.py` rồi `browser_close`, mở lại).
   Dòng `EXPLORE_READY` cho `base_url`. Mã thoát khác 0 thì dừng, báo lỗi môi trường.
   Bộ test chỉ dùng **một tài khoản đủ quyền**: không thiết kế case theo vai trò hay thiếu quyền.
2. `browser_navigate` tới `base_url` + route, `browser_wait_for` tới khi dữ liệu tải xong, `browser_snapshot` lấy cây
   accessibility. Snapshot là nguồn chính; chụp ảnh chỉ khi cần xác nhận bố cục.
3. Mở từng phần tử để thấy trạng thái con: tab, dropdown bộ lọc, tiêu đề cột sắp xếp, trang 2 của phân trang,
   dialog xem chi tiết. Gõ từ khoá vào ô tìm kiếm. Snapshot lại sau mỗi lần.
4. `browser_network_requests` ghi lại các API GET trang gọi và tham số (tìm kiếm, lọc, sắp xếp, trang), kèm một
   giá trị thời gian mẫu (để đối chiếu múi giờ). Ghi query string trên URL sau mỗi thao tác.
   `browser_console_messages` sau khi tải trang: lỗi JS là dấu hiệu case trạng thái lỗi.
5. Thử trạng thái cấp trang: F5 và Back sau khi lọc / sang trang 2, đổi ngôn ngữ (rồi đổi lại), đổi đơn vị nếu
   tài khoản có nhiều đơn vị (rồi đổi lại), `browser_resize` 1280×720 (rồi 1440×900) để thấy cuộn ngang, cột co.
   Hộp thoại trình duyệt (confirm/alert) bật lên thì `browser_handle_dialog` với `accept: false`.
6. Ghi **dữ liệu mẫu** cho các bước: tên cụ thể của vài bản ghi đang có (một bản ghi có số liệu ≥ 1000, một có
   số 0, một có nhiều giá trị ở cột danh sách...), kèm giá trị các cột cần đối chiếu. Bước của case dùng các tên
   này.

Mỗi case loại B sẽ cần kết quả quan sát: làm đúng thao tác của case trên trang (nếu là thao tác an toàn) và ghi
lại màn hình hiện gì.

**Thao tác an toàn**: điều hướng, đổi tab, mở/đóng dropdown và dialog, sắp xếp, lọc, sang trang, đổi số dòng,
gõ và xoá từ khoá, hover, sao chép, F5, Back / Forward, mở link trong tab mới, đổi ngôn ngữ, đổi đơn vị.
**Hàng rào cứng**: không bấm nút làm thay đổi dữ liệu thật hoặc tạo tác vụ trên server (Xoá, Lưu, Thêm, Tạo,
Gửi, Xác nhận, Quét, Diệt, Khôi phục, Đồng bộ, Import, Xuất, Tải về, Tạo báo cáo, Đăng xuất). Dialog xác nhận mở ra thì đóng bằng Huỷ hoặc Esc. Case cho các nút này
vẫn được thiết kế, chỉ dựa trên quan sát phần trước khi bấm và căn cứ.

Xong khi: kiểm kê liệt kê đủ mọi phần tử tương tác nhìn thấy, mỗi phần tử ghi role, nhãn, giá trị mặc định,
trạng thái đã mở được.

## 3. Tìm căn cứ

Với từng phần tử trong kiểm kê, tìm căn cứ theo thứ tự:

1. Chuỗi giao diện trong `data/i18n.py`; nếu có repo `sb-cyber-frontend` cạnh repo này thì thêm
   `src/locales/*.json` và component của route (quy tắc `rules` của `el-form`, thông báo lỗi, giá trị mặc định).
2. Dữ liệu API: số bản ghi `count`/`total`, tên trường, tham số lọc/sắp xếp mà API nhận.
3. Mô tả module trong `SecurityBox-Center-MODULES.md` và testcase Sheet đã có cùng tab.

Phần tử không có căn cứ nào thì mọi case của nó là loại B.

## 4. Thiết kế

1. Checklist cấp trang: đi hết cho **mọi** trang, cùng với case hiển thị mặc định của trang.

   | Khía cạnh | Checklist |
   |---|---|
   | Rỗng, đang tải, lỗi API, hết phiên | [checklists/trang_thai.md](checklists/trang_thai.md) |
   | Đường vào trang, URL, F5, Back | [checklists/dieu_huong.md](checklists/dieu_huong.md) |
   | Ngôn ngữ VI / EN | [checklists/ngon_ngu.md](checklists/ngon_ngu.md) |
   | Đơn vị (tenant) | [checklists/don_vi.md](checklists/don_vi.md) |
   | Trường ngày giờ, lọc theo thời gian (nếu có) | [checklists/ngay_gio.md](checklists/ngay_gio.md) |
   | Nút xuất file (nếu có) | [checklists/xuat_file.md](checklists/xuat_file.md) |

2. Với mỗi loại phần tử trong kiểm kê, mở checklist tương ứng và đi hết từng mục:

   | Phần tử | Checklist |
   |---|---|
   | Bảng, danh sách | [checklists/bang.md](checklists/bang.md) |
   | Ô tìm kiếm | [checklists/tim_kiem.md](checklists/tim_kiem.md) |
   | Bộ lọc, chip điều kiện | [checklists/bo_loc.md](checklists/bo_loc.md) |
   | Cột sắp xếp | [checklists/sap_xep.md](checklists/sap_xep.md) |
   | Phân trang | [checklists/phan_trang.md](checklists/phan_trang.md) |
   | Form, ô nhập | [checklists/form.md](checklists/form.md) |
   | Dialog, drawer, xác nhận | [checklists/dialog.md](checklists/dialog.md) |

   Mục checklist không áp dụng cho trang (ví dụ bảng không có cuộn ngang) thì bỏ, ghi lý do vào bảng phủ
   (bước 6).
3. Case kết hợp: tìm kiếm + lọc + sắp xếp + phân trang cùng lúc, giữ điều kiện khi đổi trang.
4. Bỏ case trùng với Sheet (cùng hành vi kiểm tra, dù khác chữ). Case đã có nhưng thiếu ý thì ghi vào báo cáo
   "đề xuất bổ sung cho STT <n>", không tạo dòng mới.
5. Gắn loại A hoặc B cho từng case. Mỗi lượt tối đa **40 case mới**; vượt thì giữ case ưu tiên cao, phần còn
   lại để **đợt sau**: ghi tên từng case vào báo cáo mục "Để đợt sau" và vào coverage dạng
   `"na": "đợt sau: <tên case>"`. Giới hạn 40 không bao giờ là lý do gộp hai hành vi vào một case.

Xong khi: mọi phần tử trong kiểm kê và mọi checklist cấp trang có ít nhất một case (mới hoặc đã có trên Sheet)
hoặc lý do không áp dụng.

## 5. Tự kiểm tra

Đi qua **từng** case mới, sửa đến khi đạt hết:

- **Lặp lại được**: tester khác làm theo, hôm khác, ra cùng kết quả. Bước gọi bản ghi bằng **tên cụ thể** từ dữ
  liệu mẫu bước 2.6 ("mở lượt '[ MVS ] Kiểm tra định kỳ 16/10/2026'") và nhập giá trị cụ thể ("nhập 'Tuyên'").
  Vị trí ("dòng 1", "dòng 2 trang 1") và chọn tuỳ ý ("một lượt bất kỳ", "chọn một lượt có...") đổi theo dữ liệu
  nên chưa đạt; ngoại lệ là bước trước đã ghi lại tên của vị trí đó ("ghi tên dòng đầu trang 2", rồi "mở lượt
  đã ghi").
- **Đo được, một kết quả**: mục tiêu nêu đúng một điều nhìn thấy hoặc đếm được ("Tổng giảm đúng bằng số dòng
  còn lại", "cột Tên xếp A→Z", "ô hiện '6,490'"). Liệt kê nhiều kết quả cùng được chấp nhận ("về trang cuối hoặc
  báo lỗi") hay dồn kết quả cho BA ("theo quy tắc BA chốt") thì tester không có gì để so: chưa đạt. Cụm "hiển
  thị đúng", "hoạt động bình thường" cũng chưa đạt.
- **Loại B ghi quan sát**: Mục tiêu bắt đầu bằng `Hiện quan sát: <kết quả cụ thể đã thấy ở bước 2>`; Ghi chú hỏi
  BA "kết quả này đúng không" hoặc giá trị đúng là gì. Thao tác nằm trong hàng rào cứng nên không quan sát được
  thì ghi `Hiện quan sát: chưa làm (thao tác thay đổi dữ liệu). Đề xuất: <một kết quả cụ thể>`.
- **Loại A có căn cứ đúng hành vi**: nguồn dẫn trong Ghi chú phải nói chính hành vi đó của chính phần tử đó.
  Case Sheet về modal Tạo không là căn cứ cho popup Cập nhật; STT nói cột Tên không là căn cứ cho cột Mã độc.
  Suy diễn từ phần tử khác là loại B.
- **Một hành vi mỗi case**: nhiều hành vi độc lập thì tách case, kể cả khi phải đẩy case khác sang đợt sau.
- **Không lộ bí mật**: không ghi email, mật khẩu, token, IP, URL server; tài khoản ghi "tài khoản Admin", không
  kèm `tk:`/`mk:` dù Sheet đang có.
- **Đúng bài học**: không lặp lỗi nào đã ghi trong lessons.md.

## 6. Xuất bản nháp

Ghi hai file vào `.agent-run/testcase-drafts/`:

1. `<module>-<YYYYMMDD>.csv`, mã hoá UTF-8 có BOM (Excel mở đúng tiếng Việt). Header là **đúng** dòng `COLUMNS:`
   của dump bước 1.2; tab mới thì dùng:

   ```text
   STT,Màn hình,Tên testcase,Tiền điều kiện,Mục tiêu,Phân quyền chức năng,Trạng thái,PIC,Ghi chú,Bằng chứng
   ```

2. `<module>-<YYYYMMDD>.coverage.json`, bảng phủ: mỗi checklist cấp trang và mỗi phần tử kiểm kê trỏ tới STT
   (mới hoặc đã có trên Sheet) hoặc lý do không áp dụng.

   ```json
   {"tab": "<tên tab>", "route": "/...",
    "page": {"trang_thai": ["38", "39"], "dieu_huong": ["40"], "ngon_ngu": ["5"],
             "don_vi": "không áp dụng: dữ liệu theo lượt kiểm tra", "ngay_gio": ["41"], "xuat_file": "không áp dụng: không có nút xuất"},
    "inventory": [{"phan_tu": "Ô tìm kiếm", "checklist": "tim_kiem", "stt": ["5", "42"]},
                  {"phan_tu": "Cuộn ngang bảng", "checklist": "bang", "na": "bảng vừa màn hình 1280px"}]}
   ```

Cột của CSV:

- **STT**: nối tiếp STT lớn nhất của tab.
- **Màn hình**: tên tab/màn hình như trên Sheet.
- **Tên testcase**: động từ + đối tượng, ngắn ("Sắp xếp theo kích thước", "Xoá từ khoá bằng nút X").
- **Tiền điều kiện**: các bước đánh số trong một ô, cách dòng, đúng kiểu Sheet đang dùng:
  `1) Đăng nhập hệ thống với tài khoản Admin` / `2) Tại menu bên trái, chọn ... → ...` / `3) ...` /
  bước cuối là thao tác được kiểm tra.
- **Mục tiêu**: một kết quả mong đợi, đo được; loại B bắt đầu `Hiện quan sát:`.
- **Phân quyền chức năng**: để trống (một tài khoản đủ quyền, Sheet cũng để trống).
- **Trạng thái**, **PIC**, **Bằng chứng**: để trống (tester điền).
- **Ghi chú**: `A: <căn cứ>` hoặc `B – cần BA xác nhận: <câu hỏi>`. Dòng loại B không được `sheet_watch` giao
  viết test cho tới khi BA sửa Ghi chú (xác nhận xong thì đổi thành `A: BA xác nhận ...`).

Kiểm bằng máy: `.venv\Scripts\python.exe scripts\check_drafts.py <file.csv>` (đọc coverage.json cùng tên, header và
STT của tab trên Sheet). Sửa đến khi in `CHECK_OK`; `CHECK_WARN` thì xem lại từng dòng.

Xong khi: `CHECK_OK`.

Kết thúc bằng báo cáo ngắn:

- Route, tab, số phần tử đã kiểm kê, số case mới (A / B), số case bỏ vì trùng.
- Câu hỏi cho BA (từ case loại B), mỗi câu một dòng kèm STT.
- Đề xuất bổ sung cho case đã có trên Sheet.
- Để đợt sau: tên các case vượt giới hạn 40.
- Phần tử chưa rà được (thiếu quyền, thiếu dữ liệu, cần thao tác thay đổi dữ liệu) và lý do.
- Đường dẫn file CSV.

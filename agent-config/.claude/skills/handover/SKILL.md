---
name: handover
description: Chạy lượt kiểm thử bàn giao cho khách hàng: chạy pytest headed (trình duyệt hiện trên màn hình) có quay video + chụp ảnh từng bước, rồi đóng gói báo cáo, minh chứng và biên bản kiểm thử có niêm phong SHA256. Dùng khi người dùng gõ /handover, cần "biên bản kiểm thử", "bàn giao", "minh chứng cho khách", hoặc yêu cầu inbox có mode handover.
argument-hint: <phạm vi: module | marker | nodeid> --product-version <x.y.z> [--tester <tên>] [--customer <tên>] [--video off]
---

# Bàn giao kiểm thử: $ARGUMENTS

Lượt bàn giao **chỉ chạy và ghi nhận**, không sửa gì. Số liệu trong biên bản do script tính, không do agent viết.
Agent chỉ viết mục "Phân tích lỗi", có ghi rõ là do agent viết.

Công cụ: `scripts/handover.py` (`run`/`seal`/`verify`), `fixtures/evidence.py` (`evidence.step`),
`templates/bien_ban.html`. Thiếu file nào thì dừng, báo người dùng, không tự viết thay trong lượt này.

## Thứ tự lượt chạy

```text
write   (viết test)  →  regress (chữa test, chốt code)  →  handover (chạy + đóng gói, không sửa)
```

Còn test đang được chữa hoặc chưa review thì chưa bàn giao.

## 1. Điều kiện trước khi chạy

Kiểm từng mục. Mục nào không đạt: **dừng**, báo người dùng, không chạy.

| Điều kiện | Cách kiểm |
|---|---|
| Code đã chốt | `git status --porcelain` không có thay đổi trong `tests/ pages/ components/ api/ fixtures/ data/ config/ conftest.py pytest.ini`. Ghi commit hash vào biên bản |
| Có thông tin đăng nhập | `handover.py run` tự kiểm `settings.has_credentials`. Thiếu thì **huỷ lượt**, không để test skip âm thầm. Không đọc `.env` |
| Có phiên bản sản phẩm | `--product-version` bắt buộc. Người dùng không đưa thì hỏi, không đoán |
| Máy có màn hình | headed cần desktop đang mở khoá, không ngủ. Chỉ chạy khi người dùng đang có mặt hoặc đã đồng ý; **không** chạy từ lịch cron |
| Server sống | `run` tự gọi thử `BASE_URL`; lỗi kết nối thì huỷ lượt, không tính là fail sản phẩm |

Không cần Playwright MCP.

## 2. Chạy

```powershell
.venv\Scripts\python.exe scripts\handover.py run --scope "<phạm vi>" --product-version <x.y.z> --tester "<tên>" [--customer "<tên>"] [--marker "p0 or p1"] [--video off]
```

`--allow-dirty` (chạy khi code chưa commit, biên bản ghi cảnh báo) và `--headless` (thử công cụ) chỉ dùng khi người
dùng yêu cầu rõ; lượt bàn giao thật không dùng.

Script in `HANDOVER_RUN <run_id> <thư mục>` và tự dựng lệnh pytest:

- `-o addopts=""` để bỏ `--self-contained-html` trong `pytest.ini` (nhúng video base64 làm report quá nặng).
- `--headed --slowmo 300 --browser chromium`: Chrome hiện trên màn hình, chạy chậm vừa đủ xem.
- Video: mặc định `--video on` cho **mọi** test trong phạm vi, khung 1440x900 (`record_video_size` khớp viewport).
  `--video off`: chỉ chụp ảnh. Ảnh từng bước vẫn đưa vào bàn giao như bình thường.
- `--screenshot only-on-failure --tracing retain-on-failure`; ảnh từng bước + `final.png` do `evidence` chụp.
- `--output reports/handover/<run_id>/raw`, `--html .../report.html` (không self-contained, video là link tương đối),
  `--junitxml .../junit.xml`, `EVIDENCE_DIR=reports/handover/<run_id>/evidence`.

Lượt dài hơn giới hạn 10 phút của Bash: chạy bằng `run_in_background: true`, rồi theo dõi bằng Monitor
(chờ dòng `HANDOVER_RUN_DONE` hoặc `HANDOVER_ABORT`). Không poll bằng sleep. Phiên chính chạy lệnh này, subagent không chạy.

Trong lúc chạy: không động vào chuột/bàn phím trên cửa sổ Chrome, không khoá máy.

## 3. Phân tích lỗi

Có test FAILED hoặc ERROR: gọi `testing-agent` (mode handover) hoặc skill `triage-report` với thư mục lượt chạy.
Đầu ra ghi vào `reports/handover/<run_id>/analysis.json`, mỗi test một dòng:

```json
{"tests": [{"nodeid": "...", "loai": "product|test|env", "phan_tich": "<1-3 câu, có endpoint/status hoặc màn hình>"}]}
```

- `product`: lỗi sản phẩm (đã/chưa gắn `known_bug`). `test`: lỗi kịch bản test. `env`: server, mạng, dữ liệu nền.
- Lượt này **không** sửa test, không gắn thêm `known_bug`, không chạy lại để "cho xanh". Lỗi `test`/`env` ghi
  nhận nguyên trạng, xử lý ở lượt regress sau.
- Không có fail thì bỏ qua bước này.

## 4. Đóng gói và niêm phong

```powershell
.venv\Scripts\python.exe scripts\handover.py seal reports\handover\<run_id>
.venv\Scripts\python.exe scripts\handover.py verify reports\handover\<run_id>
```

`seal` tạo bộ bàn giao:

```text
reports/handover/<run_id>/
├── bien-ban-kiem-thu.pdf / .html   biên bản (Jinja2 templates/bien_ban.html → PDF bằng Chromium)
├── report.html, assets/            pytest-html, video/ảnh/trace là link tương đối tới raw/
├── junit.xml, pytest.log, run.json
├── ket-qua.xlsx                    bảng kết quả từng test + sheet tổng hợp (không sửa file testcase gốc)
├── evidence/<module>/<stt>/        step-01.png… (evidence.step), final.png, result.json
├── raw/<test>/                     video.webm, trace.zip + test-failed-*.png khi fail (pytest-playwright)
├── analysis.json                   phân tích của agent (nếu có)
├── manifest.json                   run_id, commit, phiên bản, phạm vi, người test, kết luận, số liệu
├── SHA256SUMS                      băm mọi file trừ biên bản và SEAL
└── SEAL                            mã niêm phong (băm SHA256SUMS) + băm biên bản PDF/HTML
reports/handover/<run_id>.zip       toàn bộ thư mục trên, để gửi khách
reports/handover/<run_id>-nhe.zip   bản nhẹ không video/trace, để gửi qua chat (giới hạn 30 MB)
```

File test cũ không có STT trong tên: `evidence/<module>/<tên file>/<tên hàm>/`.

Biên bản in mã niêm phong. `verify` tính lại mọi băm, báo file bị sửa/thiếu/lạ; `VERIFY_FAIL` thì không gửi.
`seal` chỉ chạy được một lần cho mỗi lượt.

## 5. Kết luận trong biên bản

Script tính tự động:

| Kết luận | Điều kiện |
|---|---|
| **Đạt** | không test nào fail/error (skip được liệt kê riêng kèm lý do, không tính là đạt) |
| **Không đạt** | có test fail/error (kể cả `known_bug`, xfail), lượt chạy không hoàn tất, hoặc không test nào chạy |

Mỗi test chỉ có một trong ba: Đạt, Không đạt, Bỏ qua + lý do. Không có mức trung gian.

`conftest.py` đổi mọi `xfail` thành FAILED (ở mọi lượt chạy, không chỉ bàn giao); xpass không strict thành PASSED.

## 6. Báo người dùng

Một khối ngắn: run_id, phiên bản, commit, số test theo kết quả, kết luận, đường dẫn zip, kết quả `verify`,
danh sách lỗi sản phẩm (mỗi lỗi một dòng). Không tự gửi cho khách; người dùng tự gửi.

Sau khối đó **luôn** gửi minh chứng vào chat bằng SendUserFile (`display: "attach"`), kể cả khi Không đạt:

- `bien-ban-kiem-thu.pdf`, `ket-qua.xlsx` trong `reports/handover/<run_id>/`;
- `reports/handover/<run_id>.zip` nếu ≤ 30 MB, không thì `<run_id>-nhe.zip` và ghi rõ bản đủ video nằm ở đâu;
- `video.webm` của từng test fail (trong `raw/<test>/`), tối đa 5 video; nhiều hơn thì nói số còn lại.
File nào gửi không được thì nói tên file và lý do.

## Không được

- Sửa bất kỳ file nào trong `tests/ pages/ components/ api/ fixtures/ data/` trong lượt bàn giao.
- Sửa tay file trong `reports/handover/<run_id>/` sau `seal`.
- Tự bỏ khoá. `run` tạo `reports/handover/.lock`, `seal` xoá; trong lúc đó hook `guard.py` chặn sửa code test và
  chặn ghi/xoá trong `reports/handover/` (trừ `analysis.json`). Lượt hỏng/bỏ dở: báo người dùng, người dùng tự chạy
  `python scripts/handover.py unlock`.
- Gõ con số kết quả vào biên bản bằng tay hoặc để agent tự viết.
- Đưa token, mật khẩu, nội dung `.env`, `.auth/` vào bất kỳ file nào của bộ bàn giao.
- Commit `reports/`. Gửi bộ bàn giao ra ngoài khi người dùng chưa bảo.

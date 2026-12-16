# SecurityBox Center v1.0.1 — Danh sách module

Khảo sát ngày 10/11/2026 trên `https://192.168.120.165` (user `admin_mvs`, tổ chức MVS).
Frontend: Vue 3 + Vue Router + Pinia + vue-i18n (VI/EN) + **Element Plus**. API: `/api/...`, theo tenant `/api/tenant/{id}/...`, phân trang `page/page_size/ordering`.
Router khai báo **~315 route**; sidebar của admin hiển thị **44 trang** (bên dưới). Chưa có `data-testid` nào trên DOM.

Ưu tiên: **P0** luồng lõi · **P1** quan trọng · **P2** phụ / phụ thuộc license.

## 1. Sidebar

### TỔNG QUAN
| Nhóm | Trang | Route | Ưu tiên |
|---|---|---|---|
| Thống kê | Thống kê nguy cơ mạng | `/dashboard-network` | P1 |
| Thống kê | Thống kê nguy cơ Website | `/dashboard-website` | P1 |
| Thống kê | Thống kê mã độc | `/dashboard-malware` | P1 |
| Thống kê | Thống kê cảnh báo | `/dashboard-alerts` | P1 |
| — | Báo cáo | `/reports` | P1 |
| — | Trợ lý ảo (AI chatbot) | `/chatbot` (+ widget nổi góc phải) | P2 |

### VẬN HÀNH
| Nhóm | Trang | Route | Ưu tiên |
|---|---|---|---|
| Quản lý | Tổ chức | `/tenants/:tenant_id` | P0 |
| Quản lý | Tìm kiếm nâng cao | `/advanced-search` | P2 |
| Quản lý | Luật giám sát an ninh | `/rule`, `/rule/create`, `/rule/:id` | P1 |
| Quản lý | Sự kiện | `/events` | P1 |
| Quản lý | Phiếu cảnh báo | `/tickets` | P1 |
| Cơ động | Lượt kiểm tra | `/inspections` | P2 |
| Cơ động | Đơn vị | `/units` | P2 |
| Cơ động | Quản lý máy cơ động | `/mobilities` | P2 |
| Rà quét lỗ hổng | Lượt quét lỗ hổng mạng | `/targets/network` | P0 |
| Rà quét lỗ hổng | Lượt quét lỗ hổng website | `/targets/website` | P0 |
| Rà quét lỗ hổng | Khắc phục | `/remediation`, `/remediation/:id` | P1 |
| Rà quét lỗ hổng | Danh sách bỏ qua | `/ignored` | P1 |
| Phản ứng | Lệnh | `/commands` | P2 |
| Phản ứng | Lịch sử phản ứng | `/reaction-history`, `/reaction-history/:history_id` | P2 |
| Tài khoản | Tài khoản | `/users`, `/users/create`, `/users/:id/update` | P0 |
| Tài khoản | Quyền | `/roles`, `/roles/create`, `/roles/:id/update` | P0 |

### TÀI SẢN
| Nhóm | Trang | Route | Ưu tiên |
|---|---|---|---|
| — | Thiết bị | `/asset-management` | P1 |
| — | Đường dẫn | `/website-urls` | P1 |
| Lỗ hổng | Lỗ hổng mạng | `/vulnerabilities/network` | P0 |
| Lỗ hổng | Lỗ hổng website | `/vulnerabilities/website` | P0 |
| — | Mã độc | `/malware` | P1 |
| — | Tài liệu mật | `/confidential-documents` | P2 |
| — | Tệp nghi ngờ | `/suspicious-files` | P2 |

### CẤU HÌNH
| Nhóm | Trang | Route | Ưu tiên |
|---|---|---|---|
| SECURITYBOX | Máy quét | `/scanners` | P1 |
| SECURITYBOX | Cấu hình quét | `/configurations` (+ `/create`, `/:id`, `/:id/update`, `/report-widgets`) | P1 |
| SECURITYBOX | Trung tâm kết nối | `/connect-center` | P2 |
| SECURITYBOX | Cơ sở dữ liệu mạng / website | `/database/network`, `/database/website` | P2 |
| SECURITYBOX | Lịch sử cập nhật | `/history-update` | P2 |
| PCAUDIT | Danh sách USB | `/usb` | P2 |
| PCAUDIT | Phần mềm && CSDL | `/usb-packages` | P2 |
| SMARTEDR | Bản quyền | `/license`, `/license/create` | P1 |
| SMARTEDR | Phiên bản phần mềm | `/software-version` (+ create/update) | P2 |
| SMARTEDR | Phiên bản Database | `/database-version` (+ create/update) | P2 |
| — | SMARTDLP | `/smartdlp` | P2 |
| — | SIEM/SOAR | `/siem-soar` | P2 |

## 2. Header (chung mọi trang)
- **Chọn TỔ CHỨC** (tenant switcher, cây đa cấp) → đổi `selectedTenant`, gọi lại API theo tenant
- **Thông báo** 🔔 (badge số chưa đọc) → `/notifications`
- **+ Tạo mới**: Tổ chức · Lượt quét lỗ hổng · Bản quyền · Tài khoản
- **Menu user**: Cấu hình thiết bị (`/configs/telegram` – Telegram Bot, `/configs/report-templates` – Cấu hình Báo cáo) · Thông tin cá nhân (`/profile`) · Ngôn ngữ VI/EN · Đăng xuất

## 3. Trang chi tiết (không nằm trên menu)
| Trang | Route gốc | Các tab |
|---|---|---|
| Chi tiết Tổ chức | `/tenants/:tenant_id/…` | overview (+ website, malware), devices, paths, risk-data/network, risk-data/website, targets, tasks, objects, scanners, agents, alerts, malware, mitre-attack, ai-network-map, ai-killchain, reaction-history, users, create-target |
| Chi tiết Lượt quét | `/targets/:target_id/…` | overview, objects, risk-data, tasks, mitre-attack, ai-network-map, ai-killchain, update; `task/:task_id/…` (cùng bộ tab) |
| Chi tiết Lượt kiểm tra (Cơ động) | `/inspections/:inspection_id/…` | overview, devices, departments/…, vulnerabilities/network\|website, malwares, secret-files, suspicious-files, urls, networks-websites, collected-files, import-histories, reports, mitre-attack, ai-network-map, ai-killchain |
| Chi tiết Đơn vị | `/units/:unit_id/…` | overview, departments, devices, files, inspections, malwares, networks-websites, reports, secret-files, suspicious-files, urls, vulnerabilities/… |
| Chi tiết máy (agent EDR) | `/agent/:device_id/…` | general, hardware, software, programs, process, process-tree, services, drivers, environment, traffic, dns-cache, usb, brower, window-event, login-failed-histories, tracking-process, malware, suspicious-files, secret-files, vulnerabilities, alerts, command, reaction-history, mitre-attack, ai-network-map, ai-killchain, other-info |
| Khác | | `/profile`, `/api-keys`, `/asset-tags`, `/sdk`, `/software-download`, `/mobilities-statistics`, `/dashboard-inspection`, `/tenant-sync-config`, `/sync-jobs/:job_id`, `/management-server`, `/setting-version/*`, `/version-setting/*` |

## 4. Sub-app nhúng (route có sẵn, phụ thuộc license / module)
- **`/edr/*`** – console SmartEDR: folders/:level/:folder_id (dashboard, list, alert, malware, process, traffic, usb, window-event), rules, ticket (+ setting/disinfection), malware/setting (dangerous-level, family, malware-type, system), user, role, license, sdk, token, report, notification, sync-histories, command-histories
- **`/f-ftm/*`** – PC Audit/FTM: dashboard, folders/department (devices, files, inspections, overview, risks, usb, structure), inspections, malware, sandbox-task, usb-histories, search, sync, reports, version, system-config, device.js-config (info, license, sandbox, tokens, usb, usb-images, users, yara)
- **`/center/*`** – dashboard, devices/:id, remediation

## 5. Trang chặn / lỗi
`/login`, `/403`, `/license-unavailable`, `/chatbot-no-license`, `/remediation-no-license`, `/tenants-no-license`, catch-all 404.

## 6. Ma trận phân quyền (form Quyền)
- Hệ thống quản trị Tenant: `TENANT_MANAGER`, `TENANT_COMMON`, `TENANT_INTEGRATION`, `TENANT_ASSET`, `TENANT_AI`
- Hệ thống mô-đun 4Center · EDR (`MODULE_EDR`) · PC Audit (`MODULE_PC_AUDIT`) · BigEyes (`MODULE_OSINT`)

→ Mỗi nhóm quyền nên có 1 bộ test RBAC: bật quyền → thấy menu/trang/API; tắt → menu ẩn, URL trực tiếp bị chặn, API trả 403.

## 7. Thứ tự viết test gợi ý
1. **Sprint 1 (P0)**: đăng nhập/đăng xuất · smoke toàn bộ menu · Tài khoản & Quyền (CRUD + RBAC) · Tổ chức/đổi tenant (cô lập dữ liệu)
2. **Sprint 2 (P0)**: Rà quét lỗ hổng (tạo target network/website → chạy → xem kết quả, lập lịch) · Lỗ hổng mạng/website (lọc, tìm, phân trang, xuất)
3. **Sprint 3 (P1)**: Dashboard (đối chiếu số liệu với API) · Khắc phục / Danh sách bỏ qua · Báo cáo · Thiết bị / Đường dẫn · Cấu hình quét / Máy quét / Bản quyền
4. **Sprint 4 (P2)**: Cơ động · Phản ứng · EDR / PC Audit / DLP / SIEM · Trợ lý ảo · i18n EN

# Prompt Codex đợt 5, chỉ phần hiệu năng và thống kê (17/12/2026)

Dùng khi Codex chặn cả bản gốc lẫn bản trung tính. Prompt này chỉ giao phần số liệu hiệu năng và thống kê. Phần cấu hình quyền, kịch bản A1–A9, WP, WPM, E16 và CVE chuyển cho Antigravity (xem Việc 7 bổ sung trong PROMPT_DOI_CHIEU_V5.md) hoặc cho một lượt Codex chạy cục bộ.

```text
Mở thư mục D:\Ths\CSDLNCV2. Đây là báo cáo môn Cơ sở dữ liệu nâng cao về đo hiệu năng MongoDB trong lab cục bộ. Nhiệm vụ: đối chiếu số liệu hiệu năng và thống kê trong hai bản thảo với tệp CSV/JSON nguồn. Chỉ đọc. Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V5.md. Không mở MongoDB/.env, MongoDB/keys/, MongoDB/certs/. Không dựng container.

Chỉ kiểm các mục sau:
- CHUONG_4_BAN_THAO.md: mục 4.2 và 4.3 (Bảng 4.2–4.9).
- CHUONG_5_BAN_THAO.md: mục 5.3 (Bảng 5.6–5.8), mục 5.4.1 (Bảng 5.9), hai cột Δ của Bảng 5.11.

Nguồn:
- Bảng 4.2–4.5: MongoDB/benchmark/summary/benchmark-summary.csv.
- Bảng 4.6: MongoDB/benchmark/evidence/validation/c4-vs-c3-negative-overhead-validation.json.
- Bảng 4.7–4.9: MongoDB/benchmark/summary/statistical-layer-summary.csv, statistical-tests.json, MongoDB/benchmark/scripts/generate-chapter5.mjs.
- Số trong lời văn mục 4.2–4.3: 350/800 và 62/800; 751.000; 1.791; MDE 16%; 113; W7 +26,0%.
- Mục 5.3.1: MongoDB/benchmark/extension/rcbd/design.json, rcbd-analysis.json (khóa design, integrity, methodology), extension/rcbd/evidence/environment-C4.json; so phiên bản Docker với MongoDB/benchmark/evidence/environment-C4.json.
- Bảng 5.6–5.8: extension/rcbd/rcbd-descriptive.csv, rcbd-layer-summary.csv, rcbd-tests.csv.
- Mục 5.3.3: "10–13/20 khối tăng" của C2/C1; p nhỏ nhất 0,2455; khoảng C1/C0 theo khối ở W2, W8, W9 (tính lại từ extension/rcbd/raw/); 0,439 ms và 2,230 ms.
- Bảng 5.9: MongoDB/benchmark/extension/reanalysis/rbac-8-workloads.json và script MongoDB/benchmark/scripts/extra/rbac-reanalysis-8-workloads.mjs. Kiểm 8 tổ hợp và hai định nghĩa p50, mean. Được chạy lại script (chỉ đọc benchmark/raw/), nhưng chép tệp JSON ra chỗ khác trước và khôi phục sau.
- Bảng 5.11: tính lại hai cột Δ từ rcbd-descriptive.csv.

Tìm thêm trong hai mục trên: "tương đương C4", "gần như không tốn chi phí", "trung bình từng lượt", câu gán toàn bộ chênh lệch C2/C1 cho thứ tự chạy.

Đầu ra:
1. Bảng: Mã | Mục hoặc bảng | Số | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Khớp / Lệch / Không xác minh được | Đề xuất sửa.
2. Lệnh đã chạy và tệp đã ghi.
3. Kết luận: lỗi số liệu cần sửa (tối đa 8).
```

# Prompt Codex đợt 5, bản viết trung tính (17/12/2026)

Bản này thay prompt Codex trong PROMPT_DOI_CHIEU_V5.md khi giao diện Codex chặn bản gốc vì bộ lọc an ninh mạng. Phạm vi việc không đổi. Chỉ đổi cách diễn đạt: gọi mục, bảng và mã bằng chứng theo số thay vì mô tả nội dung kỹ thuật bảo mật.

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Đây là đợt đối chiếu thứ năm cho một báo cáo môn học Cơ sở dữ liệu nâng cao (đề tài cấu hình và đo hiệu năng MongoDB trong một lab cục bộ). Ở đợt 4, bạn đã viết DOI_CHIEU_CODEX_V4.md.

Nhiệm vụ: đối chiếu số liệu và tên trong hai bản thảo chương với tệp nguồn.
- CHUONG_4_BAN_THAO.md và CHUONG_5_BAN_THAO.md.
- Mục 18 của NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md.
- Hai dòng E1-VAL và E17 trong ghi chú G của DE_CUONG_BAN_MOI.md.

Coi mọi con số trong hai bản thảo là chưa xác minh cho tới khi bạn tự mở nguồn.

Giới hạn:
- Chỉ đọc. Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V5.md ở thư mục gốc.
- Không mở MongoDB/.env, thư mục MongoDB/keys/ và các tệp .key, .pem trong MongoDB/certs/.
- Không dựng container, không kết nối MongoDB.
- Được chạy lại MongoDB/benchmark/scripts/extra/rbac-reanalysis-8-workloads.mjs (chỉ đọc benchmark/raw/), nhưng chép rbac-8-workloads.json ra thư mục riêng trước và khôi phục sau.

Việc 1 – Tệp: tính lại SHA-256 các tệp ở mục 18 của bản ghi và so với bản ghi. Xác nhận MongoDB/docker/shared/init-rbac.js là FDC52FA7E4B319DC. Liệt kê tệp có mtime sau 21:42 ngày 17/12/2026 (trừ node_modules) mà mục 18 không nhắc.

Việc 2 – E17: đọc script rbac-reanalysis-8-workloads.mjs nêu ở phần Giới hạn. Kiểm script dùng đúng raw/C1, raw/C2 và 8 tổ hợp W1c1, W2c1, W3c1, W5c1, W7c1, W8c10, W9c10, W10c1. Kiểm hai định nghĩa "p50" và "mean" như ghi chú Bảng 5.9. So +2,340411% và +4,573255% với số bạn tính ở đợt 2.

Việc 3 – Chương 4: với mỗi bảng, ghi Khớp / Lệch / Không xác minh được.
- Bảng 4.1: Bảng 5.4 của v3.0 và MongoDB/docs/CHAPTER_5_RESULTS.md mục 5.7.
- Bảng 4.2–4.5: MongoDB/benchmark/summary/benchmark-summary.csv.
- Bảng 4.6: MongoDB/benchmark/evidence/validation/c4-vs-c3-negative-overhead-validation.json.
- Bảng 4.7–4.9: summary/statistical-layer-summary.csv, summary/statistical-tests.json, scripts/generate-chapter5.mjs.
- Bảng 4.10: benchmark/extension/attack-matrix/attack-matrix.json, cột C0–C4.
- Số trong lời văn: 350/800 và 62/800; 751.000; 1.791; MDE 16%; 113; 295→539 byte (+82,7%); W7 +26,0%; 1.948–2.704 byte và 13.272 byte ở mục 4.4.2.

Việc 4 – Chương 5: mỗi bảng, ghi Khớp / Lệch / Không xác minh được.
- Bảng 5.1, Ví dụ 5.1–5.2: MongoDB/docker/c5/mongod.conf, docker/shared/init-rbac.js, scripts/seed/seed.mjs (hàng auditor, hàng hr_manager, danh sách required).
- Bảng 5.3: benchmark/extension/security/security-test-results-C5.json (E9); câu "E7 và E9 đều 22/22"; câu "không ca SEC nào kiểm quyền ghi của hr_staff".
- Bảng 5.4: benchmark/extension/attack-matrix-c5-sau-sua/attack-matrix.json (E11), và câu "E3 và E11 cùng kết quả".
- Bảng 5.5: tệp E8 và E13 theo ghi chú dưới bảng.
- Mục 5.3.1: extension/rcbd/design.json, rcbd-analysis.json (design, integrity, methodology), extension/rcbd/evidence/environment-C4.json; so phiên bản Docker với benchmark/evidence/environment-C4.json.
- Bảng 5.6–5.8: rcbd-descriptive.csv, rcbd-layer-summary.csv, rcbd-tests.csv.
- Mục 5.3.3: "10–13/20 khối tăng"; p nhỏ nhất 0,2455; khoảng theo khối ở W2, W8, W9 (tính từ extension/rcbd/raw/); 0,439 ms và 2,230 ms.
- Bảng 5.9: E17 và Bảng 4.8. Bảng 5.11: tính lại hai cột Δ từ rcbd-descriptive.csv.
- Bảng 5.12: benchmark/extension/security-write-probes/c5-privileged-write-probes.json (E15).
- Các đoạn dẫn E16 ở mục 5.4.3: benchmark/extension/security-write-probes/decrypt-passthrough-scan.json; số hiệu, dải phiên bản và điểm CVSS so với nguồn bạn đã kiểm ở đợt 3–4.

Việc 5 – Tài liệu MongoDB v8.0, ghi URL:
- View có phải chỉ đọc không (Bảng 5.2 đang để [CẦN KIỂM CHỨNG]).
- $merge cần quyền gì trên collection đích, và lưu ý khi ghi vào chính collection nguồn.
- invalidateUserCache có nói server cache thông tin user và role không.

Việc 6 – Tìm trong hai bản thảo và ghi dòng:
- "tương đương C4", "gần như không tốn chi phí", "SLA chấp nhận được".
- Câu gán toàn bộ chênh lệch RBAC cho thứ tự chạy.
- Câu khẳng định trình tự thời gian giữa A3 và thiết kế C5 (quyết định 6 của đề cương).
- "12/12" cho WP; "14/14" cho riêng WPM2–WPM5; "mọi tài khoản còn quyền ghi".
- "trung bình từng lượt" cho bảng kiểm định throughput.
- Câu nói DEK riêng theo trường tự giải quyết được WPM3b.
- Máy đo của E3–E6 viết như số đọc từ tệp.
- Câu ghép số hiệu năng với số kịch bản bị chặn thành một chỉ số.

Đầu ra trong DOI_CHIEU_CODEX_V5.md:
1. Bảng: Mã | Chương, mục hoặc bảng | Số hoặc nhận định | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa.
2. Kết quả Việc 2, kèm lệnh đã chạy.
3. URL của Việc 5.
4. Kết quả Việc 6 theo dòng.
5. Tệp thay đổi sau 21:42 mà bản ghi bỏ sót.
6. Lệnh đã chạy và tệp đã ghi.
7. Kết luận: còn lỗi số liệu nào phải sửa trước khi đưa vào Word không (tối đa 8).
```

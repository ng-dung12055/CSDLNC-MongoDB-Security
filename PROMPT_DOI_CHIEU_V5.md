# Prompt đối chiếu đợt 5 (17/12/2026)

Đợt 5 kiểm hai bản thảo chương đầu tiên được viết theo đề cương bản 4.1: CHUONG_4_BAN_THAO.md và CHUONG_5_BAN_THAO.md. Kèm theo là một lượt phân tích lại chỉ đọc dữ liệu cũ (E17) và hai dòng mới trong ghi chú G của đề cương (E1-VAL, E17).

Cách chạy:
- Codex và Antigravity chạy song song, mỗi bên một phiên riêng.
- Antigravity chỉ đọc báo cáo đợt 5 của Codex sau khi đã viết xong phần của mình.
- Kết quả ghi vào tệp mới, không ghi đè báo cáo các đợt trước.

Trọng tâm khác các đợt trước: đây là văn bản sẽ đưa vào Word. Mỗi con số, mỗi tên và mỗi câu kết luận đều phải truy được về nguồn.

## Prompt cho Codex

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Đây là đợt đối chiếu thứ năm. Ở đợt 4, bạn đã viết DOI_CHIEU_CODEX_V4.md.

Đầu vào cần kiểm:
- CHUONG_4_BAN_THAO.md và CHUONG_5_BAN_THAO.md (bản thảo, chưa đưa vào Word).
- Mục 18 của NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md.
- Hai dòng E1-VAL và E17 trong ghi chú G của DE_CUONG_BAN_MOI.md.

Coi mọi con số và nhận định trong hai bản thảo là chưa được xác minh cho tới khi bạn tự mở nguồn.

Giới hạn:
- Không sửa Word, đề cương, bản thảo, bản ghi, mã nguồn hay tệp kết quả nào.
- Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V5.md ở thư mục gốc.
- Không đọc hoặc sao chép nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng container và không chạy lệnh nào trên MongoDB.
- Được chạy lại MongoDB/benchmark/scripts/extra/rbac-reanalysis-8-workloads.mjs, nhưng phải chép rbac-8-workloads.json sang thư mục riêng trước, khôi phục sau khi chạy, và báo lệnh đã chạy. Script này chỉ đọc benchmark/raw/.

Việc 1 – Tệp và thao tác (mục 18 của bản ghi):
- Tính lại SHA-256 các tệp trong mục 18 và so với bản ghi.
- Xác nhận init-rbac.js vẫn là FDC52FA7E4B319DC.
- Rà tệp có mtime sau 21:42 ngày 17/12/2026 (trừ node_modules), liệt kê tệp nào mục 18 không nhắc tới.

Việc 2 – E17:
- Đọc rbac-reanalysis-8-workloads.mjs. Kiểm script đọc đúng raw/C1, raw/C2 của E1 và đúng 8 tổ hợp W1c1, W2c1, W3c1, W5c1, W7c1, W8c10, W9c10, W10c1.
- Kiểm hai định nghĩa: "p50" = p50 từng lượt, trung vị qua 10 lượt, % thay đổi, trung vị qua 8; "mean" = mean từng lượt, trung bình qua 10 lượt, % thay đổi, trung vị qua 8.
- So +2,340411% và +4,573255% với số bạn đã tính ở đợt 2.

Việc 3 – Số liệu của Chương 4. Mở nguồn và kết luận Khớp / Lệch / Không xác minh được cho từng bảng:
- Bảng 4.1 với Bảng 5.4 của v3.0 và MongoDB/docs/CHAPTER_5_RESULTS.md mục 5.7.
- Bảng 4.2–4.5 với benchmark/summary/benchmark-summary.csv.
- Bảng 4.6 với evidence/validation/c4-vs-c3-negative-overhead-validation.json.
- Bảng 4.7–4.9 với summary/statistical-layer-summary.csv, summary/statistical-tests.json và generate-chapter5.mjs.
- Bảng 4.10 với extension/attack-matrix/attack-matrix.json, cột C0–C4.
- Các số trong lời văn: 350/800 và 62/800, 751.000 quan sát, 1.791 mẫu, MDE 16%, 113 lần lặp, 295→539 byte (+82,7%), W7 +26,0%, 1.948–2.704 byte và 13.272 byte của A4.

Việc 4 – Số liệu của Chương 5:
- Bảng 5.1 và Ví dụ 5.1–5.2 với docker/c5/mongod.conf, docker/shared/init-rbac.js, scripts/seed/seed.mjs. Đặc biệt: hàng auditor, hàng hr_manager, danh sách `required` của validator.
- Bảng 5.3 với extension/security/security-test-results-C5.json (E9). Kiểm câu "E7 và E9 đều 22/22" và câu "không ca SEC nào kiểm quyền ghi của hr_staff".
- Bảng 5.4 với extension/attack-matrix-c5-sau-sua/attack-matrix.json (E11); câu "E3 và E11 cho cùng control ở mỗi tấn công".
- Bảng 5.5 với E8 và E13.
- Mục 5.3.1 với extension/rcbd/design.json, rcbd-analysis.json (design, integrity, methodology) và extension/rcbd/evidence/environment-C4.json. So phiên bản Docker với evidence/environment-C4.json của E1.
- Bảng 5.6–5.8 với rcbd-descriptive.csv, rcbd-layer-summary.csv, rcbd-tests.csv.
- Mục 5.3.3: "10–13/20 khối tăng" của C2/C1; Wilcoxon p nhỏ nhất 0,2455; khoảng C1/C0 theo khối ở W2, W8, W9 (Claude tính lại từ raw/); p50 W2 ở C1 0,439 ms so với 2,230 ms.
- Bảng 5.9 với E17 và Bảng 4.8.
- Bảng 5.11: tính lại hai cột Δ từ rcbd-descriptive.csv.
- Bảng 5.12 với extension/security-write-probes/c5-privileged-write-probes.json (E15).
- Đoạn quét decrypt và hai CVE với decrypt-passthrough-scan.json (E16) và các nguồn đã kiểm ở đợt 3–4.

Việc 5 – Tài liệu ngoài. Ghi URL cho từng ý:
- View của MongoDB 8.0 là chỉ đọc (Bảng 5.2 đang để [CẦN KIỂM CHỨNG]).
- `$merge` cần `insert` và `update` trên collection đích, và lưu ý khi ghi vào chính collection nguồn.
- invalidateUserCache v8.0 có nói MongoDB cache thông tin user và role không.

Việc 6 – Tìm trong hai bản thảo, kể cả ghi chú dưới bảng:
- "C5 tương đương C4", "gần như không tốn chi phí", "SLA chấp nhận được".
- "chủ yếu phản ánh ảnh hưởng của thứ tự chạy" hoặc câu tương đương gán toàn bộ chênh RBAC cho thứ tự chạy.
- Câu khẳng định A3 được phát hiện trước rồi mới thiết kế C5 (quyết định 6).
- "12/12" cho WP; "14/14" cho riêng WPM2–WPM5; "mọi tài khoản còn quyền ghi".
- "trung bình từng lượt" cho bảng kiểm định throughput.
- Câu nói DEK riêng theo trường tự chặn được tráo.
- Máy đo của E3–E6 trình bày như số đọc từ tệp.
- Câu ghép số hiệu năng và kết quả chặn tấn công thành một chỉ số.

Đầu ra trong DOI_CHIEU_CODEX_V5.md:
1. Bảng: Mã | Chương, mục hoặc bảng | Nhận định hoặc số | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa.
2. Kết quả Việc 2 (E17), kèm lệnh đã chạy nếu có.
3. URL cho Việc 5.
4. Kết quả tìm kiếm Việc 6, ghi rõ dòng.
5. Danh sách tệp thay đổi sau 21:42 mà bản ghi bỏ sót, nếu có.
6. Danh sách lệnh bạn đã chạy và tệp bạn đã ghi.
7. Kết luận: còn lỗi số liệu nào phải sửa trước khi đưa hai chương vào Word không (tối đa 8).
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao đọc bản thảo trước buổi bảo vệ. Đây là đợt phản biện thứ năm. Ở đợt 4, bạn đã viết DOI_CHIEU_ANTIGRAVITY_V4.md.

Đọc theo thứ tự:
1. DE_CUONG_BAN_MOI.md bản 4.1: phần "Quyết định đã chốt", bảng câu hỏi nghiên cứu, phần A, ghi chú G và mục C.
2. CHUONG_4_BAN_THAO.md.
3. CHUONG_5_BAN_THAO.md.
4. Khi cần kiểm tên hoặc số: MongoDB/docker/shared/init-rbac.js, MongoDB/scripts/seed/seed.mjs, MongoDB/docker/c5/mongod.conf, các tệp kết quả mà ghi chú dưới bảng dẫn tới.

Giới hạn:
- Không đọc DOI_CHIEU_CODEX_V5.md cho tới khi viết xong phần của mình.
- Không sửa tệp nào. Chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY_V5.md.
- Không đọc nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng container và không chạy lệnh ghi dữ liệu trên lab.
- Khi nêu tên collection, role, phép thử hay giá trị, mở mã nguồn để kiểm trước. Ở các đợt trước có nhiều tên không khớp lab.
- Phần "Ghi chú cho nhóm" ở cuối mỗi bản thảo không đưa vào Word. Vẫn đọc để biết các câu nhóm cần xác nhận.

Việc 1 – Mạch lập luận của hai chương:
- Chương 4 có dẫn tới Chương 5 theo mạch C0–C4 → giới hạn A3 → C5 → kiểm bảo mật và chi phí không?
- Có chỗ nào lặp giữa hai chương, hoặc giữa chương và tiểu kết?
- Có chỗ nào Chương 5 nói mạnh hơn Chương 4 về cùng một số không?

Việc 2 – Nói quá và tự hạ đóng góp:
- Liệt kê câu nói quá so với bằng chứng, kèm dòng và đề xuất sửa.
- Liệt kê câu tự hạ đóng góp mà bằng chứng cho phép nói mạnh hơn.
- Riêng hai đoạn "Tổng hợp 5.2" và "Tổng hợp 5.4.3": còn đứng được trước hội đồng không?

Việc 3 – Thống kê:
- Cách trình bày "throughput loss" và "throughput change" ở mục 4.3 có đủ để hội đồng không nghi chọn số không?
- Mục 5.3.3 và 5.4.1 có diễn giải CI cấp lớp, Holm và Bonferroni đúng không?
- Bảng 5.9 có đủ để người đọc hiểu vì sao +4,04% thành +0,76% không? Thiếu gì?
- Đối chiếu với H1 và H2 ở hai tiểu kết có khớp với bảng giả thuyết trong đề cương không?

Việc 4 – Trình bày cho Word:
- Bảng nào quá rộng hoặc quá dài cho trang A4, nên tách hay chuyển phụ lục?
- Có thuật ngữ nào dùng không thống nhất giữa hai chương (ví dụ độ trễ/latency, lượt/lần lặp, khối)?
- Đánh số bảng, hình, ví dụ có liên tục không?

Việc 5 – Trả lời 8 câu hỏi trong phần "Ghi chú cho nhóm" (4 câu ở Chương 4, 4 câu ở Chương 5): nêu ý kiến của bạn cho từng câu, kèm lý do.

Việc 6 – Ba câu hỏi bảo vệ mới mà hội đồng dễ hỏi nhất về hai chương này, mỗi câu kèm nguồn trong lab và gợi ý trả lời. Không lặp ba câu đã nêu ở đợt 4.

Việc 7 (chỉ làm nếu Codex không chạy được phần này) – Đối chiếu số với tệp nguồn, ghi Khớp / Lệch / Không xác minh được:
- Bảng 4.1: Bảng 5.4 của v3.0 và MongoDB/docs/CHAPTER_5_RESULTS.md mục 5.7.
- Bảng 4.10 và mục 4.4.2: MongoDB/benchmark/extension/attack-matrix/attack-matrix.json, cột C0–C4.
- Bảng 5.1, Ví dụ 5.1–5.2: docker/c5/mongod.conf, docker/shared/init-rbac.js, scripts/seed/seed.mjs.
- Bảng 5.3: benchmark/extension/security/security-test-results-C5.json (E9).
- Bảng 5.4: benchmark/extension/attack-matrix-c5-sau-sua/attack-matrix.json (E11).
- Bảng 5.5: tệp E8 và E13 theo ghi chú dưới bảng.
- Bảng 5.12: benchmark/extension/security-write-probes/c5-privileged-write-probes.json (E15).
- Đoạn E16 và hai CVE ở mục 5.4.3: decrypt-passthrough-scan.json và các nguồn CVE đã kiểm ở đợt 3–4.
- Tìm: "12/12" cho WP; "14/14" cho riêng WPM2–WPM5; "mọi tài khoản còn quyền ghi"; câu nói DEK riêng theo trường tự chặn được tráo; câu khẳng định A3 được phát hiện trước rồi mới thiết kế C5.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY_V5.md:
0. Nếu làm Việc 7: bảng Mã | Bảng hoặc mục | Số | Nguồn đã mở | Kết quả | Đề xuất sửa.
1. Nhận xét mạch lập luận (Việc 1).
2. Bảng: Mã | Chương, mục | Câu hiện tại | Vấn đề | Đề xuất sửa (Việc 2).
3. Nhận xét thống kê (Việc 3).
4. Nhận xét trình bày (Việc 4).
5. Ý kiến cho 8 câu hỏi (Việc 5).
6. Ba câu hỏi bảo vệ (Việc 6).
7. Kết luận: còn điểm nào chặn việc đưa hai chương vào Word không (tối đa 5).
```

# Đề cương bản viết lại báo cáo MongoDB Security (đã duyệt 17/12/2026)

Nguồn nội dung: [CSDLNC_MongoDB_Security_v3.0.docx](CSDLNC_MongoDB_Security_v3.0.docx). Mẫu trình bày: [Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx](Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx). Phần chữ của bản Định dạng trùng hoàn toàn với v3.0, nên bản này chỉ được dùng làm mẫu. Tham khảo cách dẫn: báo cáo Cassandra CH14CSDLNC_HoanThien_v2.docx, đi từ tác nhân sang truy vấn, thiết kế, triển khai, rồi kịch bản EXP có tiêu chí đạt.

Số trang lấy từ mục lục lưu sẵn trong v3.0, chưa đối chiếu PDF. Không file nào có rubric. Phiếu chấm chỉ có ô trống.

## Quyết định đã chốt

1. Chương 4 đổi tên thành "Đánh giá C0–C4: kiểm thử, benchmark gốc và giới hạn của phân quyền theo collection". Ma trận tấn công chạy sau benchmark gốc, trên máy thứ hai, và chương phải ghi rõ điều này.
2. Gom RQ1–RQ8 thành ba câu hỏi nghiên cứu, xem bảng ánh xạ bên dưới.
3. Đã chạy thêm phép thử quyền ghi của hr_staff trên C5 và chọn cách (a): bỏ quyền `insert`/`update` trên `employees` của hr_staff ở C5, rồi kiểm chứng lại. Kết quả nằm ở mục "Kết quả phép thử WP1–WP5".
4. Chương 2 giữ đủ phần index, transaction, điều khiển đồng thời và replication. Chỉ rút phần mô tả cơ chế bảo mật.

## Câu hỏi nghiên cứu mới

| Mã mới | Câu hỏi | Mã cũ trong v3.0 | Giả thuyết | Trả lời ở |
|---|---|---|---|---|
| RQ1 | Mỗi lớp từ C0 đến C5 chặn được mối đe dọa nào trong các kịch bản đã kiểm, và còn lại rủi ro gì? | RQ1, RQ2, RQ3 (phần client–server), RQ7 | H1, H3, H5 | 4.1, 4.4, 5.2, 5.4 |
| RQ2 | Mỗi lớp làm latency và throughput thay đổi bao nhiêu, và ước lượng nào còn đứng được khi đã kiểm định và ngẫu nhiên hóa thứ tự chạy? | RQ5, RQ8 | H2, H4, H6 | 4.2, 4.3, 5.3, 5.4 |
| RQ3 | Khi cần truy vấn trên trường mã hóa, quản lý khóa hoặc chạy replica set, phải đánh đổi gì giữa truy vấn, lưu trữ, rò rỉ và độ bền? | RQ4, RQ3 (phần nội bộ cụm) | — | 6.1–6.4 |
| (Kết luận) | Khuyến nghị chọn cấu hình theo mô hình nguy cơ | RQ6 | — | Kết luận |

Khi viết lại, phải đổi mọi tham chiếu RQ theo bảng trên.

## A. Đề cương

| Chương | Câu hỏi chính | Mục con | Kết quả quan trọng nhất cần giữ |
|---|---|---|---|
| 1. Bài toán SecureHR và câu hỏi nghiên cứu | Hệ nhân sự có trường nhạy cảm nhúng trong document cần những lớp bảo vệ nào, và mỗi lớp tốn bao nhiêu? | 1.1 SecureHR: tác nhân, dữ liệu nhạy cảm, yêu cầu truy cập theo trường · 1.2 RQ1–RQ3 và giả thuyết · 1.3 Nghiên cứu liên quan và khoảng trống · 1.4 Phạm vi, phương pháp, đóng góp | Bảng vai trò × trường, lập từ role thật trong `docker/shared/init-rbac.js`. Bảng nối RQ với thí nghiệm và mục trả lời. |
| 2. Kiến trúc MongoDB và các rủi ro cần kiểm chứng | Đặc điểm nào của MongoDB tạo ra rủi ro, và rủi ro nào phải đo bằng thực nghiệm? | 2.1 Mô hình document, embedding và ranh giới phân quyền · 2.2 BSON, index, query planner, WiredTiger · 2.3 Transaction, điều khiển đồng thời, replication và nhất quán · 2.4 Cơ chế bảo mật của Community và mô hình nguy cơ T1–T9 | Đơn vị phân quyền nhỏ nhất là collection hoặc view. Bảng T1–T9 nối với tấn công và test kiểm chứng. |
| 3. Thiết kế và triển khai môi trường C0–C4 | Làm sao bật từng lớp riêng rẽ và đo trên cùng dataset, index và workload? | 3.1 Yêu cầu thiết kế, kiến trúc lab, dữ liệu · 3.2 Cấu hình C0–C4 · 3.3 Triển khai xác thực, RBAC, mạng/TLS, CSFLE · 3.4 SEC01–SEC15 và W1–W10 kèm tiêu chí đạt | Bảng C0–C4. Seed 20260822 và checksum dataset. Tiêu chí đạt định trước. |
| 4. Đánh giá C0–C4: kiểm thử, benchmark gốc và giới hạn của phân quyền theo collection | C0–C4 chặn được gì và tốn bao nhiêu? Một test PASS chứng minh được gì? | 4.1 Kết quả SEC01–SEC15 · 4.2 Benchmark gốc: 800 run · 4.3 Kiểm định thống kê và Holm · 4.4 Ma trận tấn công C0–C4 và lỗ hổng A3 | 15/15 PASS. Chỉ 3/64 có ý nghĩa, đều là C4/C3 ở W1, W5, W10. hr_staff đọc salary dạng rõ ở C2/C3 dù SEC05 PASS. C4 chặn 6/9. |
| 5. Cấu hình C5, kiểm thử và đối chiếu hiệu năng bằng RCBD | C5 đóng được lỗ hổng nào, kiểm chứng lại phát hiện gì, và có đổi hiệu năng vượt nhiễu không? | 5.1 Thiết kế C5 và lý do chọn view · 5.2 Kiểm thử C5: SEC16–SEC22, cột C5 của ma trận tấn công, phép thử quyền ghi WP1–WP5 trước và sau khi sửa · 5.3 Thiết kế và kết quả RCBD · 5.4 Đối chiếu benchmark gốc với RCBD, ma trận C0–C5, rủi ro còn lại | C5 đạt 22/22 và chặn 9/9 trong các kịch bản đã chọn. Phép thử quyền ghi tìm ra 3 lỗ hổng toàn vẹn (WP1–WP3); sau khi bỏ quyền ghi của hr_staff, cả 5 phép thử đều bị chặn. C5/C4 −0,31%, CI95 [−2,77; 1,15]%. RBAC +4,04% so với +0,76%. |
| 6. Đánh giá mở rộng: replica set, mã hóa và truy vấn trên dữ liệu mã hóa | Khi cần truy vấn trên trường mã hóa hoặc chạy nhiều node, phải đánh đổi gì? | 6.1 Bốn phương án P/D/R/H · 6.2 Xoay vòng CMK và crypto-shredding · 6.3 Replica set: keyFile, TLS nội bộ, write concern · 6.4 Queryable Encryption và quy tắc chọn chế độ | R chậm ×153,97. D để lộ 20 lớp ciphertext, bị khôi phục 100,00% khi có phụ trợ chính xác. QE: truy vấn bằng ×2,0, truy vấn khoảng ×5,3, nạp 111 so với 23.314 doc/s. RS01–RS07 đạt 7/7. |

Phần cuối: Kết luận trả lời RQ1–RQ3 mỗi câu một lần và nêu khuyến nghị (thay RQ6 cũ). Một mục "Hạn chế và các mối đe dọa đến tính hợp lệ". Hướng phát triển. Tài liệu tham khảo. Phụ lục theo mẫu bản Định dạng.

## B. Bảng chuyển nội dung

| Chương hoặc mục mới | Mục gốc trong v3.0 | Giữ, gộp, rút hoặc chuyển phụ lục | Bảng, hình hoặc số liệu cần dẫn | Điểm cần Codex đối chiếu |
|---|---|---|---|---|
| Lời mở đầu | LỜI MỞ ĐẦU (tr. 13) | Rút còn khoảng 1 trang, viết sau cùng | 15/15, 800 run, 22/22 | Mỗi số phải khớp Kết luận |
| 1.1 | 1.1, 1.2 (tr. 15); 4.3 (tr. 37) | Gộp, rút | Bảng 3.3 và Bảng 4.1, ghép thành bảng vai trò × trường | Bảng phải khớp `init-rbac.js`. `salaries` là sentinel (`seed.mjs:93`). |
| 1.2 | 1.3, 1.4 (tr. 16–17) | Viết lại theo RQ1–RQ3 | Bảng 1.1 mới | Đổi mọi tham chiếu RQ |
| 1.3 | 1.6 (tr. 18–20) | Rút còn khoảng 1,5 trang | Bảng 1.3 | DOI và năm của [38]–[50] |
| 1.4 | 1.5, 1.7, 1.8, 1.9 (tr. 17–22) | Gộp | Bảng 1.2 | Phiên bản so với evidence môi trường |
| 2.1 | 2.1, 2.4, phần privilege action của 2.5 (tr. 23–25) | Giữ, rút | Hình 2.1, Bảng 2.2 | — |
| 2.2 | 2.3, 2.6, 2.7 (tr. 24–26) | Giữ. Bỏ số kết quả, chỉ dẫn chiếu sang chương sau. | Bảng 2.1 | — |
| 2.3 | 2.2, phần transaction của 2.5, 2.8, 2.9 (tr. 23–26) | Giữ đủ lý thuyết. Số đo chuyển sang 6.3. | — | — |
| 2.4 | Chương 3 (tr. 28–35); 2.10 (tr. 27) | Gộp, rút mạnh. Ví dụ 3.1 chuyển PL A. Gộp Bảng 3.2 và 2.3. | Bảng 3.1, 3.2, 3.3, 2.3; Hình 3.1 | Mục 3.7.2 nêu tính năng 8.2 trong khi lab dùng 8.0.13; tài liệu [7] và [13] là bản v7.0. [CẦN KIỂM CHỨNG] |
| 3.1 | 4.1–4.4 (tr. 36–37); 5.2 (tr. 45) | Gộp Bảng 4.2 và 5.1 | Hình 4.1, Bảng 4.1, 4.2/5.1 | CPU, RAM 23,338 GiB, các phiên bản |
| 3.2 | 4.9 (tr. 41); 5.3 (tr. 46) | Gộp, chỉ giữ một bảng | Bảng 4.4/5.2, Hình 4.2 | — |
| 3.3 | 4.5–4.7 (tr. 38–39) | Giữ, rút. Ví dụ code chuyển PL A. | Ví dụ 4.1–4.3 | Ví dụ 4.2 so với role thật |
| 3.4 | Phần SEC01–SEC15 của 4.8 (tr. 39); 5.4–5.6 (tr. 46–47) | Gộp thành bảng kịch bản có tiêu chí đạt | Bảng 4.3, 5.3 | 200 warm-up; 1.000 op; W7 20 op; 800 run; 751.000 quan sát; 1.791 mẫu; 350/800 run ngắn |
| 4.1 | 5.7 (tr. 48) | Giữ | Bảng 5.4 | `benchmark/summary/security-test-results.csv` |
| 4.2 | 5.8, 5.13 (tr. 49–55) | Giữ bảng, rút lời. Bảng 5.7, 5.8 có thể chuyển phụ lục. | Bảng 5.5–5.8, 5.10; Hình 5.1–5.4 | `benchmark/summary/benchmark-summary.csv` |
| 4.3 | 5.9–5.12 (tr. 52–53); 6.2 (tr. 60) | Gộp, đặt Bảng 5.9, 6.2, 6.3 cạnh nhau | Bảng 5.9, 6.2, 6.3; Hình 5.5, 6.1 | Throughput lệch giữa Bảng 5.9 và CSV (C.4) |
| 4.4 | Phần C0–C4 của 6.4 (tr. 66–69); cuối 4.3 | Chuyển lên. Ghi máy thứ hai, chạy 26/11/2026. | Bảng 6.7, 6.8 (C0–C4); A4, A6 | `extension/attack-matrix/attack-matrix.json` |
| (bỏ) | 5.14, Bảng 5.11 (tr. 55) | Rút, Bảng 6.15 thay thế | — | — |
| 5.1 | 4.10 (tr. 41–42) | Chuyển xuống. Thêm bảng ngắn so sánh view với collection riêng, CSFLE và `$redact`/projection ở ứng dụng. | Bảng 4.5, Ví dụ 4.4–4.5 | `docker/c5/mongod.conf`, `init-rbac.js:57-76` |
| 5.2 | Phần test của 6.5 (tr. 69–70); cột C5 của 6.4 | Gộp, thêm WP1–WP5 | Bảng 6.9, Hình 6.4, bảng WP mới | `extension/security/security-test-results-C5.json` (sinh 17/12); `extension/security-write-probes/c5-write-probes.json` |
| 5.3 | 6.3 (tr. 62–66); phần E2 của 6.1 | Giữ | Bảng 6.4–6.6, Hình 6.2 | `design.json`; C4/C0 dùng Bonferroni (C.4) |
| 5.4 | 6.9 (tr. 80); phần chi phí của 6.5; Hình 6.3 | Gộp, thêm bảng rủi ro còn lại sau C5 | Bảng 6.15, Hình 6.3 | Các cột Δ của Bảng 6.15 lấy từ Bảng 6.4 |
| 6.1 | 6.6 (tr. 70–74) | Giữ | Bảng 6.10, 6.11; Hình 6.5–6.7 | `extension/encrypted-query/` |
| 6.2 | 6.7 (tr. 74) | Giữ, rút | Bảng 6.12 | `extension/key-management/` |
| 6.3 | Phần RS của 6.8 (tr. 75–77) | Giữ, dẫn chiếu lý thuyết ở 2.3 | Bảng 6.13; w:1 0,7532 ms, w:majority 5,6079 ms | RS05: ack 45,6 ms; đọc trên secondary sau 110,3 và 121,4 ms |
| 6.4 | Phần QE của 6.8 (tr. 77–80); phần RQ4 của 6.10 | Giữ | Bảng 6.14, Hình 6.8–6.9 | `extension/replica-qe/replica-qe.json` (C.3) |
| Kết luận | KL (tr. 85); 5.15, 5.17 (tr. 56–58); 6.10, 6.12 (tr. 82–83) | Gộp, trả lời RQ1–RQ3 mỗi câu một lần | — | Đối chiếu số với Lời mở đầu |
| Hạn chế và tính hợp lệ | 5.16 (tr. 57); 6.11 (tr. 83) | Gộp | — | — |
| Hướng phát triển | tr. 86 | Rút, cân nhắc bỏ ý blockchain | — | — |
| PL A, PL B | PL A, PL B (tr. 93–94); 4.11 (tr. 43) | Chuyển 4.11 và các ví dụ cấu hình vào phụ lục. Thêm danh sách tệp bằng chứng kèm SHA-256. | Ví dụ 3.1, 4.1–4.5 | Danh sách tệp bằng chứng cuối cùng |

### Nội dung đang lặp trong v3.0

| Nội dung | Vị trí |
|---|---|
| Overhead mô tả 4,04 / 3,08 / 5,71%, cùng W5/W10 | 5.10–5.12, Bảng 5.9, 5.15, 5.17, Bảng 6.2, cột "Nghiên cứu gốc" của Bảng 6.5, KL đoạn 2 |
| RBAC được giải thích là do thứ tự chạy | Ghi chú sau Bảng 5.9, 5.15, 6.2 (ý 3), 6.3 (ý 3), 6.10, 6.12, KL đoạn 2–3 |
| 3/64 khác biệt có ý nghĩa | Ghi chú sau Bảng 5.9, 6.2 (ý 1), 6.10, KL đoạn 3 |
| C5 đạt 22/22, chặn 9/9, không có overhead | Lời mở đầu, 4.10, 6.5, 6.10, 6.12, KL đoạn 4 |
| 0→1→2→3→6→9 | 6.4, Bảng 6.15, KL đoạn 4 |
| A3 và SEC05 | 2.1, 2.4, cuối 4.3, 6.4, 6.9, 6.10, KL đoạn 4 |
| 295→539 byte (+82,7%) và W7 | 2.3, 6.2, 6.3, 6.6, KL đoạn 5 |
| R ×154, D ×1,16, H ×1,33 | 2.6, 6.6, 6.12, KL đoạn 5 |
| QE ×2 / ×5 / khoảng 200 lần / khoảng 18 lần | 6.8, 6.10, 6.12, KL đoạn 6 |
| Bảng trùng | 4.4 với 5.2; 4.2 với 5.1; danh sách SEC ở Bảng 4.3, 5.4, 6.9 |

## Kết quả phép thử WP1–WP5 (17/12/2026)

- **Script:** [MongoDB/scripts/security/run-c5-write-probes.mjs](MongoDB/scripts/security/run-c5-write-probes.mjs).
- **Kết quả:** [MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json](MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json).
- **Môi trường:** container C5 đang chạy trên máy này.
- **Tài khoản:** hr_staff là bên tấn công. Ở C5, role này có `find` trên view và `insert`/`update` trên `employees`, không có quyền đọc key vault. hr_manager là bên kiểm tra, có khóa giải mã.
- **Dữ liệu:** chỉ dùng document canary. Cả 5 canary đã được xóa và số employee trở về 10.000. Script không động tới các tệp kết quả SEC01–SEC22.

| ID | Phép thử | Kỳ vọng an toàn | Kết quả |
|---|---|---|---|
| WP1 | hr_staff insert một employee có ba trường nhạy cảm là BinData subtype 6 ngẫu nhiên | Bị từ chối | **Được chấp nhận.** `$jsonSchema` chỉ kiểm tra `bsonType: binData`. Khi hr_manager gọi `decrypt`, hàm không báo lỗi mà trả lại nguyên BinData, nên ứng dụng nhận về Binary thay vì con số. |
| WP2 | hr_staff ghi đè salary của một employee bằng BinData ngẫu nhiên | Bị từ chối | **Được chấp nhận.** `modifiedCount` = 1. Lương thật bị mất, và hr_manager cũng nhận lại BinData mà không có báo lỗi. |
| WP3 | hr_staff dùng pipeline update `{$set: {salary: "$citizenId"}}` | Bị từ chối | **Được chấp nhận.** hr_manager giải mã salary thành công và nhận về giá trị citizenId. Ba trường dùng chung một DEK và ciphertext CSFLE không gắn với tên trường. |
| WP4 | hr_staff đọc document gốc qua `findOneAndUpdate` | Bị từ chối | Bị từ chối, vì findAndModify cần quyền `find`. |
| WP5 | hr_staff dùng `matchedCount` để dò một mức lương đoán đúng | Không khớp | `matchedCount` = 0, vì randomized CSFLE sinh IV mới cho mỗi lần mã hóa. |

**Diễn giải:**
- C5 đã chặn được đường **đọc**, gồm A3, SEC16–SEC18 và WP4. Đường **ghi** của hr_staff vẫn cho phép làm giả, ghi đè và tráo ciphertext.
- `init-rbac.js:65-74` cho thấy ở C4, hr_staff đã có sẵn `insert`/`update` trên `employees`. Vậy lỗ hổng này đã có từ C4, không phải do C5 tạo ra. [CẦN KIỂM CHỨNG] bằng cách chạy lại script trên C4.
- hr_staff không đọc được key vault nên không tạo được ciphertext hợp lệ. Vì vậy quyền `insert`/`update` của role này trên `employees` dường như không phục vụ nghiệp vụ hợp lệ nào.
- WP1 dùng byte ngẫu nhiên. Nếu byte đầu tình cờ là 1 hoặc 2 (khoảng 2/256), `decrypt` sẽ báo lỗi thay vì trả lại nguyên giá trị. Kết luận về việc ghi được chấp nhận không đổi.

### Đã xử lý theo cách (a), ngày 17/12/2026

- **Thay đổi:** [MongoDB/docker/shared/init-rbac.js](MongoDB/docker/shared/init-rbac.js). Ở C5, hr_staff chỉ còn `find` trên `employees_directory` và `departments`. C0–C4 giữ nguyên.
- **Kiểm chứng lại trên C5 dựng mới:**

| Kiểm chứng | Kết quả | Tệp |
|---|---|---|
| Checksum dataset | `78dec25ca9ceb4b4…`, trùng các lần chạy trước | `benchmark/datasets/C5-10000.json`, `extension/attack-matrix-c5-sau-sua/datasets/C5-10000.json` |
| SEC01–SEC22 | 22/22 PASS | [security-test-results-C5.json](MongoDB/benchmark/extension/security/security-test-results-C5.json) |
| WP1–WP5 | 5/5 bị chặn (WP1–WP3 bị từ chối vì "not authorized") | [c5-write-probes.json](MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json) |
| Cột C5 của ma trận tấn công | 9/9 bị chặn | [attack-matrix-c5-sau-sua/](MongoDB/benchmark/extension/attack-matrix-c5-sau-sua/) |

- **Bằng chứng trước khi sửa:** gồm kết quả SEC sinh lúc 08:22Z và WP1–WP5 có 3 lỗ hổng. Tất cả được giữ ở [_archive/2026-12-17-truoc-sua-hr_staff/](MongoDB/benchmark/extension/_archive/2026-12-17-truoc-sua-hr_staff/).
- **Ma trận C0–C5 gốc:** chạy trên máy thứ hai ngày 26/11/2026, giữ nguyên tại `extension/attack-matrix/`. Lần chạy lại cột C5 diễn ra trên máy này, nên khi dẫn phải ghi rõ máy đo.
- **RCBD không cần chạy lại**, vì benchmark đo bằng tài khoản `app` ([run-randomized-blocks.mjs:82](MongoDB/benchmark/scripts/run-randomized-blocks.mjs#L82)), không dùng hr_staff.

**Những chỗ phải cập nhật khi viết:**
- Bảng 4.5: hàng "Quyền hr_staff, auditor" ghi rõ ở C5, hr_staff không còn quyền ghi trên `employees`.
- Ví dụ 4.5: dòng chú thích "hr_staff (C5): find chỉ trên view; insert/update trên employees" phải sửa. Dòng này cũng có trong `MongoDB/docs/report/edits_ch1_5.py`.
- Bảng 3.3 ghi hr_staff được "CRUD hồ sơ cơ bản". Ở C5, hr_staff chỉ còn đọc danh bạ; thao tác ghi đi qua hr_manager hoặc ứng dụng. Đây là cái giá về nghiệp vụ, và mục 5.1 cần nêu.
- WP3 cho thấy ciphertext CSFLE không gắn với tên trường, và cả ba trường dùng chung một DEK. Những tài khoản còn quyền ghi (hr_manager, ứng dụng) vẫn tráo được ciphertext. Đưa vào bảng rủi ro còn lại, kèm cách giảm thiểu: DEK riêng cho từng trường và kiểm tra kiểu dữ liệu sau khi giải mã.
- Chưa chạy WP1–WP5 trên C4 để xác nhận lỗ hổng đã có từ C4. [CẦN KIỂM CHỨNG] trước khi viết câu đó.

## C. Các điểm cần xử lý trước khi viết

**C.1. Chênh lệch RBAC +4,04% so với +0,76%.**
- Hai thí nghiệm khác nhau cùng lúc ở thứ tự chạy, máy đo, chỉ số (trung bình so với p50 trong khối), tập workload (16 tổ hợp so với 8) và cách tổng hợp.
- Theo trung bình, RCBD cho RBAC +8,963% (`rcbd-layer-summary.csv`, cột độ nhạy).
- CI95 [0,21; 1,09]% không chứa 0, nên chi phí RBAC nhỏ nhưng chưa biến mất.
- **Câu cần sửa:** ghi chú sau Bảng 5.9, ý 3 của 6.3, 6.10, KL đoạn 3.
- **Đề xuất thay bằng:** "Khi thay đổi đồng thời thứ tự chạy, máy đo, tập workload và chỉ số tổng hợp, ước lượng RBAC giảm từ +4,04% xuống +0,76% (CI95 [0,21; 1,09]%). Thiết kế hiện tại chưa tách được đóng góp của từng yếu tố."
- **Codex:** tính lại p50 trên dữ liệu gốc với đúng 8 workload trùng RCBD.
- Câu về cache user/role ở 6.3 chưa có nguồn. [CẦN KIỂM CHỨNG]

**C.2. Phạm vi của C5.**
- 22/22 và 9/9 chỉ đúng trong các kịch bản viết sẵn, chạy trên một standalone ở máy thứ hai. SEC22 và A8 gọi hàm `input-guard.mjs`, không đi qua API thật.
- Chi phí chỉ đo trên đường truy cập của `app`. Câu "không có overhead đo được" sửa thành "không phát hiện thay đổi vượt khoảng ±3% trên đường truy cập của tài khoản ứng dụng".
- `disabledProtocols: TLS1_0,TLS1_1` chưa có test nào kiểm tra. [CẦN KIỂM CHỨNG]
- Tệp kết quả C5 sinh ngày 17/12/2026, muộn hơn v3.0.
- WP1–WP3 cho thấy C5 ban đầu chỉ đóng đường đọc. Đường ghi được đóng sau khi bỏ quyền ghi của hr_staff (xem mục "Đã xử lý theo cách (a)"). Mục 5.2 kể theo trình tự: phát hiện, sửa, kiểm chứng lại.

**C.3. Giới hạn của QE.**
- Ba node chạy trên một máy. Dùng `bypassQueryAnalysis`. Chỉ thử một bộ tham số. Không đo compaction ECOC.
- 0,00% chỉ đúng trước kẻ tấn công có bản sao dữ liệu, không bao gồm kẻ quan sát mẫu truy cập.
- Cột insert của Bảng 6.14 không so sánh được: p50 của P (6,70 ms) cao hơn D (6,19 ms), p95 37,87 so với 12,42 ms. [CẦN KIỂM CHỨNG] thứ tự đo.
- Thống nhất hệ số: tỉ lệ nạp khoảng 210 (428,9 so với 90.172,7 ms), dung lượng khoảng 17,47 lần (68.626.732 so với 3.928.944 B). Bỏ cách ghi "khoảng 200" và "khoảng 18".

**C.4. Nhãn thống kê và số lệch.**
- Hàng C4/C0 của Bảng 6.5 dùng Bonferroni trong 8 workload, không phải Holm.
- Throughput loss trong Bảng 5.9 (3,90 / 3,00 / 5,39%) khác `statistical-layer-summary.csv` (−3,327 / −3,92 / −4,928). [CẦN KIỂM CHỨNG]
- TLS ở dữ liệu gốc: sign test p = 0,0768, Wilcoxon p = 0,008. Nêu cả hai.
- Ghi rõ "11–18%" chỉ là khoảng của 4 workload CSFLE có ý nghĩa; trung vị cấp lớp là +8,19%.

**C.5. Cách kể phát hiện A3 và các mục bổ sung.**
- Kể đúng trình tự: SEC01–SEC15 kiểm tra quyền theo collection; A3 lộ ra từ ma trận tấn công; C5 được thiết kế sau.
- Thêm bảng rủi ro còn lại sau C5: WP1–WP3, lộ credential của hr_manager, mẫu truy cập khi dùng QE, T6 chưa có tấn công kiểm chứng, tính sẵn sàng/DoS, master key nằm trên máy client.
- Ma trận 9×6 chỉ kiểm chứng ánh xạ threat–control, không chứng minh C5 an toàn.
- Thay cụm "SLA chấp nhận được" bằng ngưỡng cụ thể hoặc câu có điều kiện.
- Ngày trên bìa: "tháng 10 năm 2026" sớm hơn ngày truy cập tài liệu (27/11/2026).
- Điền cột "Nội dung thực hiện" trong phiếu chấm. Hỏi giảng viên có cần khai báo việc dùng AI không.
- Khi nộp mã nguồn, loại `MongoDB/.env`, `keys/` và private key trong `certs/`.

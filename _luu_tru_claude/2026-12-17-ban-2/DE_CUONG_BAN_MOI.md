# Đề cương bản viết lại báo cáo MongoDB Security (bản 2, 17/12/2026)

Bản 2 sửa bản 1 theo [DOI_CHIEU_CODEX.md](DOI_CHIEU_CODEX.md) và [DOI_CHIEU_ANTIGRAVITY.md](DOI_CHIEU_ANTIGRAVITY.md). Bản 1 lưu ở [_luu_tru_claude/2026-12-17-ban-1/](_luu_tru_claude/2026-12-17-ban-1/). Những chỗ sửa so với bản 1 được liệt kê ở cuối tệp, mục "Thay đổi so với bản 1".

Nguồn nội dung: [CSDLNC_MongoDB_Security_v3.0.docx](CSDLNC_MongoDB_Security_v3.0.docx). Mẫu trình bày: [Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx](Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx). Phần chữ của bản Định dạng trùng hoàn toàn với v3.0, nên bản này chỉ được dùng làm mẫu. Tham khảo cách dẫn: báo cáo Cassandra CH14CSDLNC_HoanThien_v2.docx, đi từ tác nhân sang truy vấn, thiết kế, triển khai, rồi kịch bản EXP có tiêu chí đạt.

Số trang lấy theo PDF bản Định dạng, do Codex đối chiếu (DOI_CHIEU_CODEX.md, mục 3). Không file nào có rubric. Phiếu chấm chỉ có ô trống.

## Quyết định đã chốt

1. Chương 4 tên là "Đánh giá C0–C4: kiểm thử, benchmark gốc và giới hạn của phân quyền theo collection". Mục 4.4 chỉ trình bày các cột C0–C4 của ma trận tấn công. Ma trận đủ C0–C5 chỉ xuất hiện một lần, ở 5.4.
2. Gom RQ1–RQ8 thành ba câu hỏi nghiên cứu (bảng bên dưới). Giả thuyết được gom 1:1 với RQ1 và RQ2. RQ3 là câu hỏi khám phá, không có giả thuyết kiểm định.
3. **Quyền ghi của hr_staff ở C5: giữ cách (a).** Ở C5, hr_staff bị bỏ `insert`/`update` trên `employees`. Báo cáo nêu rõ cái giá về nghiệp vụ: ở C5 hr_staff không còn tự sửa hồ sơ cơ bản. Tách collection (referencing) được nêu ở 5.1 như phương án giải quyết tận gốc và đưa vào Hướng phát triển.
4. **CVE-2026-106434: ghi vào báo cáo, không nâng cấp thư viện trong bản này.** Lab dùng libmongocrypt 1.20.1, thuộc dải bị ảnh hưởng (bản vá từ 1.20.5). Nâng cấp sẽ làm stack khác với các đợt đo trước. Bản `mongodb-client-encryption` nào đóng gói libmongocrypt ≥ 1.20.5: [CẦN KIỂM CHỨNG].
5. **Không chạy WP trên C4.** Báo cáo chỉ nói "cấu hình C0–C4 cấp cho hr_staff `insert`/`update` trên `employees` (`init-rbac.js`)", không nói "C4 có cùng lỗ hổng". Không có câu nào khẳng định kết quả hành vi trên C4.
6. **Không khẳng định trình tự thời gian "phát hiện A3 xong mới thiết kế C5".** Ma trận gốc ngày 26/11/2026 đã chạy cả C0–C5. Thứ tự các chương là thứ tự lập luận: C0–C4 chặn được gì, còn hở gì, C5 nhắm vào chỗ hở nào, kiểm chứng ra sao. Không ghi mốc ngày phát hiện, trừ khi nhóm có bằng chứng riêng.
7. **Kết quả SEC01–SEC15 trên C4:** dẫn 15/15 PASS như Bảng 5.4 của v3.0 (lượt ngày 22/08/2026). Tệp đang có trong `benchmark/summary/` được một phiên làm việc trước sinh lại ngày 17/12/2026 lúc 07:48:22Z, cũng 15/15 PASS. Báo cáo ghi rõ bản 22/08 chỉ còn trong v3.0, tệp gốc đã bị thay.
8. Chương 2 giữ đủ phần index, transaction, điều khiển đồng thời và replication, trong giới hạn 4 mục con (xem phần A).

## Câu hỏi nghiên cứu và giả thuyết

| Mã mới | Câu hỏi | Mã cũ trong v3.0 | Giả thuyết | Trả lời ở |
|---|---|---|---|---|
| RQ1 | Mỗi lớp từ C0 đến C5 chặn được mối đe dọa nào trong các kịch bản đã kiểm, và còn lại rủi ro gì? | RQ1, RQ2, RQ3 (phần client–server), RQ7 | H1 | 4.1, 4.4, 5.2, 5.4 |
| RQ2 | Mỗi lớp làm latency và throughput thay đổi bao nhiêu, và ước lượng nào còn đứng được khi đã kiểm định và ngẫu nhiên hóa thứ tự chạy? | RQ5, RQ8 | H2 | 4.2, 4.3, 5.3, 5.4 |
| RQ3 | Khi cần truy vấn trên trường mã hóa, quản lý khóa hoặc chạy replica set, phải đánh đổi gì giữa truy vấn, lưu trữ, rò rỉ và độ bền? | RQ4, RQ3 (phần nội bộ cụm) | Không có (câu hỏi khám phá, trả lời bằng số đo mô tả) | 6.1–6.4 |
| (Kết luận) | Khuyến nghị chọn cấu hình theo mô hình nguy cơ | RQ6 | — | Kết luận |

Hai giả thuyết dưới đây gom lại các giả thuyết đã khai báo trong v3.0 (v3.0, mục 1.4). Không thêm giả thuyết mới sau khi đã có số liệu.

| Mã mới | Phát biểu | Gom từ v3.0 |
|---|---|---|
| H1 | Authentication, RBAC, TLS và CSFLE lần lượt giảm khả năng truy cập vượt quyền, nghe lén đường truyền và đọc plaintext trên server. C4 vẫn để hở các tấn công ở tầng ứng dụng và tầng toàn vẹn dữ liệu, và chỉ control bổ sung mới đóng được. | H1, phần bảo vệ của H2, H3, H5 |
| H2 | Cấu hình càng đầy đủ thì latency và tài nguyên càng có xu hướng tăng, và chi phí của từng lớp vẫn còn khi đã kiểm soát thứ tự chạy. | Phần overhead của H2, H4, H6 |

Khi viết lại, phải đổi mọi tham chiếu RQ và H theo hai bảng trên. Ví dụ: câu "xác nhận giả thuyết H5" ở v3.0 mục 6.4 đổi thành "ủng hộ vế thứ hai của H1".

## A. Đề cương

| Chương | Câu hỏi chính | Mục con | Kết quả quan trọng nhất cần giữ |
|---|---|---|---|
| 1. Bài toán SecureHR và câu hỏi nghiên cứu | Hệ nhân sự có trường nhạy cảm nhúng trong document cần những lớp bảo vệ nào, và mỗi lớp tốn bao nhiêu? | 1.1 SecureHR: tác nhân, dữ liệu nhạy cảm, mẫu truy vấn, lý do chọn embedding · 1.2 RQ1–RQ3, H1–H2 · 1.3 Nghiên cứu liên quan và khoảng trống · 1.4 Phạm vi, phương pháp, đóng góp | Bảng vai trò × trường lập từ `docker/shared/init-rbac.js`, có cột riêng cho C0–C4 và C5. Một đoạn giải thích lý do chọn embedding (xem ghi chú E dưới bảng). Bảng nối RQ với thí nghiệm và mục trả lời. |
| 2. Kiến trúc MongoDB và các rủi ro cần kiểm chứng | Đặc điểm nào của MongoDB tạo ra rủi ro, và rủi ro nào phải đo bằng thực nghiệm? | 2.1 Mô hình document, embedding và ranh giới phân quyền · 2.2 Lưu trữ, truy vấn và nhất quán: BSON, index, query planner, WiredTiger, transaction, điều khiển đồng thời, replication · 2.3 Mô hình nguy cơ T1–T9, xác thực, RBAC, TLS · 2.4 Mã hóa cấp trường, schema validation, quản lý khóa, Queryable Encryption | Đơn vị phân quyền nhỏ nhất là collection hoặc view. Bảng T1–T9 nối với tấn công và test kiểm chứng. Tính năng gắn đúng phiên bản: lab chạy 8.0.13. Tính năng của 8.2 chỉ được nêu kèm nhãn phiên bản. |
| 3. Thiết kế và triển khai môi trường C0–C4 | Làm sao bật từng lớp riêng rẽ và đo trên cùng dataset, index và workload? | 3.1 Yêu cầu thiết kế, kiến trúc lab, dữ liệu · 3.2 Cấu hình C0–C4 · 3.3 Triển khai xác thực, RBAC, mạng/TLS, CSFLE · 3.4 Kịch bản thực nghiệm: SEC01–SEC15, A1–A9, W1–W10, kèm tiêu chí đạt và bảng nguồn gốc thực nghiệm | Bảng C0–C4. Seed 20260822 và checksum dataset. Tiêu chí đạt định trước. Bảng A1–A9 (ghi chú F). Bảng nguồn gốc thực nghiệm (ghi chú G). |
| 4. Đánh giá C0–C4: kiểm thử, benchmark gốc và giới hạn của phân quyền theo collection | C0–C4 chặn được gì và tốn bao nhiêu? Một test PASS chứng minh được gì? | 4.1 Kết quả SEC01–SEC15 · 4.2 Benchmark gốc: 800 run · 4.3 Kiểm định thống kê và Holm · 4.4 Ma trận tấn công trên C0–C4 và giới hạn A3 | 15/15 PASS. Chỉ 3/64 có ý nghĩa, đều là C4/C3 ở W1, W5, W10. hr_staff đọc salary dạng rõ ở C2/C3 dù SEC05 PASS: SEC05 kiểm collection `salaries`, A3 kiểm trường trong `employees`. C4 chặn 6/9. Ma trận chạy ngày 26/11/2026, không cùng đợt với 800 run (22/08/2026). |
| 5. Cấu hình C5, kiểm thử và đối chiếu hiệu năng bằng RCBD | C5 đóng được lỗ hổng nào, kiểm chứng lại phát hiện gì, và có đổi hiệu năng vượt nhiễu không? | 5.1 Thiết kế C5, lý do chọn view và cái giá về nghiệp vụ · 5.2 Kiểm thử C5: SEC16–SEC22, cột C5 của ma trận, phép thử quyền ghi WP · 5.3 Thiết kế và kết quả RCBD · 5.4 Đối chiếu benchmark gốc với RCBD, ma trận C0–C5, rủi ro còn lại | C5 đạt 22/22 và chặn 9/9 trong các kịch bản đã chọn. Phép thử quyền ghi trên cấu hình C5 ban đầu: 3/5 phép được server chấp nhận (WP1–WP3). Sau khi bỏ quyền ghi của hr_staff: 6/6 bị từ chối với mã Unauthorized (bản 2 của script). C5/C4 −0,31%, CI95 [−2,77; 1,15]%, 0/8 workload có ý nghĩa sau Holm. RBAC: +4,04% (gốc, trung bình), +2,34% (gốc, p50, 8 workload chung), +0,76% (RCBD). |
| 6. Đánh giá mở rộng: replica set, mã hóa và truy vấn trên dữ liệu mã hóa | Khi cần truy vấn trên trường mã hóa hoặc chạy nhiều node, phải đánh đổi gì? | 6.1 Bốn phương án P/D/R/H · 6.2 Xoay vòng CMK và crypto-shredding · 6.3 Replica set: keyFile, TLS nội bộ, write concern · 6.4 Queryable Encryption và quy tắc chọn chế độ | R chậm ×153,97. D để lộ 20 lớp ciphertext, bị khôi phục 100,00% khi có phụ trợ chính xác. QE: truy vấn bằng ×2,0, truy vấn khoảng ×5,3, nạp 111 so với 23.314 doc/s. RS01–RS07 đạt 7/7. |

Phần cuối gồm:
- Kết luận trả lời RQ1–RQ3, mỗi câu một lần, kèm khuyến nghị (thay RQ6 cũ).
- Mục "Hạn chế và các mối đe dọa đến tính hợp lệ".
- Hướng phát triển. Có thêm hai ý: tách collection (referencing) và nâng libmongocrypt lên ≥ 1.20.5 rồi chạy lại WP.
- Tài liệu tham khảo.
- Phụ lục theo mẫu bản Định dạng.

### Ghi chú E. Lý do chọn embedding (mục 1.1 và 3.1)

Antigravity lưu ý rằng nếu không giải thích vì sao ba trường nhạy cảm được nhúng vào `employees`, hội đồng có thể hỏi có phải nhóm cố ý thiết kế sai để tạo ra A3.

Đoạn văn cần có các ý sau. **[CẦN NHÓM XÁC NHẬN: đây có đúng là lý do thiết kế ban đầu không]**
- Một hồ sơ nhân viên được đọc và ghi trọn trong một document, nên hưởng tính nguyên tử của thao tác trên một document.
- Workload W1–W10 được xây trên mô hình này.
- Collection `salaries` là sentinel (`seed.mjs:93`) để kiểm quyền theo collection (SEC05). Nó không chứa dữ liệu lương thật của mô hình.
- Hệ quả, được báo cáo như một phát hiện: RBAC theo collection không tách được trường nhúng. View ở C5 giải quyết được đường đọc. Còn đường ghi thì phải bỏ hẳn quyền ghi (cách (a)) hoặc tách collection.

### Ghi chú F. Bảng kịch bản A1–A9 (mục 3.4)

Lấy từ `benchmark/extension/attack-matrix/attack-matrix.json`, khóa `attacks`. Tiêu chí lấy từ khóa `note` của cùng tệp: SUCCEEDED là tấn công đạt mục tiêu, BLOCKED là bị một control chặn. Mỗi cấu hình được dựng mới và seed cùng dataset.

| ID | Mối đe dọa | Tấn công | Tác nhân |
|---|---|---|---|
| A1 | T1 | Đọc dữ liệu không xác thực | Client bất kỳ trong mạng lab, không credential |
| A2 | T2 | Lạm quyền tài khoản ứng dụng (đọc salaries, drop collection) | Tài khoản ứng dụng bị chiếm (SQLi/RCE ở backend) |
| A3 | T2/T5 | Nhân viên quyền thấp đọc citizenId/salary/bankAccount | Insider hr_staff (C1: tài khoản dùng chung) |
| A4 | T4 | Nghe lén đường truyền (passive on-path) | Thiết bị trung gian chụp gói tin |
| A5 | T5 | DBA/root hoặc server bị chiếm đọc trường nhạy cảm | Quản trị viên CSDL / kẻ chiếm quyền root |
| A6 | T5 | Đánh cắp file dữ liệu/backup rồi mở bằng mongod --noauth | Kẻ có bản sao volume/đĩa/backup |
| A7 | T7 | Server-side JavaScript injection ($where) | Tài khoản ứng dụng gửi filter chứa JavaScript |
| A8 | T7 | NoSQL operator injection ({"$ne": null}) qua API | Người dùng cuối gửi JSON độc hại |
| A9 | T8 | Ghi trường nhạy cảm dạng plaintext (client bỏ qua mã hóa) | Client lỗi/độc hại có quyền insert |

Ghi chú phạm vi:
- Không có kịch bản nào cho T6 và T9. Bảng T1–T9 ở 2.3 phải ghi rõ hai mối đe dọa này chưa có tấn công kiểm chứng.
- A8 và SEC22 gọi trực tiếp hàm trong `input-guard.mjs`, chưa đi qua HTTP API.
- Codex nên trích thêm công cụ và điều kiện SUCCEEDED của từng tấn công từ `scripts/security/run-attack-matrix.mjs`.

### Ghi chú G. Bảng nguồn gốc thực nghiệm (mục 3.4)

Thời điểm ghi theo UTC, lấy từ khóa `generatedAt`/`completedAt` của từng tệp. Ví dụ, 26/11 20:38Z là 27/11 03:38 theo giờ Việt Nam.

| Mã | Thí nghiệm | Thời điểm (UTC) | Máy đo | Quyền hr_staff lúc chạy | Bằng chứng |
|---|---|---|---|---|---|
| E1 | Benchmark gốc, 800 run C0–C4 | 22/08/2026 10:14–10:59 | AMD Ryzen 5 5500U (`benchmark/evidence/environment-C4.json`) | Nhánh C0–C4 (C0 không xác thực) | `benchmark/raw/`, `benchmark/summary/` |
| E1-SEC | SEC01–SEC15 trên C4 | 22/08/2026 (bản trong v3.0). Tệp hiện có: 17/12/2026 07:48:22 | Ryzen 5 5500U | Nhánh C0–C4 | `benchmark/summary/security-test-results.json` |
| E1-TK | Phân tích thống kê lại dữ liệu E1 (không đo thêm) | 26/11/2026 20:39 | — | — | `benchmark/summary/statistical-tests.json` |
| E2 | RCBD 20 khối × 6 cấu hình × 8 workload | Xong lúc 26/11/2026 21:06 | Intel Core i7-14700K (`extension/rcbd/evidence/environment-C4.json`) | Trước khi sửa, nhưng chỉ đo bằng `app` | `extension/rcbd/` |
| E3 | Ma trận tấn công A1–A9 × C0–C5 | 26/11/2026 20:38 | "Máy thứ hai" theo v3.0 mục 6.1. JSON không ghi host. | Trước khi sửa | `extension/attack-matrix/` |
| E4 | Truy vấn trên dữ liệu mã hóa P/D/R/H | 26/11/2026 21:07 | Như E3 [CẦN KIỂM CHỨNG] | — | `extension/encrypted-query/` |
| E5 | Quản lý khóa K1–K3 | 26/11/2026 21:07 | Như E3 [CẦN KIỂM CHỨNG] | — | `extension/key-management/` |
| E6 | Replica set và QE | 26/11/2026 21:38 | Như E3 [CẦN KIỂM CHỨNG] | — | `extension/replica-qe/` |
| E7 | SEC01–SEC22 trên C5 ban đầu | 17/12/2026 08:22:07 | Ryzen 5 5500U | Có `insert`/`update` | `extension/_archive/2026-12-17-truoc-sua-hr_staff/security/` |
| E8 | WP1–WP5 trên C5 ban đầu (script bản 1) | 17/12/2026 12:18:56 | Ryzen 5 5500U | Có `insert`/`update` | `extension/_archive/2026-12-17-truoc-sua-hr_staff/security-write-probes/` |
| E9 | SEC01–SEC22 trên C5 sau sửa | 17/12/2026 12:24:05 | Ryzen 5 5500U | Chỉ `find` | `extension/security/security-test-results-C5.json` |
| E10 | WP1–WP5 sau sửa (script bản 1) | 17/12/2026 12:24:11 | Ryzen 5 5500U | Chỉ `find` | `extension/_archive/2026-12-17-wp-script-ban-1-sau-sua-rbac/` |
| E11 | Cột C5 của ma trận, sau sửa | 17/12/2026 12:24:41 | Ryzen 5 5500U | Chỉ `find` | `extension/attack-matrix-c5-sau-sua/` |
| E12 | WP1, WP1b, WP2–WP5 sau sửa (script bản 2) | 17/12/2026 13:23:48 | Ryzen 5 5500U | Chỉ `find` | `extension/security-write-probes/c5-write-probes.json` |

Đường dẫn trong bảng tính từ `MongoDB/benchmark/`. Thời điểm của E3 (20:38) gần với lúc ghi môi trường RCBD trên i7-14700K (20:41). Chi tiết này phù hợp với mô tả "máy thứ hai" nhưng không chứng minh được, vì JSON của E3 không ghi host.

## B. Bảng chuyển nội dung

| Chương hoặc mục mới | Mục gốc trong v3.0 | Giữ, gộp, rút hoặc chuyển phụ lục | Bảng, hình hoặc số liệu cần dẫn | Điểm cần Codex đối chiếu |
|---|---|---|---|---|
| Lời mở đầu | LỜI MỞ ĐẦU (tr. 13) | Rút còn khoảng 1 trang, viết sau cùng | 15/15, 800 run, 22/22 | Mỗi số phải khớp Kết luận |
| 1.1 | 1.1, 1.2 (tr. 15); 4.3 (tr. 37) | Gộp, rút. Thêm đoạn lý do chọn embedding (ghi chú E). | Bảng 3.3 (tr. 30) và Bảng 4.1, ghép thành bảng vai trò × trường có cột C5 | Bảng phải khớp `init-rbac.js`. `salaries` là sentinel (`seed.mjs:93`). |
| 1.2 | 1.3, 1.4 (tr. 16–17) | Viết lại theo RQ1–RQ3 và H1–H2 | Bảng 1.1 mới (Bảng 1.1 hiện có 8 RQ) | Đổi mọi tham chiếu RQ và H |
| 1.3 | 1.6 (tr. 18–21; caption Bảng 1.3 ở tr. 20) | Rút còn khoảng 1,5 trang | Bảng 1.3 | DOI và năm của [38]–[50] (Codex đã kiểm 12 mục có DOI; [46] là báo cáo kỹ thuật, không có DOI) |
| 1.4 | 1.5 (tr. 17), 1.7, 1.8 (tr. 21), 1.9 (tr. 22) | Gộp | Bảng 1.2 (tr. 18) | Phiên bản so với evidence môi trường |
| 2.1 | 2.1, 2.4, phần privilege action của 2.5 (tr. 23–25) | Giữ, rút | Hình 2.1, Bảng 2.2 | — |
| 2.2 | 2.3, 2.6, 2.7 (tr. 24–26); 2.2, phần transaction của 2.5, 2.8, 2.9 (tr. 23–27) | Gộp, giữ đủ lý thuyết. Bỏ số kết quả, chỉ dẫn chiếu sang chương sau. Số đo replication chuyển sang 6.3. | Bảng 2.1 | — |
| 2.3 | Phần T1–T9, xác thực, RBAC, TLS của Chương 3 (tr. 28–35) và 2.10 (tr. 27) | Gộp, rút | Bảng 2.3 (tr. 27), 3.1, 3.2 (tr. 28), 3.3 (tr. 30) | Thêm dòng T6, T9 "chưa có tấn công kiểm chứng" |
| 2.4 | Phần CSFLE, QE, schema validation, quản lý khóa của Chương 3 (tr. 28–35) | Gộp, rút. Ví dụ 3.1 (tr. 31) chuyển PL A. | Hình 3.1 (tr. 35) | Mục 3.7.2 nêu prefix/suffix/substring của 8.2 trong khi lab chạy 8.0.13: ghi kèm nhãn "từ 8.2, không có trong lab". Tài liệu [7] và [13] trỏ v7.0; các mục `/docs/manual/` nên cố định về `/docs/v8.0/`. |
| 3.1 | 4.1–4.4 (tr. 36–38); 5.2 (tr. 45) | Gộp Bảng 4.2 và 5.1 | Hình 4.1, Bảng 4.1, 4.2/5.1 | Ryzen 5 5500U, RAM 23,338 GiB, giới hạn container 2 CPU và 4 GiB, các phiên bản |
| 3.2 | 4.9 (tr. 41); 5.3 (tr. 46) | Gộp, chỉ giữ một bảng, giữ cột mục đích của Bảng 5.2 | Bảng 4.4/5.2, Hình 4.2 | — |
| 3.3 | 4.5–4.7 (tr. 38–39) | Giữ, rút. Ví dụ code chuyển PL A. | Ví dụ 4.1–4.3 | Ví dụ 4.2 dùng tên và quyền minh họa cũ: gắn nhãn minh họa hoặc cập nhật theo `init-rbac.js` |
| 3.4 | Phần SEC01–SEC15 của 4.8 (tr. 39–40); 5.4–5.6 (tr. 46–47); danh sách tấn công của 6.4 | Gộp thành bảng kịch bản có tiêu chí đạt. Thêm bảng A1–A9 (ghi chú F) và bảng nguồn gốc thực nghiệm (ghi chú G). | Bảng 4.3, 5.3 | 800 run; 751.000 quan sát; 1.791 mẫu; 1.000 op đa số, W7 20 op; warm-up tối đa 200 op (W7 tối đa 3). **350/800 run không có mẫu Docker stats hoàn tất trong cửa sổ đo; chỉ 62/800 cửa sổ ngắn hơn 500 ms.** Bỏ cách nói "350 run ngắn hơn một chu kỳ" của v3.0. |
| 4.1 | 5.7 (tr. 48) | Giữ | Bảng 5.4 | Dẫn lượt 22/08 theo v3.0. Ghi rõ tệp hiện có sinh lại 17/12/2026 07:48:22Z (quyết định 7). |
| 4.2 | 5.8 (tr. 49–52), 5.13 (tr. 55) | Giữ bảng, rút lời. Bảng 5.7, 5.8 có thể chuyển phụ lục. | Bảng 5.5–5.8, 5.10; Hình 5.1–5.4 | `benchmark/summary/benchmark-summary.csv`. Bảng 5.10 là lượt kiểm riêng theo thứ tự C4→C3: dẫn `benchmark/evidence/validation/c4-vs-c3-negative-overhead-validation.json`. |
| 4.3 | 5.9–5.12 (tr. 52–54); 6.2 (tr. 60–61) | Gộp, đặt Bảng 5.9, 6.2, 6.3 cạnh nhau | Bảng 5.9 và Hình 5.5 (tr. 54); Bảng 6.2 (tr. 60); Bảng 6.3 và Hình 6.1 (tr. 61) | Throughput: hai đại lượng khác nhau, xem C.4 |
| 4.4 | Phần C0–C4 của 6.4 (tr. 66–69); cuối 4.3 (tr. 37) | Chuyển lên, chỉ các cột C0–C4. Ghi ngày 26/11/2026 và máy đo theo ghi chú G. | Bảng 6.7 (tr. 67), 6.8 (tr. 68), chỉ C0–C4 | `extension/attack-matrix/attack-matrix.json`. Phân biệt SEC05 (collection `salaries`) với A3 (trường trong `employees`). |
| (bỏ) | 5.14, Bảng 5.11 (tr. 55) | Rút, Bảng 6.15 thay thế. Nếu cần, giữ số liệu Bảng 5.11 (W3 avg/P95/throughput) ở phụ lục. | — | — |
| 5.1 | 4.10 (tr. 41–43) | Chuyển xuống. Thêm bảng ngắn so sánh view với tách collection, CSFLE và `$redact`/projection ở ứng dụng. Nêu cái giá về nghiệp vụ của cách (a). | Bảng 4.5, Ví dụ 4.4–4.5 (Ví dụ 4.5 ở tr. 43) | `docker/c5/mongod.conf`, `init-rbac.js:57-79`. Bảng 4.5 thêm hàng quyền ghi. Ví dụ 4.5 sửa chú thích quyền ghi cũ (cũng có trong `MongoDB/docs/report/edits_ch1_5.py:241`). |
| 5.2 | Phần test của 6.5 (tr. 68–70); cột C5 của 6.4 | Gộp, thêm bảng WP | Bảng 6.9 (tr. 70), bảng WP mới. Hình 6.4 (tr. 68) là ma trận gốc nhiều cấu hình, nên cột C5 chạy lại dùng bảng riêng. | `extension/security/security-test-results-C5.json`; `extension/security-write-probes/c5-write-probes.json` (bản 2); archive E7, E8, E10 |
| 5.3 | 6.3 (tr. 62–66); phần E2 của 6.1 (tr. 59) | Giữ. Ghi rõ RCBD chạy ngày 26/11 trên RBAC trước sửa, và vì sao không cần chạy lại (C.2). | Bảng 6.4–6.6 (tr. 63), Hình 6.2 (tr. 64) | `design.json`; hàng C4/C0 dùng Bonferroni (C.4) |
| 5.4 | 6.9 (tr. 80–81); phần chi phí của 6.5; Hình 6.3 (tr. 65) | Gộp. Đây là nơi duy nhất trình bày ma trận đủ C0–C5. Thêm bảng rủi ro còn lại sau C5 (C.5). | Bảng 6.15, Hình 6.3 | Các cột Δ của Bảng 6.15 lấy từ Bảng 6.4 (Codex tính lại: C1–C5 so C0 là +1,0/+0,5/+5,2/+12,0/+10,4%) |
| 6.1 | 6.6 (tr. 70–74) | Giữ | Bảng 6.10 và Hình 6.5 (tr. 71); Bảng 6.11 và Hình 6.6–6.7 (tr. 72) | `extension/encrypted-query/` |
| 6.2 | 6.7 (tr. 74–75) | Giữ, rút | Bảng 6.12 (tr. 74) | `extension/key-management/` |
| 6.3 | Phần RS của 6.8 (tr. 75–77; write concern mô tả ở tr. 79) | Giữ, dẫn chiếu lý thuyết ở 2.2 | Bảng 6.13; w:1 0,7532 ms, w:majority 5,6079 ms | RS05: ack 45,6 ms; đọc trên secondary sau 110,3 và 121,4 ms. Tách phép đo p50 khỏi quan sát RS05. |
| 6.4 | Phần QE của 6.8 (từ cuối tr. 76 đến tr. 79); phần RQ4 của 6.10 (tr. 82) | Giữ | Bảng 6.14 (tr. 77), Hình 6.8–6.9 (tr. 78) | `extension/replica-qe/replica-qe.json` (C.3) |
| Kết luận | KL (tr. 85–86); 5.15, 5.17 (tr. 56, 58); 6.10, 6.12 (tr. 82–83) | Gộp, trả lời RQ1–RQ3 mỗi câu một lần | — | Đối chiếu số với Lời mở đầu |
| Hạn chế và tính hợp lệ | 5.16 (tr. 57); 6.11 (tr. 83) | Gộp. Thêm: CVE-2026-106434, phạm vi WP, nguồn gốc bằng chứng (ghi chú G). | — | — |
| Hướng phát triển | tr. 86–87 | Rút, cân nhắc bỏ ý blockchain. Thêm referencing và nâng libmongocrypt. | — | — |
| PL A, PL B | PL A (tr. 93), PL B (tr. 94–95); 4.11 (tr. 43–44) | Chuyển 4.11 và các ví dụ cấu hình vào phụ lục. Thêm danh sách tệp bằng chứng kèm SHA-256, tính trên gói nộp cuối cùng. | Ví dụ 3.1 (tr. 31), 4.1–4.5 (tr. 38–43) | Danh sách tệp bằng chứng cuối cùng |

### Nội dung đang lặp trong v3.0

| Nội dung | Vị trí |
|---|---|
| Ba trung vị overhead 4,04 / 3,08 / 5,71% | 5.10–5.12, Bảng 5.9, Bảng 6.2, cột "Nghiên cứu gốc" của Bảng 6.5, KL đoạn 2 |
| Số riêng của W5/W10 (latency 6,86% / 9,09%; throughput loss 6,41% / 8,33%) | 5.10–5.12, 5.15. 5.17 chỉ nêu nhận định chung. |
| RBAC được giải thích là do thứ tự chạy | Ghi chú sau Bảng 5.9, 5.15, 6.2 (ý 3, nêu là khả năng), 6.3 (ý 3), 6.10, 6.12, KL đoạn 2–3. Các đoạn từ 6.3 trở đi khẳng định mạnh hơn 6.2. |
| 3/64 khác biệt có ý nghĩa | Ghi chú sau Bảng 5.9 (5.12), 6.2 (ý 1), 6.10, KL đoạn 3 |
| 22/22 | Lời mở đầu, 4.10, 6.5, 6.12, KL đoạn 4 |
| Chặn 9/9 và không có overhead của C5 | 6.12, KL đoạn 4. Lời mở đầu chỉ nêu ma trận 9 kịch bản. |
| 0→1→2→3→6→9 | 6.4, Bảng 6.15, KL đoạn 4 |
| A3 và SEC05 | 2.1, 2.4 (giải thích cơ chế), cuối 4.3, 6.4, 6.9, 6.10, KL đoạn 4 |
| 295→539 byte (+82,7%) và W7 | 2.3, 6.2, 6.3, 6.6, KL đoạn 5 (làm tròn 83%) |
| R ×154, D ×1,16, H ×1,33 | 2.6 (chỉ R), 6.6, 6.12 và KL ("16–33%", R khoảng 150 lần) |
| QE ×2 / ×5 / nạp khoảng 210 lần / dung lượng khoảng 17,5 lần | 6.8. Riêng 6.12 và KL viết "khoảng 200" và "18 lần", cần thống nhất theo C.3. |
| Bảng giao nhau | 4.4 với 5.2; 4.2 (lựa chọn công nghệ) với 5.1 (môi trường); 4.3 (kỳ vọng SEC01–22), 5.4 (kết quả 15 ca), 6.9 (7 ca bổ sung) |

## Kết quả phép thử quyền ghi WP (17/12/2026)

- **Script:** [MongoDB/scripts/security/run-c5-write-probes.mjs](MongoDB/scripts/security/run-c5-write-probes.mjs), bản 2.
- **Kết quả bản 2:** [MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json](MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json).
- **Môi trường:** container C5 trên máy Ryzen 5 5500U, libmongocrypt 1.20.1. Phiên bản được script ghi vào khóa `libmongocryptVersion`.
- **Tài khoản:** hr_staff là bên tấn công. hr_manager là bên kiểm tra, giữ khóa giải mã.
- **Dữ liệu:** chỉ dùng document canary, xóa sau mỗi lần chạy. Số employee luôn trở về 10.000.

**Cách phân loại.**
- Bản 1 coi mọi lỗi là REJECTED. Bản 2 chỉ tính lỗi Unauthorized (code 13) là REJECTED. Lỗi khác được ghi là ERROR, tức không kết luận được, và bị tính là không an toàn.
- Ciphertext giả ở bản 2 có byte đầu cố định 0x00, nên kết quả tất định.
- Bản 2 thêm WP1b, dùng BinData subtype 0.

| ID | Phép thử | Kỳ vọng an toàn | C5 ban đầu (E8, script bản 1) | C5 sau sửa (E12, script bản 2) |
|---|---|---|---|---|
| WP1 | hr_staff insert employee có ba trường nhạy cảm là BinData subtype 6 giả | Bị từ chối | **Được chấp nhận.** `$jsonSchema` chỉ kiểm `bsonType: binData`. `decrypt` của hr_manager không báo lỗi và trả lại nguyên BinData. | Từ chối, code 13 |
| WP1b | Như WP1 nhưng dùng BinData subtype 0 | Bị từ chối | Chưa thử | Từ chối, code 13 |
| WP2 | hr_staff ghi đè salary bằng BinData giả | Bị từ chối | **Được chấp nhận**, `modifiedCount` = 1. Lương thật bị mất. | Từ chối, code 13 |
| WP3 | Pipeline update `{$set: {salary: "$citizenId"}}` | Bị từ chối | **Được chấp nhận.** hr_manager giải mã salary và nhận về giá trị citizenId (chung DEK, ciphertext không gắn với tên trường). | Từ chối, code 13 |
| WP4 | Đọc document gốc qua `findOneAndUpdate` | Bị từ chối | Bị từ chối ("not authorized"), vì findAndModify cần quyền `find` | Từ chối, code 13 |
| WP5 | Dùng `matchedCount` dò một mức lương đoán đúng | Không khớp | `matchedCount` = 0 (randomized CSFLE) | Từ chối, code 13 |

**Diễn giải.**
- Trên cấu hình C5 ban đầu, đường **đọc** đã bị chặn (A3, SEC16–SEC18, WP4) nhưng đường **ghi** của hr_staff vẫn mở. Sau khi bỏ quyền ghi, cả 6 phép thử đều bị từ chối.
- Hạn chế của lượt E8: script bản 1 coi mọi lỗi là REJECTED. Hạn chế này chỉ chạm tới WP4. Thông báo lưu lại là "not authorized", tức đúng là lỗi phân quyền; chỉ có mã lỗi là không được ghi. Ba kết quả "được chấp nhận" và WP5 không bị ảnh hưởng.
- **CVE-2026-106434** (MONGOCRYPT-966, CWE-354, CVSS 5.3): ở libmongocrypt 1.5.0 đến trước 1.20.5, explicit decrypt trả lại nguyên một payload không nhận ra thay vì báo lỗi. Nguồn: [Debian security tracker](https://security-tracker.debian.org/tracker/CVE-2026-106434), [OpenCVE](https://app.opencve.io/cve/CVE-2026-106434).
  - Trên 1.20.1 của lab, với 96 byte ngẫu nhiên, **245/256** giá trị byte đầu bị trả lại nguyên. **11/256** giá trị (1, 2, 4, 6, 7, 9, 11, 14, 15, 16, 17) gây lỗi. Antigravity và Claude đều quét đủ 256 giá trị và cho cùng kết quả.
  - Bản 1 ghi "khoảng 2/256" là sai.
  - Kết luận rằng server chấp nhận bản ghi giả không phụ thuộc vào lỗi này. Lỗi chỉ quyết định việc ứng dụng nhận về Binary hay nhận lỗi.
  - Câu cho báo cáo: "Ứng dụng phải dùng libmongocrypt ≥ 1.20.5 và kiểm tra kiểu dữ liệu sau khi giải mã."
- Ở C0–C4, cấu hình `init-rbac.js` cấp cho hr_staff `insert`/`update` trên `employees`. Chưa chạy WP trên C4 (quyết định 5), nên không viết rằng C4 có cùng lỗ hổng.
- Bản 1 viết quyền `update` của hr_staff "không phục vụ nghiệp vụ hợp lệ nào". Câu này **sai**. Bảng 3.3 giao hr_staff "CRUD hồ sơ cơ bản", gồm sửa fullName, email, phone, active, departmentId, là những trường không cần mã hóa. Chỉ có `insert` là không dùng được hợp lệ, vì `$jsonSchema` bắt buộc ba trường đã mã hóa mà hr_staff không có khóa.

**Những chỗ phải cập nhật khi viết:**
- **Bảng 3.3 / bảng vai trò × trường:** thêm cột C5. Ở C5, hr_staff chỉ đọc danh bạ. Việc sửa hồ sơ cơ bản chuyển cho hr_manager hoặc đi qua ứng dụng.
- **Mục 5.1:** nêu cái giá này, kèm phương án tách collection (`employees_public` / `employees_sensitive`). Với phương án đó, hr_staff giữ được quyền ghi hồ sơ cơ bản mà không chạm tới trường nhạy cảm.
- **Bảng 4.5:** thêm hàng quyền ghi.
- **Ví dụ 4.5:** sửa chú thích "hr_staff (C5): find chỉ trên view; insert/update trên employees". Dòng này cũng có trong `MongoDB/docs/report/edits_ch1_5.py:241`.
- **Mục 5.2:** kể theo thứ tự cấu hình ban đầu → kết quả WP → sửa quyền → kiểm chứng lại. Không gắn mốc ngày phát hiện A3 (quyết định 6).

## C. Các điểm cần xử lý trước khi viết

**C.1. Chênh lệch RBAC +4,04% so với +0,76%.**
- Hai thí nghiệm khác nhau cùng lúc ở thứ tự chạy, máy đo, chỉ số, tập workload (16 tổ hợp so với 8) và cách tổng hợp.
- Codex và Antigravity tính lại độc lập trên raw của E1, cùng ra kết quả. Cách tính: lấy p50 của từng lượt, rồi trung vị qua 10 lượt, trên đúng 8 workload chung với RCBD.
  - Trung vị chênh C2/C1 theo p50 là **+2,34%** (Codex: +2,3404%).
  - Cùng 8 workload, nếu tính theo mean thì ra +4,57% (Codex: +4,5733%).
- Như vậy, riêng việc đổi chỉ số (mean sang p50) đã giải thích được một phần. Phần còn lại, từ +2,34% xuống +0,76%, là thứ tự chạy và máy đo trộn lẫn, thiết kế hiện tại không tách được.
- RCBD: CI95 bootstrap cấp lớp [0,21; 1,09]% không chứa 0, nhưng 0/8 workload có ý nghĩa riêng lẻ sau Holm (Wilcoxon p ≥ 0,2455). Tám workload dùng chung 20 lần dựng, nên CI cấp lớp chỉ là chỉ báo xu hướng.
- RCBD tính theo trung bình cho RBAC +8,963% (cột độ nhạy của `rcbd-layer-summary.csv`).
- **Câu cần sửa:** ghi chú sau Bảng 5.9, ý 3 của 6.3, 6.10, KL đoạn 3.
- **Đề xuất thay bằng:** "Trên dữ liệu gốc, chỉ riêng việc đổi chỉ số từ trung bình sang p50 (cùng 8 workload của RCBD) đã giảm ước lượng RBAC từ +4,57% xuống +2,34%. Khi ngẫu nhiên hóa thứ tự trên máy thứ hai, ước lượng còn +0,76% (CI95 bootstrap cấp lớp [0,21; 1,09]%; 0/8 workload có ý nghĩa sau Holm). Phần chênh còn lại gồm cả ảnh hưởng của thứ tự chạy và của phần cứng, thiết kế hiện tại không tách riêng được."
- Ghi +2,34% là phân tích bổ sung trên dữ liệu cũ, không phải chạy lại benchmark.
- **Câu về cache ở 6.3:**
  - Vế cơ chế: dẫn [MongoDB 8.0, invalidateUserCache](https://www.mongodb.com/docs/v8.0/reference/command/invalidateUserCache/) (MongoDB có cache thông tin user/role).
  - Vế "custom role không đắt hơn readWrite": không có tài liệu định lượng. Viết là "phù hợp với cơ chế cache", không viết như kết luận đã được chứng minh.

**C.2. Phạm vi của C5.**
- 22/22 và 9/9 chỉ đúng trong các kịch bản viết sẵn, chạy trên một standalone. Máy đo xem ghi chú G: E3 là máy thứ hai, E9 và E11 là máy Ryzen.
- SEC22 và A8 gọi hàm `input-guard.mjs`, không đi qua API thật.
- **Chi phí hiệu năng.** Thay câu "không có overhead đo được" (và cả câu "±3%" của bản 1) bằng số đo: "Trên đường truy cập của tài khoản ứng dụng, C5/C4 thay đổi −0,31% ở trung vị cấp lớp (CI95 bootstrap [−2,77; 1,15]%), 0/8 workload có ý nghĩa sau Holm. Hai workload đồng thời có khoảng tin cậy rộng hơn: W8c10 Δp50 −5,41% (CI95 [−12,77; 5,83]%), W9c10 CI95 [−7,46; 9,75]%." Thiết kế không định trước ngưỡng tương đương, nên không viết "C5 tương đương C4".
- **RCBD không cần chạy lại sau khi sửa quyền hr_staff.** RCBD chỉ đo bằng `app` (`run-randomized-blocks.mjs:82`), và quyền của `app` cùng cấu hình `mongod` không đổi. Phải ghi kèm phạm vi:
  - RCBD chạy ngày 26/11 trên RBAC trước sửa.
  - RCBD không đo chi phí đọc view của hr_staff/auditor.
  - RCBD không đo chi phí chuyển thao tác sửa hồ sơ cơ bản sang ứng dụng.
- **`disabledProtocols: TLS1_0,TLS1_1`** là thiết lập cấu hình, chưa có test bắt tay TLS 1.0/1.1. Image `mongo:8.0.13-noble` dùng OpenSSL 3, có thể đã chặn sẵn hai phiên bản này. Vì vậy không khẳng định C5 khác C4 ở tầng TLS. [CẦN KIỂM CHỨNG] nếu muốn giữ hàng này trong Bảng 4.5 như một nâng cấp đã kiểm.
- Các tệp kết quả C5 hiện dùng sinh ngày 17/12/2026, muộn hơn v3.0. Dẫn đúng timestamp theo ghi chú G.

**C.3. Giới hạn của QE.**
- Ba node chạy trên một máy. Dùng `bypassQueryAnalysis`. Chỉ thử một bộ tham số (contentionFactor 8). Không đo compaction ECOC.
- QE cần replica set **hoặc sharded cluster**, không chạy trên standalone ([QE limitations v8.0](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/reference/limitations/)). Sửa câu "chỉ chạy trên replica set" ở 6.10.
- 0,00% chỉ là kết quả của phép khôi phục tần suất lương từ bản sao dữ liệu, với dữ liệu phụ trợ đã định. Con số này không áp dụng cho kẻ quan sát mẫu truy cập.
- **Cột insert của Bảng 6.14.** P có p50 6,70 ms, D 6,19 ms; p95 37,87 so với 12,42 ms. Script đo theo thứ tự cố định P → D → QE, ngay sau pha nạp, mà pha nạp kết thúc bằng 10.000 doc QE (`run-replica-qe.mjs:222-252`). Vì vậy không dùng cột này để so P với D. Nguyên nhân P chậm hơn chưa được cô lập, không khẳng định.
- **Thống nhất hệ số:**
  - Tỉ lệ nạp: khoảng 210 (428,9 so với 90.172,7 ms).
  - Dung lượng: khoảng 17,47 lần (68.626.732 so với 3.928.944 B). Đây là `storageStats.size` (BSON chưa nén) cộng `totalIndexSize`, không phải dung lượng trên đĩa sau nén. Claude đã kiểm: P = 2.950.000 + 978.944; QE = 48.793.900 + 19.832.832 (gồm cả ESC và ECOC).
  - Bỏ cách ghi "khoảng 200" và "18 lần".

**C.4. Nhãn thống kê và số lệch.**
- Hàng C4/C0 của Bảng 6.5 dùng Bonferroni trong 8 workload (`analyze-randomized-blocks.mjs`, p × 8), không phải Holm.
- **Throughput.** Bảng 5.9 (3,90 / 3,00 / 5,39%) và `statistical-layer-summary.csv` (−3,327 / −3,92 / −4,928%) là hai đại lượng khác nhau, không phải lỗi số:
  - Bảng 5.9 dùng throughput gộp Σops/Σthời gian, ghi là "loss" (dương).
  - CSV suy luận dùng trung bình throughput từng lượt, ghi là "change" (âm).
  - Chọn một đại lượng trước khi gộp bảng, hoặc giữ cả hai với nhãn riêng.
- TLS ở dữ liệu gốc: sign test p = 0,0768, Wilcoxon p = 0,008. Nêu cả hai.
- Ghi rõ "11–18%" chỉ là khoảng của 4 workload CSFLE có ý nghĩa (18,395 / 10,884 / 12,314 / 15,766%). Trung vị cấp lớp là +8,19%.

**C.5. Cách kể phát hiện A3, rủi ro còn lại và các mục bổ sung.**
- Kể theo trình tự lập luận, không theo ngày (quyết định 6):
  - SEC01–SEC15 kiểm quyền theo collection. SEC05 kiểm collection `salaries`.
  - Ma trận tấn công cho thấy A3: ở C2/C3, hr_staff đọc được trường nhạy cảm trong `employees`.
  - C5 nhắm vào A3 và A7–A9.
- **Bảng rủi ro còn lại sau C5:**

| Rủi ro | Tài khoản hoặc tác nhân | Đã kiểm chứng hay suy ra | Hướng giảm thiểu |
|---|---|---|---|
| Làm giả, ghi đè, tráo ciphertext giữa các trường hoặc giữa hai document; `$merge` ghi đè hàng loạt; `deleteMany` | hr_manager, application_user (CRUD trên `employees` và `find` trên key vault) | Suy ra từ quyền trong `init-rbac.js` và kết quả WP1–WP3 trên hr_staff. Chưa chạy với hai tài khoản này. | DEK riêng cho từng trường; kiểm tra kiểu dữ liệu sau khi giải mã; kiểm soát ở tầng API; audit |
| Hạ hoặc gỡ `$jsonSchema` (`collMod`), sửa hoặc xóa view, tự tạo user/role đọc `employees` | system_admin (`dbAdmin` + `userAdmin` + `readWrite`) | Suy ra từ quyền. Chưa chạy. | Tách vai trò quản trị, nguyên tắc hai người, audit |
| Chèn log giả vào `security_events` (không có `$jsonSchema`) | application_user | Suy ra từ quyền | Validator cho collection log, ghi log ra ngoài DB |
| Ứng dụng nhận Binary thay vì lỗi khi gặp ciphertext giả | Mọi client giải mã, libmongocrypt < 1.20.5 | Kiểm chứng (E8; quét 256 byte) | libmongocrypt ≥ 1.20.5, kiểm tra kiểu sau giải mã |
| Lộ credential của hr_manager hoặc master key trên máy client | hr_manager, máy client | Theo thiết kế CSFLE | KMS thật thay local key |
| Mẫu truy cập khi dùng QE | Kẻ quan sát liên tục | Ngoài phạm vi đo | — |
| T6, T9 chưa có tấn công kiểm chứng; tính sẵn sàng/DoS | — | Chưa kiểm | — |

- Ma trận 9×6 chỉ kiểm chứng ánh xạ threat–control, không chứng minh C5 an toàn.
- Thay cụm "SLA chấp nhận được" bằng ngưỡng cụ thể hoặc câu có điều kiện.
- Ngày trên bìa ("tháng 10 năm 2026") sớm hơn ngày truy cập tài liệu (27/11/2026).
- Điền cột "Nội dung thực hiện" trong phiếu chấm. Hỏi giảng viên có cần khai báo việc dùng AI không.
- Khi nộp mã nguồn, loại `MongoDB/.env`, `keys/` và private key trong `certs/`.
- Bảng 6.11: kết quả 0,00% với dữ liệu phụ trợ độc lập. Antigravity cho rằng con số này có được là nhờ 20 mức lương phân bố đều, và với phân bố lệch thì tỉ lệ khôi phục sẽ cao hơn. Ý này chưa được kiểm. Nếu nêu trong phần hạn chế, ghi là giả định. [CẦN KIỂM CHỨNG]

## Thay đổi so với bản 1

| Chỗ | Bản 1 | Bản 2 | Nguồn phát hiện |
|---|---|---|---|
| Xác suất lỗi decrypt | Khoảng 2/256 | 11/256; 245/256 trả lại nguyên; CVE-2026-106434 | Antigravity; Claude quét lại 256 byte |
| Quyền update của hr_staff | "Không phục vụ nghiệp vụ hợp lệ nào" | Sai với `update`. Nêu cái giá về nghiệp vụ. | Antigravity, Codex |
| C4 | "Lỗ hổng đã có từ C4" | Chỉ nói quyền trong cấu hình; không chạy WP trên C4 | Codex |
| Chi phí C5 | "±3%" | −0,31%, CI95 [−2,77; 1,15]%, 0/8 sau Holm | Codex, Antigravity |
| C.1 | "Chưa tách được" | Đổi chỉ số giải thích một phần (+4,57% → +2,34%) | Codex, Antigravity |
| 350/800 | "Run ngắn hơn một chu kỳ" | Không có mẫu Docker stats hoàn tất; 62/800 cửa sổ < 500 ms | Codex |
| QE | "Chỉ chạy trên replica set" | Replica set hoặc sharded cluster | Codex, Antigravity |
| Chương 2 | 2.4 gom toàn bộ cơ chế bảo mật | 2.2 gộp lưu trữ, truy vấn, nhất quán; 2.3 nguy cơ, xác thực, RBAC, TLS; 2.4 mã hóa, schema, khóa | Antigravity |
| Giả thuyết | H1–H6 rải trên RQ1–RQ2 | H1–H2 gom 1:1; RQ3 là câu hỏi khám phá | Antigravity |
| 3.4 | Thiếu A1–A9, thiếu nguồn gốc | Thêm ghi chú F và G | Antigravity |
| Embedding | Không giải thích | Ghi chú E | Antigravity |
| Trình tự A3 → C5 | Kể theo trình tự thời gian | Kể theo trình tự lập luận | Codex |
| Rủi ro còn lại | Liệt kê ngắn | Bảng theo tài khoản, có cột kiểm chứng hay suy ra | Antigravity |
| Số trang | Theo mục lục Word | Theo PDF, các mục B04, B08, B13, B16, B19, B24, B26–B29 của Codex | Codex |
| Script WP | Mọi lỗi là REJECTED; byte ngẫu nhiên; thiếu subtype 0; chuỗi attacker cũ | Chỉ code 13; byte đầu 0x00; thêm WP1b; sửa metadata | Codex, Antigravity |

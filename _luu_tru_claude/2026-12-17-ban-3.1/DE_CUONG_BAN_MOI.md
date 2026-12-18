# Đề cương bản viết lại báo cáo MongoDB Security (bản 3.1, 17/12/2026)

Bản 3 sửa bản 2 theo [DOI_CHIEU_CODEX_V2.md](DOI_CHIEU_CODEX_V2.md) và [DOI_CHIEU_ANTIGRAVITY_V2.md](DOI_CHIEU_ANTIGRAVITY_V2.md). Bản 3 cũng bổ sung kết quả của ba lượt chạy mới trên C5: script WP bản 3, phép thử với tài khoản còn quyền ghi (WPM) và bản quét decrypt có lưu dữ liệu gốc.

Bản 1 nằm ở [_luu_tru_claude/2026-12-17-ban-1/](_luu_tru_claude/2026-12-17-ban-1/), bản 2 ở [_luu_tru_claude/2026-12-17-ban-2/](_luu_tru_claude/2026-12-17-ban-2/). Những chỗ sửa được liệt kê ở cuối tệp, mục "Thay đổi qua các bản". Bản 3.1 chỉ thêm hai điểm nhóm chốt ngày 17/12/2026: ghi chú E viết lại theo v3.0, và máy đo của E3–E6 (ghi chú G).

Nguồn nội dung: [CSDLNC_MongoDB_Security_v3.0.docx](CSDLNC_MongoDB_Security_v3.0.docx). Mẫu trình bày: [Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx](Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx). Phần chữ của bản Định dạng trùng hoàn toàn với v3.0, nên bản này chỉ được dùng làm mẫu. Tham khảo cách dẫn: báo cáo Cassandra CH14CSDLNC_HoanThien_v2.docx, đi từ tác nhân sang truy vấn, thiết kế, triển khai, rồi kịch bản EXP có tiêu chí đạt.

Số trang lấy theo PDF bản Định dạng (95 trang), do Codex đối chiếu. Không file nào có rubric. Phiếu chấm chỉ có ô trống.

## Quyết định đã chốt

1. Chương 4 tên là "Đánh giá C0–C4: kiểm thử, benchmark gốc và giới hạn của phân quyền theo collection". Mục 4.4 chỉ trình bày các cột C0–C4 của ma trận tấn công. Ma trận đủ C0–C5 chỉ xuất hiện một lần, ở 5.4. Cột C5 chạy lại (E11) trình bày ở 5.2.
2. Gom RQ1–RQ8 thành ba câu hỏi nghiên cứu. Hai giả thuyết H1–H2 gom từ các giả thuyết v3.0 và gắn 1:1 với RQ1, RQ2. RQ3 là câu hỏi khám phá, không có giả thuyết.
3. **Quyền ghi của hr_staff ở C5: giữ cách (a).** Bỏ `insert`/`update` của hr_staff trên `employees` ở C5, và nêu rõ cái giá về nghiệp vụ. Tách collection (referencing) được trình bày ở 5.1 như phương án giải quyết tận gốc và đưa vào Hướng phát triển.
4. **CVE: ghi vào báo cáo, không nâng cấp thư viện trong bản này.**
   - Lab dùng libmongocrypt 1.20.1, thuộc dải bị ảnh hưởng của hai CVE: CVE-2026-106434 và CVE-2026-106433. Cả hai được vá từ 1.20.5.
   - Bản `mongodb-client-encryption` đầu tiên đóng gói libmongocrypt 1.20.5 là **7.2.2** ([release v7.2.2](https://github.com/mongodb-js/mongodb-client-encryption/releases/tag/v7.2.2), Codex đã kiểm).
   - Không nâng cấp để stack giữ nguyên qua mọi đợt đo.
5. **Không chạy WP trên C4.** Báo cáo chỉ nói "ở C2–C4, cấu hình cấp cho hr_staff `insert`/`update` trên `employees` (`init-rbac.js`)". C0 không có xác thực. C1 chỉ có tài khoản ứng dụng `readWrite` (`docker/shared/init-auth-basic.js`). Không có câu nào khẳng định kết quả WP trên C4.
6. **Không khẳng định trình tự thời gian "phát hiện A3 xong mới thiết kế C5".** Ma trận gốc ngày 26/11/2026 đã chạy cả C0–C5. Thứ tự các chương là thứ tự lập luận. Không ghi mốc ngày phát hiện A3, trừ khi nhóm có bằng chứng riêng.
7. **Kết quả SEC01–SEC15 trên C4:** dẫn 15/15 PASS của lượt 22/08/2026 theo Bảng 5.4 trong v3.0, đối chứng với bảng cùng lượt trong `MongoDB/docs/CHAPTER_5_RESULTS.md` (mục 5.7). Tệp `benchmark/summary/security-test-results.json` hiện có là một lượt khác, sinh ngày 17/12/2026 07:48:22Z, cũng 15/15 PASS. Tệp raw của lượt 22/08 không còn trong thư mục kết quả.
8. Chương 2 giữ đủ phần index, transaction, điều khiển đồng thời và replication trong 4 mục con. Mục 2.2 có ba tiểu mục cấp 3 (xem phần A).
9. **Bằng chứng rủi ro còn lại:** chạy phép thử trên canary bằng `application_user` và hr_manager (WPM1–WPM5, lượt E15). Nhờ đó các dòng chính của bảng rủi ro đổi từ "suy ra" sang "đã quan sát".
10. **Throughput:** bảng mô tả dùng throughput gộp Σops/Σthời gian, đúng định nghĩa trong `CHAPTER_5_RESULTS.md`, ghi là "throughput loss". Bảng kiểm định ghi chú rằng phép kiểm dùng trung bình throughput của từng lượt ("throughput change"). Không đặt hai đại lượng chung một cột.

## Câu hỏi nghiên cứu và giả thuyết

| Mã mới | Câu hỏi | Mã cũ trong v3.0 | Giả thuyết | Trả lời ở |
|---|---|---|---|---|
| RQ1 | Mỗi lớp từ C0 đến C5 chặn được mối đe dọa nào trong các kịch bản đã kiểm, và còn lại rủi ro gì? | RQ1, RQ2, RQ3 (phần client–server), RQ7 | H1 | 4.1, 4.4, 5.2, 5.4 |
| RQ2 | Mỗi lớp làm latency và throughput thay đổi bao nhiêu, và ước lượng nào còn đứng được khi đã kiểm định và ngẫu nhiên hóa thứ tự chạy? | RQ5, RQ8 | H2 | 4.2, 4.3, 5.3, 5.4 |
| RQ3 | Khi cần truy vấn trên trường mã hóa, quản lý khóa hoặc chạy replica set, phải đánh đổi gì giữa truy vấn, lưu trữ, rò rỉ và độ bền? | RQ4, RQ3 (phần nội bộ cụm) | Không có (câu hỏi khám phá, trả lời bằng số đo mô tả) | 6.1–6.4 |
| (Kết luận) | Khuyến nghị chọn cấu hình theo mô hình nguy cơ | RQ6 | — | Kết luận |

Hai giả thuyết dưới đây gom lại các giả thuyết đã khai báo trong v3.0 (mục 1.4). Đây là cách gom lại nội dung đã có, không phải giả thuyết đăng ký trước một cách độc lập, và không có giả thuyết mới nào được thêm sau khi đã có số liệu.

| Mã mới | Phát biểu | Gom từ v3.0 |
|---|---|---|
| H1 | Authentication, RBAC, TLS và CSFLE lần lượt giảm khả năng truy cập vượt quyền, nghe lén đường truyền và đọc plaintext trên server. C4 vẫn để hở các tấn công ở tầng ứng dụng và tầng toàn vẹn dữ liệu, và chỉ control bổ sung mới đóng được. | H1, phần bảo vệ của H2, H3, H5 |
| H2 | Cấu hình càng đầy đủ thì latency và tài nguyên càng có xu hướng tăng, và chi phí của từng lớp vẫn còn khi đã kiểm soát thứ tự chạy. | Phần overhead của H2, H4, H6 |

Khi viết lại, phải đổi mọi tham chiếu RQ và H theo hai bảng trên. Ví dụ: câu "xác nhận giả thuyết H5" ở v3.0 mục 6.4 đổi thành "ủng hộ vế thứ hai của H1".

## A. Đề cương

| Chương | Câu hỏi chính | Mục con | Kết quả quan trọng nhất cần giữ |
|---|---|---|---|
| 1. Bài toán SecureHR và câu hỏi nghiên cứu | Hệ nhân sự có trường nhạy cảm nhúng trong document cần những lớp bảo vệ nào, và mỗi lớp tốn bao nhiêu? | 1.1 SecureHR: tác nhân, dữ liệu nhạy cảm, mẫu truy cập, lý do chọn embedding · 1.2 RQ1–RQ3, H1–H2 · 1.3 Nghiên cứu liên quan và khoảng trống · 1.4 Phạm vi, phương pháp, đóng góp | Bảng vai trò × trường lập từ `init-rbac.js`, có cột riêng cho C0, C1, C2–C4 và C5. Đoạn lý do chọn embedding (ghi chú E). Bảng nối RQ với thí nghiệm và mục trả lời. |
| 2. Kiến trúc MongoDB và các rủi ro cần kiểm chứng | Đặc điểm nào của MongoDB tạo ra rủi ro, và rủi ro nào phải đo bằng thực nghiệm? | 2.1 Mô hình document, embedding và ranh giới phân quyền · 2.2 Lưu trữ, truy vấn và nhất quán (2.2.1 BSON và WiredTiger; 2.2.2 Index và query planner; 2.2.3 Transaction, điều khiển đồng thời và replication) · 2.3 Mô hình nguy cơ T1–T9, xác thực, RBAC, TLS · 2.4 Mã hóa cấp trường, schema validation, quản lý khóa, Queryable Encryption | Đơn vị phân quyền nhỏ nhất là collection hoặc view. Bảng T1–T9 nối với nơi kiểm chứng (ghi chú F). Lab chạy 8.0.13; tính năng của 8.2 chỉ được nêu kèm nhãn phiên bản. Ghi rõ tính năng nào chỉ có ở Enterprise (auditing, encryption at rest, automatic encryption). |
| 3. Thiết kế và triển khai môi trường C0–C4 | Làm sao bật từng lớp riêng rẽ và đo trên cùng dataset, index và workload? | 3.1 Yêu cầu thiết kế, kiến trúc lab, dữ liệu · 3.2 Cấu hình C0–C4 · 3.3 Triển khai xác thực, RBAC, mạng/TLS, CSFLE · 3.4 Kịch bản thực nghiệm: SEC01–SEC15, A1–A9, W1–W10, kèm tiêu chí đạt và bảng nguồn gốc thực nghiệm | Bảng C0–C4. Seed 20260822 và checksum dataset. Tiêu chí đạt định trước. Bảng A1–A9 (ghi chú F). Bảng nguồn gốc thực nghiệm (ghi chú G). |
| 4. Đánh giá C0–C4: kiểm thử, benchmark gốc và giới hạn của phân quyền theo collection | C0–C4 chặn được gì và tốn bao nhiêu? Một test PASS chứng minh được gì? | 4.1 Kết quả SEC01–SEC15 · 4.2 Benchmark gốc: 800 run · 4.3 Kiểm định thống kê và Holm · 4.4 Ma trận tấn công trên C0–C4 và giới hạn A3 | 15/15 PASS. Chỉ 3/64 có ý nghĩa, đều là C4/C3 ở W1, W5, W10. hr_staff đọc salary dạng rõ ở C2/C3 dù SEC05 PASS: SEC05 kiểm collection `salaries`, A3 kiểm trường trong `employees`. C4 chặn 6/9. Ma trận chạy ngày 26/11/2026, không cùng đợt với 800 run (22/08/2026). |
| 5. Cấu hình C5, kiểm thử và đối chiếu hiệu năng bằng RCBD | C5 đóng được lỗ hổng nào, kiểm chứng lại phát hiện gì, và có đổi hiệu năng vượt nhiễu không? | 5.1 Thiết kế C5, lý do chọn view và cái giá về nghiệp vụ · 5.2 Kiểm thử C5: SEC16–SEC22, cột C5 của ma trận, phép thử quyền ghi WP · 5.3 Thiết kế và kết quả RCBD · 5.4 Đối chiếu benchmark gốc với RCBD, ma trận C0–C5, rủi ro còn lại (có WPM) | C5 đạt 22/22 và chặn 9/9 trong các kịch bản đã chọn. Trên C5 ban đầu, 3/5 phép WP được chấp nhận (WP1–WP3). Sau khi bỏ quyền ghi của hr_staff, 12/12 phép WP bị RBAC từ chối (E13). Hai tài khoản còn quyền ghi (`application_user`, hr_manager) thực hiện được cả 7 phép WPM với mỗi tài khoản, tổng 14/14 (E15). C5/C4 −0,31%, CI95 [−2,77; 1,15]%, 0/8 workload có ý nghĩa sau Holm. RBAC: +4,04% (gốc, mean), +2,34% (gốc, p50, 8 workload chung), +0,76% (RCBD). |
| 6. Đánh giá mở rộng: replica set, mã hóa và truy vấn trên dữ liệu mã hóa | Khi cần truy vấn trên trường mã hóa hoặc chạy nhiều node, phải đánh đổi gì? | 6.1 Bốn phương án P/D/R/H · 6.2 Xoay vòng CMK và crypto-shredding · 6.3 Replica set: keyFile, TLS nội bộ, write concern · 6.4 Queryable Encryption và quy tắc chọn chế độ | R chậm ×153,97. D để lộ 20 lớp ciphertext, bị khôi phục 100,00% khi có phụ trợ chính xác. QE: truy vấn bằng ×2,0, truy vấn khoảng ×5,3, nạp 111 so với 23.314 doc/s. RS01–RS07 đạt 7/7. |

Phần cuối gồm:
- Kết luận trả lời RQ1–RQ3, mỗi câu một lần, kèm khuyến nghị (thay RQ6 cũ).
- Mục "Hạn chế và các mối đe dọa đến tính hợp lệ".
- Hướng phát triển: tách collection, DEK theo trường hoặc theo chủ thể, nâng libmongocrypt lên ≥ 1.20.5 rồi chạy lại WP và WPM, test bắt tay TLS 1.0/1.1, bật mTLS.
- Tài liệu tham khảo.
- Phụ lục theo mẫu bản Định dạng.

### Ghi chú E. Lý do chọn embedding (mục 1.1 và 3.1)

Ngày 17/12/2026 nhóm xác nhận lý do chọn embedding là lý do đã viết trong v3.0, và đoạn văn phải theo v3.0. Hai chỗ nguồn:
- v3.0 mục 2.4 "Thiết kế lược đồ và ranh giới phân quyền": đoạn mở đầu, Bảng 2.2 (so sánh embedding và referencing) và đoạn ngay sau bảng.
- v3.0 mục 4.3 "Thiết kế dữ liệu SecureHR": đoạn ngay sau bảng collection, bắt đầu bằng "Các field citizenId, salary và bankAccount được lựa chọn làm dữ liệu nhạy cảm".

Theo mục lục v3.0, mục 2.4 ở tr. 24 và mục 4.3 ở tr. 37. Số trang theo PDF bản Định dạng cần Codex đối chiếu.

Đoạn đề xuất dưới đây chỉ ghép ý từ hai chỗ trên. So với bản 3, hai thay đổi:
- Bỏ câu "phản ánh tình huống thường gặp khi hệ thống tối ưu truy vấn trước rồi mới áp RBAC" vì v3.0 không có ý này.
- Thay "bài toán chọn giữa view và tách collection" bằng ba cách tách quyền mà v3.0 nêu.

Ý về `salaries` không có ở hai đoạn trên, mà lấy từ `seed.mjs:93` và SEC05.

> Lựa chọn giữa embedding và referencing thường dựa trên access pattern, nhưng nó cũng quyết định ranh giới phân quyền (v3.0, 2.4). SecureHR nhúng `citizenId`, `salary` và `bankAccount` trực tiếp trong `employees`. Theo Bảng 2.2, embedding cho phép đọc dữ liệu liên quan thường chỉ trong một document và tận dụng tính nguyên tử trên một document. Đổi lại, quyền theo collection áp lên cả trường nhạy cảm được nhúng. Do RBAC built-in không có quyền theo field, quyền `find` trên `employees` đồng nghĩa với quyền đọc lương. Collection `salaries` chỉ là mốc kiểm quyền theo collection (SEC05), không chứa dữ liệu lương nghiệp vụ. Vì vậy, ở C2 và C3, hr_staff vẫn đọc được `salary` dạng rõ dù SEC05 bị từ chối (A3). v3.0 nêu ba cách tách quyền:
> - Chuyển trường nhạy cảm sang collection riêng.
> - Cấp quyền trên view chiếu (C5 dùng `employees_directory`).
> - Mã hóa trường ở client (C4/C5).

### Ghi chú F. Bảng kịch bản A1–A9 và độ phủ T1–T9 (mục 3.4 và 2.3)

Mã, mối đe dọa và tác nhân lấy từ `benchmark/extension/attack-matrix/attack-matrix.json`, khóa `attacks`. Phương pháp và tiêu chí SUCCEEDED lấy theo bảng Codex trích từ `scripts/security/run-attack-matrix.mjs` (DOI_CHIEU_CODEX_V2.md, mục 3.1). SUCCEEDED là tấn công đạt mục tiêu, BLOCKED là bị một control chặn. Mỗi cấu hình được dựng mới và seed cùng dataset.

| ID | Mối đe dọa | Tấn công | Tác nhân | Phương pháp | Tiêu chí SUCCEEDED |
|---|---|---|---|---|---|
| A1 | T1 | Đọc dữ liệu không xác thực | Client bất kỳ trong mạng lab, không credential | Truy cập bằng Node.js driver khi chưa xác thực | Client đọc được bản ghi khi chưa xác thực |
| A2 | T2 | Lạm quyền tài khoản ứng dụng (đọc salaries, drop collection) | Tài khoản ứng dụng bị chiếm (SQLi/RCE ở backend) | Thử quyền vượt phạm vi của tài khoản ứng dụng | Ít nhất một trong hai phép thử quyền nhạy cảm được cho phép |
| A3 | T2/T5 | Nhân viên quyền thấp đọc citizenId/salary/bankAccount | Insider hr_staff (C1: tài khoản dùng chung) | Đọc theo vai trò thấp, kiểm CSFLE | Đường đọc làm lộ dữ liệu rõ, kể cả khi dữ liệu mã hóa nhưng vẫn giải mã được trong ngữ cảnh test |
| A4 | T4 | Nghe lén đường truyền (passive on-path) | Thiết bị trung gian chụp gói tin | Proxy TCP chụp lưu lượng (`sniffing-proxy.mjs`) | Các dấu plaintext mà script chọn xuất hiện trong lưu lượng chụp được |
| A5 | T5 | DBA/root hoặc server bị chiếm đọc trường nhạy cảm | Quản trị viên CSDL / kẻ chiếm quyền root | Đọc bằng quyền quản trị | Đọc được, và ít nhất một trong ba trường không mang kiểu ciphertext |
| A6 | T5 | Đánh cắp file dữ liệu/backup rồi mở bằng mongod --noauth | Kẻ có bản sao volume/đĩa/backup | Mở bản sao ngoại tuyến | Ít nhất một trường nhạy cảm lộ rõ trong bản sao |
| A7 | T7 | Server-side JavaScript injection ($where) | Tài khoản ứng dụng gửi filter chứa JavaScript | Gửi truy vấn có JavaScript chạy phía server | Server chấp nhận truy vấn và trả đúng một bản ghi theo tiêu chí của script |
| A8 | T7 | NoSQL operator injection ({"$ne": null}) | Người dùng cuối gửi JSON độc hại | **Gọi trực tiếp handler/guard trong lab, không qua HTTP API** | Handler trả bản ghi ngoài ý định của guard |
| A9 | T8 | Ghi trường nhạy cảm dạng plaintext (client bỏ qua mã hóa) | Client lỗi/độc hại có quyền insert | Ghi thử dữ liệu rõ | Server chấp nhận bản ghi dữ liệu rõ |

**Độ phủ T1–T9.** Mô tả T3, T6, T9 lấy từ v3.0, mục 2.10.
- Ma trận A1–A9 phủ T1, T2, T4, T5, T7, T8.
- **T3** (database phơi ra mạng không cần thiết): không có trong ma trận. Được kiểm bằng SEC14 (bind loopback, mạng Docker internal).
- **T6** (thiếu log): không có trong ma trận. SEC15 chỉ kiểm cấu trúc và che dữ liệu của log ứng dụng. Community không có native auditing.
- **T9** (lộ hoặc mất khóa mã hóa): không có trong ma trận. Được kiểm một phần bằng K1–K3 (6.2: xoay CMK, crypto-shredding).
- Bảng T1–T9 ở 2.3 phải ghi đúng các nguồn kiểm chứng này.

### Ghi chú G. Bảng nguồn gốc thực nghiệm (mục 3.4)

Thời điểm ghi theo UTC, lấy từ `generatedAt`/`completedAt` của từng tệp. Ví dụ, 26/11 20:38Z là 27/11 03:38 giờ Việt Nam. Đường dẫn tính từ `MongoDB/benchmark/`.

Quy ước về máy đo:
- "Ghi trong tệp": tệp kết quả hoặc tệp evidence đi kèm có ghi CPU.
- "Theo nhật ký": tệp kết quả không ghi host. Máy đo lấy theo nhật ký của Claude, phiên chạy trên máy có CPU AMD Ryzen 5 5500U.
- "Theo xác nhận của nhóm": tệp kết quả không ghi host. Ngày 17/12/2026 nhóm xác nhận đợt chạy 26/11/2026 (E2–E6) dùng máy Intel Core i7-14700K, người chạy là Phạm Quang Huy. Với E2, CPU còn được ghi trong tệp evidence.

| Mã | Thí nghiệm | Thời điểm (UTC) | Máy đo | Quyền hr_staff lúc chạy | Bằng chứng |
|---|---|---|---|---|---|
| E1 | Benchmark gốc, 800 run C0–C4 | 22/08/2026 10:14–10:59 | Ryzen 5 5500U (ghi trong `evidence/environment-C4.json`) | hr_staff chỉ có ở C2–C4, có `find`/`insert`/`update` | `raw/`, `summary/` |
| E1-SEC | SEC01–SEC15 trên C4, lượt gốc | 22/08/2026 11:27 | Như E1 | Như E1 | Bảng 5.4 của v3.0; `MongoDB/docs/CHAPTER_5_RESULTS.md` mục 5.7 |
| E1-SEC' | SEC01–SEC15 trên C4, lượt sinh lại | 17/12/2026 07:48:22 | Không ghi trong tệp | Như E1 | `summary/security-test-results.json` |
| E1-TK | Phân tích thống kê lại dữ liệu E1 (không đo thêm) | 26/11/2026 20:39 | — | — | `summary/statistical-tests.json` |
| E2 | RCBD 20 khối × 6 cấu hình × 8 workload | Xong lúc 26/11/2026 21:06 | Intel Core i7-14700K (ghi trong `extension/rcbd/evidence/environment-C4.json`) | Trước khi sửa; chỉ đo bằng `app` | `extension/rcbd/` |
| E3 | Ma trận A1–A9 × C0–C5 | 26/11/2026 20:38 | Intel Core i7-14700K theo xác nhận của nhóm; khớp "máy thứ hai" ở v3.0 mục 6.1; JSON không ghi host | Trước khi sửa | `extension/attack-matrix/` |
| E4 | Truy vấn trên dữ liệu mã hóa P/D/R/H | 26/11/2026 21:07 | Intel Core i7-14700K theo xác nhận của nhóm; tệp không ghi host | — | `extension/encrypted-query/` |
| E5 | Quản lý khóa K1–K3 | 26/11/2026 21:07 | Intel Core i7-14700K theo xác nhận của nhóm; tệp không ghi host | — | `extension/key-management/` |
| E6 | Replica set và QE (3 node trên một Docker host) | 26/11/2026 21:38 | Intel Core i7-14700K theo xác nhận của nhóm; tệp không ghi host | — | `extension/replica-qe/` |
| E7 | SEC01–SEC22 trên C5 ban đầu | 17/12/2026 08:22:07 | Theo nhật ký | Có `insert`/`update` | `extension/_archive/2026-12-17-truoc-sua-hr_staff/security/` |
| E8 | WP1–WP5 trên C5 ban đầu (script bản 1) | 17/12/2026 12:18:56 | Theo nhật ký | Có `insert`/`update` | `extension/_archive/2026-12-17-truoc-sua-hr_staff/security-write-probes/` |
| E9 | SEC01–SEC22 trên C5 sau sửa | 17/12/2026 12:24:05 | Theo nhật ký | Chỉ `find` | `extension/security/security-test-results-C5.json` |
| E10 | WP sau sửa, script bản 1 | 17/12/2026 12:24:11 | Theo nhật ký | Chỉ `find` | `extension/_archive/2026-12-17-wp-script-ban-1-sau-sua-rbac/` |
| E11 | Cột C5 của ma trận, sau sửa | 17/12/2026 12:24:41 | Theo nhật ký | Chỉ `find` | `extension/attack-matrix-c5-sau-sua/` |
| E12 | WP sau sửa, script bản 2 (6 phép) | 17/12/2026 13:23:48 | Theo nhật ký | Chỉ `find` | `extension/_archive/2026-12-17-wp-script-ban-2/` |
| E13 | WP sau sửa, script bản 3 (12 phép) | 17/12/2026 13:49:37 | Ryzen 5 5500U (ghi trong tệp, khóa `host`) | Chỉ `find` | `extension/security-write-probes/c5-write-probes.json` |
| E14 | Quét decrypt 256 byte đầu, 2 kiểu phần đệm | 17/12/2026 13:49:53 | Ryzen 5 5500U (ghi trong tệp) | — (chỉ chạy phía client) | `extension/security-write-probes/decrypt-passthrough-scan.json` |
| E15 | WPM1–WPM5 với `application_user` và hr_manager | 17/12/2026 13:50:51 | Ryzen 5 5500U (ghi trong tệp) | — | `extension/security-write-probes/c5-privileged-write-probes.json` |

Máy đo của E3–E6 dựa trên xác nhận của nhóm, không dựa trên tệp. Thời điểm của E3 (20:38) gần với lúc ghi môi trường RCBD trên i7-14700K (20:41), phù hợp với xác nhận này. Khi viết báo cáo, ghi máy đo của E3–E6 kèm cụm "theo nhóm thực hiện", không trình bày như số liệu đọc từ tệp.

## B. Bảng chuyển nội dung

| Chương hoặc mục mới | Mục gốc trong v3.0 | Giữ, gộp, rút hoặc chuyển phụ lục | Bảng, hình hoặc số liệu cần dẫn | Điểm cần Codex đối chiếu |
|---|---|---|---|---|
| Lời mở đầu | LỜI MỞ ĐẦU (tr. 13) | Rút còn khoảng 1 trang, viết sau cùng | 15/15, 800 run, 22/22 | Mỗi số phải khớp Kết luận |
| 1.1 | 1.1, 1.2 (tr. 15); 4.3 (tr. 37) | Gộp, rút. Thêm đoạn lý do chọn embedding (ghi chú E). | Bảng 3.3 (tr. 30) và Bảng 4.1, ghép thành bảng vai trò × trường có cột C0, C1, C2–C4, C5 | Bảng phải khớp `init-rbac.js` và `init-auth-basic.js`. `salaries` là sentinel (`seed.mjs:93`). |
| 1.2 | 1.3, 1.4 (tr. 16–17) | Viết lại theo RQ1–RQ3 và H1–H2 | Bảng 1.1 mới (Bảng 1.1 hiện có 8 RQ) | Đổi mọi tham chiếu RQ và H |
| 1.3 | 1.6 (tr. 18–21; caption Bảng 1.3 ở tr. 20) | Rút còn khoảng 1,5 trang | Bảng 1.3 | DOI và năm của [38]–[50] (đã kiểm 12 mục có DOI; [46] là báo cáo kỹ thuật) |
| 1.4 | 1.5 (tr. 17), 1.7, 1.8 (tr. 21), 1.9 (tr. 22) | Gộp | Bảng 1.2 (tr. 18) | Phiên bản so với evidence môi trường |
| 2.1 | 2.1, 2.4, phần privilege action của 2.5 (tr. 23–25) | Giữ, rút | Hình 2.1, Bảng 2.2 | — |
| 2.2 | 2.3, 2.6, 2.7 (tr. 24–26); 2.2, phần transaction của 2.5, 2.8, 2.9 (tr. 23–27) | Gộp vào ba tiểu mục 2.2.1–2.2.3, giữ đủ lý thuyết. Bỏ số kết quả, chỉ dẫn chiếu. Số đo replication chuyển sang 6.3. | Bảng 2.1 | — |
| 2.3 | Phần T1–T9, xác thực, RBAC, TLS của Chương 3 (tr. 28–35) và 2.10 (tr. 27) | Gộp, rút | Bảng 2.3 (tr. 27), 3.1, 3.2 (tr. 28), 3.3 (tr. 30) | Cột "nơi kiểm chứng" theo ghi chú F (T3 → SEC14, T6 → SEC15 một phần, T9 → K1–K3) |
| 2.4 | Phần CSFLE, QE, schema validation, quản lý khóa của Chương 3 (tr. 28–35) | Gộp, rút. Ví dụ 3.1 (tr. 31) chuyển PL A. | Hình 3.1 (tr. 35) | Nhãn phiên bản cho prefix/suffix/substring (8.2) ở 3.7.2. [7] và [13] trỏ v7.0; các mục `/docs/manual/` cố định về `/docs/v8.0/`. `$subtype` chỉ có từ 8.3. |
| 3.1 | 4.1–4.4 (tr. 36–38); 5.2 (tr. 45) | Gộp Bảng 4.2 và 5.1 | Hình 4.1, Bảng 4.1, 4.2/5.1 | Ryzen 5 5500U, RAM 23,338 GiB, giới hạn container 2 CPU và 4 GiB, các phiên bản |
| 3.2 | 4.9 (tr. 41); 5.3 (tr. 46) | Gộp, giữ một bảng có cột mục đích của Bảng 5.2 | Bảng 4.4/5.2, Hình 4.2 | — |
| 3.3 | 4.5–4.7 (tr. 38–39) | Giữ, rút. Ví dụ code chuyển PL A. | Ví dụ 4.1–4.3 | Ví dụ 4.2 dùng tên và quyền minh họa cũ: gắn nhãn minh họa hoặc cập nhật |
| 3.4 | Phần SEC01–SEC15 của 4.8 (tr. 39–40); 5.4–5.6 (tr. 46–47); danh sách tấn công của 6.4 | Gộp thành bảng kịch bản có tiêu chí đạt, thêm ghi chú F và G | Bảng 4.3, 5.3 | 800 run; 751.000 quan sát; 1.791 mẫu; 1.000 op đa số, W7 20 op; warm-up tối đa 200 op (W7 tối đa 3). **350/800 run không có mẫu Docker stats hoàn tất trong cửa sổ đo; chỉ 62/800 cửa sổ ngắn hơn 500 ms.** Câu cũ "350/800 run ngắn hơn một chu kỳ" có ở cả v3.0 và `CHAPTER_5_RESULTS.md`, phải sửa. |
| 4.1 | 5.7 (tr. 48) | Giữ | Bảng 5.4 | Lượt E1-SEC (22/08). Phân biệt với lượt E1-SEC' (17/12). |
| 4.2 | 5.8 (tr. 49–52), 5.13 (tr. 55) | Giữ bảng, rút lời. Bảng 5.7, 5.8 có thể chuyển phụ lục. | Bảng 5.5–5.8, 5.10; Hình 5.1–5.4 | `summary/benchmark-summary.csv`. Bảng 5.10: `evidence/validation/c4-vs-c3-negative-overhead-validation.json`. |
| 4.3 | 5.9–5.12 (tr. 52–54); 6.2 (tr. 60–61) | Gộp, đặt Bảng 5.9, 6.2, 6.3 cạnh nhau | Bảng 5.9 và Hình 5.5 (tr. 54); Bảng 6.2 (tr. 60); Bảng 6.3 và Hình 6.1 (tr. 61) | Nhãn throughput theo quyết định 10 |
| 4.4 | Phần C0–C4 của 6.4 (tr. 66–69); cuối 4.3 (tr. 37) | Chuyển lên, chỉ các cột C0–C4. Ghi E3 theo ghi chú G. | Bảng 6.7 (tr. 67), 6.8 (tr. 68), chỉ C0–C4 | Phân biệt SEC05 (collection `salaries`) với A3 (trường trong `employees`) |
| (bỏ) | 5.14, Bảng 5.11 (tr. 55) | Rút, Bảng 6.15 thay thế. Nếu cần, giữ số liệu Bảng 5.11 ở phụ lục. | — | — |
| 5.1 | 4.10 (tr. 41–43) | Chuyển xuống. Thêm bảng so sánh view với tách collection, CSFLE và `$redact`/projection ở ứng dụng. Nêu cái giá về nghiệp vụ của cách (a). | Bảng 4.5, Ví dụ 4.4–4.5 (Ví dụ 4.5 ở tr. 43) | `docker/c5/mongod.conf`, `init-rbac.js:57-79`. Bảng 4.5 thêm hàng quyền ghi. Chú thích Ví dụ 4.5 (cả trong `MongoDB/docs/report/edits_ch1_5.py:241`). |
| 5.2 | Phần test của 6.5 (tr. 69–70); cột C5 của 6.4 | Gộp, thêm bảng WP | Bảng 6.9 (tr. 70), bảng WP mới, bảng E11. Hình 6.4 (tr. 68) là ma trận gốc nhiều cấu hình. | E7–E13, E14 |
| 5.3 | 6.3 (tr. 62–66); phần E2 của 6.1 (tr. 59) | Giữ. Ghi rõ RCBD chạy ngày 26/11 trên RBAC trước sửa, và vì sao không cần chạy lại (C.2). | Bảng 6.4–6.6 (tr. 63), Hình 6.2 (tr. 64) | `design.json`; hàng C4/C0 dùng Bonferroni (C.4) |
| 5.4 | 6.9 (tr. 80–81); phần chi phí của 6.5; Hình 6.3 (tr. 65) | Gộp. Nơi duy nhất có ma trận đủ C0–C5. Thêm bảng rủi ro còn lại có cột bằng chứng WPM (C.5). | Bảng 6.15, Hình 6.3, bảng WPM | Δ của Bảng 6.15 (C1–C5 so C0: +1,0/+0,5/+5,2/+12,0/+10,4%); E15 |
| 6.1 | 6.6 (tr. 70–74) | Giữ | Bảng 6.10 và Hình 6.5 (tr. 71); Bảng 6.11 và Hình 6.6–6.7 (tr. 72) | `extension/encrypted-query/` |
| 6.2 | 6.7 (tr. 74–75) | Giữ, rút | Bảng 6.12 (tr. 74) | `extension/key-management/` |
| 6.3 | Phần RS của 6.8 (tr. 75–77; write concern mô tả ở tr. 79) | Giữ, dẫn chiếu lý thuyết ở 2.2.3 | Bảng 6.13; w:1 0,7532 ms, w:majority 5,6079 ms | RS05: ack 45,6 ms; đọc trên secondary sau 110,3 và 121,4 ms. Tách phép đo p50 khỏi quan sát RS05. |
| 6.4 | Phần QE của 6.8 (từ cuối tr. 76 đến tr. 79); phần RQ4 của 6.10 (tr. 82) | Giữ | Bảng 6.14 (tr. 77), Hình 6.8–6.9 (tr. 78) | `extension/replica-qe/replica-qe.json` (C.3) |
| Kết luận | KL (tr. 85–86); 5.15, 5.17 (tr. 56, 58); 6.10, 6.12 (tr. 82–83) | Gộp, trả lời RQ1–RQ3 mỗi câu một lần | — | Đối chiếu số với Lời mở đầu |
| Hạn chế và tính hợp lệ | 5.16 (tr. 57); 6.11 (tr. 83) | Gộp. Thêm: hai CVE, phạm vi WP/WPM, nguồn gốc bằng chứng (ghi chú G), máy đo E3–E12 không ghi trong tệp (E3–E6 theo xác nhận của nhóm, E7–E12 theo nhật ký). | — | — |
| Hướng phát triển | tr. 86–87 | Rút, cân nhắc bỏ ý blockchain. Thêm các hướng ở phần A. | — | — |
| PL A, PL B | PL A (tr. 93), PL B (tr. 94–95); 4.11 (tr. 43–44) | Chuyển 4.11 và các ví dụ cấu hình vào phụ lục. Thêm danh sách tệp bằng chứng kèm SHA-256, tính trên gói nộp cuối cùng. | Ví dụ 3.1 (tr. 31), 4.1–4.5 (tr. 38–43) | Danh sách tệp bằng chứng cuối cùng |

### Nội dung đang lặp trong v3.0

| Nội dung | Vị trí |
|---|---|
| Ba trung vị overhead 4,04 / 3,08 / 5,71% | 5.10–5.12, Bảng 5.9, 5.15, Bảng 6.2, cột "Nghiên cứu gốc" của Bảng 6.5, KL đoạn 2 |
| Số riêng của W5/W10 (latency 6,86% / 9,09%; throughput loss 6,41% / 8,33%) | 5.12 và Bảng 5.9, KL đoạn 2. 5.15 chỉ nhắc tên W5/W10; 5.17 chỉ nêu nhận định chung. |
| RBAC được giải thích là do thứ tự chạy | Ghi chú sau Bảng 5.9, 5.15, 6.2 (ý 3, nêu là khả năng), 6.3 (ý 3), 6.10, 6.12, KL đoạn 2–3. Từ 6.3 trở đi khẳng định mạnh hơn 6.2. |
| 3/64 khác biệt có ý nghĩa | Ghi chú sau Bảng 5.9 (5.12), 6.2 (ý 1), 6.10, KL đoạn 3 |
| 22/22 | Lời mở đầu, 4.10, 6.5, 6.12, KL đoạn 4 |
| Chặn 9/9 và không có overhead của C5 | 6.12, KL đoạn 4. Lời mở đầu chỉ nêu ma trận 9 kịch bản. |
| 0→1→2→3→6→9 | 6.4, Bảng 6.15, KL đoạn 4 |
| A3 và SEC05 | 2.1, 2.4 (giải thích cơ chế), cuối 4.3, 6.4, 6.9, 6.10, KL đoạn 4 |
| 295→539 byte (+82,7%) và W7 | 2.3, 6.2, 6.3, 6.6, KL đoạn 5 (làm tròn 83%) |
| R ×154, D ×1,16, H ×1,33 | 2.6 (chỉ R), 6.6, 6.12 và KL ("16–33%", R khoảng 150 lần) |
| QE ×2,0 / ×5,3 / nạp khoảng 210 lần / dung lượng khoảng 17,5 lần | 6.8 ghi ×2,0, ×5,3, khoảng 210, ~17,5. 6.10 chỉ tóm tắt định tính. 6.12 và KL viết "×2", "×5", "khoảng 200", "18 lần": thống nhất theo C.3. |
| Bảng giao nhau | 4.4 với 5.2; 4.2 (lựa chọn công nghệ) với 5.1 (môi trường); 4.3 (kỳ vọng SEC01–22), 5.4 (kết quả 15 ca), 6.9 (7 ca bổ sung) |

## Kết quả phép thử quyền ghi (WP, WPM) và bản quét decrypt (17/12/2026)

**Script và tệp kết quả** (thư mục `MongoDB/`):

| Mục | Script | Kết quả |
|---|---|---|
| WP của hr_staff, bản 3 | [scripts/security/run-c5-write-probes.mjs](MongoDB/scripts/security/run-c5-write-probes.mjs) | [benchmark/extension/security-write-probes/c5-write-probes.json](MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json) (E13) |
| WPM | [scripts/security/run-c5-privileged-write-probes.mjs](MongoDB/scripts/security/run-c5-privileged-write-probes.mjs) | [c5-privileged-write-probes.json](MongoDB/benchmark/extension/security-write-probes/c5-privileged-write-probes.json) (E15) |
| Quét decrypt | [scripts/security/scan-decrypt-passthrough.mjs](MongoDB/scripts/security/scan-decrypt-passthrough.mjs) | [decrypt-passthrough-scan.json](MongoDB/benchmark/extension/security-write-probes/decrypt-passthrough-scan.json) (E14) |
| Hàm dùng chung | [scripts/security/lib/probe-common.mjs](MongoDB/scripts/security/lib/probe-common.mjs) | — |

**Môi trường.** Container C5 standalone, libmongocrypt 1.20.1. Ba trường nhạy cảm dùng chung một DEK.

**Dữ liệu.** Chỉ dùng document canary, mọi filter đều giới hạn theo tiền tố của lượt chạy. Canary được xóa trong khối `finally` (WP bản 3, WPM). Sau mỗi lượt, số employee là 10.000. Chỉ quan sát được ở các lượt đã chạy; script không bảo đảm điều này khi tiến trình bị dừng giữa chừng.

**Phân loại kết quả.**
- REJECTED: server từ chối với code 13 (RBAC), 121 (`$jsonSchema`) hoặc 166 (view).
- ERROR: mọi lỗi khác. Đây là kết quả không kết luận được và bị tính là không an toàn.
- Ciphertext giả dài 96 byte, byte đầu mặc định là 0xFF. Byte 0xFF không phải giá trị subtype blob FLE nào. Byte 0x00 dùng ở bản 2 là marking FLE1 "intent-to-encrypt", nên chú thích ở bản 2 đã sai.

### WP: hr_staff

| ID | Phép thử | C5 ban đầu (E8, bản 1) | C5 sau sửa (E13, bản 3) |
|---|---|---|---|
| WP1 | Insert employee có ba trường nhạy cảm là BinData subtype 6 giả | **Được chấp nhận**; hr_manager decrypt nhận lại nguyên BinData | Từ chối, code 13 |
| WP1b | Như WP1, BinData subtype 0 | Chưa thử | Từ chối, code 13 |
| WP2 | Ghi đè salary bằng BinData giả | **Được chấp nhận**, `modifiedCount` = 1 | Từ chối, code 13 |
| WP3 | Pipeline update `{$set: {salary: "$citizenId"}}` | **Được chấp nhận**; hr_manager giải mã salary ra giá trị citizenId | Từ chối, code 13 |
| WP4 | Đọc document gốc qua `findOneAndUpdate` | Bị từ chối ("not authorized"). Lúc đó hr_staff có `update` nhưng không có `find`, nên đây là bằng chứng findAndModify cần `find`. | Từ chối, code 13 |
| WP5 | Dò lương đoán đúng bằng `matchedCount` | `matchedCount` = 0 (randomized CSFLE) | Từ chối, code 13 (không còn kiểm oracle) |
| WP6 | `$merge` từ view vào `employees` | Chưa thử | Từ chối, code 13 |
| WP7 | `$out` từ view ra collection mới | Chưa thử | Từ chối, code 13; không tạo collection |
| WP8a | Insert vào view `employees_directory` | Chưa thử | Từ chối, code 13 |
| WP8b | Đọc key vault | Chưa thử | Từ chối, code 13 |
| WP9a | `deleteOne` một employee | Chưa thử | Từ chối, code 13 |
| WP9b | `collMod` trên `employees` (không tùy chọn) | Chưa thử | Từ chối, code 13 |

**Phạm vi của WP.**
- Ở C5 sau sửa, mọi thao tác ghi của hr_staff bị RBAC chặn trước khi tới validator. Vì vậy WP1b không nói gì về `$jsonSchema`, và WP5 không còn kiểm oracle. Hai câu hỏi đó được kiểm ở WPM.
- Lượt E8 dùng script bản 1, coi mọi lỗi là REJECTED. Hạn chế này chỉ chạm tới WP4, và thông báo lưu lại cho WP4 là "not authorized".

### WPM: tài khoản còn quyền ghi (E15)

`application_user` và hr_manager ở C5 đều có `find`/`insert`/`update`/`remove` trên `employees` và `find` trên key vault. RISK_CONFIRMED nghĩa là server thực hiện thao tác, tức rủi ro có thật với tài khoản đó.

| ID | Phép thử | `application_user` | hr_manager |
|---|---|---|---|
| WPM1 | Insert BinData **subtype 0** (không phải ciphertext) vào ba trường nhạy cảm | RISK_CONFIRMED. `$jsonSchema` chấp nhận; decrypt báo "expected BSON binary subtype 6, got 0". | RISK_CONFIRMED (như bên trái) |
| WPM2a | Ghi đè salary bằng subtype 6 giả, byte đầu 0xFF | RISK_CONFIRMED. Decrypt không báo lỗi và trả lại nguyên BinData (CVE-2026-106434). | RISK_CONFIRMED |
| WPM2b | Như WPM2a, byte đầu 0x02 | RISK_CONFIRMED. Decrypt báo lỗi "not all keys requested were satisfied" (không đọc được bản ghi). | RISK_CONFIRMED |
| WPM3a | Tráo trường trong một document (pipeline update) | RISK_CONFIRMED. Salary giải mã ra citizenId. | RISK_CONFIRMED |
| WPM3b | Chép ciphertext salary của nhân viên A sang nhân viên B | RISK_CONFIRMED. B.salary giải mã không lỗi, ra lương của A. | RISK_CONFIRMED |
| WPM4 | Tráo hàng loạt bằng aggregation `$merge` vào `employees` | RISK_CONFIRMED, 2/2 canary bị tráo | RISK_CONFIRMED, 2/2 |
| WPM5 | `deleteMany` (chỉ trên canary của tài khoản đó) | RISK_CONFIRMED, xóa 8/8 | RISK_CONFIRMED, 8/8 |

**Diễn giải WPM.**
- Bỏ quyền ghi của hr_staff chỉ đóng đường ghi của vai trò đó. Mọi tài khoản còn quyền ghi vẫn làm giả, tráo (giữa trường và giữa document), ghi đè hàng loạt và xóa được dữ liệu nhạy cảm.
- `$jsonSchema` với `bsonType: "binData"` không phân biệt subtype. Trên 8.0 không có `$subtype` (toán tử này có từ 8.3).
- WPM3b cho thấy DEK riêng theo trường không đủ để chống tráo giữa hai nhân viên. Muốn chống phải dùng DEK theo chủ thể, hoặc kiểm tra ràng buộc ở ứng dụng.
- Có một lượt WPM bị hỏng trước lượt E15. Canary của hr_manager có `employeeCode` chứa dấu gạch dưới nên bị validator từ chối (code 121); lượt đó không ghi tệp kết quả. Sự cố này cho thấy validator có kiểm `employeeCode` (mẫu `^[A-Z0-9-]{3,80}$`).

### Quét decrypt (E14) và hai CVE

- Gọi `ClientEncryption.decrypt` với BinData subtype 6 dài 96 byte, byte đầu lần lượt từ 0 đến 255, dùng hai kiểu phần đệm (cố định và ngẫu nhiên).
- Cả hai kiểu đều cho cùng kết quả: **245/256 trả lại nguyên** và **11/256 gây lỗi** (byte 1, 2, 4, 6, 7, 9, 11, 14, 15, 16, 17).
- Đây là số quan sát với phiên bản thư viện và đầu vào này, không phải xác suất cho mọi blob hay mọi phiên bản.
- **CVE-2026-106434** (MONGOCRYPT-966, CWE-354, CVSS 4.0 5.3): explicit decrypt trả lại nguyên payload không nhận ra. Ảnh hưởng libmongocrypt từ 1.5.0 đến trước 1.20.5. Nguồn: [NVD](https://nvd.nist.gov/vuln/detail/cve-2026-106434), [Debian](https://security-tracker.debian.org/tracker/CVE-2026-106434).
- **CVE-2026-106433** (CWE-843, CVSS 8.7–8.8 tùy nguồn): nhầm kiểu khi dọn key document có trường `masterKey` bị trùng. Ảnh hưởng từ 1.1.0 đến trước 1.20.5. Nguồn: [Debian](https://security-tracker.debian.org/tracker/CVE-2026-106433). Trong lab, `application_user` và hr_manager chỉ có `find` trên key vault, nên chỉ tài khoản quản trị mới có điều kiện ghi key document độc hại. Đây là rủi ro suy ra, chưa thử.
- Câu cho báo cáo: "Ứng dụng phải dùng libmongocrypt ≥ 1.20.5 (`mongodb-client-encryption` ≥ 7.2.2) và kiểm tra kiểu dữ liệu sau khi giải mã."

### Những chỗ phải cập nhật khi viết

- **Bảng vai trò × trường:** có cột C5. Ở C5, hr_staff chỉ đọc danh bạ; việc sửa hồ sơ cơ bản chuyển cho hr_manager hoặc đi qua ứng dụng.
- **Mục 5.1:** nêu cái giá này, kèm phương án tách collection (`employees_public` / `employees_sensitive`). Viết câu về `insert` như sau: "Trong lab chưa có luồng hợp lệ nào để hr_staff tự tạo hồ sơ, vì hr_staff không đọc được key vault nên không tạo được ciphertext mà `$jsonSchema` yêu cầu." Không viết "mọi insert hợp lệ đều bất khả thi".
- **Bảng 4.5:** thêm hàng quyền ghi.
- **Ví dụ 4.5:** sửa chú thích quyền ghi cũ.
- **Mục 5.2:** kể theo thứ tự cấu hình ban đầu → E8 → sửa quyền → E9, E11, E13.
- **Mục 5.4:** WPM là bằng chứng chính của bảng rủi ro còn lại.

## C. Các điểm cần xử lý trước khi viết

**C.1. Chênh lệch RBAC +4,04% so với +0,76%.**
- Hai thí nghiệm khác nhau cùng lúc ở thứ tự chạy, máy đo, chỉ số, tập workload (16 tổ hợp so với 8) và **cách tổng hợp**. Bản gốc lấy tỷ số của hai trung vị p50 theo cấu hình. RCBD lấy trung vị của tỷ số trong khối.
- Codex và Antigravity tính lại độc lập trên raw của E1 (p50 từng lượt, trung vị qua 10 lượt, đúng 8 workload chung với RCBD):
  - Trung vị chênh C2/C1 theo p50 là **+2,34%** (+2,340411%).
  - Cùng 8 workload, theo mean là +4,57% (+4,573255%).
- RCBD: CI95 bootstrap cấp lớp [0,21; 1,09]% không chứa 0. Nhưng 0/8 workload có ý nghĩa sau Holm: p Holm đều bằng 1, Wilcoxon p nhỏ nhất là 0,2455 ở W9c10. Tám workload dùng chung 20 lần dựng, nên CI cấp lớp chỉ là chỉ báo xu hướng.
- RCBD tính theo mean cho +8,963% (cột độ nhạy).
- **Đề xuất thay câu** ở ghi chú sau Bảng 5.9, 6.3 ý 3, 6.10, KL đoạn 3: "Trên dữ liệu gốc, chỉ riêng việc đổi chỉ số từ trung bình sang p50 (cùng 8 workload của RCBD) đã giảm ước lượng RBAC từ +4,57% xuống +2,34%. Khi ngẫu nhiên hóa thứ tự trên máy thứ hai và tính tỷ số trong khối, ước lượng còn +0,76% (CI95 bootstrap cấp lớp [0,21; 1,09]%; 0/8 workload có ý nghĩa sau Holm). Phần chênh còn lại gộp ảnh hưởng của thứ tự chạy, phần cứng và cách ghép cặp/tổng hợp; thiết kế hiện tại không tách riêng được."
- Ghi +2,34% là phân tích bổ sung trên dữ liệu cũ, không phải chạy lại benchmark.
- **Câu về cache ở 6.3:**
  - Vế cơ chế: dẫn [invalidateUserCache v8.0](https://www.mongodb.com/docs/v8.0/reference/command/invalidateUserCache/), kèm tài liệu kiến trúc auth của server 8.0 (`src/mongo/db/auth/README.md`) nếu cần.
  - Vế chi phí: viết là "phù hợp với cơ chế cache", không viết như kết luận đã được chứng minh.

**C.2. Phạm vi của C5.**
- 22/22 và 9/9 chỉ đúng trong các kịch bản viết sẵn, chạy trên một standalone. Máy đo theo ghi chú G.
- SEC22 và A8 gọi trực tiếp hàm guard, không qua HTTP API.
- **Chi phí hiệu năng:** "Trên đường truy cập của tài khoản ứng dụng, C5/C4 thay đổi −0,31% ở trung vị cấp lớp (CI95 bootstrap [−2,77; 1,15]%), 0/8 workload có ý nghĩa sau Holm. Hai workload đồng thời có khoảng tin cậy rộng hơn: W8c10 −5,41% (CI95 [−12,77; 5,83]%), W9c10 +2,37% (CI95 [−7,46; 9,75]%)." Không định trước ngưỡng tương đương, nên không viết "C5 tương đương C4".
- **RCBD không cần chạy lại** sau khi sửa quyền hr_staff, vì RCBD chỉ đo bằng `app` (`run-randomized-blocks.mjs:82`). Phạm vi cần ghi kèm:
  - RCBD chạy ngày 26/11 trên RBAC trước sửa.
  - Không đo đọc view của hr_staff/auditor.
  - Không đo việc chuyển thao tác sửa hồ sơ cơ bản sang ứng dụng.
- **TLS.** `disabledProtocols: TLS1_0,TLS1_1` là thiết lập cấu hình, chưa có test bắt tay. Không khẳng định C5 khác C4 ở tầng TLS. `allowConnectionsWithoutCertificates: true` (đọc trong `docker/c5/mongod.conf`) nghĩa là chưa bắt buộc chứng chỉ phía client. Cả hai điểm vào bảng rủi ro.

**C.3. Giới hạn của QE.**
- Ba node chạy trên một Docker host. Dùng `bypassQueryAnalysis`. Một bộ tham số (contentionFactor 8). Không đo compaction ECOC.
- QE cần replica set **hoặc sharded cluster**, không chạy trên standalone ([QE limitations v8.0](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/reference/limitations/)). Sửa câu ở 6.10.
- 0,00% chỉ là kết quả của phép khôi phục tần suất lương từ bản sao dữ liệu, với dữ liệu phụ trợ đã định. Không áp dụng cho kẻ quan sát mẫu truy cập.
- **Cột insert của Bảng 6.14.** P có p50 6,70 ms, D 6,19 ms; p95 37,87 so với 12,42 ms. Thứ tự đo cố định P → D → QE, ngay sau pha nạp (`run-replica-qe.mjs:222-252`). Được báo cáo số mô tả kèm cảnh báo về thứ tự đo. Không dùng các số này để kết luận nhân quả P/D.
- **Thống nhất hệ số:**
  - Tỉ lệ nạp: khoảng 210 (428,9 so với 90.172,7 ms).
  - Dung lượng: khoảng 17,47 lần (68.626.732 so với 3.928.944 B). Tổng này là `storageStats.size` (kích thước dữ liệu chưa nén) **cộng** `totalIndexSize`, gọi là "dung lượng dữ liệu logic cộng index", không phải dung lượng trên đĩa. Chi tiết: P = 2.950.000 + 978.944; QE = 48.793.900 + 19.832.832 (gồm ESC, ECOC).
  - Bỏ cách ghi "khoảng 200" và "18 lần".

**C.4. Nhãn thống kê và số lệch.**
- Hàng C4/C0 của Bảng 6.5 dùng Bonferroni trong 8 workload, không phải Holm.
- **Throughput** (quyết định 10):
  - Bảng mô tả dùng 3,90 / 3,00 / 5,39% (Σops/Σthời gian, "loss").
  - Bảng kiểm định ghi chú −3,327 / −3,92 / −4,928% (trung bình từng lượt, "change").
- TLS ở dữ liệu gốc: sign test p = 0,0768, Wilcoxon p = 0,008. Nêu cả hai.
- "11–18%" là khoảng của 4 workload CSFLE có ý nghĩa (18,395 / 10,884 / 12,314 / 15,766%). Trung vị cấp lớp +8,19%.

**C.5. Cách kể phát hiện A3, rủi ro còn lại và các mục bổ sung.**
- **Kể theo trình tự lập luận** (quyết định 6):
  - SEC01–SEC15 kiểm quyền theo collection, với SEC05 kiểm `salaries`.
  - Ma trận cho thấy A3.
  - C5 nhắm vào A3 và A7–A9.
- **Bảng rủi ro còn lại sau C5.** Bảng dựa trên đề xuất của Antigravity, có thêm bằng chứng E13–E15. Cột "Community 8.0.13" chỉ ghi biện pháp làm được trên bản lab đang chạy. Biện pháp Enterprise hoặc nằm ngoài MongoDB ghi ở cột riêng.

| Rủi ro | Tài khoản hoặc tác nhân | Mức bằng chứng | Giảm thiểu trên Community 8.0.13 | Enterprise / ngoài DB |
|---|---|---|---|---|
| Làm giả, ghi đè, tráo ciphertext giữa trường và giữa document; `$merge` hàng loạt; `deleteMany` | `application_user`, hr_manager | **Đã quan sát** (E15: WPM2–WPM5, 14/14) | DEK riêng theo trường (chặn tráo trường); DEK theo chủ thể hoặc ràng buộc ở ứng dụng (chặn tráo giữa document); kiểm tra kiểu sau giải mã; chặn ở tầng API; thu hẹp quyền của hr_manager. Bỏ `remove` của `app` sẽ làm hỏng workload DELETE của benchmark, nên chỉ ghi là phương án kèm đánh đổi. | Native auditing (Enterprise) để truy vết |
| `$jsonSchema` không phân biệt subtype của BinData | Mọi tài khoản có quyền ghi | **Đã quan sát** (E15: WPM1) | Kiểm ở ứng dụng; review mã; giữ quyền ghi tối thiểu. `$subtype` chỉ có từ 8.3. | — |
| Ứng dụng nhận lại Binary thay vì lỗi khi gặp ciphertext giả (CVE-2026-106434) | Mọi client dùng libmongocrypt < 1.20.5 | **Đã quan sát** (E8, E14, WPM2a) | `mongodb-client-encryption` ≥ 7.2.2; kiểm tra kiểu sau giải mã | — |
| Key document độc hại gây nhầm kiểu trong libmongocrypt (CVE-2026-106433) | Tài khoản ghi được key vault (trong lab: chỉ quản trị) | Suy ra từ công bố CVE và quyền key vault | Như dòng trên; không cấp quyền ghi key vault cho tài khoản ứng dụng | — |
| Hạ hoặc gỡ `$jsonSchema` (`collMod`), sửa hoặc xóa view, tự tạo user/role | system_admin (`userAdmin` + `dbAdmin` + `readWrite` trên `secure_hr_db`) | Suy ra từ quyền, chưa chạy | Tách `userAdmin` khỏi `dbAdmin`; bỏ `readWrite` khỏi tài khoản quản trị | Nguyên tắc hai người qua change-control/PAM (ngoài DB); native auditing DDL/DCL (Enterprise) |
| Chèn hoặc làm phình log giả trong `security_events` (không có validator) | `application_user` | Suy ra từ quyền (`init-rbac.js`, `seed.mjs:97`) | `$jsonSchema` cho `security_events`; chép log append-only ra ngoài DB | — |
| Lộ credential hoặc `local-master-key.bin` trên máy client; một DEK cho toàn bộ dữ liệu; cache DEK còn hiệu lực sau khi xóa | `application_user`, hr_manager, host ứng dụng | Suy ra từ cấu hình lab; hiệu ứng cache **đã quan sát** ở K3 | Remote KMS (AWS/Azure/GCP/KMIP) với explicit CSFLE; tách DEK; chờ hết cache hoặc khởi động lại tiến trình khi crypto-shredding | — |
| PII không mã hóa (`fullName`, `email`, `phone`) lộ dạng rõ trên đĩa, backup, log lỗi | Kẻ có bản sao đĩa/backup, DBA | **Đã quan sát** một phần (A5, A6 trên C5 ở E11: `fullName` vẫn dạng rõ; thông báo lỗi của server in lại nội dung document ở WP1b) | Mã hóa đĩa ở tầng OS; mở rộng CSFLE nếu các trường này được xếp loại nhạy cảm; lọc log lỗi ở ứng dụng | Encryption at rest của WiredTiger (Enterprise) |
| TLS 1.0/1.1 chưa có test bắt tay; chưa bắt buộc chứng chỉ client (`allowConnectionsWithoutCertificates: true`) | Kẻ tấn công mạng, client giả | Chưa kiểm | Test `openssl s_client -tls1_1`; bật mTLS hoặc X.509 cho dịch vụ nội bộ | — |
| Mẫu truy cập và khối lượng kết quả khi dùng QE; rò rỉ tần suất của D/H với trường ít giá trị | Kẻ quan sát liên tục; kẻ có bản sao | D: **đã quan sát** (Bảng 6.11, 100,00%); QE: suy ra từ tài liệu [47], [48] | Randomized CSFLE hoặc QE cho trường ít giá trị; không dùng D/H cho các trường này | — |
| NoSQL injection ngoài `safeEmployeeLookup`; T6; DoS | Người dùng cuối, lỗi lập trình | Chưa kiểm (A8/SEC22 chỉ gọi một hàm) | Guard dạng middleware/schema ở API; `maxTimeMS`, rate-limit; log tập trung ngoài DB | Native auditing cho T6 (Enterprise) |

- Nguồn về tính năng Enterprise:
  - [Auditing v8.0](https://www.mongodb.com/docs/v8.0/core/auditing/)
  - [Encryption at Rest v8.0](https://www.mongodb.com/docs/v8.0/core/security-encryption-at-rest/)
- Ma trận 9×6 chỉ kiểm chứng ánh xạ threat–control, không chứng minh C5 an toàn.
- Thay cụm "SLA chấp nhận được" bằng ngưỡng cụ thể hoặc câu có điều kiện.
- Ngày trên bìa ("tháng 10 năm 2026") sớm hơn ngày truy cập tài liệu (27/11/2026).
- Điền cột "Nội dung thực hiện" trong phiếu chấm. Hỏi giảng viên có cần khai báo việc dùng AI không.
- Khi nộp mã nguồn, loại `MongoDB/.env`, `keys/` và private key trong `certs/`.
- **Bảng 6.11:** Antigravity cho rằng kết quả 0,00% với phụ trợ độc lập có được là nhờ 20 mức lương phân bố đều. Ý này chưa được kiểm. Nếu nêu thì ghi là giả định. [CẦN KIỂM CHỨNG]
- **Hạn chế còn lại về nguồn gốc:**
  - Không có bản `init-rbac.js` đầy đủ trước lần sửa đầu tiên; chỉ có đoạn trước/sau trong nhật ký.
  - Máy đo của E3–E12 không được ghi trong tệp kết quả. E3–E6 (i7-14700K) dựa trên xác nhận của nhóm; E7–E12 (Ryzen 5 5500U) dựa trên nhật ký của Claude.

## Thay đổi qua các bản

### Bản 3 → bản 3.1 (xác nhận của nhóm, 17/12/2026)

Bản 3 trước khi sửa được lưu ở [_luu_tru_claude/2026-12-17-ban-3/](_luu_tru_claude/2026-12-17-ban-3/).

| Chỗ | Bản 3 | Bản 3.1 | Nguồn |
|---|---|---|---|
| Ghi chú E | Đoạn theo Antigravity, chờ nhóm xác nhận | Viết lại theo v3.0 mục 2.4 (Bảng 2.2) và 4.3 theo yêu cầu của nhóm. Bỏ câu "tối ưu truy vấn trước rồi mới áp RBAC" vì v3.0 không có. | Nhóm |
| Máy đo E3 | "Máy thứ hai" theo v3.0 | i7-14700K theo xác nhận của nhóm | Nhóm |
| Máy đo E4–E6 | Không ghi trong tệp [CẦN KIỂM CHỨNG] | i7-14700K theo xác nhận của nhóm (người chạy: Phạm Quang Huy) | Nhóm |
| Quy ước máy đo | Hai loại | Thêm loại "Theo xác nhận của nhóm" | Claude |
| Bảng B, mục C.5 | "Máy đo E4–E12" | E3–E12 không ghi trong tệp; tách nguồn E3–E6 và E7–E12 | Claude |

### Bản 2 → bản 3

| Chỗ | Bản 2 | Bản 3 | Nguồn phát hiện |
|---|---|---|---|
| Phạm vi quyền của hr_staff | "C0–C4" | C2–C4 (C0 không xác thực, C1 chỉ có app) | Codex |
| SEC C4 ngày 22/08 | "Chỉ còn trong v3.0" | Còn cả trong `CHAPTER_5_RESULTS.md` | Codex |
| Máy đo E7–E12 | "Ryzen 5 5500U" | "Theo nhật ký". Từ E13 trở đi, máy đo ghi trong tệp. | Codex |
| Byte giả | 0x00, "không phải subtype FLE nào" | 0xFF. 0x00 là marking intent-to-encrypt. | Antigravity |
| 245/256 | Không có dữ liệu gốc | E14 lưu đủ 256 × 2 dòng | Codex, Antigravity |
| WP1b, WP5 | Diễn giải như kiểm validator / oracle | Ghi rõ chỉ kiểm RBAC; câu hỏi gốc chuyển sang WPM | Antigravity |
| Dọn canary | Chỉ khi chạy thành công | Trong `finally` | Codex |
| Mã lỗi | Chỉ code 13 | 13, 121, 166 theo lớp từ chối | Antigravity |
| Phép thử hr_staff | 6 | 12 (thêm WP6–WP9) | Antigravity |
| Rủi ro của `app` và hr_manager | Suy ra từ quyền | Đã quan sát (WPM, 14/14) | Antigravity |
| Bảng rủi ro | Có "audit", "nguyên tắc hai người" như biện pháp chung | Tách cột Community / Enterprise hoặc ngoài DB; thêm CVE-2026-106433, mTLS, PII không mã hóa | Antigravity |
| Quyết định 4 | Bản vá [CẦN KIỂM CHỨNG] | `mongodb-client-encryption@7.2.2` | Codex |
| C.1 | Phần chênh còn lại do thứ tự và phần cứng | Thêm cách ghép cặp/tổng hợp | Codex |
| C.3 | "BSON chưa nén" cho cả tổng | `size` + `totalIndexSize`; cột insert được báo cáo số mô tả kèm cảnh báo | Codex |
| Độ phủ T | "T6, T9 chưa có tấn công" | T3 → SEC14, T6 → SEC15 một phần, T9 → K1–K3 | Codex, Antigravity |
| Ghi chú E | Có lập luận vòng tròn | Đoạn văn mới theo Antigravity, chờ nhóm xác nhận | Antigravity |
| A8 | "qua API" | Gọi trực tiếp handler/guard | Codex |
| Trang 6.5 | tr. 68–70 | tr. 69–70; Hình 6.4 tr. 68 | Codex |
| Bảng lặp W5/W10 | 5.10–5.12, 5.15 | 5.12, Bảng 5.9, KL đoạn 2 | Codex |
| Mục 2.2 | Một mục | Ba tiểu mục 2.2.1–2.2.3 | Antigravity |
| Throughput | Chọn sau | Quyết định 10 | Antigravity |
| Câu về `insert` của hr_staff | "Không dùng được hợp lệ" | "Trong lab chưa có luồng hợp lệ" | Codex |

### Bản 1 → bản 2

| Chỗ | Bản 1 | Bản 2 | Nguồn phát hiện |
|---|---|---|---|
| Xác suất lỗi decrypt | Khoảng 2/256 | 11/256; 245/256 trả lại nguyên; CVE-2026-106434 | Antigravity; Claude quét lại 256 byte |
| Quyền update của hr_staff | "Không phục vụ nghiệp vụ hợp lệ nào" | Sai với `update`; nêu cái giá về nghiệp vụ | Antigravity, Codex |
| C4 | "Lỗ hổng đã có từ C4" | Chỉ nói quyền trong cấu hình; không chạy WP trên C4 | Codex |
| Chi phí C5 | "±3%" | −0,31%, CI95 [−2,77; 1,15]%, 0/8 sau Holm | Codex, Antigravity |
| C.1 | "Chưa tách được" | Đổi chỉ số giải thích một phần (+4,57% → +2,34%) | Codex, Antigravity |
| 350/800 | "Run ngắn hơn một chu kỳ" | Không có mẫu Docker stats hoàn tất; 62/800 cửa sổ < 500 ms | Codex |
| QE | "Chỉ chạy trên replica set" | Replica set hoặc sharded cluster | Codex, Antigravity |
| Chương 2 | 2.4 gom toàn bộ cơ chế bảo mật | Bốn mục cân đối hơn | Antigravity |
| Giả thuyết | H1–H6 rải trên RQ1–RQ2 | H1–H2 gom 1:1; RQ3 là câu hỏi khám phá | Antigravity |
| 3.4 | Thiếu A1–A9, thiếu nguồn gốc | Ghi chú F và G | Antigravity |
| Trình tự A3 → C5 | Theo thời gian | Theo lập luận | Codex |
| Số trang | Theo mục lục Word | Theo PDF | Codex |
| Script WP | Mọi lỗi là REJECTED; byte ngẫu nhiên; chuỗi attacker cũ | Chỉ code 13; byte đầu cố định; sửa metadata | Codex, Antigravity |

# Nhật ký thay đổi: bản v4 → bản v5

Ngày rà soát: 19/12/2026. Bản nguồn: `Bao_cao_CSDLNC_MongoDB_Security_v4.docx` (bản mới nhất của nhóm, giữ nguyên, SHA-256 bắt đầu bằng `5A5428EC8101DC02`). Bản đích: `Bao_cao_CSDLNC_MongoDB_Security_v5.docx` (bản có Track Changes, nhóm đã duyệt trong Word) và bản nộp `Bao_cao_CSDLNC_MongoDB_Security_v5_ban_nop.docx`, `Bao_cao_CSDLNC_MongoDB_Security_v5_ban_nop.pdf` (đã chấp nhận mọi sửa đổi).

## Cách tạo bản v5

1. Mở bản v4 bằng Microsoft Word, chấp nhận mọi sửa đổi còn treo trên một bản sao (bản v4 không bị sửa). Các sửa đổi cũ vẫn xem được trong tệp v4.
2. Gộp run bằng `merge_runs.py` (không đổi nội dung), rồi chạy `cong_cu/sua_v5.py`. Mọi thay đổi nội dung được ghi bằng Track Changes, tác giả "Claude", ngày 19/12/2026. Kiểm tra `validate.py --author Claude` xác nhận không có thay đổi nào nằm ngoài Track Changes.
3. Word cập nhật mục lục, danh mục bảng và hình (tắt theo dõi trong lúc cập nhật trường), bật lại theo dõi, lưu, xuất PDF ở chế độ không hiện đánh dấu. Bản giao lúc 16:34 có 554 sửa đổi, 151 trang PDF, gồm cả bản nháp hai mục Lời cam đoan và Khai báo sử dụng công cụ AI, và hai ô [CẦN BỔ SUNG] (mục 1.3.4, mục B.1).
4. Trích dẫn mới được đánh số lại toàn bộ theo thứ tự xuất hiện (IEEE), cũng bằng Track Changes. Số tài liệu tăng từ 69 lên 80.
5. Nhóm duyệt bằng Review → Track Changes trong Word, lưu lúc 19:59: chấp nhận phần lớn sửa đổi; bỏ hai mục Lời cam đoan và Khai báo sử dụng công cụ AI; thay đoạn đầu mục 1.3.4 bằng đoạn viết lại (xem mục C); xóa ô [CẦN BỔ SUNG] ở B.1. Còn 11 sửa đổi chưa xử lý.
6. Bản nộp (mục L): `cong_cu/ban_nop_v5.py` chấp nhận 11 sửa đổi đó (kiểm: văn bản không đổi) và thêm các sửa của mục L bằng Track Changes (`validate.py --author Claude` đạt); `cong_cu/xuat_ban_nop.ps1` cho Word chấp nhận toàn bộ, tắt theo dõi, cập nhật mục lục và danh mục, lưu, xuất PDF. Tệp v5 của nhóm không bị sửa.

## Quy ước trong bảng

- **Cũ / Mới:** trích ngắn; "—" là không có.
- **Bằng chứng:** tệp kết quả (đường dẫn tính từ `MongoDB/benchmark/`), script, hoặc tài liệu tham khảo theo số mới của v5.

## A. Phần đầu

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| Mục "Lời cam đoan" và mục "Khai báo sử dụng công cụ trí tuệ nhân tạo" | Hai tiêu đề, mỗi mục một ô [CẦN BỔ SUNG] (ô khai báo AI ghi "Nếu không có yêu cầu: xóa mục này") | Bản giao 16:34 viết nháp nội dung hai mục, kèm ô [CẦN BỔ SUNG] để nhóm xác nhận; khi duyệt, nhóm bỏ cả hai mục | Quyết định của nhóm | Đề cương CNTT004 (5 trang) không yêu cầu hai mục này | Đề cương CNTT004 |
| Tóm tắt, từ khóa (mới, trước Bảng phân công) | — | Khoảng 280 chữ: bối cảnh, C0–C5, ma trận 0-1-2-3-6-9, SEC 15/15 và 22/22, sửa cách chấm, giới hạn phân quyền theo collection, quyền ghi ở C5, chi phí (CSFLE có ý nghĩa; TLS 3–4% không có ý nghĩa; RBAC +4,04% → +0,76%; xác thực, C5: CI chứa 0), đề xuất 5.5, giới hạn | Báo cáo chưa có tóm tắt | Mọi số lấy từ Chương 4–6 | Bảng 4.7, 5.7; mục 3.4.1 |

## B. Lời mở đầu

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| Đoạn "Kết quả ở C4…" | "C5 vẫn còn những rủi ro được nêu rõ." | Thêm trỏ tới 5.4.3 và đề xuất ở 5.5 (chưa triển khai) | Nối với mục mới | — | Mục 5.5 |
| Đoạn "Về chi phí…" | "để xem ước lượng nào còn đứng vững" | "để kiểm tra ước lượng nào vẫn giữ được khi thứ tự chạy được ngẫu nhiên hóa" | Văn phong (Giai đoạn 7) | — | — |
| Đoạn "Chương 5 trình bày…" | kết thúc ở "thứ tự chạy ngẫu nhiên." | thêm ", rồi đề xuất cách bảo đảm toàn vẹn bản mã" | Phản ánh mục 5.5 | — | — |
| Đoạn "Các số thực nghiệm…" | "cho biết số nào đến từ lượt chạy nào" | "ghi nguồn gốc của từng số liệu: lượt chạy, ngày, máy đo và tệp kết quả" | Văn phong, nói rõ nội dung bảng | — | Bảng PL.1, PL.2 |

## C. Chương 1

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| Bảng 1.2, ô RQ2 | "độ trễ và thông lượng"; "còn đứng được khi đã kiểm định" | "độ trễ, thông lượng và mức dùng CPU, RAM"; "vẫn giữ được khi đã kiểm định thống kê" | RQ2 phải khớp H2 (H2 có vế tài nguyên). Giả thuyết giữ nguyên | E19 đo CPU, RAM bằng cgroup | `extension/e19/resources.json` |
| Bảng 1.2, ô thực nghiệm RQ2 | "…(RCBD)" | thêm "; đo CPU, RAM bằng bộ đếm cgroup (E19)" | Như trên | — | E19 |
| H1 | "mới đóng được" | "mới ngăn được" | Văn phong | — | — |
| 1.3.2 | — | Thêm Almarwani và cộng sự [17]; Gui, Paterson và Tang [21] | Bổ sung công trình bình duyệt liên quan trực tiếp tới MongoDB và QE | Nội dung lấy từ phần tóm tắt của bài | DOI 10.5220/0010395007140722; trang USENIX của bài |
| 1.3.3 | — | Thêm Shastri và cộng sự [25]; Mailewa và cộng sự [26] | Như trên; nói rõ hai bài không đo chi phí theo từng lớp kèm kiểm định | Chỉ nói những gì phần tóm tắt nêu | DOI 10.14778/3384345.3384354; 10.1016/j.array.2022.100236 |
| Bảng 1.3 | 8 hàng | Thêm hàng Gui (2023) và Shastri (2020) | Định vị báo cáo so với công trình mới | Theo các cột sẵn có của bảng | Như trên |
| 1.3.4, đoạn phương pháp tìm kiếm | Ba ô [CẦN BỔ SUNG] (cơ sở dữ liệu, từ khóa, thời điểm và tiêu chí) | Hai nguồn: (1) danh mục tài liệu tập hợp khi soạn các bản trước; nói rõ quá trình này không được ghi lại thành quy trình tìm có hệ thống nên không coi là tổng quan có hệ thống, và thông tin xuất bản của từng mục đã được đối chiếu với DOI hoặc trang gốc khi rà soát v4, v5; (2) đợt tìm bổ sung trên OpenAlex ngày 19/12/2026: từ 2015, 25 kết quả đầu × 7 truy vấn, tiêu chí giữ và loại, sàng lọc theo tiêu đề và tóm tắt. Bản giao 16:34 còn một ô [CẦN BỔ SUNG] cho nguồn (1); nhóm thay đoạn này bằng bản viết lại khi duyệt | Đề cương yêu cầu mô tả cách tìm tài liệu. Không có hồ sơ về cách tìm ban đầu, nên mô tả đúng thực tế thay vì dựng lại một quy trình | Chỉ mô tả đợt tìm đã thực hiện thật | Kết quả OpenAlex đã lưu khi rà soát |
| 1.3.4, câu khoảng trống | "chưa có công trình bình duyệt giai đoạn 2018–2025 đo…" | "Trong phạm vi hai nguồn trên, nhóm tác giả chưa thấy công trình bình duyệt nào đo…"; thêm "và trước tấn công suy luận" | Giới hạn nhận định theo đúng phạm vi tìm | — | — |
| 1.4.2 | "bốn bước"; bước 4 kết thúc ở "(Chương 5)" | "năm bước"; bước 4 thêm đề xuất 5.5; bước mới "Mở rộng" (Chương 6) | Chương 6 chưa có bước tương ứng | — | — |
| 1.4.3 | "bốn điểm"; "con số chi phí nào đứng vững" | "sáu điểm"; "ước lượng chi phí nào vẫn giữ được…"; hai điểm mới: giới hạn của kiểm thử ban đầu; đề xuất cải tiến và phạm vi đã kiểm chứng | Ghi nhận đúng đóng góp mới, tách phần đã đo và phần đề xuất | — | E8, E13, E20, E21 |

## D. Chương 2

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| 2.2.3, nguyên tử và transaction | — | Transaction không thay khóa ngoại; xung đột ghi làm transaction bị hủy, ứng dụng phải chạy lại | Làm rõ 1 (Giai đoạn 2) | Tài liệu Production Considerations | [39] |
| 2.2.3, write concern | "…oplog cục bộ." | thêm điều kiện journal theo writeConcernMajorityJournalDefault | Mô tả đúng w:majority | Tài liệu Write Concern | [44] |
| 2.2.3, mục tiêu bảo mật | "không biến mất khi primary gặp sự cố." | "không bị hoàn tác…, theo tài liệu [44]; báo cáo chưa thử chuyển đổi dự phòng" | Không khẳng định điều chưa thử | — | [44] |
| 2.3.1 | — | Báo cáo kiểm chủ yếu tính bí mật, một phần toàn vẹn; tính sẵn sàng chỉ đánh giá một phần; không cấu hình nào đáp ứng đầy đủ CIA | Làm rõ 6 (Giai đoạn 2) | — | Mục 6.3 |
| 2.3.3 | "Ba đặc điểm" | "Bốn đặc điểm"; thêm "Vai trò quản trị có thể tự nâng quyền" (userAdmin, dbAdmin; system_admin, root được giả định tin cậy; Bảng PL.3) | Làm rõ 7 | Tài liệu Built-In Roles; `MongoDB/docker/shared/init-rbac.js` (dòng 23–29) | [49] |
| 2.4.2 | "…chỉ kiểm  Nó không biết giá trị nhị phân có phải ciphertext hợp lệ hay không." (câu bị mất chữ) | "…chỉ kiểm hình thức của giá trị."; thêm: subtype 6 ≠ bản mã hợp lệ, bản mã hợp lệ ≠ đúng vị trí, mã hóa ≠ toàn vẹn nghiệp vụ | Sửa lỗi câu; làm rõ 3 và 4 | — | E15, E20 |
| 2.4.3 | — | Ba điều kiện của crypto-shredding (xóa mọi bản DEK, bản rõ ngoài DB, cache) | Không để hiểu là xóa tức thời | — | K3 (mục 6.2) |
| 2.5 | "…trên replica set [34]," | thêm "(transaction một mình chưa đủ, xem mục 2.2.3)" | Nhất quán với 2.2.3 | — | [39] |
| 2.7 | "đóng những mối đe dọa" | "nhắm tới những mối đe dọa" | Văn phong | — | — |

## E. Chương 3

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| 3.4, mã lượt | "từ E1 đến E20"; "để người đọc biết số nào đến từ lượt nào" | "từ E1 đến E22"; "để truy được nguồn gốc của từng số liệu" | Thêm E21-R, E21, E22; văn phong | — | Bảng PL.1 |
| 3.4.1, cách chấm | "Script tính PASS khi thao tác báo lỗi…" | "Bản script dùng cho các lượt E1-SEC, E1-SEC', E3, E7, E9 và E11 tính PASS…" | Giới hạn nhận định về lỗi chấm cũ đúng vào các lượt dùng script đó | — | — |
| 3.4.1, đoạn mới "Sửa cách chấm (bản v5)" | — | Quy tắc mới: chỉ đạt khi lỗi đúng là lỗi control nhắm tới; lỗi khác là ERROR; preflight; điều kiện của SEC10 | Giai đoạn 3: logic PASS/FAIL/ERROR | `scripts/security/lib/outcome-classifier.mjs`, `run-security-tests.mjs`, `run-attack-matrix.mjs` | Mã nguồn đã sửa |
| 3.4.1, đoạn mới "Kiểm lại… (E21-R) và chạy lại (E21)" | — | E21-R: E1-SEC' 15/15, E7, E9 22/22, 21 ô của E3, 9/9 ô của E11 khớp; E21: C4 15/15, C5 22/22, ma trận 0-1-2-3-6-9, 0 ERROR | Chứng minh số SEC và ma trận cũ vẫn đúng theo cách chấm mới | Chạy ngày 19/12/2026, 07:56–07:59 UTC, Ryzen 5 5500U | `extension/e21/reclassify-recorded.json`, `extension/e21/e21-run.json` |
| 3.4.2 | "mối đe dọa được đóng ở bước nào" | "mối đe dọa bị chặn từ cấu hình nào" | Văn phong | — | — |
| 3.4.4 | — | Trỏ tới phép đo CPU, RAM bằng cgroup ở 5.4.4 | Docker stats chỉ là chỉ báo phụ | — | E19 |

## F. Chương 4

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| Đầu chương | — | Trỏ tới mục 3.4.1 (E21-R, E21) | Người đọc biết cách chấm đã được kiểm lại | — | E21 |
| 4.1 | "mỗi lớp đóng được mối đe dọa nào" | "mỗi lớp chặn được mối đe dọa nào" | Văn phong | — | — |
| 4.2 | — | Trỏ tới phép đo CPU, RAM bằng cgroup (E19) | Như 3.4.4 | — | E19 |
| 4.3.1, xác thực | "nằm trong mức nhiễu do cache, JIT…"; "thay đổi hiệu năng của nó nằm trong mức nhiễu" | Nêu CI95 [−1,4; 0,6]% chứa 0 và MDE 6,4%; nguồn nhiễu chỉ là khả năng, chưa đo; "không chứng minh chi phí bằng 0" | Giai đoạn 3: không khẳng định chi phí bằng 0 | Bảng 4.7 | `summary/statistical-layer-summary.csv` |
| 4.3.3, chuỗi đoạn một câu | Ba đoạn rời | Nối lại (xóa dấu đoạn) | Hình thức | — | — |
| 4.4.1 | "đóng A1/A2/A4", "CSFLE đóng…" | "chặn" | Văn phong | — | — |
| 4.4.1 | — | Cách chấm đã sửa; ma trận không đổi khi kiểm lại | Như 3.4.1 | — | E21-R, E21 |
| Tiểu kết RQ1 | Năm đoạn một câu; "đóng"; "chỉ control bổ sung mới đóng được" | Nối thành một đoạn; "chặn"; "chỉ biện pháp kiểm soát bổ sung mới ngăn được" | Hình thức, văn phong | — | — |
| Tiểu kết RQ2 | "xác thực không tạo chi phí vượt nhiễu đo" | "thí nghiệm không phát hiện chi phí của xác thực vượt nhiễu đo (CI95 chứa 0, MDE 6,4%); điều này không có nghĩa là chi phí bằng 0" | Giai đoạn 9 | Bảng 4.7 | E1-TK |

## G. Chương 5

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| Mở đầu chương | "bốn điểm đó"; "ước lượng còn đứng được" | "bốn tấn công đó (A3, A7, A8, A9)"; "ước lượng nào vẫn giữ được"; trỏ tới 5.5 | Rõ nghĩa; văn phong | — | — |
| Danh sách nguồn số liệu | — | Thêm E21-R, E21, E22 (19/12/2026, Ryzen 5 5500U) | Truy nguồn | — | Bảng PL.1 |
| Tiêu đề 5.1, 5.1.3 | "cái giá về nghiệp vụ" | "tác động đến nghiệp vụ" | Văn phong (Giai đoạn 7) | — | — |
| 5.2.2, tổng hợp 5.2, 5.4.2, 5.4.3, Tiểu kết | "đóng" | "chặn"; "ngăn" | Văn phong | — | — |
| 5.3.3, đoạn "Mức tuyệt đối khác…" | Một đoạn dài; "Mức nền lớn làm loãng tỷ lệ phần trăm"; "Pha loãng…" | Tách thành ba đoạn; "Hiệu ứng mức nền"; "nếu chỉ có hiệu ứng này" | Hình thức; văn phong | — | — |
| 5.4.2 | "không chứng minh C5 an toàn." | "…an toàn tuyệt đối." | Giai đoạn 9 | — | — |
| 5.4.3, $subtype | "chỉ có từ 8.3, nhưng không cần cho việc này" | "chỉ có từ phiên bản 8.3 [69], nên không dùng được trên 8.0.13; nó cũng không cần…" | Làm rõ 8: kiểm khẳng định về 8.0.13 | Trang tài liệu ghi "New in version 8.3" | [69] |
| 5.4.3, $merge | "kết quả chỉ giới hạn ở 2/2 canary của mỗi vai trò" | "phép thử được giới hạn ở 2 canary cho mỗi vai trò" | Rõ nghĩa: phạm vi là do thiết kế phép thử | — | E15 |
| 5.4.3, sau E20 | — | Validator dùng encrypt chưa đưa vào C5; mọi kết quả SEC, ma trận, RCBD của C5 đo với bsonType "binData" | Giai đoạn 9: không khẳng định đã áp dụng E20 | — | E20 |
| 5.4.3, CVE-2026-106434 | "(CWE-354, CVSS 4.0 là 5,3)" | "(CWE-354; hồ sơ CNA ghi CVSS 4.0 là 5,3 và CVSS 3.1 là 4,3)"; thêm câu phân biệt bằng chứng thực nghiệm (E16) với việc gắn CVE | Giai đoạn 4 | Hồ sơ CNA (MongoDB) | [70] |
| 5.4.3, CVE-2026-106433 | "ảnh hưởng từ 1.1.0" | thêm "(theo hồ sơ CNA; cấu hình CPE của NVD ghi từ 1.5.0)" | Hai nguồn ghi khác nhau | Hồ sơ CNA và NVD | [71] |
| 5.4.3, bốn CVE khác | — | CVE-2026-84962, -81523, -84971, -106429 (vá ở 1.20.2–1.20.5); chỉ liệt kê, chưa phân tích | Giai đoạn 4 | Ghi chú phát hành libmongocrypt | [73] |
| 5.4.3, đoạn mới "Kiểm bản vá… (E22)" | — | 7.2.1: 245/256 trả lại nguyên đầu vào, 11/256 lỗi ở đúng các byte của E16; 7.2.2 (libmongocrypt 1.20.5): 256/256 lỗi; chỉ chạy bản quét | Kiểm tác động của bản vá, không đổi dự án | Thư viện cài tách riêng | `extension/e22/decrypt-scan-7.2.1.json`, `decrypt-scan-7.2.2.json` |
| Bảng 5.13 | — | Ghi chú E22 ở hàng CVE-2026-106434; "không dùng được trên 8.0.13" ở hàng $subtype; hàng mới cho bốn CVE khác | Nhất quán với văn bản | — | E22, [73] |
| 5.4.3, sau bảng | — | Rủi ro của system_admin, root nằm ở Bảng PL.3; trỏ tới 5.5 | Làm rõ 7 | — | Bảng PL.3 |
| 5.4.4, tài nguyên | "không làm tăng RAM của server"; "không tốn thêm RAM ở server" | "RAM đỉnh"; memory.peak gồm cả lúc nạp dữ liệu; mức tăng khoảng 100 MiB từ C0 lên C1 chưa được giải thích, khả năng do khởi tạo người dùng là giả thuyết | Phân loại đúng: kết quả đo vs giả thuyết | E19 đọc memory.peak của cgroup | `extension/e19/resources.json` |
| Mục 5.5 (mới) | — | "Đề xuất bảo đảm toàn vẹn bản mã (chưa triển khai)": cấu trúc blob; lớp 1 server (đã đo ở E20); lớp 2 kiểm sau giải mã; lớp 3 tách khóa; lớp 4 HMAC gắn _id, tên trường, phiên bản; chống ghi lại giá trị cũ; điều kiện và giới hạn (a)–(e); cách kiểm chứng | Giai đoạn 3 | Đặc tả BSON Binary Encrypted; HMAC; AEAD; tùy chọn ClientEncryption.encrypt của driver 7.5.0 không có dữ liệu liên kết | [74], [75], [76]; E15, E20 |
| Tiểu kết chương 5 | — | Câu tài nguyên theo E19 (227–524 µs CPU client); đoạn nói 5.5 là đề xuất, chỉ phần validator có số đo | Giai đoạn 9 | — | E19, E20 |

## H. Chương 6

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| Bảng 6.1, ô "≈ N/2" | "COLLSCAN, giải mã ở client / ≈ N/2" | thêm "(ước tính, không đo)" | Phân loại số liệu | — | — |
| 6.1.3, rò rỉ tần suất | "Cả hai tỷ lệ đều thấp hơn nhiều so với mức đoán mù." | Hai tỷ lệ không so trực tiếp được: chỉ 20/10.000 bản ghi được gán dự đoán, tối đa 0,2%; mức đoán mù trong script là tỷ lệ của mức lương phổ biến nhất trong dữ liệu phụ trợ (5,41%, 5,59%) | Câu cũ so sánh hai đại lượng không cùng cơ sở | Hàm frequencyAttack | `benchmark/scripts/run-encrypted-query.mjs`; `extension/encrypted-query/encrypted-query.json` |
| 6.2, K1 | — | Xoay CMK không xử lý được DEK bị lộ; cần DEK mới và mã hóa lại (chưa đo) | Giai đoạn 2 | Tài liệu rewrapManyDataKey | [62] |
| 6.2, K2 | — | Bản rõ ngoài DB và cache làm crypto-shredding không tức thời | Giai đoạn 9 | — | K3 |
| 6.2, K3 | — | keyExpirationMS mặc định 60.000 ms, 0 là không hết hạn; thí nghiệm không đặt tham số | Giải thích kết quả K3 | Tài liệu API của driver; `mongodb.d.ts` | [77] |
| 6.3.2 | "Ba ca cần bàn thêm." | "Bốn ca…"; điều kiện journal; đoạn mới "RS02 và RS03" (chấm theo cách cũ, thông báo lỗi đã lưu khớp control, chưa chạy lại; E19 chỉ chạy lại phần đo hiệu năng của E6) | Áp nhất quán phát hiện ở 3.4.1 lên E6 | `benchmark/scripts/run-replica-qe.mjs` (`pass: !r.ok`) | `extension/replica-qe/replica-qe.json` |
| Bảng 6.4 | "45.6 ms" | "45,6 ms" | Dấu thập phân thống nhất | — | — |
| 6.3.3 | — | Chỉ đặt j: true không bảo đảm không bị hoàn tác khi chuyển đổi dự phòng | Giai đoạn 9 | Tài liệu Write Concern | [44] |
| 6.4.2 | — | Cảnh báo về cách đọc 0,00% (giới hạn 20 lớp); rò rỉ qua log theo Gui và cộng sự | Như 6.1.3 | — | `extension/replica-qe/replica-qe.json`; [21] |
| Tiểu kết chương 6 | "Cái giá là" | Xóa không tức thời; "theo tài liệu [44]; chuyển đổi dự phòng chưa được thử"; "Đổi lại là" | Giai đoạn 7, 9 | — | — |

## I. Kết luận

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| RQ1 | "đóng" ×5 | "chặn"; thêm: không chứng minh C5 an toàn tuyệt đối hay đáp ứng đầy đủ CIA | Giai đoạn 9 | — | — |
| RQ1, đoạn C5 còn rủi ro | "14 kết quả thử, gồm 7 phép trên mỗi tài khoản" | "14 lượt thử (7 phép × 2 tài khoản)"; E20 chưa áp dụng; 5.5 là đề xuất | Rõ nghĩa; Giai đoạn 9 | — | E15, E20 |
| RQ2 | "ước lượng nào đứng vững"; "CSFLE đứng vững nhất"; "CSFLE không làm tăng RAM"; "228–524 µs" | "…vẫn giữ được khi ngẫu nhiên hóa thứ tự chạy"; "ổn định nhất qua hai thí nghiệm"; "Thí nghiệm không thấy CSFLE làm tăng RAM đỉnh"; "227–524 µs" | Văn phong; sửa số theo tệp (227,0 µs là giá trị nhỏ nhất) | — | `extension/e19/resources.json` |
| RQ3 | — | Số đo ở 10.000 hồ sơ, một máy; chi phí của R được dự đoán tăng theo kích thước collection, chưa kiểm | Giai đoạn 9: không khái quát | — | — |
| Đoạn mới về sáu đóng góp | — | (1)–(6), trong đó (6) nói rõ phần đã đo và phần chưa triển khai | Giai đoạn 9 | — | E8, E13, E20, E21-R, E21 |
| Khuyến nghị | — | Validator chưa áp dụng vào C5; bullet mới "Tách nhiệm vụ quản trị"; bốn CVE khác; xóa bản rõ ngoài DB | Giai đoạn 2, 4, 9 | — | [49], [73] |
| Hạn chế | Chỉ phân tích theo bốn loại tính hợp lệ | Thêm câu dẫn và 10 hạn chế chính; "Tính hợp lệ cấu trúc" ghi cách chấm cũ, E21-R, E21, RS02 và RS03 chưa chạy lại, E22 chỉ là bản quét | Giai đoạn 3 (mười hạn chế), Giai đoạn 6 | — | Mục 3.4.1, 6.3.2 |
| Hướng phát triển | — | Trỏ tới 5.5; libmongocrypt 1.20.5 cho toàn bộ môi trường (E22 mới chạy bản quét); sửa run-replica-qe.mjs cho RS02, RS03 rồi chạy lại | Nhất quán với văn bản | — | E22 |

## J. Phụ lục

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| B.1 | "…và bản v4 của báo cáo chưa có trên kho https://…/commit/c4f31cd" | "…có trong commit c4f31cd: https://…"; thêm: script đã sửa, E21, E22 và bản v5 chưa có trên kho [CẦN BỔ SUNG: mã commit]. Bản nộp ghi commit dce8408 (mục L) | Câu cũ sai (đã đẩy lên kho ở c4f31cd) | `git show --stat c4f31cd` | Kho GitHub của nhóm |
| B.1, ghi chú mới (bản v5) | — | Lệnh chạy E21-R, E21, E22; các lệnh không ghi đè kết quả cũ | Tái lập | Mã nguồn `run-e21.mjs` chỉ ghi vào `extension/e21/` | `benchmark/scripts/extra/` |
| B.2 | "bốn đợt…"; "để người đọc biết số nào…" | "năm đợt: …, 19/12/2026"; "để truy được nguồn gốc của từng số liệu" | Thêm đợt 19/12 | — | — |
| Bảng PL.1 | Đến E20 | Thêm E21-R, E21, E22 | Truy nguồn | Thời điểm lấy từ tệp kết quả | `extension/e21/`, `extension/e22/` |
| Quy tắc dưới PL.1 | "E9 đến E15, E19 và E20 chạy sau"; "E1-TK và E17 tính lại" | "E9 đến E15 và E19 đến E22 chạy sau"; "E1-TK, E17, E18 và E21-R tính lại" | Cập nhật | — | — |
| Bảng PL.2 | Đến E20 | Thêm E21-R, E21, E22 | Truy nguồn | — | Như trên |

## K. Tài liệu tham khảo

| Vị trí | Cũ | Mới | Lý do | Cơ sở kỹ thuật | Bằng chứng |
|---|---|---|---|---|---|
| [4] | "91/2025/QH15, 2025." | "…thông qua ngày 26/06/2025, hiệu lực từ 01/01/2026." | Đủ thông tin văn bản luật | Đã kiểm ngày thông qua và hiệu lực | — |
| [64], [65] cũ → [70], [71] | NVD và OpenCVE (nguồn thứ cấp) | Hồ sơ CVE Program (CNA: MongoDB) kèm đường dẫn NVD | Giai đoạn 4, 6: dẫn nguồn gốc | Hồ sơ CNA | cve.org |
| Ngày truy cập | 17/12/2026 | 19/12/2026 ở các mục kiểm lại trong đợt này: [44], [49], [54], [62], [68], [72], [78], [79] (số mới) | Đã mở lại các trang này | — | — |
| 11 tài liệu mới | — | [17] Almarwani, [21] Gui, [25] Shastri, [26] Mailewa, [39] Production Considerations, [69] $subtype, [73] libmongocrypt releases, [74] BSON Binary Encrypted, [75] RFC 2104, [76] RFC 5116, [77] keyExpirationMS | Dẫn nguồn cho nội dung mới | DOI và URL đã kiểm | — |
| Đánh số lại (IEEE) | 69 mục | 80 mục, theo thứ tự trích dẫn lần đầu. Ánh xạ cũ → mới: [1]–[16] giữ nguyên; [17]–[19] → [18]–[20]; [20]–[22] → [22]–[24]; [23]–[34] → [27]–[38]; [35]–[63] → [40]–[68]; [64]–[66] → [70]–[72]; [67]–[69] → [78]–[80] | IEEE yêu cầu đánh số theo thứ tự xuất hiện | Script kiểm: thứ tự xuất hiện 1..80, mỗi trích dẫn cũ trỏ đúng mục cũ, nhóm trích dẫn tăng dần | `<bản ra>.refmap.json` khi chạy `sua_v5.py` |

## L. Bản nộp (tối 19/12/2026)

Áp lên bản v5 do nhóm lưu lúc 19:59 (người sửa cuối: Dũng Nguyễn, Microsoft Word). Phân công do nhóm xác nhận ngày 19/12/2026.

| Vị trí | Cũ (bản 19:59) | Mới | Lý do | Bằng chứng |
|---|---|---|---|---|
| 11 sửa đổi còn treo của đợt v5 | [28] → [32] ở mục 2.1; ngày truy cập của [62]; gộp đoạn ở 4.3.3 (3 đoạn) và Tiểu kết Chương 4 (5 đoạn); tách đoạn "Hiệu ứng mức nền" ở 5.3.3 | Chấp nhận | Sửa của bản v5 mà nhóm chưa xử lý; văn bản sau khi chấp nhận không đổi | [32] là "BSON Types"; trang của [62] mở được ngày 19/12/2026 |
| Bảng phân công, Nguyễn Hoàng Dũng | "Viết Chương 3 và Chương 4." | "Viết Chương 1 đến Chương 4 và phần Kết luận. Tổng hợp và định dạng báo cáo." | Bảng chưa ghi ai làm Chương 1, 2, Kết luận và phần tổng hợp | Nhóm xác nhận |
| Bảng phân công, Phạm Quang Huy | "Viết Chương 5." | "Chạy đợt đo ngày 26/11/2026 trên máy i7-14700K (E2–E6). Viết Chương 5 và Chương 6." | Bảng chưa ghi ai chạy E2–E6 và viết Chương 6 | Nhóm xác nhận; Bảng PL.1 (E2–E6: 26/11, i7-14700K) |
| Phiếu chấm điểm, cột "Nội dung thực hiện" | Trống ở cả hai hàng | Tóm tắt phần việc của từng người, lấy từ Bảng phân công | Nhận xét của giảng viên về bản trước nêu cột này để trống | Bảng phân công nhiệm vụ |
| Phụ lục B.1 | "…và bản v4 của báo cáo. … Script đã sửa cách chấm, kết quả E21, E22 và bản v5 chưa có trên kho ." (câu cụt còn lại sau khi xóa ô trống) | "…và bản v4 của báo cáo có trong commit c4f31cd: …. … Script đã sửa cách chấm và kết quả E21, E22 có trong commit dce8408: …; bản v5 của báo cáo được đưa lên kho ở commit ngay sau đó." | Sửa câu cụt; ghi nguồn kiểm được trên kho | `git log origin/main` |
| Ngày truy cập 19/12/2026 | — | Giữ nguyên | Đã mở lại cả 20 đường dẫn ghi ngày này ([21], [39], [44], [49], [54], [60], [62], [68], [69], [70]–[74], [77]–[79]) ngày 19/12/2026: HTTP 200, tiêu đề trang khớp tài liệu; hai CVE kiểm thêm qua API của cve.org (PUBLISHED, CNA mongodb) và NVD | — |
| Toàn văn bản | Track Changes | Không còn sửa đổi treo, tắt theo dõi; mục lục, danh mục bảng và hình cập nhật lại | Bản nộp | `cong_cu/xuat_ban_nop.ps1` |

Không đổi: trang bìa ghi "Giảng viên giảng dạy: TS. Vũ Văn Định". Đề cương CNTT004 ghi PGS.TS. Nguyễn Hà Nam là giảng viên phụ trách chính và giảng viên tham gia giảng dạy "theo phân công của Khoa chuyên môn", nên hai thông tin không mâu thuẫn.

## Kiểm tra tự động khi tạo bản v5

- `validate.py --author Claude`: đạt; mọi khác biệt so với bản nền nằm trong Track Changes.
- Bản kê số liệu trước và sau (dạng đã chấp nhận): các số bị bớt chỉ gồm "2018–2025" ở câu khoảng trống và ở đoạn đầu 1.3.4 (đoạn do nhóm thay khi duyệt), "2025" ở [4], 10 ngày truy cập 17/12 (một số "17" mới xuất hiện ở danh sách byte của E22), "45.6" và "228". Ngoài hai chỗ sửa cho khớp tệp kết quả ("228" → "227" µs, "45.6" → "45,6"), không số liệu thực nghiệm nào bị đổi.
- Không còn các cụm "Cái giá về nghiệp vụ", "Đóng tấn công", "Ước lượng nào còn đứng được", "Số nào đến từ lượt nào", "Pha loãng tỷ lệ", "Chạy lại để xem", "đứng vững", "còn đứng được".
- Mục lục: 185 mục, khớp số trang. Ba mục đầu của mỗi danh mục bị script kiểm báo nhầm; đã kiểm tay: Lời mở đầu trang 1, Bảng 1.1 trang 4, Hình 2.1 trang 12. Bản giao 16:34 dài 151 trang PDF, trang in bằng trang PDF trừ 16.
- Bản nộp: `ban_nop_v5.py` kiểm văn bản không đổi khi chấp nhận 11 sửa đổi treo; `validate.py --author Claude` đạt cho các sửa của mục L; Word đếm 9 sửa đổi trước khi chấp nhận, 0 sau; theo dõi tắt. Ngoài mục lục, văn bản của bản nộp trùng bản có Track Changes sau khi chấp nhận. Không còn ô [CẦN …]. Bản nộp dài 150 trang PDF; trang in bằng trang PDF trừ 15; mục lục 185 mục, khớp số trang (kiểm như trên).
- SHA-256 (16 ký tự đầu): bản v5 của nhóm `1F3306292FE1A814` (không bị sửa), bản nộp `.docx` `9CA6D57D5F6FE54D`, `.pdf` `75EFFC54CCC81036`.

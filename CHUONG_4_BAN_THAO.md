# CHƯƠNG 4. ĐÁNH GIÁ C0–C4: KIỂM THỬ, BENCHMARK GỐC VÀ GIỚI HẠN CỦA PHÂN QUYỀN THEO COLLECTION

Chương này trả lời RQ1 và RQ2 cho năm cấu hình C0–C4. Câu hỏi của chương có hai vế: C0–C4 chặn được gì và tốn bao nhiêu, và một kiểm thử đạt (PASS) thực sự chứng minh được điều gì. Bốn nguồn số liệu được dùng:

- Lượt kiểm thử SEC01–SEC15 trên C4 ngày 22/08/2026 [E1-SEC].
- Benchmark gốc gồm 800 lượt chạy trên C0–C4 ngày 22/08/2026, đo trên máy AMD Ryzen 5 5500U [E1].
- Phân tích thống kê lại trên chính 800 lượt đó, không đo thêm [E1-TK].
- Ma trận tấn công A1–A9 chạy ngày 26/11/2026 trên máy Intel Core i7-14700K theo nhóm thực hiện [E3].

Ma trận tấn công không cùng đợt và không cùng máy với benchmark gốc. Vì vậy chương này không ghép số hiệu năng của mục 4.2–4.3 với kết quả chặn tấn công của mục 4.4 thành một chỉ số chung. Định nghĩa các kịch bản SEC, A và W, tiêu chí đạt và bảng nguồn gốc thực nghiệm nằm ở mục 3.4.

## 4.1. Kết quả SEC01–SEC15

Bảng 4.1 trình bày kết quả 15 ca kiểm thử bảo mật trên C4 của lượt 22/08/2026 [E1-SEC]. Nguồn là bảng tổng hợp của chính lượt đó trong `MongoDB/docs/CHAPTER_5_RESULTS.md`, mục 5.7. Hai cột kỳ vọng và kết quả được dịch từ đầu ra tiếng Anh của script.

*Bảng 4.1. Kết quả 15 ca kiểm thử bảo mật trên C4 (lượt 22/08/2026)*

| ID | Kỳ vọng | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| SEC01 | Đọc dữ liệu không xác thực bị từ chối | Bị từ chối | PASS |
| SEC02 | Sai tên hoặc mật khẩu bị từ chối | Bị từ chối | PASS |
| SEC03 | Tài khoản ứng dụng hợp lệ xác thực được | Xác thực được; đếm được 10.000 nhân viên | PASS |
| SEC04 | hr_staff đọc được `employees` | Được phép | PASS |
| SEC05 | hr_staff không đọc được `salaries` | Bị từ chối | PASS |
| SEC06 | auditor không thêm được vào `employees` | Bị từ chối | PASS |
| SEC07 | auditor không sửa được `employees` | Bị từ chối | PASS |
| SEC08 | auditor không xóa được trong `employees` | Bị từ chối | PASS |
| SEC09 | application_user không xóa được database `secure_hr_db` | Bị từ chối | PASS |
| SEC10 | Kết nối không mã hóa bị `requireTLS` từ chối | Bị từ chối | PASS |
| SEC11 | Kết nối TLS có CA tin cậy và kiểm tên máy chủ thành công | Xác minh TLS và đọc thành công | PASS |
| SEC12 | Đọc trực tiếp từ MongoDB chỉ thấy BSON Binary subtype 6 ở các trường nhạy cảm | Cả ba trường là ciphertext (BSON Binary subtype 6) | PASS |
| SEC13 | Ứng dụng có khóa giải mã được các trường nhạy cảm | Giải mã thành công | PASS |
| SEC14 | Cổng trên host chỉ bind loopback và mạng Docker là internal | Cổng: 127.0.0.1:27017; internal = true | PASS |
| SEC15 | Log bảo mật của ứng dụng đủ trường bắt buộc, không có bí mật hoặc định danh dạng rõ | Tìm thấy sự kiện có cấu trúc, đã che dữ liệu | PASS |

C4 đạt 15/15 PASS [E1-SEC]. Các ca được xếp thành năm nhóm:

- **SEC01–SEC09:** server thực thi xác thực và các custom role theo nguyên tắc quyền tối thiểu. Thao tác được cấp quyền vẫn thành công. Đọc `salaries` bằng hr_staff, ghi và xóa bằng auditor, xóa database bằng tài khoản ứng dụng đều bị từ chối.
- **SEC10–SEC11:** C4 từ chối kết nối không mã hóa. Kết nối có CA tin cậy và kiểm tên máy chủ thì thành công.
- **SEC12–SEC13:** ba trường `citizenId`, `salary`, `bankAccount` được lưu dưới dạng BSON Binary subtype 6. Ứng dụng có khóa hợp lệ giải mã được.
- **SEC14:** cổng của host chỉ bind loopback, và mạng Docker `secure-lab` là mạng internal. Container còn nối vào một mạng bridge thông thường để client trên host truy cập được (mục 3.3.2), nên ca này không chứng minh container bị cô lập hoàn toàn về mạng.
- **SEC15:** log bảo mật của ứng dụng có cấu trúc và không ghi dữ liệu nhạy cảm dạng rõ. Log hệ thống của MongoDB và log bảo mật của ứng dụng trong lab không phải là tính năng native auditing (chỉ có ở bản Enterprise).

Tệp `MongoDB/benchmark/summary/security-test-results.json` hiện có trong thư mục là một lượt khác, sinh lại lúc 07:48:22Z ngày 17/12/2026, cũng đạt 15/15 [E1-SEC']. Bảng 4.1 dẫn lượt 22/08 vì đây là lượt đi cùng benchmark gốc.

Mỗi ca SEC chỉ kiểm đúng một điều kiện, nên 15/15 PASS cho thấy các chính sách đã cấu hình được server và ứng dụng thực thi. Kết quả này chưa cho biết mỗi lớp đóng được mối đe dọa nào, và cũng chưa cho biết dữ liệu nhạy cảm có thực sự được bảo vệ ở mọi đường đọc. Ví dụ, SEC05 kiểm việc hr_staff không đọc được collection `salaries`. Đây là phép kiểm theo collection. Mục 4.4 cho thấy giới hạn của phép kiểm này khi lương được nhúng trong `employees`.

## 4.2. Benchmark gốc: 800 lượt chạy

Mỗi tổ hợp cấu hình × workload × mức đồng thời được chạy 10 lần lặp. Quy trình đo, warm-up, cách tính chỉ số nằm ở mục 3.4.4. Các điểm cần nhớ khi đọc bảng:

- Thứ tự cấu hình cố định C0 → C1 → C2 → C3 → C4.
- Toàn bộ benchmark gồm 800 lượt chạy và 751.000 quan sát độ trễ, không có lỗi thao tác [E1].
- Throughput của một tổ hợp là tổng số thao tác chia tổng thời gian đo của 10 lần lặp. p50, p95 và p99 tính trực tiếp từ dữ liệu độ trễ thô.

Các bảng dưới đây lấy từ `MongoDB/benchmark/summary/benchmark-summary.csv` [E1]. Bảng 4.2, 4.3 và 4.4 gồm các workload đơn luồng. Hình 4.1, 4.2 và 4.3 biểu diễn độ trễ trung bình, throughput và p95 của cả năm cấu hình.

*Bảng 4.2. Độ trễ trung bình (ms) của các workload đơn luồng*

| Workload | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| Insert | 2,330 | 2,328 | 2,428 | 2,479 | 2,750 |
| Read theo _id | 2,329 | 2,323 | 2,386 | 2,458 | 2,570 |
| Read theo index | 2,303 | 2,322 | 2,478 | 2,536 | 2,493 |
| Update thường | 2,354 | 2,385 | 2,436 | 2,512 | 2,705 |
| Update trường nhạy cảm | 2,365 | 2,371 | 2,410 | 2,532 | 2,705 |
| Delete | 2,295 | 2,314 | 2,326 | 2,512 | 2,478 |
| Aggregation | 10,743 | 10,225 | 10,785 | 10,036 | 12,646 |
| Sensitive roundtrip | 4,604 | 4,568 | 4,790 | 4,911 | 5,357 |

*Bảng 4.3. Throughput (ops/s) của các workload đơn luồng*

| Workload | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|
| Insert | 429,20 | 429,51 | 411,85 | 403,34 | 363,50 |
| Read theo _id | 429,21 | 430,46 | 419,01 | 406,69 | 388,95 |
| Read theo index | 434,17 | 430,52 | 403,53 | 394,28 | 400,99 |
| Update thường | 424,79 | 419,21 | 410,52 | 397,94 | 369,55 |
| Update trường nhạy cảm | 422,81 | 421,72 | 414,94 | 394,84 | 369,53 |
| Delete | 435,62 | 432,02 | 429,85 | 398,02 | 403,44 |
| Aggregation | 93,08 | 97,78 | 92,71 | 99,63 | 79,07 |
| Sensitive roundtrip | 217,18 | 218,91 | 208,78 | 203,60 | 186,64 |

*Bảng 4.4. Độ trễ đuôi p95/p99 (ms) của C0 và C4*

| Workload | p95 C0 | p95 C4 | p99 C0 | p99 C4 |
|---|---|---|---|---|
| Insert | 3,084 | 3,566 | 4,609 | 5,418 |
| Read theo _id | 3,113 | 3,540 | 4,904 | 5,972 |
| Read theo index | 2,926 | 3,198 | 3,636 | 4,929 |
| Update thường | 3,026 | 3,522 | 4,288 | 6,006 |
| Update trường nhạy cảm | 3,080 | 3,525 | 4,884 | 5,272 |
| Delete | 2,967 | 3,221 | 3,882 | 4,433 |
| Aggregation | 14,940 | 18,795 | 18,811 | 26,884 |
| Sensitive roundtrip | 5,734 | 7,076 | 8,592 | 10,103 |

[Hình 4.1. Độ trễ trung bình theo cấu hình bảo mật — dùng lại Hình 5.1 của v3.0]

[Hình 4.2. Throughput theo cấu hình bảo mật — dùng lại Hình 5.2 của v3.0]

[Hình 4.3. Độ trễ p95 theo cấu hình bảo mật — dùng lại Hình 5.3 của v3.0]

Ở các workload đơn luồng có một thao tác mỗi lần gọi, độ trễ trung bình nằm trong khoảng 2,295–2,750 ms. Aggregation nằm trong khoảng 10,036–12,646 ms, roundtrip trường nhạy cảm trong khoảng 4,568–5,357 ms. C4 có độ trễ cao nhất ở sáu trên tám workload. Hai ngoại lệ là Read theo index và Delete, nơi C3 chậm hơn C4. Ở Bảng 4.5 còn một ngoại lệ thứ ba: W8 với 1 client, C4 có throughput cao hơn C3. Cả ba trường hợp được kiểm lại ở mục 4.2.1. Độ trễ đuôi tăng theo cùng hướng: p99 của Aggregation tăng từ 18,811 ms ở C0 lên 26,884 ms ở C4.

*Bảng 4.5. Throughput (ops/s) theo mức đồng thời*

| Workload | Client | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|---|
| W8 – Concurrent Read | 1 | 426,01 | 419,68 | 387,57 | 392,24 | 401,84 |
| W8 – Concurrent Read | 5 | 1.515,90 | 1.517,97 | 1.430,13 | 1.434,79 | 1.281,73 |
| W8 – Concurrent Read | 10 | 1.542,75 | 1.616,89 | 1.488,48 | 1.486,66 | 1.356,54 |
| W8 – Concurrent Read | 20 | 1.729,30 | 1.733,86 | 1.526,79 | 1.448,63 | 1.433,13 |
| W9 – Concurrent Write | 1 | 422,96 | 427,63 | 413,02 | 398,62 | 393,21 |
| W9 – Concurrent Write | 5 | 1.649,78 | 1.639,70 | 1.579,26 | 1.458,39 | 1.357,45 |
| W9 – Concurrent Write | 10 | 1.721,81 | 1.767,37 | 1.716,30 | 1.424,62 | 1.409,49 |
| W9 – Concurrent Write | 20 | 1.745,10 | 1.810,40 | 1.777,19 | 1.472,19 | 1.423,11 |

[Hình 4.4. Throughput đọc đồng thời (W8) theo số client — dùng lại Hình 5.4 của v3.0]

Với W8 và W9, throughput tăng rõ khi số client tăng từ 1 lên 5, rồi tăng ít hơn ở 10 và 20 client (Bảng 4.5; Hình 4.4 vẽ riêng W8). Thí nghiệm không đo riêng nguyên nhân của mức tăng chậm lại; giới hạn 2 CPU của container MongoDB là một khả năng. Ở 20 client, C3 và C4 có throughput thấp hơn C0 và C1 ở cả W8 và W9. Kết luận này chỉ áp dụng cho một `mongod` standalone và bốn mức 1, 5, 10, 20 client của thí nghiệm.

Số liệu CPU và RAM từ Docker stats chỉ được dùng làm chỉ báo phụ, không dùng để kết luận. Có 350/800 lượt chạy không có mẫu Docker stats nào hoàn tất trong cửa sổ đo: toàn bộ W7 và W8, W9 với 5, 10, 20 client (mục 3.4.4) [E1].

### 4.2.1. Các trường hợp C4 nhanh hơn C3

Benchmark gốc có ba trường hợp C4 đo được nhanh hơn C3: W3, W6 và W8 với 1 client. Cả ba workload này không mã hóa trường nào trong cửa sổ đo. Nhóm đã chạy kiểm tra riêng với thứ tự đảo C4 → C3 để xem kết quả có phụ thuộc thứ tự chạy không. Kết quả kiểm tra ở Bảng 4.6, lấy từ `MongoDB/benchmark/evidence/validation/c4-vs-c3-negative-overhead-validation.json`. Lượt kiểm tra này chạy ngày 22/08/2026 lúc 11:08 UTC; tệp không ghi tên máy [E1-VAL].

*Bảng 4.6. Kiểm tra các trường hợp C4 nhanh hơn C3 (thứ tự đảo, CI 95% theo phân phối t)*

| Workload | C3 avg (ms) | C4 avg (ms) | C4/C3 (%) | CI95 C3 (ms) | CI95 C4 (ms) | CI chồng lấn |
|---|---|---|---|---|---|---|
| W3 | 2,488 | 2,497 | 0,35 | ±0,104 | ±0,060 | Có |
| W6 | 2,353 | 2,455 | 4,36 | ±0,065 | ±0,097 | Có |
| W8 | 2,469 | 2,424 | −1,84 | ±0,064 | ±0,073 | Có |

*Ghi chú Bảng 4.6.* Độ trễ trung bình và CI95 (ms) được tính lại từ 10 giá trị độ trễ trung bình theo lần lặp của mỗi cấu hình, với phân phối Student t, df = 9. Tệp JSON nguồn lưu nửa độ rộng tính với hệ số 1,96, nên nhỏ hơn số trong bảng (ví dụ ±0,090 so với ±0,104 ở W3, C3) [E1-VAL].

Khi đảo thứ tự, W3 và W6 chuyển sang chênh lệch dương, còn W8 vẫn âm nhẹ. Ở cả ba trường hợp, khoảng tin cậy 95% của C3 và C4 chồng lấn nhau. Vì vậy dữ liệu không đủ để kết luận CSFLE làm tăng hiệu năng. Các giá trị âm được giữ nguyên trong bảng như biểu hiện của nhiễu đo. Lượt kiểm tra này là một lượt chạy khác, nên ngoài thứ tự còn khác cả điều kiện chạy. Kết quả chỉ cho thấy dấu của các chênh lệch nhỏ nhạy với điều kiện chạy, trong đó thứ tự là một khả năng; vấn đề được xét tiếp ở mục 4.3 và Chương 5. Chồng lấn khoảng tin cậy ở đây không phải phép kiểm hiệu giữa hai cấu hình.

## 4.3. Kiểm định thống kê và hiệu chỉnh Holm

### 4.3.1. Chi phí theo lớp: số mô tả

Bảng 4.7 tóm tắt chi phí tăng thêm của từng lớp bảo mật.

*Bảng 4.7. Chi phí tăng thêm của từng lớp bảo mật (số mô tả)*

| So sánh | Lớp hoặc workload | Độ trễ thay đổi (%) | Throughput loss (%) |
|---|---|---|---|
| C1/C0 | Authentication / access control | −0,20 | −0,20 |
| C2/C1 | Least-privilege RBAC | 4,03 | 3,90 |
| C3/C2 | TLS | 3,08 | 3,00 |
| C4/C3 | Explicit CSFLE | 5,71 | 5,39 |
| C4/C3 – W5 | Encrypt khi update salary | 6,86 | 6,41 |
| C4/C3 – W10 | Encrypt + insert + fetch + decrypt | 9,09 | 8,33 |

*Ghi chú Bảng 4.7.* Bốn hàng đầu là trung vị qua 16 tổ hợp workload × mức đồng thời. Hai hàng W5, W10 là giá trị của riêng workload đó ở 1 client. Trong mỗi tổ hợp, throughput của một cấu hình là tỷ số Σ thao tác / Σ thời gian của 10 lần lặp. "Throughput loss" là phần trăm giảm so với cấu hình liền trước; giá trị dương nghĩa là chậm hơn. Đây là số mô tả, chưa qua kiểm định [E1].

Theo Bảng 4.7, Authentication thay đổi rất nhỏ (−0,20%), nằm trong mức nhiễu do cache, JIT, lập lịch và trạng thái hệ thống. Giá trị âm không có nghĩa là xác thực làm hệ thống nhanh hơn. Đóng góp chính của C1 là chặn truy cập không xác thực, không phải thay đổi hiệu năng.

Ba lớp RBAC, TLS và CSFLE có trung vị độ trễ tăng 4,03%, 3,08% và 5,71%. Với TLS, mức tăng đo trên loopback của Docker gồm chi phí xử lý bản ghi TLS và trạng thái connection pool của Node.js driver. Số này không đại diện cho mạng nhiều máy.

W5 và W10 là hai trong ba workload có mã hóa trong cửa sổ đo, và cho chi phí CSFLE rõ hơn trung vị chung của lớp (Hình 4.5):
- W5 tăng độ trễ 6,86% và giảm throughput 6,41%.
- W10 tăng độ trễ 9,09% và giảm throughput 8,33%.

[Hình 4.5. Chi phí của CSFLE trên W5 và W10 — dùng lại Hình 5.5 của v3.0]

### 4.3.2. Kiểm định suy luận

Số mô tả chưa trả lời được câu hỏi chênh lệch có vượt nhiễu đo hay không. Phân tích suy luận được thực hiện lại trên chính 800 lượt chạy, không đo thêm [E1-TK], theo các bước sau:

- **Đơn vị phân tích:** độ trễ trung bình của từng lần lặp (n = 10 cho mỗi cấu hình và tổ hợp). Các thao tác trong cùng một lần lặp không độc lập với nhau nên không được dùng làm đơn vị.
- **So sánh:** mỗi bước thêm lớp (C1/C0, C2/C1, C3/C2, C4/C3) được so trên 16 tổ hợp, tổng cộng 64 phép kiểm định.
- **Kiểm định:** kiểm định chính là Welch t-test hai phía [27]. Mann–Whitney U chính xác dùng để kiểm độ vững; Hedges' g đo cỡ hiệu ứng. Giá trị p được hiệu chỉnh Holm–Bonferroni trên toàn bộ họ 64 phép [28].
- **Cấp lớp:** trung vị của 16 thay đổi được ước lượng khoảng tin cậy bằng bootstrap 10.000 lần, kèm kiểm định dấu và Wilcoxon signed-rank.

Cách làm này theo khuyến nghị đánh giá hiệu năng có kiểm định thống kê của Georges và cộng sự [24]. Bảng 4.7 và Bảng 4.8 ước lượng cùng loại thay đổi độ trễ. Hai bảng lấy từ hai tệp tổng hợp khác nhau, với cách gộp và làm tròn nguồn khác nhau một chút, nên lệch ở chữ số thứ ba: RBAC là 4,03435% ở Bảng 4.7 và 4,035% ở Bảng 4.8, làm tròn thành 4,03% và 4,04%.

*Bảng 4.8. Kết quả kiểm định độ trễ theo lớp bảo mật (dữ liệu gốc, thứ tự cố định)*

| Lớp | Δ độ trễ trung vị | CI95 bootstrap (%) | Tổ hợp tăng | Sign test p | Wilcoxon p | Có ý nghĩa (Holm) | g trung vị | MDE trung vị |
|---|---|---|---|---|---|---|---|---|
| C1/C0 Authentication | −0,20% | [−1,4; 0,6] | 6/16 | 0,4545 | 0,348 | 0/16 | −0,03 | 6,4% |
| C2/C1 Least-privilege RBAC | +4,04% | [2,73; 6,15] | 16/16 | 3,05·10⁻⁵ | 3,05·10⁻⁵ | 0/16 | 0,37 | 16,4% |
| C3/C2 TLS | +3,08% | [2,1; 5,8] | 12/16 | 0,0768 | 0,008 | 0/16 | 0,41 | 16,5% |
| C4/C3 Explicit CSFLE | +5,71% | [1,2; 9,09] | 13/16 | 0,0213 | 0,003 | 3/16 | 0,54 | 11,8% |

*Ghi chú Bảng 4.8.* Nguồn: `MongoDB/benchmark/summary/statistical-layer-summary.csv` [E1-TK]. "g" là Hedges' g. MDE là hiệu ứng nhỏ nhất phát hiện được với công suất 80% ở α = 0,05 chưa hiệu chỉnh, tính theo phương sai quan sát.

Bảng 4.9 xét cùng các lớp theo throughput.

*Bảng 4.9. Throughput change theo lớp bảo mật (dữ liệu gốc)*

| Lớp | Throughput change trung vị (%) | CI95 bootstrap (%) | Throughput loss ở Bảng 4.7 (%) |
|---|---|---|---|
| C1/C0 Authentication | +0,315 | [−0,34; 1,34] | −0,20 |
| C2/C1 Least-privilege RBAC | −3,327 | [−4,30; −2,50] | 3,90 |
| C3/C2 TLS | −3,920 | [−5,68; −2,81] | 3,00 |
| C4/C3 Explicit CSFLE | −4,928 | [−7,41; −1,40] | 5,39 |

*Ghi chú Bảng 4.9.* Nguồn: `statistical-layer-summary.csv`, cột `medianThroughputChangePercent` và `medianThroughputChangeBootstrapCi95` [E1-TK]; cột cuối lấy từ Bảng 4.7 để đối chiếu, không phải cùng đại lượng. Tệp nguồn ghi bỏ số 0 ở cuối (−3,92; [−4,3; −2,5]; [−7,41; −1,4]); bảng thêm số 0 cho đều chữ số thập phân.

"Throughput change" được tính theo ba bước:
- Mỗi lần lặp có throughput riêng của nó.
- Trong mỗi tổ hợp, lấy trung bình cộng throughput của 10 lần lặp, rồi tính phần trăm thay đổi giữa hai cấu hình.
- Lấy trung vị của 16 thay đổi đó.

Giá trị âm nghĩa là chậm hơn, tức quy ước dấu ngược với "throughput loss" của Bảng 4.7. Hai đại lượng đều là trung vị qua 16 tổ hợp. Chúng chỉ khác nhau ở cách gộp 10 lần lặp trong mỗi tổ hợp: "loss" dùng tỷ số Σ thao tác / Σ thời gian, "change" dùng trung bình cộng throughput của từng lần lặp.

Hai đại lượng xếp RBAC và TLS theo thứ tự ngược nhau:
- Theo "throughput loss", RBAC (3,90%) lớn hơn TLS (3,00%).
- Theo độ lớn của "throughput change", TLS (3,920%) lớn hơn RBAC (3,327%).

Khoảng tin cậy của "throughput change" ở hai lớp chồng lấn nhau: [−4,30; −2,50]% và [−5,68; −2,81]%. Chồng lấn khoảng tin cậy không phải là phép kiểm hiệu giữa hai lớp. Tuy vậy, dữ liệu không đủ để xếp hạng RBAC và TLS theo throughput, nên báo cáo không xếp hạng hai lớp này.

Trong 64 phép so sánh, ba khác biệt còn có ý nghĩa sau hiệu chỉnh (Bảng 4.10). Hình 4.6 cho thấy khoảng tin cậy của cả 64 phép.

*Bảng 4.10. Các khác biệt còn có ý nghĩa sau hiệu chỉnh Holm*

| So sánh | Workload | Δ độ trễ | CI95 của Δ | Welch p | Holm p | Mann–Whitney p | Hedges g |
|---|---|---|---|---|---|---|---|
| C4/C3 | W1 c = 1 | +10,96% | [6,85; 15,08] | 2,65·10⁻⁵ | 0,002 | 2,17·10⁻⁵ | 2,40 |
| C4/C3 | W5 c = 1 | +6,86% | [3,42; 10,31] | 5,70·10⁻⁴ | 0,035 | 0,001 | 1,79 |
| C4/C3 | W10 c = 1 | +9,09% | [6,11; 12,07] | 8,02·10⁻⁶ | 5,13·10⁻⁴ | 7,58·10⁻⁵ | 2,77 |

*Ghi chú Bảng 4.10.* Nguồn: `MongoDB/benchmark/summary/statistical-tests.json`, khóa `tests[]` [E1-TK]. Holm p lưu trong tệp: 0,001667; 0,03532; 0,000513. Mann–Whitney U là phép kiểm chính xác.

[Hình 4.6. Thay đổi độ trễ và CI 95% Welch của 64 phép so sánh trên dữ liệu gốc — dùng lại Hình 6.1 của v3.0]

### 4.3.3. Diễn giải

Kết quả kiểm định có ba điểm chính.

**Thứ nhất, chỉ 3/64 khác biệt còn có ý nghĩa sau hiệu chỉnh Holm.** Cả ba đều là C4/C3 ở W1, W5 và W10, đúng các workload mã hóa hoặc giải mã phía client trong cửa sổ đo (Bảng 4.10) [E1-TK]. Đây là bằng chứng mạnh nhất của benchmark gốc: với n = 10, chỉ khác biệt độ trễ giữa C4 và C3 ở các workload có mã hóa là tách được khỏi nhiễu ở cấp từng workload. Thứ tự chạy cố định chưa cho phép tách riêng phần trôi theo thời gian khỏi chi phí mật mã; Chương 5 kiểm lại điểm này bằng RCBD.

**Thứ hai, W7 (aggregation) tăng 26,0% ở C4/C3 nhưng không còn ý nghĩa sau Holm** (Welch p = 0,005, g = 1,48). W7 không mã hóa gì. Một cách giải thích hợp lý là document ở C4 lớn hơn: kích thước tăng từ 295 lên 539 byte (+82,7%), đo ở mục 6.1. Pipeline vì thế phải quét nhiều byte hơn. Đây là giả thuyết về cơ chế, chưa được kiểm riêng.

**Thứ ba, chi phí RBAC có cùng hướng ở 16/16 tổ hợp (Wilcoxon p = 3,05·10⁻⁵), nhưng không tổ hợp nào có ý nghĩa riêng.**
- Công suất kiểm định hạn chế là một cách giải thích. Với 10 lần lặp, hiệu ứng nhỏ nhất phát hiện được (MDE) của RBAC là 16,39% ở α = 0,05 chưa hiệu chỉnh, lớn hơn nhiều so với mức chênh quan sát khoảng 4%.
- Muốn phát hiện g ≈ 0,37 với công suất 80% cần khoảng 113 lần lặp mỗi nhóm. Đây là ước lượng ở α chưa hiệu chỉnh, chưa bảo đảm đủ công suất sau hiệu chỉnh Holm.
- TLS cũng tương tự. Kết quả còn phụ thuộc phép kiểm: kiểm định dấu cho p = 0,0768, Wilcoxon cho p = 0,008.

Vì vậy các con số "RBAC +4,03%, TLS +3,08%" của Bảng 4.7 nên được hiểu là xu hướng nhỏ, nhất quán về hướng, chưa phải chi phí đã được chứng minh cho từng workload.

Thứ tự cấu hình cố định C0 → C4 còn để lại một nguồn sai lệch nữa. Xu hướng tăng dần có thể chứa phần trôi theo thời gian chạy, như mục 4.2.1 đã gợi ý. Thiết kế này không tách được phần đó. Chương 5 tái lập phép đo bằng thiết kế khối ngẫu nhiên đầy đủ (RCBD), với thứ tự cấu hình ngẫu nhiên trong từng khối. Mục 5.4 so ước lượng RBAC của hai thí nghiệm.

Đối chiếu với giả thuyết H2: dữ liệu gốc ủng hộ vế "chi phí có xu hướng tăng theo số lớp", vì ba lớp RBAC, TLS, CSFLE đều tăng độ trễ theo cùng hướng. Ở cấp từng workload, chỉ chênh lệch C4/C3 có ý nghĩa sau Holm, ở W1, W5 và W10. Thứ tự chạy cố định nên chênh lệch này chưa tách được chi phí mật mã khỏi trôi theo thời gian. Vế "chi phí vẫn còn khi đã kiểm soát thứ tự chạy" chưa được kiểm ở chương này mà được kiểm ở Chương 5.

## 4.4. Ma trận tấn công trên C0–C4 và giới hạn của phân quyền theo collection

### 4.4.1. Nguồn gốc và cách đọc ma trận

SEC01–SEC15 cho biết chính sách của C4 hoạt động, nhưng không cho biết lớp nào đóng mối đe dọa nào. Ma trận tấn công trả lời câu hỏi đó bằng cách chạy cùng 9 tấn công A1–A9 trên từng cấu hình [E3]:

- Mỗi cấu hình được dựng mới và seed lại cùng dataset (checksum logic trùng với benchmark gốc).
- Phương pháp và tiêu chí "thành công" của từng tấn công nằm ở Bảng 3.6 (mục 3.4.2).
- Một tấn công được ghi là thành công khi đạt mục tiêu theo tiêu chí đó. Nếu không đạt, nó được ghi là bị chặn. Tên control do script gán sẵn cho từng tấn công; nhóm đã đối chiếu tên này với thông báo lỗi và bằng chứng lưu trong tệp kết quả, và chúng phù hợp. Riêng tên cơ chế SCRAM-SHA-256 ở A1 lấy từ cấu hình server, vì thông báo lỗi chỉ ghi "requires authentication".

Ma trận chạy ngày 26/11/2026 (20:38 UTC), trên máy Intel Core i7-14700K theo nhóm thực hiện. Tệp kết quả không ghi tên máy [E3]. Ma trận đủ sáu cấu hình C0–C5 nằm ở mục 5.4; mục này chỉ trình bày năm cột C0–C4 (Bảng 4.11).

*Bảng 4.11. Control chặn từng tấn công trên C0–C4 ("—" = tấn công thành công)*

| Mã | Tấn công | C0 | C1 | C2 | C3 | C4 |
|---|---|---|---|---|---|---|
| A1 | Đọc dữ liệu không xác thực | — | Authentication (SCRAM-SHA-256) | Authentication (SCRAM-SHA-256) | Authentication (SCRAM-SHA-256) | Authentication (SCRAM-SHA-256) |
| A2 | Lạm quyền tài khoản ứng dụng (đọc `salaries`, drop collection) | — | — | Least-privilege custom role | Least-privilege custom role | Least-privilege custom role |
| A3 | Nhân viên quyền thấp đọc `citizenId`, `salary`, `bankAccount` | — | — | — | — | CSFLE + RBAC trên key vault |
| A4 | Nghe lén đường truyền (passive on-path) | — | — | — | TLS (requireTLS) | TLS (requireTLS) |
| A5 | DBA/root hoặc server bị chiếm đọc trường nhạy cảm | — | — | — | — | Explicit CSFLE |
| A6 | Đánh cắp file dữ liệu/backup rồi mở bằng `mongod --noauth` | — | — | — | — | Explicit CSFLE |
| A7 | Server-side JavaScript injection (`$where`) | — | — | — | — | — |
| A8 | NoSQL operator injection (`{"$ne": null}`), gọi trực tiếp handler/guard | — | — | — | — | — |
| A9 | Ghi trường nhạy cảm dạng rõ (client bỏ qua mã hóa) | — | — | — | — | — |
| | **Số tấn công bị chặn** | **0/9** | **1/9** | **2/9** | **3/9** | **6/9** |

*Ghi chú Bảng 4.11.* Nguồn: `MongoDB/benchmark/extension/attack-matrix/attack-matrix.json`, cột C0–C4 [E3]. A8 gọi trực tiếp hàm tra cứu trong lab, không đi qua HTTP API; ở C0–C4, đó là hàm cố ý để dễ tổn thương. A9 chỉ có ý nghĩa bảo mật từ C4, vì C0–C3 không yêu cầu mã hóa. Sáu tấn công bị chặn ở C4 đều do cấu hình MongoDB và CSFLE chặn.

Số tấn công bị chặn tăng đơn điệu 0 → 1 → 2 → 3 → 6 (trên 9) từ C0 đến C4. Mỗi bước khớp với đúng một nhóm control:
- Authentication đóng A1.
- RBAC theo nguyên tắc quyền tối thiểu đóng A2.
- TLS đóng A4.
- CSFLE đóng đồng thời A3, A5 và A6.

Ma trận chỉ kiểm chứng ánh xạ giữa mối đe dọa và control trong các kịch bản đã chọn, không chứng minh cấu hình nào là an toàn tuyệt đối.

### 4.4.2. Nghe lén (A4) và đánh cắp đĩa (A6)

**Nghe lén (A4).** Ở C0–C2, proxy chụp được 1.948–2.704 byte và thấy nguyên văn `citizenId`, `bankAccount`, `fullName`. Ở C3, 13.272 byte chụp được bắt đầu bằng bản ghi TLS handshake và không chứa chuỗi nào trong số đó [E3]. SCRAM-SHA-256 không gửi mật khẩu qua mạng, nhưng nếu không có TLS thì kết quả truy vấn vẫn đi dạng rõ.

**Đánh cắp đĩa (A6).** Chạy `mongod --noauth` trên bản sao volume của C3 đọc được `citizenId = "SYN-CID-00000001"` và `salary` kiểu number, dù C3 đã bật xác thực, RBAC và TLS [E3]. Xác thực chỉ bảo vệ đường truy cập đi qua `mongod`, không bảo vệ file dữ liệu. Ở C4, cả ba trường trong bản sao đều là Binary subtype 6.

MongoDB Community 8.0.13 dùng trong lab không có encryption at rest của WiredTiger. Vì vậy, trong các lớp mà lab có, CSFLE là lớp duy nhất bảo vệ ba trường nhạy cảm trên đĩa và trong backup. Mã hóa đĩa ở tầng hệ điều hành là lựa chọn ngoài MongoDB, không được đo trong nghiên cứu này (mục 2.4).

### 4.4.3. Giới hạn của phân quyền theo collection (A3)

Ở C2 và C3, hr_staff đọc được `salary` dạng rõ, trong khi SEC05 (hr_staff không đọc được collection `salaries`) vẫn PASS [E1-SEC, E3]. Hai kết quả không mâu thuẫn, vì chúng kiểm hai việc khác nhau:

- **SEC05 kiểm theo collection.** Collection `salaries` chỉ chứa một document mốc dùng để kiểm quyền (`seed.mjs:93`), không chứa dữ liệu lương nghiệp vụ.
- **A3 kiểm theo trường.** Dữ liệu lương nằm trong trường `salary`, được nhúng trong `employees`.
- **RBAC của MongoDB cấp quyền ở mức collection hoặc view.** hr_staff có `find` trên `employees` để đọc hồ sơ (SEC04). Khi `salary` đang lưu dạng rõ như ở C2 và C3, quyền đó cũng là quyền đọc lương.

Đây là hệ quả trực tiếp của quyết định nhúng ba trường nhạy cảm vào `employees` (mục 1.1, mục 2.1).

Ở C4, hr_staff chỉ thấy ciphertext (BSON Binary subtype 6). Việc giải mã thất bại vì vai trò này không có quyền `find` trên key vault [E3]. Ma trận vì thế ghi control chặn A3 ở C4 là "CSFLE + RBAC trên key vault".

Bài học về phương pháp: một kiểm thử PASS chỉ chứng minh đúng điều nó kiểm. Mục tiêu bảo vệ dữ liệu phải được kiểm ở mức chính dữ liệu đó, ở đây là trường `salary`, không chỉ ở mức collection. Phát hiện A3 là điểm xuất phát của cấu hình C5 ở Chương 5. Thứ tự trình bày ở đây là thứ tự lập luận, không khẳng định trình tự thời gian giữa phát hiện A3 và thiết kế C5.

### 4.4.4. Các tấn công còn thành công trên C4

Ba tấn công A7, A8 và A9 vẫn thành công ở C4 [E3]. Cả ba đều dùng chính tài khoản ứng dụng hợp lệ, nên xác thực, RBAC, TLS và CSFLE đều không chặn được. Kết quả này ủng hộ vế thứ hai của H1. Mô hình C0–C4 kiểm soát ai được truy cập và dữ liệu đi qua đâu, nằm ở đâu, nhưng chưa kiểm soát nội dung yêu cầu và tính toàn vẹn của dữ liệu được ghi. Riêng A8 phản ánh mã ứng dụng chứ không phản ánh cấu hình MongoDB: hàm tra cứu dùng ở C0–C4 chép thẳng đầu vào vào bộ lọc. Chương 5 bổ sung các control cho ba tấn công này.

## 4.5. Tiểu kết chương

**Về RQ1, phần C0–C4:**
- C4 đạt 15/15 ca SEC.
- Trong ma trận, C4 chặn 6/9 tấn công, với mỗi lớp đóng đúng nhóm mối đe dọa tương ứng.
- Ba tấn công còn lại (A7–A9) đi qua tài khoản ứng dụng hợp lệ.
- Ma trận cũng làm lộ giới hạn của phân quyền theo collection: ở C2–C3, một kiểm thử theo collection PASS không ngăn được việc đọc trường lương nhúng trong document.
- Đối chiếu với H1: kết quả ủng hộ vế thứ nhất (xác thực, RBAC, TLS và CSFLE lần lượt đóng A1, A2, A4 và A3, A5, A6) và cho bằng chứng cho vế thứ hai (A7–A9 còn thành công trên C4). Phần "chỉ control bổ sung mới đóng được" được kiểm ở Chương 5.

**Về RQ2, phần dữ liệu gốc:**
- Authentication không tạo chi phí vượt nhiễu đo.
- RBAC, TLS và CSFLE có trung vị độ trễ tăng 4,04%, 3,08% và 5,71% (Bảng 4.8).
- Sau hiệu chỉnh Holm, chỉ 3/64 khác biệt còn có ý nghĩa, đều là C4/C3 ở các workload có mã hóa W1, W5 và W10.
- Thứ tự chạy cố định của benchmark gốc chưa cho phép tách chi phí nhỏ của RBAC và TLS khỏi phần trôi theo thời gian. Chương 5 xét lại câu hỏi này bằng RCBD và bổ sung control cho A7–A9.
- Đối chiếu với H2: dữ liệu gốc ủng hộ vế "độ trễ có xu hướng tăng theo số lớp". Phần tài nguyên của H2 chưa kết luận được, vì 350/800 lượt chạy không có mẫu Docker stats hoàn tất trong cửa sổ đo. Vế "chi phí vẫn còn khi đã kiểm soát thứ tự chạy" được kiểm ở Chương 5.

---

## Ghi chú cho nhóm (không đưa vào Word)

**Mã bằng chứng** theo ghi chú G của DE_CUONG_BAN_MOI.md:
- E1: 800 lượt, 22/08/2026, Ryzen 5 5500U.
- E1-SEC: SEC C4, 22/08.
- E1-SEC': SEC C4 sinh lại, 17/12.
- E1-TK: thống kê lại.
- E1-VAL: kiểm tra thứ tự đảo C4 → C3, 22/08/2026 11:08 UTC; tệp không ghi máy. Mới thêm vào ghi chú G.
- E3: ma trận tấn công, 26/11/2026.

**Hình:** chưa chèn. Dùng lại Hình 5.1–5.5 và 6.1 của v3.0. Không dùng Hình 6.4 của v3.0 (ma trận C0–C5) ở chương này.

**Bảng 3.6** ở mục 4.4.1 là bảng A1–A9 của mục 3.4.2 (số bảng đã chốt theo bản thảo Chương 3).

**Bản 2 (sửa theo DOI_CHIEU_CODEX_V5.md và DOI_CHIEU_ANTIGRAVITY_V5.md):**
- Bảng 4.7: RBAC mô tả là 4,03% (4,03435% trong `benchmark-summary.csv`), không phải 4,04%. 4,04% chỉ dùng cho Bảng 4.8 (4,035%). v3.0 ghi 4,04% ở cả hai chỗ.
- Bảng 4.8 cũ tách thành Bảng 4.8 (độ trễ) và Bảng 4.9 (throughput change). Bảng Holm thành 4.10, ma trận thành 4.11.
- Bảng 4.6 thêm ghi chú CI theo Student t (df = 9) và JSON lưu theo 1,96.
- 4.2.1, 4.3.3: hạ mức khẳng định về thứ tự chạy, công suất kiểm định, MDE 16,39%, 113 lần lặp.
- 4.2: thêm ngoại lệ W8 với 1 client; viết lại câu về bão hòa ở 10–20 client.
- 4.5: thêm đối chiếu H1, H2 và phần tài nguyên của H2.

**Bản 3 (sửa theo DOI_CHIEU_CODEX_V6.md):**
- 4.2: warm-up riêng của W7 (tối đa 3 aggregation, `run-benchmark.mjs`).
- Bảng 4.6: thêm đơn vị ms ở tiêu đề cột.
- Câu đối chiếu H2 ở mục 4.3: "chi phí mật mã của CSFLE vượt được nhiễu đo" đổi thành chênh lệch C4/C3 có ý nghĩa ở W1, W5, W10, kèm giới hạn về thứ tự chạy.
- Viết thống nhất p50, p95, p99 ở cả ba chương.

**Bản 4 (sửa khi viết Chương 3, sau khi đọc lại mã nguồn):**
- 4.1, SEC14: chỉ mạng `secure-lab` là internal; container còn nối vào mạng bridge `host-lab`.
- 4.4.1: tên control do script gán sẵn, không lấy từ thông báo lỗi. Câu cũ chép theo v3.0.
- Bảng 4.11 và 4.4.4: A8 ở C0–C4 dùng hàm cố ý dễ tổn thương; A9 chỉ có ý nghĩa từ C4.
- Không đổi số liệu nào.

**Bản 5 (sửa theo đối chiếu V7):**
- 4.2: bỏ phần quy trình đo lặp lại với mục 3.4.4; nêu rõ 350 lượt thiếu mẫu là trọn bảy tổ hợp.
- 4.4.1: ngoại lệ về tên cơ chế ở A1. Bảng 4.11: ghi chú sáu tấn công bị chặn ở C4 không phụ thuộc mã ứng dụng.
- Không đổi số liệu nào.

**Câu đã chốt theo ý kiến hai bên phản biện (nhóm có thể đổi):**
1. Giữ nhận xét về ngoại lệ C3 chậm hơn C4, thêm W8 với 1 client.
2. Đã tách cột throughput change thành Bảng 4.9.
3. Giữ việc chuyển câu "4,04% chủ yếu do thứ tự chạy" sang 5.4.1.
4. Chuyển Bảng 4.4 (p95/p99) sang phụ lục khi dàn Word; giữ Bảng 4.5 trong chương vì nối sang W8, W9 với 10 client của RCBD.

**Còn để lại cho bước dàn Word:** thống nhất kiểu chữ tên role (`hr_staff`, `auditor`…); quyết định có đổi mã bằng chứng [E1] sang (E1) để khỏi lẫn với tài liệu tham khảo [24]; Việt hóa hay giữ nguyên văn tiếng Anh ở cột Kỳ vọng/Kết quả của Bảng 4.1 (nếu giữ, ghi "trích nguyên văn đầu ra kiểm thử").

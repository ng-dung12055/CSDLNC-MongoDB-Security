# CHƯƠNG 1. BÀI TOÁN SECUREHR VÀ CÂU HỎI NGHIÊN CỨU

Trong một công ty, nhiều người cần xem hồ sơ nhân viên, nhưng chỉ một số ít người được phép xem lương và số định danh cá nhân. Khi các trường này nằm chung trong một document, câu hỏi đặt ra là: cần những lớp bảo vệ nào, và mỗi lớp tốn bao nhiêu? Chương này mô tả bài toán SecureHR, phát biểu câu hỏi và giả thuyết nghiên cứu, nêu khoảng trống so với các công trình liên quan, rồi xác định phạm vi và phương pháp.

## 1.1. Bài toán SecureHR

### 1.1.1. Bối cảnh

MongoDB là hệ quản trị cơ sở dữ liệu document được dùng rộng rãi nhờ lược đồ linh hoạt và dữ liệu gần với đối tượng của ứng dụng. Tuy vậy, kiểm soát truy cập không được bật sẵn khi tự triển khai, còn một số tính năng bảo vệ như auditing và mã hóa khi lưu trữ chỉ có ở bản Enterprise [5], [11], [12]. Người vận hành bản Community phải tự ghép các lớp bảo vệ lại với nhau.

Mỗi lớp cũng thêm việc cho hệ thống: kiểm quyền ở mỗi lệnh, mã hóa đường truyền, mã hóa và giải mã ở ứng dụng. Vì vậy câu hỏi thực tế không chỉ là có bật bảo mật hay không, mà là mỗi lớp chặn được gì và làm chậm bao nhiêu.

Báo cáo xét câu hỏi này trên SecureHR, một cơ sở dữ liệu nhân sự giả lập. Nhân sự là ngữ cảnh phù hợp vì cùng một hồ sơ chứa cả thông tin ai cũng cần tra cứu lẫn thông tin phải giữ kín.

### 1.1.2. Tác nhân, dữ liệu nhạy cảm và mẫu truy cập

Dữ liệu chính là collection `employees` với 10.000 hồ sơ giả lập. Mỗi hồ sơ có các trường thông thường như họ tên, phòng ban, email, điện thoại, và ba trường được báo cáo xếp vào loại nhạy cảm:

- `citizenId`: số định danh cá nhân, có thể bị dùng để mạo danh.
- `salary`: lương, dễ gây tổn hại trong nội bộ khi bị lộ.
- `bankAccount`: số tài khoản ngân hàng, có thể bị dùng để lừa đảo.

Cách xếp loại này dựa trên hậu quả khi lộ dữ liệu, không phải phân loại pháp lý. Luật Bảo vệ dữ liệu cá nhân [32] và Nghị định 356/2025/NĐ-CP [31] có danh mục dữ liệu cá nhân cơ bản và nhạy cảm riêng; một hệ thống thật phải đối chiếu với danh mục đó.

Năm vai trò truy cập hệ thống. Trong bài toán này, `hr_staff` làm công việc hành chính và tra cứu hồ sơ nhân sự, không xử lý bảng lương; `auditor` kiểm toán hệ thống và an toàn thông tin, không phải kiểm toán tài chính. Vì vậy cả hai được giả định không cần giá trị lương rõ. Bảng 1.1 so nhu cầu nghiệp vụ với những gì từng cấu hình cho phép trên ba trường nhạy cảm. Các cấu hình C0–C5 tăng dần số lớp bảo vệ và được định nghĩa ở mục 3.2 và 5.1.

*Bảng 1.1. Khả năng tiếp cận ba trường nhạy cảm theo vai trò và cấu hình*

| Vai trò | Cần giá trị rõ? | C0–C1 | C2–C3 | C4 | C5 |
|---|---|---|---|---|---|
| `application_user` (ứng dụng) | Có | Đọc, ghi dạng rõ | Đọc, ghi dạng rõ | Đọc, ghi, giải mã được | Như C4 |
| `hr_manager` (quản lý nhân sự) | Có | Chưa có vai trò này | Đọc, ghi dạng rõ | Đọc, ghi ciphertext; không giải mã được | Đọc, ghi, giải mã được |
| `hr_staff` (nhân viên nhân sự) | Không | Chưa có vai trò này | **Đọc, ghi dạng rõ** | Đọc, ghi ciphertext; không giải mã được | Không đọc, không ghi |
| `auditor` (kiểm toán) | Không | Chưa có vai trò này | **Đọc dạng rõ** | Đọc ciphertext; không giải mã được | Không đọc |
| `system_admin` (quản trị) | Không | Chưa có vai trò này | **Đọc, ghi dạng rõ** | Đọc, ghi ciphertext; không giải mã được | Như C4 |

*Ghi chú Bảng 1.1.* Bảng được lập từ hai script tạo tài khoản và phân quyền: `MongoDB/docker/shared/init-auth-basic.js` (C1) và `MongoDB/docker/shared/init-rbac.js` (C2–C5). Cột "Cần giá trị rõ?" là giả định của nhóm về nhu cầu công việc của từng vai trò. Các ô in đậm là chỗ một vai trò không cần xem nhưng vẫn đọc được giá trị rõ, tức được cấp quyền rộng hơn nhu cầu. Ở C0, server không yêu cầu đăng nhập nên ai kết nối được cũng đọc, ghi được mọi dữ liệu. Ở C1, hệ thống chỉ có một tài khoản duy nhất là tài khoản ứng dụng, nên các vai trò khác ghi "Chưa có vai trò này". Ở C4, "Đọc, ghi" nghĩa là vai trò vẫn truy cập được document, nhưng ba trường nhạy cảm đã được mã hóa; vai trò không có quyền đọc key vault nên chỉ thấy ciphertext. Quyền của `hr_staff` ở C5 là quyền sau lần sửa ngày 17/12/2026 (mục 5.2.3). Riêng `system_admin`, ngoài quyền đọc, ghi dữ liệu còn có quyền quản trị người dùng và database (`userAdmin`, `dbAdmin`) trên `secure_hr_db`. Với các quyền này, vai trò có thể tắt schema validation bằng lệnh `collMod` hoặc tự cấp thêm quyền cho mình; rủi ro này được phân tích ở Phụ lục C.

Bảng 1.1 cho thấy vấn đề trung tâm của báo cáo: ở C2 và C3, dù đã có phân quyền tối thiểu theo collection, ba vai trò không cần lương vẫn đọc được lương.

Các thao tác chính trên hồ sơ gồm tra cứu theo mã nhân viên hoặc theo `_id`, thêm, sửa, xóa hồ sơ, cập nhật lương và thống kê theo phòng ban. Mục 3.4.3 chuyển các thao tác này thành mười workload.

### 1.1.3. Vì sao nhúng trường nhạy cảm

SecureHR nhúng ba trường nhạy cảm trực tiếp trong `employees` thay vì tách sang collection khác. Lý do nằm ở Bảng 2.2: đọc một hồ sơ đầy đủ chỉ cần một document, và việc sửa hồ sơ tận dụng được tính nguyên tử trên một document.

Đổi lại, RBAC của MongoDB không cấp quyền theo trường. Khi các trường này lưu ở dạng rõ, quyền `find` trên `employees` cũng là quyền đọc lương. Có ba cách tách quyền:

- Chuyển trường nhạy cảm sang collection riêng.
- Cấp quyền trên một view chỉ chiếu các trường không nhạy cảm.
- Mã hóa trường ở client.

Báo cáo triển khai và kiểm hai cách sau. Cách thứ nhất được so sánh ở mục 5.1.2 và đưa vào hướng phát triển.

Database còn có collection `salaries` với một document mốc, không chứa dữ liệu lương nghiệp vụ. Collection này chỉ dùng để kiểm phân quyền theo collection.

## 1.2. Câu hỏi và giả thuyết nghiên cứu

Báo cáo trả lời ba câu hỏi (Bảng 1.2). Hai câu đầu đi cùng giả thuyết. Câu thứ ba là câu hỏi khám phá, trả lời bằng số đo mô tả.

*Bảng 1.2. Câu hỏi nghiên cứu, thí nghiệm và nơi trả lời*

| Mã | Câu hỏi | Giả thuyết | Thí nghiệm | Trả lời ở mục |
|---|---|---|---|---|
| RQ1 | Mỗi lớp từ C0 đến C5 chặn được mối đe dọa nào trong các kịch bản đã kiểm, và còn lại rủi ro gì? | H1 | Kiểm thử SEC01–SEC22; ma trận tấn công A1–A9; phép thử quyền ghi | 4.1, 4.4, 5.2, 5.4 |
| RQ2 | Mỗi lớp làm độ trễ và throughput thay đổi bao nhiêu, và ước lượng nào còn đứng được khi đã kiểm định và ngẫu nhiên hóa thứ tự chạy? | H2 | Benchmark 800 lượt; kiểm định thống kê; thiết kế khối ngẫu nhiên (RCBD) | 4.2, 4.3, 5.3, 5.4 |
| RQ3 | Khi cần truy vấn trên trường mã hóa, quản lý khóa hoặc chạy replica set, phải đánh đổi gì giữa truy vấn, lưu trữ, rò rỉ và độ bền? | Không có | So sánh bốn phương án mã hóa; quản lý khóa; replica set và Queryable Encryption | 6.1–6.4 |

Hai giả thuyết được phát biểu như sau:

- **H1.** Authentication, RBAC, TLS và CSFLE lần lượt giảm khả năng truy cập vượt quyền, nghe lén đường truyền và đọc plaintext trên server. C4 vẫn để hở các tấn công ở tầng ứng dụng và tầng toàn vẹn dữ liệu, và chỉ control bổ sung mới đóng được.
- **H2.** Cấu hình càng đầy đủ thì độ trễ và tài nguyên càng có xu hướng tăng, và chi phí của từng lớp vẫn còn khi đã kiểm soát thứ tự chạy.

Hai giả thuyết này gom lại các giả thuyết nhóm đặt ra trong quá trình nghiên cứu. Chúng không được đăng ký trước, nên kết quả được đọc là bằng chứng ủng hộ hoặc không ủng hộ trong phạm vi đã kiểm, không phải phép xác nhận độc lập.

## 1.3. Nghiên cứu liên quan và khoảng trống

### 1.3.1. Phơi nhiễm và tấn công trên hệ NoSQL

Okman và cộng sự [19] là một trong những phân tích sớm về bảo mật của Cassandra và MongoDB, chỉ ra việc thiếu xác thực, mã hóa và ghi log. Gần một thập kỷ sau, vấn đề vẫn nằm ở cấu hình triển khai. Ferrari và cộng sự [38] quét 67.725.641 địa chỉ IP trên cloud từ tháng 10/2019 đến tháng 3/2020 và tìm thấy 12.276 dịch vụ NoSQL cấu hình sai. Song và cộng sự [39] vận hành 278 honeypot cơ sở dữ liệu năm 2024 và ghi nhận kiểu tấn công sao chép rồi xóa dữ liệu để tống tiền. Sicari và cộng sự [40] khảo sát xác thực và phân quyền của các hệ NoSQL phổ biến; Colombo và Ferrari [41] nhấn mạnh nhu cầu kiểm soát truy cập chi tiết.

Về injection, Ron và cộng sự [20] cho thấy hệ NoSQL vẫn bị chèn toán tử và chèn JavaScript, và OWASP [30] đã hệ thống hóa cách kiểm thử. Các nghiên cứu sau chuyển sang phát hiện tự động [42], [43] hoặc khảo sát trên hệ khác như Neo4j [44]. Những công trình này tập trung vào tầng ứng dụng, chưa đặt injection cạnh các control của chính database như tắt JavaScript hoặc schema validation.

### 1.3.2. Truy vấn trên dữ liệu mã hóa

CryptDB [21] xử lý truy vấn trên dữ liệu mã hóa nhờ các lớp mã hóa bảo toàn tính chất. Naveed và cộng sự [22] sau đó chỉ ra rằng các lớp này bị khôi phục phần lớn bằng phân tích tần suất khi kẻ tấn công có dữ liệu phụ trợ. Hướng tiếp theo là structured encryption, với rò rỉ được định nghĩa hình thức [45]. Queryable Encryption của MongoDB thuộc hướng này [46]. Grubbs và cộng sự [47] tái dựng được giá trị từ rò rỉ của truy vấn khoảng, còn Kamara và cộng sự [48] đánh giá lại các tấn công đó trên dữ liệu thực. Các công trình này chủ yếu là phân tích mật mã, ít nói về chi phí trên một bản triển khai cụ thể.

### 1.3.3. Đo chi phí của bảo mật

YCSB [23] chuẩn hóa workload nhưng không xét cấu hình bảo mật. Georges và cộng sự [24] cho thấy kết luận hiệu năng dễ sai khi thiếu kiểm định thống kê. Papadopoulos và cộng sự [49] đề xuất các nguyên tắc để phép đo tái lập được. Van der Kouwe và cộng sự [50] tìm thấy nhiều lỗi đo lường lặp lại trong các bài báo về bảo mật hệ thống. Báo cáo áp dụng các khuyến nghị này: lặp nhiều lần, công bố khoảng tin cậy, hiệu chỉnh đa so sánh và mô tả đủ môi trường.

### 1.3.4. Khoảng trống

Trong phạm vi tìm kiếm của nhóm, chưa có công trình bình duyệt giai đoạn 2018–2025 đo chi phí của TLS, CSFLE hoặc Queryable Encryption trên MongoDB hiện hành kèm kiểm định thống kê. Các nghiên cứu ở 1.3.1 cho biết điều gì xảy ra ngoài thực tế, các nghiên cứu ở 1.3.2 cho biết lược đồ an toàn đến đâu trên lý thuyết. Báo cáo kết hợp ba việc mà các công trình trong Bảng 1.3 làm riêng lẻ: thử tấn công trên từng cấu hình, đo chi phí có kiểm định và kiểm soát thứ tự chạy, và so sánh chi phí với rò rỉ của các chế độ mã hóa.

*Bảng 1.3. Vị trí của báo cáo so với các nghiên cứu liên quan*

| Công trình | Trọng tâm | Bằng chứng thực nghiệm | Đo chi phí | MongoDB hiện hành |
|---|---|---|---|---|
| Okman và cộng sự, 2011 [19] | Khảo sát bảo mật NoSQL | Không | Không | Không |
| Ferrari và cộng sự, 2020 [38] | Cấu hình sai trên Internet | Quét diện rộng | Không | Một phần |
| Song và cộng sự, 2025 [39] | Honeypot cơ sở dữ liệu | Tấn công thật | Không | Có |
| Islam và cộng sự, 2019 [42] | Phát hiện NoSQL injection | Tập dữ liệu gán nhãn | Không | Một phần |
| Naveed và cộng sự, 2015 [22] | Tấn công suy luận | Dữ liệu y tế | Không | Không |
| Kamara và Moataz, 2023 [46] | Lược đồ nền tảng của QE | Chứng minh lý thuyết | Không (phân tích lý thuyết) | Thiết kế |
| Papadopoulos và cộng sự, 2021 [49] | Phương pháp đo tái lập được | Không | Phương pháp | Không |
| Báo cáo này | Phòng vệ nhiều lớp trên MongoDB 8.0 | 9 tấn công × 6 cấu hình; phép thử quyền ghi; replica set | Welch, Holm, RCBD; chi phí QE | 8.0.13, driver 7.5.0 |

## 1.4. Phạm vi, phương pháp và đóng góp

### 1.4.1. Phạm vi

Bảng 1.4 nêu những gì báo cáo thực nghiệm và những gì nằm ngoài phạm vi.

*Bảng 1.4. Phạm vi nghiên cứu*

| Nội dung | Trong phạm vi | Ngoài phạm vi |
|---|---|---|
| Hệ quản trị | MongoDB Community 8.0.13, tự triển khai bằng Docker | Enterprise, Atlas |
| Xác thực | SCRAM-SHA-256; keyFile giữa các thành viên replica set | X.509 cho người dùng, mTLS |
| Phân quyền | Role dựng sẵn, custom role, view | Phân quyền ở tầng ứng dụng |
| Mã hóa | TLS; CSFLE tường minh; Queryable Encryption tường minh | Encryption at rest, KMS thật |
| Truy vết | Log hệ thống, log bảo mật của ứng dụng | Native auditing |
| Triển khai | Một `mongod` standalone (C0–C5); replica set ba node trên một máy | Sharded cluster, nhiều máy, failover |
| Dữ liệu | 10.000 hồ sơ giả lập | Dữ liệu cá nhân thật |

### 1.4.2. Phương pháp

Nghiên cứu đi theo bốn bước:

1. **Phân tích nguy cơ.** Từ đặc điểm kiến trúc của MongoDB, lập danh sách chín mối đe dọa T1–T9 và control tương ứng (Chương 2).
2. **Dựng chuỗi cấu hình.** Mỗi cấu hình từ C0 đến C4 thêm đúng một lớp, trên cùng dữ liệu, cùng index và cùng giới hạn tài nguyên (Chương 3).
3. **Kiểm và đo.** Mỗi cấu hình chịu cùng bộ tấn công và cùng workload. Tiêu chí đạt được viết sẵn trong script (Chương 4).
4. **Sửa và kiểm lại.** Các điểm C4 chưa chặn được dẫn tới C5. C5 được thử lại, và chi phí của mọi lớp được đo lại với thứ tự chạy ngẫu nhiên trên máy thứ hai (Chương 5).

Phần mở rộng ở Chương 6 xét truy vấn trên dữ liệu mã hóa, quản lý khóa và replica set. Nguồn kỹ thuật ưu tiên tài liệu chính thức của MongoDB phiên bản 8.0.

### 1.4.3. Đóng góp

Báo cáo không đề xuất thuật toán mới. Đóng góp nằm ở bốn điểm:

- **Một chuỗi cấu hình tái lập được.** C0–C5 được đóng gói bằng mã nguồn, với dữ liệu sinh từ seed cố định và ranh giới rõ giữa tính năng Community và Enterprise.
- **Bằng chứng theo từng lớp.** Ma trận 9 tấn công × 6 cấu hình chỉ ra lớp nào chặn mối đe dọa nào. Nó cũng cho thấy một kiểm thử phân quyền theo collection có thể đạt trong khi lương nhúng trong document vẫn đọc được.
- **Chi phí có kiểm định.** Hai thí nghiệm, một với thứ tự chạy cố định và một với thứ tự ngẫu nhiên, cho biết ước lượng nào đứng vững và ước lượng nào thay đổi theo cách đo và môi trường.
- **Số đo về chế độ mã hóa.** Báo cáo định lượng truy vấn, lưu trữ và rò rỉ tần suất của CSFLE randomized, deterministic, blind index và Queryable Encryption trên cùng bộ dữ liệu.

### 1.4.4. Cấu trúc báo cáo

Chương 2 trình bày kiến trúc MongoDB và các rủi ro cần kiểm. Chương 3 mô tả môi trường C0–C4, các kịch bản và nguồn gốc của từng kết quả. Chương 4 đánh giá C0–C4 về bảo mật và hiệu năng, kết thúc ở giới hạn của phân quyền theo collection. Chương 5 thiết kế C5, kiểm lại bảo mật và đo lại chi phí bằng RCBD. Chương 6 đánh giá phần mở rộng. Cuối báo cáo là kết luận, hạn chế, hướng phát triển, tài liệu tham khảo và phụ lục.

---

## Ghi chú cho nhóm (không đưa vào Word)

- Nguồn: Chương 1 của v3.0 (mục 1.1–1.9), ghi chú E và bảng câu hỏi, giả thuyết của đề cương.
- Bảng 1.1 lập từ `init-rbac.js` và `init-auth-basic.js`. Đề cương gộp C2–C4 thành một cột; ở đây tách C4 vì ba trường đã thành ciphertext. Cột "Cần giá trị rõ?" là giả định nghiệp vụ, nhóm xem lại.
- Khác v3.0:
  - RQ1–RQ8 gom thành RQ1–RQ3; H1–H6 gom thành H1–H2.
  - Nghị định 13/2023/NĐ-CP thay bằng Nghị định 356/2025/NĐ-CP, và không khẳng định ba trường là "dữ liệu nhạy cảm" theo luật: số định danh cá nhân nằm trong nhóm dữ liệu cơ bản của nghị định này.
  - Công trình [39]: không gán kiểu tấn công tống tiền riêng cho honeypot MongoDB vì phần tóm tắt của bài không nêu rõ.
  - Công trình [50]: bỏ con số "trung bình khoảng năm lỗi" vì chưa đối chiếu lại với bài gốc.
- Chương này chưa được Codex và Antigravity đối chiếu.

**Bản 2 (18/12/2026, sau đối chiếu V8):** H2 dùng "độ trễ"; mô tả vai trò hr_staff và auditor; ghi chú quyền system_admin; Bảng 1.3 [46] "Không (phân tích lý thuyết)"; giữ [39] "Có" (Song et al. có Mongo-honeypot tương tác cao).

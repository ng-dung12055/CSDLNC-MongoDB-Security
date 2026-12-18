# CHƯƠNG 2. KIẾN TRÚC MONGODB VÀ CÁC RỦI RO CẦN KIỂM CHỨNG

Chương này trả lời câu hỏi: đặc điểm nào của MongoDB tạo ra rủi ro, và rủi ro nào phải đo bằng thực nghiệm. Mục 2.1 và 2.2 trình bày các đặc điểm kiến trúc có hệ quả trực tiếp đến bảo mật. Mục 2.3 nêu mô hình nguy cơ T1–T9 cùng các cơ chế kiểm soát truy cập và đường truyền. Mục 2.4 trình bày các cơ chế bảo vệ chính dữ liệu: mã hóa cấp trường, schema validation và quản lý khóa.

Các mô tả về MongoDB áp dụng cho phiên bản 8.0, là phiên bản dùng trong lab (8.0.13, bản Community). Tính năng chỉ có ở bản Enterprise hoặc ở phiên bản sau 8.0 được ghi rõ tại chỗ.

## 2.1. Mô hình document, embedding và ranh giới phân quyền

NoSQL chỉ nhóm hệ quản trị không lấy bảng quan hệ làm mô hình duy nhất. Bigtable [1] và Dynamo [2] định hình các kiến trúc lưu trữ phân tán, mở rộng theo chiều ngang. Từ đó hình thành bốn mô hình phổ biến: key–value, document, wide-column và graph (Hình 2.1). NoSQL không thay thế cơ sở dữ liệu quan hệ mà bổ sung lựa chọn theo mẫu truy cập của ứng dụng.

[Hình 2.1. Phân loại khái quát các mô hình NoSQL]

MongoDB thuộc nhóm document và tổ chức dữ liệu theo ba cấp: database, collection, document. Document được lưu bằng BSON, một định dạng nhị phân mở rộng JSON với các kiểu như ObjectId, Date, Decimal128 và Binary [63]. Bảng 2.1 liệt kê các kiểu xuất hiện trong báo cáo.

*Bảng 2.1. Một số kiểu BSON liên quan đến báo cáo*

| Kiểu BSON | Ví dụ | Ý nghĩa |
|---|---|---|
| String | `"EMP000001"` | Chuỗi ký tự |
| ObjectId | `ObjectId("...")` | Định danh, giá trị mặc định của `_id` |
| Date | `ISODate("...")` | Thời điểm |
| Int32, Decimal128 | `25000000`, `NumberDecimal("25000000")` | Số nguyên và số thập phân |
| Embedded document, Array | `{...}`, `[...]` | Document lồng và danh sách |
| Binary subtype 0 | `BinData(0, "...")` | Dữ liệu nhị phân chung |
| Binary subtype 6 | `BinData(6, "...")` | Giá trị đã mã hóa bằng CSFLE hoặc Queryable Encryption |

*Ghi chú Bảng 2.1.* Ví dụ trong bảng mang tính minh họa chung. Bộ sinh dữ liệu của lab (`dataset.mjs`) chỉ tạo các giá trị String, ObjectId, Date, số nguyên và Boolean; hồ sơ nhân viên không dùng Decimal128. Binary subtype 6 xuất hiện khi trường được mã hóa. Binary subtype 0 chỉ xuất hiện trong một phép thử ghi giá trị không phải ciphertext (`run-c5-privileged-write-probes.mjs`).

Dữ liệu liên quan có thể đặt chung trong một document (embedding) hoặc tách thành collection riêng rồi tham chiếu (referencing). Lựa chọn thường dựa trên mẫu truy cập, nhưng nó cũng quyết định ranh giới phân quyền (Bảng 2.2).

*Bảng 2.2. So sánh embedding và referencing*

| Tiêu chí | Embedding | Referencing |
|---|---|---|
| Đọc dữ liệu liên quan | Thường chỉ cần một document | Có thể cần nhiều truy vấn hoặc `$lookup` |
| Tính nguyên tử | Tận dụng được tính nguyên tử trên một document | Có thể cần transaction nhiều document |
| Kích thước document | Có thể tăng nhanh | Kiểm soát tốt hơn |
| Phù hợp khi | Dữ liệu luôn đi cùng nhau | Thực thể độc lập, số lượng liên kết lớn |
| Phân quyền | Quyền theo collection áp lên cả trường nhạy cảm được nhúng | Có thể cấp quyền riêng cho collection nhạy cảm |

Hàng cuối của Bảng 2.2 là điểm quan trọng nhất với báo cáo này. Trong MongoDB, tài nguyên nhỏ nhất mà một privilege chỉ định được là collection hoặc view [5], [65]; không có privilege theo trường. Trong khi đó, mã hóa cấp trường lại tác động tới từng trường. Khi một trường nhạy cảm được nhúng ở dạng rõ, ai đọc được collection thì đọc được trường đó. Có ba cách tách quyền:

- Chuyển trường nhạy cảm sang collection riêng.
- Cấp quyền trên một view chỉ chiếu các trường không nhạy cảm. View chỉ đọc, và người dùng chỉ cần quyền `find` trên view, không cần quyền trên collection gốc [51].
- Mã hóa trường ở client.

SecureHR nhúng trường nhạy cảm (mục 1.1), nên rủi ro này phải được kiểm bằng thực nghiệm. Kịch bản A3 ở mục 4.4 thực hiện việc đó.

## 2.2. Lưu trữ, truy vấn và nhất quán

### 2.2.1. BSON và WiredTiger

**Nhận diện ciphertext.** Giá trị đã mã hóa được lưu thành BSON Binary subtype 6 [63]. Nhờ đặc điểm này, kiểm thử có thể xác nhận server chỉ giữ ciphertext mà không cần khóa. Subtype chỉ là nhãn kiểu, không chứng minh nội dung bên trong là ciphertext hợp lệ. Mục 5.4.3 cho thấy hệ quả khi có người ghi một giá trị subtype 6 giả.

**Nén không phải là mã hóa.** WiredTiger là storage engine mặc định. Nó ghi checkpoint định kỳ, dùng journal dạng write-ahead log để phục hồi sau sự cố, và mặc định nén dữ liệu bằng snappy [18]. Ai có bản sao file dữ liệu thì mở được bằng một `mongod` khác, vì xác thực và phân quyền do tiến trình server thực thi, không nằm trong file. Mã hóa dữ liệu lưu trữ ngay trong WiredTiger (encryption at rest) chỉ có ở bản Enterprise [11]. Với bản Community, hai lựa chọn là mã hóa đĩa ở tầng hệ điều hành hoặc mã hóa trường ở client. Kịch bản A6 kiểm rủi ro này.

### 2.2.2. Index và query planner

Query planner chọn giữa quét index (IXSCAN) và quét toàn collection (COLLSCAN). Lệnh `explain("executionStats")` cho biết số key và số document đã đọc [64]. Với dữ liệu mã hóa, index chỉ còn tác dụng khi server so khớp được giá trị cần tìm với giá trị đã lưu:

- **CSFLE deterministic** cho cùng một ciphertext với cùng plaintext và cùng khóa, nên truy vấn bằng dùng được index thông thường.
- **CSFLE randomized** cho ciphertext khác nhau ở mỗi lần mã hóa, nên server không so khớp được. Ứng dụng phải đọc về và giải mã.
- **Queryable Encryption** lưu thêm các tag có index trong trường `__safeContent__`, nhờ đó server trả lời được truy vấn bằng và truy vấn khoảng.

Vì vậy index và chế độ mã hóa phải được thiết kế cùng nhau. Mục 6.1 và 6.4 đo chi phí của từng lựa chọn.

### 2.2.3. Transaction, điều khiển đồng thời và replication

**Nguyên tử và transaction.** Thao tác ghi trên một document luôn nguyên tử [14]. Khi phải thay đổi nhiều document cùng lúc, MongoDB hỗ trợ transaction trên replica set và sharded cluster, không hỗ trợ trên `mongod` standalone [15]. Các cấu hình C0–C5 của lab là standalone, nên không dùng được transaction. Một thiết kế cần ghi nguyên tử trên nhiều document, như tách trường nhạy cảm sang collection riêng, vì vậy đòi hỏi chuyển sang replica set.

**Điều khiển đồng thời.** WiredTiger điều khiển đồng thời ở mức document. Thao tác đọc làm việc trên một snapshot theo cơ chế đa phiên bản (MVCC). Khi hai thao tác ghi cùng sửa một document, một thao tác gặp write conflict và được server thử lại. Ở mức global, database và collection, phần lớn thao tác chỉ cần khóa ý định [18]. Do đó các workload đồng thời ở mục 3.4.3, vốn chọn ngẫu nhiên document để đọc và ghi, không bị tuần tự hóa bởi khóa mức collection.

**Replication và sharding.** Replica set gồm một primary nhận ghi và các secondary sao chép oplog, có bầu chọn primary mới khi gặp sự cố [16]. Sharding phân phối dữ liệu qua shard, `mongos` và config server [17]. Cụm nhiều node đặt ra hai yêu cầu bảo mật mà standalone không có:

- Các thành viên phải xác thực lẫn nhau bằng keyFile hoặc chứng chỉ X.509, và kết nối giữa chúng cũng cần TLS [66].
- Oplog nhân bản mọi lần ghi. Trường nào không được mã hóa ở client thì có mặt ở dạng rõ trên mọi node.

Mục 6.3 kiểm hai yêu cầu này. Sharding nằm ngoài phạm vi thực nghiệm.

**Nhất quán và độ bền.** Gilbert và Lynch [3] chứng minh rằng khi xảy ra phân hoạch mạng, hệ phân tán không thể bảo đảm đồng thời tính nhất quán và tính sẵn sàng cho mọi yêu cầu (định lý CAP). MongoDB để ứng dụng chọn mức bảo đảm cho từng thao tác:

- **Write concern** quy định bao nhiêu thành viên phải ghi nhận trước khi server xác nhận. Với `w:"majority"`, đa số thành viên đã ghi bền vững thay đổi vào oplog cục bộ. Đây là mặc định ngầm của phần lớn triển khai [54].
- **Read concern** quy định dữ liệu đọc được ở mức nào. `"local"` là mặc định và có thể trả về dữ liệu sau này bị rollback. `"majority"` chỉ trả về dữ liệu đã được đa số thành viên ghi nhận. `"snapshot"` trả về dữ liệu đã được đa số ghi nhận tại một thời điểm [56].

Về bảo mật, hai thiết lập này phục vụ mục tiêu toàn vẹn và sẵn sàng: bản ghi đã xác nhận ở mức đa số không biến mất khi primary gặp sự cố. Chi phí của chúng được đo ở mục 6.3.3.

## 2.3. Mô hình nguy cơ và kiểm soát truy cập

### 2.3.1. Mục tiêu bảo mật và mô hình nguy cơ

An toàn thông tin có ba mục tiêu: bí mật, toàn vẹn và sẵn sàng (CIA). Không cơ chế nào của MongoDB đáp ứng cả ba (Bảng 2.3).

*Bảng 2.3. Ánh xạ mục tiêu CIA với các cơ chế của MongoDB*

| Mục tiêu | Cơ chế liên quan | Phần được kiểm trong báo cáo |
|---|---|---|
| Bí mật | Xác thực, RBAC, TLS, mã hóa cấp trường, encryption at rest | Tất cả, trừ encryption at rest (Enterprise) |
| Toàn vẹn | RBAC, schema validation, transaction, write concern, ghi log | RBAC, schema validation, một phần log và write concern |
| Sẵn sàng | Replica set, sao lưu, giới hạn tài nguyên | Chỉ trạng thái và chi phí của replica set; không thử failover |

Mô hình nguy cơ của báo cáo xác định tài sản, mối đe dọa và control tương ứng. Tài sản gồm tài khoản và mật khẩu, dữ liệu nhân sự, khóa mã hóa, cấu hình database và log. Bảng 2.4 liệt kê chín mối đe dọa cùng nơi kiểm chứng.

*Bảng 2.4. Các mối đe dọa T1–T9 và nơi kiểm chứng*

| Mã | Mối đe dọa | Hậu quả | Control chính | Kịch bản kiểm chứng |
|---|---|---|---|---|
| T1 | Không bật xác thực | Truy cập trái phép | Xác thực | A1; SEC01, SEC02 |
| T2 | Tài khoản có quyền quá lớn | Lạm dụng quyền, phá hủy dữ liệu | RBAC, quyền tối thiểu | A2, A3; SEC05–SEC09, SEC16–SEC18; WP |
| T3 | Database phơi ra mạng | Tăng bề mặt tấn công | Giới hạn mạng | SEC14 (một phần) |
| T4 | Đường truyền không mã hóa | Nghe lén dữ liệu | TLS | A4; SEC10, SEC11 |
| T5 | Dữ liệu nhạy cảm ở dạng rõ | Lộ dữ liệu khi server, đĩa hoặc backup bị đọc | Mã hóa cấp trường | A3, A5, A6; SEC12, SEC13; RS06 |
| T6 | Thiếu log | Khó điều tra và truy vết | Ghi log, auditing | SEC15 (một phần) |
| T7 | Đầu vào chứa toán tử hoặc JavaScript | Vượt kiểm tra, đọc dữ liệu ngoài ý muốn | Kiểm đầu vào; tắt JavaScript phía server | A7, A8; SEC19, SEC22 |
| T8 | Client ghi trường nhạy cảm ở dạng rõ | Phá vỡ giả định về mã hóa | Schema validation | A9; SEC20 |
| T9 | Lộ hoặc mất khóa mã hóa | Mã hóa mất tác dụng hoặc mất dữ liệu | KMS, xoay vòng khóa, phân quyền key vault | K1–K3 (một phần) |

*Ghi chú Bảng 2.4.* Các ca SEC01–SEC15 và kịch bản A1–A9 được định nghĩa ở mục 3.4; SEC16–SEC22 ở mục 5.2; K1–K3 ở mục 6.2; RS06 ở mục 6.3.2. WP là các phép thử quyền ghi ở mục 5.2.3. SEC14 chỉ kiểm một phần T3 vì container còn nối vào một mạng bridge thông thường (mục 4.1). Việc làm giả hoặc tráo ciphertext bởi tài khoản có quyền ghi không có mã riêng trong bảng; mối đe dọa này được kiểm bằng WP và WPM ở Chương 5. Tấn công từ chối dịch vụ (DoS) nằm ngoài phạm vi báo cáo. T6 chỉ được kiểm một phần vì bản Community không có native auditing. T9 chỉ được kiểm phần xoay vòng và xóa khóa.

### 2.3.2. Xác thực

Access control của MongoDB không bật sẵn. Khi quản trị viên bật lên, mọi client phải xác thực trước khi truy cập dữ liệu [5], [13]. Bản Community hỗ trợ hai cơ chế:

- **SCRAM** là cơ chế mặc định. Client chứng minh mình biết mật khẩu qua giao thức thách thức – phản hồi, dùng salt riêng cho từng người dùng và số vòng lặp cấu hình được. Mật khẩu không đi qua mạng. Tuy vậy, SCRAM chỉ bảo vệ bước đăng nhập; kết quả truy vấn vẫn đi ở dạng rõ nếu không có TLS.
- **X.509** dùng chứng chỉ thay cho mật khẩu và bắt buộc có TLS [7]. Cơ chế này cũng dùng được cho xác thực giữa các thành viên replica set.

Lab dùng SCRAM-SHA-256. Báo cáo chỉ phân tích X.509 ở mức lý thuyết.

### 2.3.3. Phân quyền theo vai trò

MongoDB phân quyền theo RBAC, mô hình được Sandhu và cộng sự hình thức hóa [25]. Mỗi người dùng được gán một hoặc nhiều role. Mỗi role là tập các cặp tài nguyên – thao tác, ví dụ `find` trên `secure_hr_db.employees`. Ba đặc điểm sau ảnh hưởng trực tiếp tới thiết kế:

- **Quyền chỉ cộng thêm.** Một role không bao giờ thu hẹp quyền của role khác [5]. Thêm một role hẹp cho tài khoản đã có role rộng không làm giảm rủi ro.
- **Role dựng sẵn thường rộng hơn nhu cầu.** Role `readWrite` có cả `dropCollection` [57], nên tài khoản ứng dụng dùng role này xóa được cả collection. Kịch bản A2 kiểm rủi ro đó.
- **Đơn vị nhỏ nhất là collection hoặc view**, như đã nêu ở mục 2.1.

Nguyên tắc quyền tối thiểu của Saltzer và Schroeder [26] yêu cầu mỗi chủ thể chỉ có đúng quyền cần thiết. Áp dụng nguyên tắc này cho dữ liệu nhúng thì phải xét quyền theo dữ liệu mà vai trò thực sự đọc được, không chỉ theo tên collection.

### 2.3.4. Mạng, TLS và ghi log

**Giới hạn mạng.** Danh mục kiểm tra bảo mật của MongoDB yêu cầu chỉ cho máy tin cậy kết nối tới server: bind vào interface phù hợp, dùng tường lửa và không phơi database ra Internet [4]. Ferrari và cộng sự [38] tìm thấy 12.276 dịch vụ NoSQL cấu hình sai khi quét các dải địa chỉ cloud, nên đây không phải rủi ro lý thuyết.

**TLS.** Với `net.tls.mode: requireTLS`, server chỉ nhận kết nối TLS [6]. TLS bảo vệ dữ liệu trên đường truyền và cho phép client xác minh server. Nó không thay thế phân quyền, cũng không bảo vệ dữ liệu đã nằm trên đĩa.

**Ghi log và auditing.** Log hệ thống ghi sự kiện vận hành, kết nối và lỗi. Auditing là tính năng riêng, ghi các sự kiện xác thực, phân quyền và thay đổi cấu trúc theo bộ lọc, và chỉ có ở bản Enterprise [12]. Lab dùng log hệ thống cùng log bảo mật do ứng dụng ghi, nên không có khả năng truy vết tương đương auditing.

### 2.3.5. NoSQL injection và JavaScript phía server

MongoDB không dùng SQL nhưng vẫn có bề mặt injection [20], [30]:

- **Chèn toán tử.** Ứng dụng chép thẳng JSON của người dùng vào bộ lọc. Giá trị `{"$ne": null}` khi đó biến phép so sánh bằng thành điều kiện gần như luôn đúng.
- **Chèn JavaScript.** Các toán tử `$where`, `$function`, `$accumulator` và map-reduce chạy JavaScript trên server. Tài liệu MongoDB đã đánh dấu chúng là lỗi thời (map-reduce từ 5.0, ba toán tử còn lại từ 8.0), nhưng server 8.0 vẫn bật JavaScript theo mặc định [35], [58].

Access control không chặn được hai dạng này, vì truy vấn độc hại đi qua chính tài khoản ứng dụng hợp lệ. Biện pháp ở tầng ứng dụng là chỉ nhận giá trị đúng kiểu và từ chối key bắt đầu bằng `$` hoặc chứa dấu chấm. Biện pháp ở tầng server là đặt `security.javascriptEnabled: false` khi ứng dụng không cần JavaScript [35]. Các bộ phát hiện bằng học máy [42], [43] có thể bổ sung nhưng không thay thế được việc kiểm kiểu và tham số hóa truy vấn [44].

## 2.4. Bảo vệ chính dữ liệu: mã hóa cấp trường, schema validation và quản lý khóa

### 2.4.1. Ba lớp mã hóa của MongoDB

MongoDB phân biệt ba lớp mã hóa: trên đường truyền (TLS), khi lưu trữ (encryption at rest) và khi đang sử dụng (CSFLE, Queryable Encryption) [8]. Chỉ lớp thứ ba giữ được bí mật của dữ liệu trước chính server và quản trị viên database, vì khóa nằm ở phía client. Bảng 2.5 tóm tắt bốn chế độ cấp trường được xét trong báo cáo.

*Bảng 2.5. Bốn chế độ bảo vệ trường được xét*

| Chế độ | Truy vấn trên server | Thông tin lộ cho người có bản sao dữ liệu | Triển khai trên Community 8.0 |
|---|---|---|---|
| CSFLE randomized | Không | Số bản ghi và độ dài giá trị | Mã hóa tường minh |
| CSFLE deterministic | So sánh bằng | Thêm quan hệ bằng nhau và phân phối tần suất | Mã hóa tường minh |
| Randomized kèm blind index | So sánh bằng, qua trường HMAC | Như deterministic, trên trường HMAC | Do ứng dụng tự xây dựng |
| Queryable Encryption | So sánh bằng và so sánh khoảng | Metadata và số lượng tag; không lộ phân phối tần suất của giá trị | Mã hóa tường minh; cần replica set hoặc sharded cluster |

*Ghi chú Bảng 2.5.* Cột thứ ba tổng hợp từ [10], [22], [37] và từ định nghĩa của từng chế độ. Phần tần suất được đo ở mục 6.1.3 và 6.4.2.

**CSFLE.** Ứng dụng mã hóa trường trước khi gửi, server chỉ nhận ciphertext. Bản Community hỗ trợ mã hóa tường minh và tự động giải mã; tự động mã hóa cần bản Enterprise hoặc Atlas [9]. Với mã hóa tường minh, trách nhiệm gọi hàm mã hóa thuộc về mã ứng dụng. Tài liệu MongoDB cảnh báo rằng trường có ít giá trị khác nhau, khi mã hóa deterministic, dễ bị phân tích tần suất [37]. Naveed và cộng sự [22] đã khôi phục phần lớn dữ liệu y tế mã hóa kiểu này bằng dữ liệu phụ trợ công khai.

**Queryable Encryption.** Cơ chế này dựa trên OST, tên mà Kamara và Moataz đặt cho lược đồ mã hóa document database của họ [46]; tài liệu không giải nghĩa chữ viết tắt này. Lược đồ được thiết kế để không lưu trạng thái ở client (stateless), cho phép nhiều client ghi đồng thời và không cần thêm vòng trao đổi khi truy vấn, và thuộc họ structured encryption [45]. Giá trị được mã hóa ngẫu nhiên; khả năng truy vấn đến từ tag trong `__safeContent__` và hai collection metadata ESC, ECOC. Phiên bản 8.0 hỗ trợ truy vấn bằng và truy vấn khoảng [10]; truy vấn theo tiền tố, hậu tố và chuỗi con chỉ có ở các phiên bản sau, nằm ngoài phạm vi báo cáo. Cơ chế này được thiết kế để chống kẻ chỉ có bản sao dữ liệu. Kẻ quan sát được cả truy vấn vẫn thu được mẫu truy cập và số lượng kết quả, và với truy vấn khoảng, loại rò rỉ này có thể bị khai thác để tái dựng gần đúng giá trị [47], dù mức khả thi trên dữ liệu thực còn tùy trường hợp [48].

### 2.4.2. Schema validation như rào chắn cho mã hóa

Nếu một client ghi `salary` ở dạng số, do lỗi lập trình hoặc cố ý, server vẫn chấp nhận. MongoDB cho phép ràng buộc document bằng `$jsonSchema`. Mặc định, `validationLevel` là `strict` và `validationAction` là `error`, tức server từ chối document không hợp lệ [34]. Khai báo `bsonType: "binData"` cho các trường nhạy cảm biến quy ước "phải mã hóa" thành ràng buộc do server thực thi.

Rào chắn này có hai giới hạn cần nhớ khi đọc Chương 5:

- **Validator chỉ kiểm kiểu.** Nó không biết giá trị nhị phân có phải ciphertext hợp lệ hay không.
- **Có quyền bỏ qua validator.** Thao tác `bypassDocumentValidation` thuộc các role dựng sẵn `dbAdmin` và `restore` [59]. Trong lab, role `system_admin` bao gồm `dbAdmin`. Điểm này suy ra từ tài liệu, báo cáo chưa thử.

### 2.4.3. Quản lý khóa

CSFLE và Queryable Encryption dùng mã hóa phong bì. Mỗi trường hoặc nhóm trường được mã hóa bằng một khóa dữ liệu (DEK). DEK lưu trong collection key vault ở dạng đã được bọc bằng khóa chủ (CMK), còn CMK nằm ngoài MongoDB, thường trong một dịch vụ quản lý khóa (KMS). Cấu trúc này có ba hệ quả:

- **Xoay vòng CMK không chạm vào dữ liệu.** Lệnh `rewrapManyDataKey` chỉ bọc lại các DEK; bản thân DEK không đổi [36]. NIST SP 800-57 [29] khuyến nghị giới hạn thời gian sử dụng của khóa.
- **Xóa DEK là một cách xóa dữ liệu.** Khi DEK mất, mọi ciphertext tương ứng không giải mã được nữa, kể cả trong backup. Kỹ thuật này gọi là crypto-shredding. Nó hữu ích cho yêu cầu xóa dữ liệu theo Luật Bảo vệ dữ liệu cá nhân [32] và Nghị định 356/2025/NĐ-CP [31], với điều kiện mỗi chủ thể có DEK riêng.
- **Mất khóa là mất dữ liệu.** CMK hoặc key vault bị mất thì dữ liệu không khôi phục được. CMK bị lộ cùng với key vault thì mã hóa mất tác dụng.

Lab dùng CMK cục bộ đặt trong một tệp ở phía client. Cách này chỉ phục vụ thí nghiệm, không phải mô hình cho môi trường thật.

## 2.5. Tổng hợp: từ đặc điểm kiến trúc đến thực nghiệm

Bảng 2.6 gom các đặc điểm đã nêu thành danh sách rủi ro cần kiểm. Cột cuối cho biết nơi báo cáo đưa ra bằng chứng.

*Bảng 2.6. Đặc điểm kiến trúc, hệ quả bảo mật và nơi kiểm chứng*

| Đặc điểm của MongoDB | Hệ quả bảo mật | Nơi kiểm chứng |
|---|---|---|
| Collection hoặc view là đơn vị phân quyền nhỏ nhất | Trường nhúng không tách quyền được nếu không có view, collection riêng hoặc mã hóa | A3 (4.4.3); SEC16–SEC18 (5.2.1) |
| Role dựng sẵn rộng, quyền chỉ cộng thêm | Tài khoản ứng dụng có quyền phá hủy | A2 (4.4) |
| Ciphertext là Binary subtype 6 | Nhận diện được ciphertext, nhưng nhãn kiểu không chứng minh tính hợp lệ | SEC12 (4.1); WP, WPM (5.2.3, 5.4.3) |
| Index cần giá trị so khớp được | Chế độ mã hóa quyết định truy vấn nào còn dùng được | 6.1, 6.4 |
| WiredTiger nén nhưng không mã hóa | File dữ liệu và backup đọc được ngoài tầm kiểm soát của server | A6 (4.4.2) |
| JavaScript phía server bật mặc định | Bề mặt injection | A7 (4.4.4); SEC19 (5.2.1) |
| Mã hóa do client thực hiện | Server không biết trường nào phải mã hóa | A9 (4.4.4); SEC20 (5.2.1) |
| Oplog nhân bản mọi lần ghi | Trường không mã hóa có mặt ở dạng rõ trên mọi node (suy luận) | RS06 (6.3.2), đo trên secondary và oplog |
| Write concern chọn được theo thao tác | Đánh đổi độ bền với độ trễ | 6.3.3 |
| Mỗi lớp bảo vệ thêm việc xử lý | Chi phí độ trễ và throughput | 4.2, 4.3, 5.3 |

Các cơ chế trên bù cho nhau theo nguyên tắc phòng vệ nhiều lớp (Hình 2.2). Xác thực trả lời "ai đang kết nối". RBAC trả lời "được làm gì". Giới hạn mạng và TLS bảo vệ đường đi. Mã hóa cấp trường bảo vệ dữ liệu ngay cả khi server bị đọc. Hai rào chắn ở rìa là kiểm đầu vào tại ứng dụng và schema validation tại server.

[Hình 2.2. Mô hình phòng vệ nhiều lớp và mối đe dọa mà mỗi lớp nhắm tới]

*Ghi chú Hình 2.2.* Các lớp được xếp chồng theo nguyên tắc phòng vệ nhiều lớp; mũi tên chỉ các lớp mà một yêu cầu phải vượt qua để tới dữ liệu, không phải luồng xử lý thực. Riêng CSFLE chạy ở client: giá trị được mã hóa trước khi gửi qua kênh TLS, server chỉ nhận và lưu ciphertext. Hai khung nét đứt là các cơ chế áp dụng xuyên suốt, không thuộc một lớp.

## 2.6. Tiểu kết chương

Rủi ro đáng chú ý nhất đến từ khoảng cách giữa hai cấp: MongoDB phân quyền theo collection, còn dữ liệu nhạy cảm nằm ở cấp trường. Chọn embedding để đọc nhanh thì cũng chấp nhận rằng quyền đọc collection bao trùm các trường được nhúng.

Các cơ chế của MongoDB đóng những mối đe dọa khác nhau, và có ba mối đe dọa mà xác thực, RBAC, TLS và mã hóa đều không xử lý được: injection qua tài khoản hợp lệ, JavaScript phía server, và client quên mã hóa. Lý thuyết cho biết lớp nào nhắm tới rủi ro nào, nhưng không cho biết lớp đó có thực sự chặn được trong một cấu hình cụ thể hay không, và tốn bao nhiêu. Chương 3 xây dựng môi trường để trả lời hai câu hỏi này.

---

## Ghi chú cho nhóm (không đưa vào Word)

- Nội dung lấy từ Chương 2 và Chương 3 của v3.0, gộp và rút; các câu về MongoDB đã đối chiếu với tài liệu v8.0 ngày 17/12/2026.
- Khác v3.0:
  - Bỏ cụm "randomized an toàn ngữ nghĩa" vì tài liệu MongoDB không viết như vậy.
  - Đổi "prefix/suffix/substring ở 8.2 là public preview" thành "chỉ có ở các phiên bản sau 8.0", vì lab chạy 8.0.13.
  - Thêm ý `$where`, `$function`, `$accumulator` bị đánh dấu lỗi thời từ 8.0.
  - Thêm ý `bypassDocumentValidation` nằm trong `dbAdmin` và `restore`. Suy ra từ tài liệu, chưa thử trong lab.
  - Thay Nghị định 13/2023/NĐ-CP bằng Nghị định 356/2025/NĐ-CP (hiệu lực 01/01/2026, thay Nghị định 13).
  - Không lặp số đo (×154, 5,61 ms...) ở chương lý thuyết; chỉ dẫn mục.
- Hình 2.2 vẽ lại, thay Hình 3.1 của v3.0 vì hình cũ thiếu hai rào chắn ở rìa và quản lý khóa.
- Số bảng: Bảng 2.2 giữ đúng số mà mục 5.1.2 đang dẫn.
- Chương này chưa được Codex và Antigravity đối chiếu.

**Bản 2 (18/12/2026, sau đối chiếu V8):** ghi chú Bảng 2.1 và Hình 2.2; đồng bộ Bảng 2.4 (T2, T3, T5, ghi chú WP/WPM và DoS); Bảng 2.6 dòng oplog; OST: đã đọc PDF của [46], tên OST không được giải nghĩa trong tài liệu nên không đưa vào bảng chữ viết tắt.

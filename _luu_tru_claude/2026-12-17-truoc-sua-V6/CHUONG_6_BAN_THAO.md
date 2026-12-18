# CHƯƠNG 6. ĐÁNH GIÁ MỞ RỘNG: TRUY VẤN TRÊN DỮ LIỆU MÃ HÓA, QUẢN LÝ KHÓA, REPLICA SET VÀ QUERYABLE ENCRYPTION

Chương 4 và 5 đánh giá các cấu hình C0–C5 trên một `mongod` standalone. Chương này trả lời RQ3, câu hỏi khám phá: khi cần truy vấn trên trường mã hóa, quản lý khóa hoặc chạy replica set, phải đánh đổi gì giữa truy vấn, lưu trữ, rò rỉ và độ bền. RQ3 không có giả thuyết định trước. Các kết quả dưới đây là số đo mô tả, không có kiểm định thống kê giữa các phương án.

Ba thí nghiệm được dùng (mã theo bảng nguồn gốc thực nghiệm ở mục 3.4):

- Truy vấn trên dữ liệu mã hóa với bốn phương án P, D, R, H [E4], chạy ngày 26/11/2026 lúc 21:07 UTC.
- Quản lý khóa K1–K3 [E5], chạy ngày 26/11/2026 lúc 21:07 UTC.
- Replica set ba node và Queryable Encryption [E6], chạy ngày 26/11/2026 lúc 21:38 UTC.

Cả ba chạy trên máy Intel Core i7-14700K theo nhóm thực hiện; các tệp kết quả không ghi tên máy. E4 và E5 dùng server C4. E6 dựng một replica set riêng.

## 6.1. Bốn phương án bảo vệ trường định danh: P, D, R, H

### 6.1.1. Thiết kế

C4 dùng CSFLE randomized, nên server không tìm được nhân viên theo `citizenId`. Thí nghiệm E4 so bốn cách bảo vệ trường này trên cùng một server C4 (SCRAM-SHA-256 và requireTLS như nhau) [E4]:

- **P – plaintext có index** (tương đương C3 về trường này).
- **D – CSFLE deterministic có index trên ciphertext.** Ở E4, cả ba trường `citizenId`, `salary`, `bankAccount` đều mã hóa deterministic.
- **R – CSFLE randomized như C4.** Không có vị từ trên server; tra cứu bằng cách quét collection và giải mã `citizenId` ở client cho tới khi gặp giá trị cần tìm.
- **H – CSFLE randomized kèm blind index.** Thêm trường `citizenIdTag` = HMAC-SHA-256 của `citizenId` với một khóa 32 byte riêng, và đặt index trên trường này.

Mỗi phương án nạp 10.000 document từ cùng seed. P, D, H đo 5 lần lặp × 1.000 lần tra cứu; R đo 5 × 5 lần, vì mỗi lần tra cứu phải giải mã trung bình khoảng một nửa collection. Mỗi lần tra cứu được đối chiếu đúng nhân viên. Thứ tự đo cố định P → D → H → R. Mọi phương án dùng tài khoản `root`, vì các collection thí nghiệm nằm ngoài quyền của tài khoản ứng dụng; chi phí xác thực và TLS vì vậy như nhau giữa các phương án (`run-encrypted-query.mjs:95–98`).

### 6.1.2. Hiệu năng và lưu trữ

*Bảng 6.1. Tra cứu theo `citizenId` và chi phí lưu trữ của bốn phương án*

| Phương án | Độ trễ TB (ms) | CI95 (ms) | P95 (ms) | So với P | Kế hoạch thực thi | Docs examined | avgObjSize (B) | Dữ liệu so với P |
|---|---|---|---|---|---|---|---|---|
| P – Plaintext + index | 1,056 | ±0,132 | 3,361 | ×1,00 | IXSCAN | 1 | 295 | 0,0% |
| D – CSFLE deterministic + index | 1,222 | ±0,105 | 4,495 | ×1,16 | IXSCAN | 1 | 539 | +82,7% |
| H – CSFLE randomized + HMAC blind index | 1,402 | ±0,223 | 5,497 | ×1,33 | IXSCAN | 1 | 602 | +104,1% |
| R – CSFLE randomized (C4), quét ở client | 162,534 | ±79,893 | 296,425 | ×153,97 | COLLSCAN, giải mã ở client | ≈ N/2 trung bình | 539 | +82,7% |

*Ghi chú Bảng 6.1.* Nguồn: `MongoDB/benchmark/extension/encrypted-query/encrypted-query.json`, khóa `rows`, `queryPlans`, `storage` [E4]. CI95 là nửa độ rộng theo phân phối t trên 5 giá trị trung bình theo lần lặp. "≈ N/2 trung bình" của R là nhãn ghi trong script, không phải số đếm từ `explain`. Kích thước index: P 139.264 B, D 991.232 B, H 589.824 B, R 4.096 B.

[Hình 6.1. Độ trễ tra cứu theo `citizenId` của bốn phương án (thang log) — dùng lại Hình 6.5 của v3.0]

[Hình 6.2. Kích thước document trung bình theo phương án — dùng lại Hình 6.6 của v3.0]

D và H giữ được truy vấn dùng index (IXSCAN, 1 document được đọc), với độ trễ trung bình ×1,16 và ×1,33 so với P. Phần tăng thêm gồm việc mã hóa giá trị tìm kiếm (D) hoặc tính HMAC (H), và giải mã `citizenId` của kết quả ở client. R chậm ×153,97 (162,534 ms mỗi lần tra cứu), với CI95 rất rộng (±79,893 ms) vì vị trí của nhân viên cần tìm trong collection thay đổi theo từng lần. Theo thiết kế của phép tra cứu, chi phí của R tăng tuyến tính theo kích thước collection; thí nghiệm chỉ đo ở 10.000 document. R vì vậy không dùng được cho tra cứu trực tuyến theo trường mã hóa.

Về lưu trữ, mã hóa ba trường làm document tăng từ 295 lên 539 byte (+82,7% dung lượng dữ liệu). Mỗi ciphertext mang thêm byte đánh dấu, keyId, IV và HMAC, và được bọc thành BSON Binary. H lớn thêm (602 byte) do có trường tag. Mức tăng kích thước này là cơ sở của giả thuyết đã nêu ở mục 4.3.3 và 5.3.3 về W7 (aggregation) chậm hơn ở C4.

### 6.1.3. Rò rỉ tần suất

Với trường `salary`, thí nghiệm mô phỏng kẻ có bản sao dữ liệu và một tập dữ liệu phụ trợ về phân phối lương. Phép tấn công xếp các lớp ciphertext theo tần suất, rồi ghép với các mức lương xếp theo tần suất trong dữ liệu phụ trợ (`run-encrypted-query.mjs:69–90`). Có hai loại dữ liệu phụ trợ:

- **Chính xác:** chính phân phối lương thật của dataset.
- **Độc lập:** một mẫu 10.000 lương sinh từ seed khác, cùng quy tắc sinh.

Mức "đoán mù" là tỷ lệ của mức lương phổ biến nhất trong dữ liệu phụ trợ, tức tỷ lệ đúng nếu luôn đoán mức đó.

*Bảng 6.2. Tấn công phân tích tần suất trên trường `salary`*

| Phương án | Ciphertext khác nhau | Mức lương thật | Khôi phục – phụ trợ chính xác | Đoán mù (phụ trợ chính xác) | Khôi phục – phụ trợ độc lập | Đoán mù (phụ trợ độc lập) |
|---|---|---|---|---|---|---|
| D – Deterministic | 20 | 20 | 100,00% | 5,41% | 0,00% | 5,59% |
| R – Randomized | 10.000 | 20 | 0,00% | 5,41% | 0,02% (2 bản ghi) | 5,59% |

*Ghi chú Bảng 6.2.* Nguồn: `encrypted-query.json`, khóa `leakage` [E4]. Bảng 6.11 của v3.0 chỉ có một cột đoán mù 5,41%; tệp nguồn ghi hai mức khác nhau cho hai loại dữ liệu phụ trợ.

[Hình 6.3. Tỷ lệ bản ghi bị khôi phục mức lương bằng phân tích tần suất — dùng lại Hình 6.7 của v3.0]

Deterministic biến 10.000 mức lương thành đúng 20 ciphertext khác nhau, bằng số mức lương thật, nên phân phối tần suất lộ nguyên vẹn. Với dữ liệu phụ trợ chính xác, phép tấn công khôi phục 100,00% bản ghi. Randomized tạo 10.000 ciphertext khác nhau, và tỷ lệ khôi phục là 0,00% với phụ trợ chính xác, 0,02% với phụ trợ độc lập. Kết quả phù hợp với Naveed và cộng sự [22]: mức rò rỉ của deterministic phụ thuộc vào số giá trị khác nhau của trường và chất lượng dữ liệu phụ trợ.

Con số 0,00% của D với phụ trợ độc lập cần đọc thận trọng:

- Dataset sinh lương phân bố đều trên 20 mức (`scripts/lib/dataset.mjs:24,33`). Khi tần suất của các mức gần bằng nhau, thứ hạng tần suất trong mẫu độc lập gần như ngẫu nhiên so với mẫu thật.
- Theo suy luận (không đo), nếu phép ghép thứ hạng gần như một hoán vị ngẫu nhiên của 20 mức, tỷ lệ khôi phục kỳ vọng khoảng 5%, và xác suất không ghép đúng mức nào khoảng 37% (≈ 1/e). 0,00% là kết quả của một lần thử, không phải mức bảo vệ được bảo đảm.
- Phân bố đều là trường hợp thuận lợi nhất cho deterministic. Với phân bố lương lệch, thứ hạng tần suất ổn định hơn giữa các mẫu, và tỷ lệ khôi phục với dữ liệu phụ trợ công khai có thể cao hơn nhiều. Lab chưa đo trường hợp này.

Kết quả của E4 cho thấy chọn chế độ mã hóa theo đặc điểm của từng trường. `citizenId` là duy nhất: deterministic tạo 10.000 ciphertext khác nhau cho 10.000 giá trị (`citizenIdDeterministicDistinct`), nên chỉ lộ quan hệ bằng nhau. `salary` có ít giá trị khác nhau, nên deterministic làm lộ phân phối. Quy tắc chọn chế độ được tổng hợp ở mục 6.4.3.

## 6.2. Xoay vòng CMK và crypto-shredding

Thí nghiệm E5 dùng các key vault riêng trên server C4. CMK được sinh ngẫu nhiên trong bộ nhớ, không ghi ra đĩa, với KMS loại `local` chỉ dùng trong lab [E5]:

- **K1 – xoay vòng CMK.** Tạo 10 DEK bọc bởi CMK v1, mã hóa 1.000 document, rồi gọi `rewrapManyDataKey` sang CMK v2.
- **K2 – crypto-shredding.** Mỗi chủ thể dữ liệu (100 nhân viên) có một DEK riêng. Xóa DEK của một nhân viên rồi dùng một client mới giải mã toàn bộ.
- **K3 – cache DEK.** Kiểm một instance `ClientEncryption` đã dùng DEK trước khi DEK bị xóa.

*Bảng 6.3. Kết quả thí nghiệm quản lý khóa*

| Kiểm tra | Kết quả |
|---|---|
| K1 – Số DEK được bọc lại và thời gian | 10/10 DEK trong 2,73 ms |
| K1 – Ciphertext trong collection sau xoay vòng | Giữ nguyên từng byte |
| K1 – Key material đã bọc trong key vault | Đã thay đổi; provider = `local:v2` |
| K1 – Giải mã với client chỉ cấu hình CMK v2 | 1.000/1.000 document |
| K1 – Giải mã với client chỉ cấu hình CMK v1 | 0/1.000 document; lỗi "KMS provider `local:v2` is not configured" |
| K2 – Xóa DEK của EMP000007 | `deletedCount` = 1; 0,88 ms; ciphertext vẫn còn trong collection |
| K2 – Client mới sau khi xóa | 99 chủ thể đọc được; 1 không giải mã được (EMP000007), lỗi "not all keys requested were satisfied" |
| K3 – Instance cũ ngay sau khi xóa DEK | Vẫn giải mã được |
| K3 – Instance mới sau khi xóa DEK | Không giải mã được |

*Ghi chú Bảng 6.3.* Nguồn: `MongoDB/benchmark/extension/key-management/key-management.json` [E5].

**K1.** Đổi CMK chỉ ghi lại các DEK trong key vault; ciphertext trong collection không đổi từng byte. Đây là đặc điểm của mã hóa phong bì: chi phí xoay vòng gắn với số DEK chứ không với khối lượng dữ liệu. Thí nghiệm chỉ đo với 10 DEK, nên không có số đo về chi phí ở quy mô lớn hơn. Sau xoay vòng, key document trỏ tới provider `local:v2`, nên client chỉ cấu hình CMK v1 không giải mã được document nào. Điều này đáp ứng yêu cầu giới hạn thời gian sử dụng khóa của NIST SP 800-57 [29], với điều kiện CMK v1 được thu hồi khỏi mọi client.

**K2.** Crypto-shredding là một cách "xóa" dữ liệu đã lan vào backup: ciphertext vẫn còn, nhưng client mới không giải mã được. Điều kiện là mọi bản sao của key vault, kể cả backup của key vault, cũng phải xóa DEK đó. Lab không kiểm điều kiện này.

**K3.** Instance đã nạp DEK vẫn giải mã được ngay sau khi DEK bị xóa, còn instance mới thì không. Tệp kết quả giải thích hiện tượng bằng cache DEK của libmongocrypt; thí nghiệm không đo thời gian sống của cache. Vì vậy quy trình xóa dữ liệu cá nhân phải tính tới cache, ví dụ khởi động lại các tiến trình ứng dụng sau khi xóa DEK.

K2 và K3 dùng DEK theo chủ thể. Ở C4 và C5, lab dùng một DEK chung cho cả ba trường. Mục 5.4.3 đã nêu rằng DEK riêng theo chủ thể tự nó không chặn tráo ciphertext nếu ứng dụng không kiểm keyId.

## 6.3. Replica set: keyFile, TLS nội bộ và write concern

### 6.3.1. Thiết kế

Các thí nghiệm trước dùng một `mongod` standalone. Production thường chạy replica set, và Queryable Encryption chỉ chạy trên replica set hoặc sharded cluster ([QE limitations v8.0](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/reference/limitations/)). Thí nghiệm E6 dựng replica set `rs0` gồm ba node, `mongo1` ưu tiên làm primary [E6]:

- **Một Docker host.** Ba node chạy trên cùng một máy. Mỗi node có giới hạn 2 CPU và 4 GiB như C0–C5 (`docker/rs/compose.yml`).
- **Cấu hình `mongod`** (`docker/rs/mongod.conf`): `requireTLS`, `disabledProtocols: TLS1_0,TLS1_1`, `authorization: enabled`, `javascriptEnabled: false`, và `keyFile` cho xác thực giữa các thành viên.
- **Chứng chỉ thành viên:** một chứng chỉ có SAN cho `mongo1`–`mongo3`, `localhost`, `127.0.0.1`, và EKU `serverAuth`, `clientAuth`, dùng cho cả kết nối client–server lẫn kết nối giữa các thành viên (`scripts/certs/generate-certs.mjs:106–117`).
- **Khởi tạo:** cụm dùng localhost exception đúng một lần, để chạy `rs.initiate` và tạo user đầu tiên; sau đó mọi kết nối đều phải xác thực (`scripts/rs-lab.mjs`).
- **Tài khoản ứng dụng:** role `qe_application` có `find`, `insert`, `update`, `remove`, `listCollections`, `listIndexes` trên database `crypto_rs`, và `find` trên key vault.

### 6.3.2. Kiểm thử bảo mật của replica set

*Bảng 6.4. Kiểm thử bảo mật của replica set*

| ID | Kỳ vọng | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| RS01 | 3 thành viên khỏe; mỗi node bật keyFile + requireTLS | mongo1:27017=PRIMARY, mongo2:27017=SECONDARY, mongo3:27017=SECONDARY; keyFile+requireTLS+JS off trên 3/3 node: true | PASS |
| RS02 | Đọc không xác thực trên secondary bị từ chối | Rejected: Command find requires authentication | PASS |
| RS03 | Kết nối không TLS tới thành viên bị từ chối | Rejected: connection <monitor> to 127.0.0.1:27038 closed | PASS |
| RS04 | Xác thực nội bộ: `__system` với keyFile sai bị từ chối, keyFile đúng được chấp nhận | keyFile sai: từ chối; keyFile đúng: __system@local | PASS |
| RS05 | Ghi w:majority được sao chép tới cả hai secondary | ack w:majority sau 45.6 ms; đọc thấy trên mongo2 sau 110 ms, mongo3 sau 121 ms | PASS |
| RS06 | Secondary và oplog chỉ chứa ciphertext của trường QE | secondary: citizenId/salary subtype 6 = true; oplog (applyOps): true; __safeContent__ = 13 tag | PASS |
| RS07 | Tài khoản ứng dụng không đọc được oplog và không cấu hình lại replica set | oplog: từ chối; replSetGetConfig: từ chối | PASS |

*Ghi chú Bảng 6.4.* Nguồn: `MongoDB/benchmark/extension/replica-qe/replica-qe.json`, khóa `security` [E6]. Cột kết quả trích nguyên văn đầu ra của script. RS01–RS07 chạy sau phần đo QE và write concern, trên cùng cụm (`run-replica-qe.mjs:355–357`).

Cả 7/7 ca đạt. Ba ca cần bàn thêm.

**RS04.** Nội dung keyFile là mật khẩu của tài khoản nội bộ `__system`, tài khoản có toàn quyền trên cụm. keyFile vì vậy phải được bảo vệ như mật khẩu `root`. Tài liệu MongoDB khuyến nghị xác thực thành viên bằng X.509 cho production [7].

**RS06.** Dữ liệu QE vẫn là ciphertext trên secondary và trong oplog. Các insert QE xuất hiện trong oplog dưới dạng `applyOps`. Một cách giải thích là server ghi document và metadata của QE trong cùng một transaction nội bộ; lab không kiểm riêng cơ chế này. Hệ quả rộng hơn: mọi trường không được mã hóa ở client sẽ được nhân bản dạng rõ ra mọi node, mọi oplog và mọi backup.

**RS05.** Ca này chỉ kiểm bản ghi w:majority cuối cùng đọc được trên cả hai secondary. Ba con số thời gian trong cột kết quả không phải độ trễ sao chép, vì cách đo (`run-replica-qe.mjs:132–149`):

- Mốc thời gian bắt đầu trước khi mở kết nối mới tới primary, nên 45,6 ms gồm cả thời gian bắt tay TLS và xác thực SCRAM, không chỉ thời gian ghi.
- Mỗi secondary được kiểm bằng một kết nối mới, thăm dò 50 ms một lần. mongo3 chỉ được kiểm sau khi mongo2 đã thấy bản ghi.
- 110,3 ms và 121,4 ms vì vậy là cận trên gồm cả thời gian mở kết nối và chu kỳ thăm dò.

Độ trễ của ghi w:majority được đo riêng ở mục 6.3.3. Tài liệu MongoDB nêu rằng w:majority bảo đảm bản ghi đã bền vững trên đa số thành viên, không bảo đảm bản ghi đã hiển thị cho mọi lần đọc trên secondary ngay khi ack [CẦN KIỂM CHỨNG: chưa mở trang Write Concern v8.0 để dẫn nguồn]. RS05 không đủ chính xác để định lượng khoảng chênh này.

### 6.3.3. Chi phí của write concern

*Bảng 6.5. Độ trễ insert theo write concern trên replica set*

| Write concern | Số thao tác | Trung bình (ms) | p50 (ms) | p95 (ms) |
|---|---|---|---|---|
| w:1 | 2.500 | 0,8662 | 0,7532 | 1,4212 |
| w:majority | 2.500 | 6,5266 | 5,6079 | 10,9941 |

*Ghi chú Bảng 6.5.* Nguồn: `replica-qe.json`, khóa `writeConcern` [E6]. Mỗi thao tác chèn một document nhỏ có trường `payload` 200 byte vào collection `wc_probe`. 5 lần lặp × 500 thao tác, có warm-up. Thứ tự đo cố định w:1 → w:majority (`run-replica-qe.mjs:343–353`).

p50 của w:majority gấp khoảng 7,4 lần w:1 (5,6079 so với 0,7532 ms). w:majority bảo đảm bản ghi không bị mất khi primary gặp sự cố và failover, tức phục vụ tính toàn vẹn và tính sẵn sàng. Ba node chạy trên cùng một host, nên độ trễ mạng giữa các node gần với loopback. Trên cụm nhiều máy thật, chi phí của w:majority sẽ phụ thuộc vào độ trễ mạng giữa các node; thí nghiệm không đo trường hợp này. Kết quả này cho thấy chi phí bảo mật theo nghĩa rộng không chỉ đến từ mã hóa mà còn từ các bảo đảm về độ bền.

## 6.4. Queryable Encryption và quy tắc chọn chế độ

### 6.4.1. Thiết kế

Collection `employees_qe` được tạo bằng `createEncryptedCollection` với ba trường [E6] (`run-replica-qe.mjs:196–218`):

- `citizenId`: truy vấn bằng (equality).
- `salary`: truy vấn khoảng (range), kiểu `int`, min = 0, max = 100.000.000, sparsity = 2, trimFactor = 6.
- `bankAccount`: mã hóa, không truy vấn.
- Contention factor = 8 cho các trường có truy vấn.

Community không có tự động mã hóa cho QE, nên client mã hóa tường minh (thuật toán Indexed, Range, Unindexed) và bật `bypassQueryAnalysis`; kết quả trả về vẫn được giải mã tự động. QE được so với hai phương án trên cùng replica set:

- **P:** plaintext, có index trên `citizenId` và `salary`.
- **D:** CSFLE deterministic cho `citizenId`, randomized cho `salary` và `bankAccount`. D ở đây khác D của mục 6.1, nơi cả ba trường đều deterministic.

Mỗi phương án nạp 10.000 document theo lô 500, với write concern mặc định của replica set. Truy vấn bằng đo 5 × 1.000 lần. Truy vấn khoảng đo 5 × 100 lần, mỗi lần lấy các nhân viên có lương trong một dải 2.000.000 đồng; trung bình 1.501,3 document khớp mỗi lần. Mỗi lần truy vấn được đối chiếu đúng document (truy vấn bằng) hoặc đúng số lượng (truy vấn khoảng).

### 6.4.2. Kết quả

*Bảng 6.6. Queryable Encryption so với plaintext và deterministic CSFLE trên replica set*

| Chỉ số | P – plaintext | D – deterministic | QE |
|---|---|---|---|
| Nạp 10.000 document (doc/s) | 23.314,5 | 7.599,8 | 110,9 |
| Thời gian nạp (ms) | 428,9 | 1.315,8 | 90.172,7 |
| Insert một document, w:majority, p50 (ms) | 6,70 | 6,19 | 10,98 |
| Insert một document, w:majority, p95 (ms) | 37,87 | 12,42 | 12,21 |
| Truy vấn bằng `citizenId`, p50 (ms) | 0,557 | 0,605 | 1,128 |
| Truy vấn khoảng `salary`, p50 (ms) | 3,74 | Không hỗ trợ | 19,74 |
| Truy vấn khoảng `salary`, p95 (ms) | 4,89 | Không hỗ trợ | 43,45 |
| Dữ liệu (MB) | 2,95 | 5,39 | 48,79 (gồm ESC 7,67 và ECOC 17,16) |
| Index (MB) | 0,98 | 2,65 | 19,83 |
| Tag `__safeContent__` mỗi document | — | — | 13 |
| Khôi phục `salary` bằng phân tích tần suất (phụ trợ chính xác) | Dạng rõ | Không áp dụng (`salary` randomized) | 0,00% |

*Ghi chú Bảng 6.6.* Nguồn: `replica-qe.json`, khóa `seed`, `insertLatency`, `equality`, `range`, `storage`, `leakage` [E6]. MB = 10⁶ byte. "Dữ liệu" là `storageStats.size` (kích thước dữ liệu chưa nén), "Index" là `totalIndexSize`; cả hai không phải dung lượng trên đĩa. Dữ liệu của QE gồm collection chính (23,97 MB) và hai collection metadata ESC, ECOC. Hàng insert một document: thứ tự đo cố định P → D → QE, ngay sau pha nạp (`run-replica-qe.mjs:220–252`); chỉ dùng làm số mô tả, không kết luận nhân quả giữa P và D.

[Hình 6.4. Chi phí truy vấn và ghi của Queryable Encryption trên replica set (p50, thang log) — dùng lại Hình 6.8 của v3.0]

[Hình 6.5. Dung lượng dữ liệu, metadata và index của QE so với P và D — dùng lại Hình 6.9 của v3.0]

**Truy vấn.** Trong ba thí nghiệm của nghiên cứu, QE là phương án duy nhất vừa hỗ trợ truy vấn bằng lẫn truy vấn khoảng trên server, vừa không để lộ phân phối tần suất trước kẻ có bản sao dữ liệu. Ở lần đo này có 10.000 ciphertext `citizenId` khác nhau và 130.000 tag khác nhau, và phép tấn công tần suất với phụ trợ chính xác khôi phục 0,00% (mức đoán mù 5,41%), so với 100,00% của deterministic ở mục 6.1. Truy vấn bằng vẫn dùng index (1 key, 1 document được đọc) và p50 chỉ chậm khoảng ×2,0 so với P. Truy vấn khoảng chậm khoảng ×5,3. Một cách giải thích là client phải sinh token cho các nút của cây khoảng và server phải so khớp nhiều tag; lab không đo riêng hai phần này.

**Ghi và lưu trữ.** Cái giá của QE nằm ở phía ghi và lưu trữ:
- Nạp hàng loạt chậm hơn khoảng 210 lần so với P (90.172,7 so với 428,9 ms). Mỗi document cần mã hóa range với 13 tag, và mỗi lần ghi thêm token vào ESC và ECOC. Sau khi nạp, mỗi collection metadata có 163.150 document.
- Tổng dữ liệu logic cộng index lớn gấp khoảng 17,47 lần P (68.626.732 so với 3.928.944 byte).
- Với insert đơn lẻ, p50 của QE là 10,98 ms so với 6,70 ms của P. Hàng này đo theo thứ tự cố định nên chỉ là số mô tả.
- ECOC tăng theo số lần ghi và cần chạy `compactStructuredEncryptionData` định kỳ. Lab không đo compaction.

**Giới hạn của thí nghiệm QE:**
- Ba node chạy trên một Docker host.
- Chỉ một bộ tham số (contention factor 8, sparsity 2, trimFactor 6).
- Dùng `bypassQueryAnalysis` với mã hóa tường minh.
- 0,00% chỉ là kết quả của phép khôi phục tần suất từ một bản sao dữ liệu, với dữ liệu phụ trợ đã định. Kết quả không áp dụng cho kẻ quan sát liên tục mẫu truy cập và khối lượng kết quả; QE không che được hai thông tin này [47], [48].

### 6.4.3. Quy tắc chọn chế độ mã hóa

Ghép kết quả của mục 6.1 và 6.4 cho quy tắc chọn chế độ theo từng trường:

*Bảng 6.7. Quy tắc chọn chế độ mã hóa theo đặc điểm của trường*

| Đặc điểm của trường | Ví dụ trong SecureHR | Chế độ đề xuất | Căn cứ trong lab | Đánh đổi |
|---|---|---|---|---|
| Không cần truy vấn trên server | `bankAccount` | CSFLE randomized | R: 10.000 ciphertext khác nhau, khôi phục 0,00% | Không tra cứu được trên server |
| Định danh duy nhất, cần tra cứu bằng, tần suất ghi cao | `citizenId` | CSFLE deterministic hoặc blind index (H) | D, H: IXSCAN, ×1,16 và ×1,33 so với P | Lộ quan hệ bằng nhau. H cần quản lý thêm một khóa HMAC và một trường tag. |
| Ít giá trị khác nhau, cần truy vấn bằng hoặc khoảng | `salary` | Queryable Encryption | QE: truy vấn bằng ×2,0, khoảng ×5,3, khôi phục 0,00% với phụ trợ chính xác | Nạp chậm khoảng 210 lần, dữ liệu logic cộng index khoảng 17,47 lần; cần replica set hoặc sharded cluster; cần compaction ECOC |
| Ít giá trị khác nhau, không cần truy vấn | `salary` ở C4, C5 | CSFLE randomized | R: khôi phục 0,00% và 0,02% | Không tra cứu được trên server |
| Ít giá trị khác nhau | `salary` | **Không** dùng deterministic | D: khôi phục 100,00% với phụ trợ chính xác | — |

*Ghi chú Bảng 6.7.* Quy tắc rút ra từ một dataset 10.000 document, lương phân bố đều trên 20 mức, trên một máy. Đây là quy tắc định hướng, không phải ngưỡng định lượng.

## 6.5. Tiểu kết chương

**Về RQ3.**
- **Truy vấn trên trường mã hóa.** Randomized CSFLE bảo vệ trước DBA, server bị chiếm và bản sao đĩa (Chương 4) nhưng không cho truy vấn trên server; tra cứu bằng quét ở client chậm ×153,97. Deterministic và blind index khôi phục truy vấn bằng với chi phí nhỏ (×1,16 và ×1,33) nhưng lộ quan hệ bằng nhau. Với trường ít giá trị như `salary`, deterministic để lộ phân phối tần suất (100,00% với phụ trợ chính xác).
- **Lưu trữ.** Mã hóa ba trường làm document tăng 82,7%. QE làm dữ liệu logic cộng index tăng khoảng 17,47 lần.
- **Quản lý khóa.** Xoay vòng CMK không chạm vào ciphertext trong collection. Crypto-shredding theo chủ thể hoạt động với client mới, nhưng instance đã nạp DEK vẫn giải mã được ngay sau khi xóa.
- **Replica set.** Cụm ba node với keyFile và TLS nội bộ đạt 7/7 ca kiểm thử. Trường không mã hóa ở client được nhân bản dạng rõ ra mọi node và oplog. w:majority làm p50 của insert tăng khoảng 7,4 lần trên một host.
- **Queryable Encryption.** Hỗ trợ truy vấn bằng và khoảng mà không lộ phân phối tần suất trước kẻ có bản sao dữ liệu, đổi lại chi phí nạp và lưu trữ cao hơn nhiều và cần replica set hoặc sharded cluster.

Các kết quả này là số đo mô tả trên một máy, một dataset và một bộ tham số. Phần Kết luận dùng Bảng 6.7 cùng với Bảng 5.11 và 5.13 để đưa ra khuyến nghị chọn cấu hình theo mô hình nguy cơ.

---

## Ghi chú cho nhóm (không đưa vào Word)

**Mã bằng chứng.** E4 (truy vấn P/D/R/H), E5 (K1–K3), E6 (replica set và QE), theo ghi chú G của DE_CUONG_BAN_MOI.md. v3.0 đặt tên khác: "Thí nghiệm E3" là E4 ở đây, "E4" là E5, "E5" là E6. Khi dàn Word, không giữ cách đặt tên của v3.0.

**Đã kiểm lại từ tệp nguồn khi viết** (chỉ đọc):
- `encrypted-query.json`: mọi số của Bảng 6.1, 6.2. Thứ tự đo P → D → H → R, warm-up 50 lần (R 5 lần), tài khoản `root` (`run-encrypted-query.mjs:95–165`).
- `key-management.json`: mọi số của Bảng 6.3.
- `replica-qe.json`: mọi số của Bảng 6.4–6.6; tính lại ×2,02 (truy vấn bằng), ×5,28 (khoảng), ×210,2 (nạp), ×17,467 (dữ liệu cộng index), ×7,445 (write concern).
- `run-replica-qe.mjs`, `rs-lab.mjs`, `docker/rs/*`, `generate-certs.mjs`: thiết kế của mục 6.3.1 và 6.4.1.
- `dataset.mjs:24,33`: lương = 15.000.000 + bậc × 1.000.000, bậc lấy đều từ 0 đến 19.

**Đã sửa so với v3.0:**
- Bảng 6.11 của v3.0 ghi một mức đoán mù 5,41% cho cả hai loại phụ trợ. Tệp nguồn ghi 5,41% (phụ trợ chính xác) và 5,59% (phụ trợ độc lập). Bảng 6.2 tách thành hai cột.
- v3.0 viết "Randomized … tỷ lệ khôi phục chỉ 0,00%". Với phụ trợ độc lập, tệp ghi 0,02% (2 bản ghi).
- **RS05:** v3.0 đọc 45,6 ms và 110–121 ms như độ trễ ack và độ trễ sao chép. Mã đo cho thấy cả ba số gồm thời gian mở kết nối mới (TLS, SCRAM) và chu kỳ thăm dò 50 ms, nên chỉ là cận trên. Bản thảo không dùng các số này để định lượng.
- Thêm ghi chú: D của mục 6.1 (cả ba trường deterministic) khác D của mục 6.4 (chỉ `citizenId` deterministic).
- Hệ số thống nhất theo C.3 của đề cương: nạp khoảng 210 lần, dung lượng khoảng 17,47 lần; bỏ "khoảng 200" và "18 lần".
- "QE chỉ hoạt động trên replica set" sửa thành "replica set hoặc sharded cluster", kèm trang QE limitations v8.0.
- Hạ mức khẳng định: cơ chế `applyOps` của RS06, chi phí xoay vòng "tỷ lệ với số DEK" (chỉ đo 10 DEK), cache DEK (không đo thời gian sống), cơ chế chậm của truy vấn khoảng.
- "Áp dụng toàn bộ hardening của C5 ở tầng server" (v3.0) viết lại thành danh sách thiết lập cụ thể trong `docker/rs/mongod.conf`. Replica set không có view, `$jsonSchema` hay input guard của C5.

**Còn [cần dẫn]:**
- Mục 6.3.2, RS05: câu "w:majority không bảo đảm hiển thị ngay trên secondary" cần dẫn trang Write Concern v8.0. Mình chưa mở trang này.
- [7], [22], [29], [47], [48] giữ số tài liệu tham khảo của v3.0; cần đối chiếu lại danh mục khi ghép.

**Câu cần nhóm xác nhận:**
1. Có giữ suy luận "xác suất không ghép đúng mức nào khoảng 37% (≈ 1/e)" của v3.0 không? Đây là suy luận toán học, không phải số đo. Bản thảo đã gắn nhãn "theo suy luận, không đo".
2. Bảng 6.6 thêm các hàng thời gian nạp, p95 của insert và truy vấn khoảng so với Bảng 6.14 của v3.0. Nếu bảng quá dài, có thể bỏ hàng thời gian nạp (đã có doc/s).
3. Hàng p95 insert của P (37,87 ms) lớn hơn hẳn D và QE. Theo đề cương C.3, đây là ảnh hưởng của thứ tự đo ngay sau pha nạp. Có giữ hàng này trong bảng chính không, hay chuyển phụ lục?
4. Bảng 6.7 là bảng mới (v3.0 chỉ có đoạn văn). Nhóm có muốn giữ dạng bảng không?

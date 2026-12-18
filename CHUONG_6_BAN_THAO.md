# CHƯƠNG 6. ĐÁNH GIÁ MỞ RỘNG: TRUY VẤN TRÊN DỮ LIỆU MÃ HÓA, QUẢN LÝ KHÓA, REPLICA SET VÀ QUERYABLE ENCRYPTION

Chương 4 và 5 đánh giá các cấu hình C0–C5 trên một `mongod` standalone. C5 dừng ở CSFLE randomized với một DEK chung, nên còn ba câu hỏi: có truy vấn được trên trường đã mã hóa không, xoay và xóa khóa diễn ra thế nào, và chuyển sang replica set tốn chi phí gì.

Chương này xét ba câu hỏi đó để trả lời RQ3: khi cần truy vấn trên trường mã hóa, quản lý khóa hoặc chạy replica set, phải đánh đổi gì giữa truy vấn, lưu trữ, rò rỉ và độ bền. RQ3 là câu hỏi khám phá, không có giả thuyết định trước. Các kết quả dưới đây là số đo mô tả, không có kiểm định thống kê giữa các phương án.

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

Mỗi phương án nạp 10.000 document từ cùng seed. P, D, H đo 5 lần lặp × 1.000 lần tra cứu. R đo 5 × 5 lần, vì mỗi lần tra cứu phải giải mã nhiều document ở client. Trước mỗi lần lặp có warm-up 50 lượt (R: 5 lượt), không tính giờ. Mỗi lần tra cứu được đối chiếu đúng nhân viên. Thứ tự đo cố định P → D → H → R.

Mọi phương án dùng chung một client với tài khoản `root`, vì các collection thí nghiệm nằm ngoài quyền của tài khoản ứng dụng (`run-encrypted-query.mjs:95–98`). Điều kiện xác thực và TLS vì vậy giống nhau giữa các phương án; chi phí của hai lớp này không được đo riêng ở đây.

### 6.1.2. Hiệu năng và lưu trữ

Bảng 6.1 so bốn phương án. Hình 6.1 và 6.2 biểu diễn độ trễ tra cứu và kích thước document.

*Bảng 6.1. Tra cứu theo `citizenId` và chi phí lưu trữ của bốn phương án*

| Phương án | Độ trễ TB ± CI95 (ms) | p95 (ms) | So với P | Kế hoạch / số document đọc | avgObjSize (B) | Dữ liệu so với P |
|---|---|---|---|---|---|---|
| P – Plaintext + index | 1,056 ± 0,132 | 3,361 | ×1,00 | IXSCAN / 1 | 295 | 0,0% |
| D – CSFLE deterministic + index | 1,222 ± 0,105 | 4,495 | ×1,16 | IXSCAN / 1 | 539 | +82,7% |
| H – CSFLE randomized + HMAC blind index | 1,402 ± 0,223 | 5,497 | ×1,33 | IXSCAN / 1 | 602 | +104,1% |
| R – CSFLE randomized (C4), quét ở client | 162,534 ± 79,893 | 296,425 | ×153,97 | COLLSCAN, giải mã ở client / ≈ N/2 | 539 | +82,7% |

*Ghi chú Bảng 6.1.* Nguồn: `MongoDB/benchmark/extension/encrypted-query/encrypted-query.json`, khóa `rows`, `queryPlans`, `storage` [E4]. CI95 là nửa độ rộng của trung bình theo phân phối t (df = 4) trên 5 giá trị trung bình theo lần lặp. Kế hoạch của P, D, H lấy từ một `explain` mẫu cho mỗi phương án. Với R, "COLLSCAN" và "≈ N/2" là nhãn ghi trong script, không phải kết quả `explain`. Tổng kích thước index của mỗi collection, gồm cả index `_id`: P 139.264 B, D 991.232 B, H 589.824 B, R 4.096 B.

[Hình 6.1. Độ trễ tra cứu theo `citizenId` của bốn phương án (thang log) — dùng lại Hình 6.5 của v3.0]

[Hình 6.2. Kích thước document trung bình theo phương án — dùng lại Hình 6.6 của v3.0]

D và H giữ được truy vấn dùng index (IXSCAN, 1 document được đọc trong lượt `explain` mẫu), với độ trễ trung bình ×1,16 và ×1,33 so với P. Đường đo của hai phương án này có thêm bước mã hóa giá trị tìm kiếm (D) hoặc tính HMAC (H), và bước giải mã `citizenId` ở client. Lab không đo riêng từng bước.

R chậm ×153,97 (162,534 ms mỗi lần tra cứu), và CI95 rất rộng (±79,893 ms). Một cách giải thích là số document phải giải mã phụ thuộc vị trí của nhân viên cần tìm; lab không ghi lại số này. Theo thuật toán, số document phải duyệt trong trường hợp xấu nhất bằng kích thước collection, nên chi phí của R sẽ tăng khi dữ liệu lớn lên. Thí nghiệm chỉ đo ở 10.000 document. R có phù hợp cho tra cứu trực tuyến hay không tùy ngân sách độ trễ và quy mô dữ liệu.

Về lưu trữ, mã hóa ba trường làm document trung bình tăng từ 295 lên 539 byte (+82,7% kích thước dữ liệu chưa nén). Theo định dạng CSFLE, mỗi ciphertext mang thêm metadata (loại mã hóa, keyId), IV và HMAC; kích thước từng phần không được đo riêng. H lớn thêm (602 byte) do có trường tag. Index cũng lớn hơn: tổng index của D gấp khoảng 7,1 lần P, của H gấp khoảng 4,2 lần P. Mức tăng kích thước document là cơ sở của giả thuyết đã nêu ở mục 4.3.3 và 5.3.3 về W7 (aggregation) chậm hơn ở C4.

### 6.1.3. Rò rỉ tần suất

Với trường `salary`, thí nghiệm mô phỏng kẻ có bản sao dữ liệu và một tập dữ liệu phụ trợ về phân phối lương. Phép tấn công xếp các lớp ciphertext theo tần suất, rồi ghép với các mức lương xếp theo tần suất trong dữ liệu phụ trợ (`run-encrypted-query.mjs:69–90`). Có hai loại dữ liệu phụ trợ:

- **Chính xác:** chính phân phối lương thật của dataset.
- **Độc lập:** một mẫu 10.000 lương sinh từ seed khác, cùng quy tắc sinh.

Mức "đoán mù" là tỷ lệ của mức lương phổ biến nhất trong dữ liệu phụ trợ, tức tỷ lệ đúng nếu luôn đoán mức đó. Kết quả ở Bảng 6.2 và Hình 6.3.

*Bảng 6.2. Tấn công phân tích tần suất trên trường `salary`*

| Phương án | Ciphertext khác nhau | Mức lương thật | Khôi phục – phụ trợ chính xác | Đoán mù (phụ trợ chính xác) | Khôi phục – phụ trợ độc lập | Đoán mù (phụ trợ độc lập) |
|---|---|---|---|---|---|---|
| D – Deterministic | 20 | 20 | 100,00% | 5,41% | 0,00% | 5,59% |
| R – Randomized | 10.000 | 20 | 0,00% | 5,41% | 0,02% (2 bản ghi) | 5,59% |

*Ghi chú Bảng 6.2.* Nguồn: `encrypted-query.json`, khóa `leakage` [E4]. Tệp nguồn ghi hai mức đoán mù khác nhau cho hai loại dữ liệu phụ trợ.

[Hình 6.3. Tỷ lệ bản ghi bị khôi phục mức lương bằng phân tích tần suất — dùng lại Hình 6.7 của v3.0]

Deterministic biến 10.000 mức lương thành đúng 20 ciphertext khác nhau, bằng số mức lương thật, nên phân phối tần suất lộ nguyên vẹn. Với dữ liệu phụ trợ chính xác, phép tấn công khôi phục 100,00% bản ghi. Randomized tạo 10.000 ciphertext khác nhau, và tỷ lệ khôi phục là 0,00% với phụ trợ chính xác, 0,02% với phụ trợ độc lập. Hai bản ghi trúng là do ngẫu nhiên: mọi ciphertext chỉ xuất hiện một lần, nên phép tấn công chỉ gán 20 mức lương cho 20 ciphertext đứng đầu danh sách. Cả hai tỷ lệ đều thấp hơn nhiều so với mức đoán mù. Kết quả phù hợp với Naveed và cộng sự [22]: mức rò rỉ của deterministic phụ thuộc vào số giá trị khác nhau của trường và chất lượng dữ liệu phụ trợ.

Con số 0,00% của D với phụ trợ độc lập cần đọc thận trọng:

- Dataset sinh lương phân bố đều trên 20 mức (`scripts/lib/dataset.mjs:24,33`). Khi tần suất của các mức gần bằng nhau, thứ hạng tần suất trong mẫu độc lập gần như ngẫu nhiên so với mẫu thật.
- Theo suy luận (không đo), nếu phép ghép thứ hạng gần như một hoán vị ngẫu nhiên của 20 mức, tỷ lệ khôi phục kỳ vọng khoảng 5%, và xác suất không ghép đúng mức nào khoảng 37% (≈ 1/e). 0,00% là kết quả của một lần thử, không phải mức bảo vệ được bảo đảm.
- Phân bố đều có thể là trường hợp thuận lợi cho deterministic, vì tần suất của các mức sát nhau. Với phân bố lương lệch, thứ hạng tần suất có thể ổn định hơn giữa các mẫu, và tỷ lệ khôi phục với dữ liệu phụ trợ độc lập có thể cao hơn. Đây là giả thuyết; lab chưa đo trường hợp này.

Kết quả của E4 cho thấy nên chọn chế độ mã hóa theo đặc điểm của từng trường. `citizenId` là duy nhất: deterministic tạo 10.000 ciphertext khác nhau cho 10.000 giá trị (`citizenIdDeterministicDistinct`), nên phép tấn công tần suất không có tín hiệu để khai thác. Deterministic vẫn để lộ quan hệ bằng nhau giữa các giá trị. `salary` có ít giá trị khác nhau, nên deterministic làm lộ phân phối. Quy tắc chọn chế độ được tổng hợp ở mục 6.4.3.

## 6.2. Xoay vòng CMK và crypto-shredding

Thí nghiệm E5 dùng các key vault riêng trên server C4. CMK được sinh ngẫu nhiên trong bộ nhớ, không ghi ra đĩa, với KMS loại `local` chỉ dùng trong lab [E5]:

- **K1 – xoay vòng CMK.** Tạo 10 DEK bọc bởi CMK v1, mã hóa 1.000 document, rồi gọi `rewrapManyDataKey` sang CMK v2.
- **K2 – crypto-shredding.** Mỗi chủ thể dữ liệu (100 nhân viên) có một DEK riêng. Xóa DEK của một nhân viên rồi dùng một client mới giải mã toàn bộ.
- **K3 – cache DEK.** Kiểm một instance `ClientEncryption` đã dùng DEK trước khi DEK bị xóa.

Bảng 6.3 ghi kết quả của ba phép thử.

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

**K1.** Đổi CMK chỉ ghi lại các DEK trong key vault; ciphertext trong collection không đổi từng byte. Đây là đặc điểm của mã hóa phong bì: chi phí xoay vòng gắn với số DEK chứ không với khối lượng dữ liệu. Thí nghiệm chỉ đo với 10 DEK, nên không có số đo về chi phí ở quy mô lớn hơn. Sau xoay vòng, key document trỏ tới provider `local:v2`, nên client chỉ cấu hình CMK v1 không giải mã được document nào. Xoay vòng CMK phục vụ yêu cầu giới hạn thời gian sử dụng khóa của NIST SP 800-57 [29], với điều kiện CMK v1 được thu hồi khỏi mọi client.

**K2.** Crypto-shredding là một cách "xóa" dữ liệu đã lan vào backup: ciphertext vẫn còn, nhưng client mới không giải mã được. Điều kiện là mọi bản sao của key vault, kể cả backup của key vault, cũng phải xóa DEK đó. Lab không kiểm điều kiện này. Nếu dùng phương án H của mục 6.1, trường `citizenIdTag` không phụ thuộc DEK, nên xóa DEK không xóa được tag; người có khóa HMAC vẫn kiểm được một `citizenId` cho trước có trong dữ liệu hay không. Ý này suy ra từ thiết kế của H, chưa thử trong lab.

**K3.** Instance đã nạp DEK vẫn giải mã được ngay sau khi DEK bị xóa, còn instance mới thì không. Tệp kết quả giải thích hiện tượng bằng cache DEK của libmongocrypt; thí nghiệm không đo thời gian sống của cache. Vì vậy quy trình xóa dữ liệu cá nhân phải tính tới cache, ví dụ khởi động lại các tiến trình ứng dụng sau khi xóa DEK.

K2 và K3 dùng DEK theo chủ thể. Ở C4 và C5, lab dùng một DEK chung cho cả ba trường. Mục 5.4.3 đã nêu rằng DEK riêng theo chủ thể tự nó không chặn tráo ciphertext nếu ứng dụng không kiểm keyId.

## 6.3. Replica set: keyFile, TLS nội bộ và write concern

### 6.3.1. Thiết kế

Các thí nghiệm trước dùng một `mongod` standalone. Production thường chạy replica set, và Queryable Encryption chỉ chạy trên replica set hoặc sharded cluster ([QE limitations v8.0](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/reference/limitations/)). Thí nghiệm E6 dựng replica set `rs0` gồm ba node, `mongo1` ưu tiên làm primary [E6]:

- **Một Docker host.** Ba node chạy trên cùng một máy. Mỗi node có giới hạn 2 CPU và 4 GiB như C0–C5 (`docker/rs/compose.yml`).
- **Cấu hình `mongod`** (`docker/rs/mongod.conf`): `requireTLS`, `disabledProtocols: TLS1_0,TLS1_1`, `authorization: enabled`, `javascriptEnabled: false`, và `keyFile` cho xác thực giữa các thành viên. Như C5, `allowConnectionsWithoutCertificates: true`, nên client không bắt buộc có chứng chỉ.
- **Chứng chỉ thành viên:** một chứng chỉ có SAN cho `mongo1`–`mongo3`, `localhost`, `127.0.0.1`, và EKU `serverAuth`, `clientAuth`, dùng cho cả kết nối client–server lẫn kết nối giữa các thành viên (`scripts/certs/generate-certs.mjs:106–117`).
- **Khởi tạo:** cụm dùng localhost exception đúng một lần, để chạy `rs.initiate` và tạo user đầu tiên; sau đó mọi kết nối đều phải xác thực (`scripts/rs-lab.mjs`).
- **Tài khoản ứng dụng:** role `qe_application` có `find`, `insert`, `update`, `remove`, `listCollections`, `listIndexes` trên database `crypto_rs`, và `find` trên key vault. Tài khoản này chỉ dùng trong ca RS07; các phép đo hiệu năng ở mục 6.3.3 và 6.4 dùng tài khoản `root` (`run-replica-qe.mjs:179–189`).

### 6.3.2. Kiểm thử bảo mật của replica set

Bảy ca RS01–RS07 kiểm xác thực, TLS, sao chép và phân quyền của cụm (Bảng 6.4).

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

*Ghi chú Bảng 6.4.* Nguồn: `MongoDB/benchmark/extension/replica-qe/replica-qe.json`, khóa `security` [E6]. Cột kết quả trích nguyên văn đầu ra của script, nên giữ dấu chấm thập phân (45.6 ms). Cột kỳ vọng của RS05 bỏ cụm "(đo độ trễ áp dụng)" có trong tệp nguồn, vì cách đo không cho độ trễ này (xem bên dưới). RS01–RS07 chạy sau phần đo QE và write concern, trên cùng cụm (`run-replica-qe.mjs:355–357`).

Cả 7/7 ca đạt. Ba ca cần bàn thêm.

**RS04.** Nội dung keyFile là mật khẩu của tài khoản nội bộ `__system`, tài khoản có toàn quyền trên cụm. keyFile vì vậy phải được bảo vệ như mật khẩu `root`. Tài liệu MongoDB khuyến nghị xác thực thành viên bằng X.509 cho production [7].

**RS06.** Trên secondary được kiểm và trong oplog, các trường QE vẫn là ciphertext. Các insert QE xuất hiện trong oplog dưới dạng `applyOps`. Một cách giải thích là server ghi document và metadata của QE trong cùng một transaction nội bộ; lab không kiểm riêng cơ chế này. Hệ quả theo cơ chế nhân bản: trường nào không được mã hóa ở client thì nằm dạng rõ trên các node và trong oplog, vì replica set sao chép đúng dữ liệu mà primary nhận.

**RS05.** Ca này chỉ kiểm bản ghi w:majority đọc được trên cả hai secondary. Ba con số thời gian không phải độ trễ ack hay độ trễ sao chép. Cả ba tính từ một mốc chung, đặt trước khi mở kết nối tới primary (`run-replica-qe.mjs:132–149`):

- 45,6 ms gồm thời gian mở kết nối (bắt tay TLS, xác thực SCRAM), ghi với w:majority, rồi đóng kết nối.
- 110,3 ms và 121,4 ms là thời điểm script nhìn thấy bản ghi trên mongo2 và mongo3. Mỗi secondary được đọc qua một kết nối mới, và mongo3 chỉ được kiểm sau khi kiểm xong mongo2.
- Script đọc ngay sau khi kết nối, và chỉ chờ 50 ms sau mỗi lần chưa thấy bản ghi. Tệp kết quả không lưu số lần đọc, nên không tách được thời gian chờ.

Độ trễ của ghi w:majority được đo riêng ở mục 6.3.3. Theo tài liệu MongoDB, w:majority xác nhận rằng đa số thành viên có quyền bầu và chứa dữ liệu đã ghi bền vững thay đổi vào oplog cục bộ. Các thành viên áp dụng thay đổi đó sau, theo cách bất đồng bộ. Vì vậy truy vấn trên secondary ngay sau khi ack có thể chưa thấy bản ghi; ứng dụng cần đọc ngay thì dùng causally consistent session ([Write Concern v8.0](https://www.mongodb.com/docs/v8.0/reference/write-concern/)). RS05 không định lượng được khoảng chênh này.

### 6.3.3. Chi phí của write concern

Bảng 6.5 so độ trễ insert giữa w:1 và w:majority.

*Bảng 6.5. Độ trễ insert theo write concern trên replica set*

| Write concern | Số thao tác | Trung bình (ms) | p50 (ms) | p95 (ms) |
|---|---|---|---|---|
| w:1 | 2.500 | 0,8662 | 0,7532 | 1,4212 |
| w:majority | 2.500 | 6,5266 | 5,6079 | 10,9941 |

*Ghi chú Bảng 6.5.* Nguồn: `replica-qe.json`, khóa `writeConcern` [E6]. Mỗi thao tác chèn một document có trường `payload` dài 200 byte, cùng vài trường nhỏ khác, vào collection `wc_probe`. 5 lần lặp × 500 thao tác, mỗi lần lặp có 20 lượt warm-up. Thứ tự đo cố định w:1 → w:majority, hai pha ghi vào cùng một collection (`run-replica-qe.mjs:343–353`).

Trong lượt đo này, p50 của w:majority gấp khoảng 7,4 lần w:1 (5,6079 so với 0,7532 ms). Đổi lại là độ bền: với w:1, dữ liệu có thể bị rollback nếu primary ngừng vai trò trước khi bản ghi tới secondary; với w:majority, server chỉ ack khi đa số thành viên đã ghi bền vững vào oplog ([Write Concern v8.0](https://www.mongodb.com/docs/v8.0/reference/write-concern/)). Lab không chạy failover để kiểm điều này. Ba node nằm trên cùng một host, nên phép đo không gồm độ trễ mạng giữa các máy; chi phí trên cụm nhiều máy chưa được đo. Kết quả cho thấy chi phí của một cấu hình an toàn không chỉ đến từ mã hóa mà còn từ các bảo đảm về độ bền.

## 6.4. Queryable Encryption và quy tắc chọn chế độ

### 6.4.1. Thiết kế

Collection `employees_qe` được tạo bằng `createEncryptedCollection` với ba trường [E6] (`run-replica-qe.mjs:196–218`):

- `citizenId`: truy vấn bằng (equality).
- `salary`: truy vấn khoảng (range), kiểu `int`, min = 0, max = 100.000.000, sparsity = 2, trimFactor = 6.
- `bankAccount`: mã hóa, không truy vấn.
- Contention factor = 8 cho các trường có truy vấn.

Community không có tự động mã hóa cho QE, nên client mã hóa tường minh (thuật toán Indexed, Range, Unindexed) và bật `bypassQueryAnalysis`; kết quả trả về vẫn được giải mã tự động. Nhờ cách này, lab chạy được cả truy vấn bằng và truy vấn khoảng của QE trên bản Community 8.0.13. QE được so với hai phương án trên cùng replica set:

- **P:** plaintext, có index trên `citizenId` và `salary`.
- **D:** CSFLE deterministic cho `citizenId`, randomized cho `salary` và `bankAccount`. D ở đây khác D của mục 6.1, nơi cả ba trường đều deterministic.

Mỗi phương án nạp 10.000 document theo lô 500, với write concern mặc định của replica set. Insert đơn lẻ đo 5 × 500 lần, sau khi đã nạp cả ba phương án và tạo index cho P, D. Truy vấn bằng đo 5 × 1.000 lần. Truy vấn khoảng đo 5 × 100 lần, mỗi lần lấy các nhân viên có lương trong một dải rộng 2.000.000 đồng, tính cả hai đầu; trong 50 dải đầu tiên, trung bình có 1.501,3 document khớp. Mỗi lần truy vấn được đối chiếu đúng document (truy vấn bằng) hoặc đúng số lượng (truy vấn khoảng).

### 6.4.2. Kết quả

Bảng 6.6 so ba phương án. Hình 6.4 và 6.5 biểu diễn phần độ trễ và phần lưu trữ.

*Bảng 6.6. Queryable Encryption so với plaintext và deterministic CSFLE trên replica set*

| Chỉ số | P – plaintext | D – deterministic | QE |
|---|---|---|---|
| Nạp 10.000 document (doc/s) | 23.314,5 | 7.599,8 | 110,9 |
| Insert một document, w:majority, p50 (ms) | 6,70 | 6,19 | 10,98 |
| Insert một document, w:majority, p95 (ms) | 37,87 | 12,42 | 12,21 |
| Truy vấn bằng `citizenId`, p50 (ms) | 0,557 | 0,605 | 1,128 |
| Truy vấn khoảng `salary`, p50 (ms) | 3,74 | Không hỗ trợ | 19,74 |
| Truy vấn khoảng `salary`, p95 (ms) | 4,89 | Không hỗ trợ | 43,45 |
| Dữ liệu (MB) | 2,95 | 5,39 | 48,79 (gồm ESC 7,67 và ECOC 17,16) |
| Index (MB) | 0,98 | 2,65 | 19,83 |
| Số tag `__safeContent__` trung bình mỗi document | — | — | 13 |
| Khôi phục `salary` bằng phân tích tần suất (phụ trợ chính xác) | Dạng rõ | Không áp dụng (`salary` randomized) | 0,00% |

*Ghi chú Bảng 6.6.* Nguồn: `replica-qe.json`, khóa `seed`, `insertLatency`, `equality`, `range`, `storage`, `leakage` [E6]. MB = 10⁶ byte.
- **Lưu trữ.** "Dữ liệu" là `storageStats.size`, kích thước chưa nén. "Index" là `totalIndexSize`, kích thước index do server báo cáo. Tổng hai số là chỉ số để so sánh các phương án, không phải dung lượng collection trên đĩa. Dữ liệu của QE gồm collection chính (23,97 MB) và hai collection metadata ESC, ECOC. Số liệu lấy ở cuối phần đo QE, sau khi đã chèn rồi xóa các bản ghi thử của phép đo insert (xem phần diễn giải).
- **Insert một document.** Thứ tự đo cố định P → D → QE (`run-replica-qe.mjs:242–252`). Thiết kế này không xác định được vì sao p95 của P cao, nên hai hàng insert chỉ là số mô tả.
- **Truy vấn khoảng.** Thời gian đo gồm cả bước script đếm lại số kết quả đúng ở client, như nhau cho P và QE.

[Hình 6.4. Chi phí truy vấn và ghi của Queryable Encryption trên replica set (p50, thang log) — dùng lại Hình 6.8 của v3.0]

[Hình 6.5. Dung lượng dữ liệu, metadata và index của QE so với P và D — dùng lại Hình 6.9 của v3.0]

**Truy vấn.** Trong các phương án đã thử ở Bảng 6.1 và 6.6, QE là phương án mã hóa duy nhất thực thi được cả truy vấn bằng lẫn truy vấn khoảng trên server. Với bản sao tĩnh của dữ liệu và phụ trợ chính xác, phép tấn công tần suất không khôi phục được bản ghi `salary` nào (0,00%, mức đoán mù 5,41%), so với 100,00% của deterministic ở mục 6.1. Lần đo này có 10.000 ciphertext `citizenId` khác nhau và 130.000 tag khác nhau.

p50 của truy vấn bằng gấp khoảng 2,0 lần P; trong lượt `explain` mẫu, truy vấn vẫn chỉ đọc 1 key và 1 document. p50 của truy vấn khoảng gấp khoảng 5,3 lần P. Một cách giải thích là client phải sinh token cho các nút của cây khoảng và server phải so khớp nhiều tag; lab không đo riêng hai phần này.

**Ghi và lưu trữ.** Chi phí lớn nhất của QE nằm ở phía ghi và lưu trữ:

- **Nạp hàng loạt.** Thời gian nạp gấp khoảng 210 lần P (90.172,7 so với 428,9 ms). Đường đo gồm mã hóa ở client, sinh trung bình 13 tag mỗi document, và ghi thêm vào ESC, ECOC ở server. Lab không tách đóng góp của từng phần.
- **Lưu trữ.** Tổng kích thước dữ liệu chưa nén cộng index gấp khoảng 17,47 lần P (68.626.732 so với 3.928.944 byte).
- **Metadata không giảm khi xóa document.** Tại thời điểm lấy số liệu, ESC và ECOC mỗi collection có 163.150 document. Con số này đúng bằng 12.550 × 13, tức gồm cả 2.550 bản ghi thử đã chèn rồi xóa ở phép đo insert, không chỉ 10.000 bản ghi còn lại. Nếu quy metadata về 10.000 document theo tỷ lệ, tỷ số lưu trữ còn khoảng 16,2 lần. Đây là ước tính, không phải số đo.
- **So với tài liệu.** MongoDB nêu mức 2–3 lần dung lượng cho collection mã hóa mọi trường ([Manage collections v8.0](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/fundamentals/manage-collections/)). Số của lab cao hơn nhiều. Một cách giải thích là document của lab nhỏ (295 byte) trong khi truy vấn khoảng sinh nhiều tag; lab chưa thử bộ tham số hay kích thước document khác.
- **Insert đơn lẻ.** p50 của QE là 10,98 ms so với 6,70 ms của P. Hàng này đo theo thứ tự cố định nên chỉ là số mô tả.
- **Compaction.** Theo tài liệu, hai collection metadata lớn dần khi chèn hoặc cập nhật document. Lệnh `compactStructuredEncryptionData` làm rỗng ECOC và thu nhỏ ESC, và phải chạy thủ công ([Manage collections v8.0](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/fundamentals/manage-collections/)). Lab chưa chạy lệnh này, nên số liệu lưu trữ ở trên là trước compaction.

**Giới hạn của thí nghiệm QE:**

- Ba node chạy trên một Docker host.
- Chỉ một bộ tham số (contention factor 8, sparsity 2, trimFactor 6).
- Dùng `bypassQueryAnalysis` với mã hóa tường minh, chạy bằng tài khoản `root`.
- Mọi truy vấn QE chạy trên primary. Tài liệu MongoDB nêu rằng QE không hỗ trợ đọc từ secondary ([QE limitations v8.0](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/reference/limitations/)), nên replica set không giúp chia tải đọc cho các collection này.
- 0,00% chỉ là kết quả của phép khôi phục tần suất từ một bản sao dữ liệu, với dữ liệu phụ trợ đã định. Kết quả không áp dụng cho kẻ quan sát liên tục mẫu truy cập và khối lượng kết quả; QE không che được hai thông tin này [47], [48].

### 6.4.3. Quy tắc chọn chế độ mã hóa

Ghép kết quả của mục 6.1 và 6.4 cho quy tắc chọn chế độ theo từng trường:

*Bảng 6.7. Quy tắc chọn chế độ mã hóa theo đặc điểm của trường*

| Đặc điểm của trường | Ví dụ trong SecureHR | Chế độ đề xuất | Căn cứ trong lab | Đánh đổi |
|---|---|---|---|---|
| Không cần truy vấn trên server | `bankAccount` | CSFLE randomized | R, đo trên `salary`: 10.000 ciphertext khác nhau, khôi phục 0,00% và 0,02% | Không tra cứu được trên server |
| Định danh duy nhất, cần tra cứu bằng | `citizenId` | CSFLE deterministic hoặc blind index (H) | D, H: IXSCAN, độ trễ trung bình ×1,16 và ×1,33 so với P. Chưa đo chi phí ghi của H. | Lộ quan hệ bằng nhau. Tổng index gấp khoảng 7,1 lần (D) và 4,2 lần (H) so với P. H cần thêm một khóa HMAC: lộ khóa thì dò được các định danh có cấu trúc; xoay khóa thì phải tính lại mọi tag. |
| Ít giá trị khác nhau, cần truy vấn bằng hoặc khoảng | `salary` | Queryable Encryption | QE: p50 truy vấn khoảng trên `salary` ×5,3; p50 truy vấn bằng ×2,0, đo trên `citizenId`; khôi phục `salary` 0,00% với phụ trợ chính xác | Thời gian nạp khoảng 210 lần, dữ liệu chưa nén cộng index khoảng 17,47 lần P; cần replica set hoặc sharded cluster, không đọc từ secondary; cần compaction |
| Ít giá trị khác nhau, không cần truy vấn | `salary` ở C4, C5 | CSFLE randomized | R: khôi phục 0,00% và 0,02% | Không tra cứu được trên server |
| Ít giá trị khác nhau | `salary` | **Không** dùng deterministic | D: khôi phục 100,00% với phụ trợ chính xác | — |

*Ghi chú Bảng 6.7.* Quy tắc rút ra từ một dataset 10.000 document, lương phân bố đều trên 20 mức, trên một máy. Đây là quy tắc định hướng, không phải ngưỡng định lượng. Rủi ro về khóa HMAC ở hàng `citizenId` suy ra từ thiết kế của H, chưa thử trong lab.

## 6.5. Tiểu kết chương

**Về RQ3.**
- **Truy vấn trên trường mã hóa.** Randomized CSFLE bảo vệ trước DBA, server bị chiếm và bản sao đĩa (Chương 4), nhưng buộc client phải quét và giải mã để tra cứu, chậm hơn P hai bậc độ lớn ở 10.000 document. Deterministic và blind index khôi phục được truy vấn bằng, độ trễ trung bình tăng 16% và 33%, đổi lại lộ quan hệ bằng nhau. Với trường ít giá trị như `salary`, deterministic lộ cả phân phối tần suất.
- **Lưu trữ.** CSFLE làm document gần gấp đôi. QE tốn hơn nhiều, và metadata của QE không giảm khi xóa document.
- **Quản lý khóa.** Xoay vòng CMK không chạm vào ciphertext trong collection. Crypto-shredding theo chủ thể hoạt động với client mới, nhưng instance đã nạp DEK vẫn giải mã được ngay sau khi xóa.
- **Replica set.** Cụm ba node với keyFile và TLS nội bộ đạt cả 7 ca kiểm thử. Trường không mã hóa ở client được nhân bản dạng rõ. w:majority chậm hơn w:1 rõ rệt (p50 khoảng 7,4 lần trên một host), đổi lại độ bền khi primary gặp sự cố.
- **Queryable Encryption.** Chạy được truy vấn bằng và khoảng trên bản Community bằng mã hóa tường minh, và chặn được phép tấn công tần suất trên bản sao tĩnh đã thử. QE không che mẫu truy cập và khối lượng kết quả trước kẻ quan sát liên tục [47], [48]. Cái giá là thời gian nạp, lưu trữ, và yêu cầu replica set hoặc sharded cluster.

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
- **RS05:** v3.0 đọc 45,6 ms và 110–121 ms như độ trễ ack và độ trễ sao chép. Mã đo cho thấy cả ba số tính từ trước khi mở kết nối tới primary. Bản thảo không dùng các số này để định lượng.
- Thêm ghi chú: D của mục 6.1 (cả ba trường deterministic) khác D của mục 6.4 (chỉ `citizenId` deterministic).
- Hệ số thống nhất theo C.3 của đề cương: nạp khoảng 210 lần, dung lượng khoảng 17,47 lần; bỏ "khoảng 200" và "18 lần".
- "QE chỉ hoạt động trên replica set" sửa thành "replica set hoặc sharded cluster", kèm trang QE limitations v8.0.
- Hạ mức khẳng định: cơ chế `applyOps` của RS06, chi phí xoay vòng "tỷ lệ với số DEK" (chỉ đo 10 DEK), cache DEK (không đo thời gian sống), cơ chế chậm của truy vấn khoảng.
- "Áp dụng toàn bộ hardening của C5 ở tầng server" (v3.0) viết lại thành danh sách thiết lập cụ thể trong `docker/rs/mongod.conf`. Replica set không có view, `$jsonSchema` hay input guard của C5.

**Còn [cần dẫn]:** [7], [22], [29], [47], [48] giữ số tài liệu tham khảo của v3.0; cần đối chiếu lại danh mục khi ghép. Các URL trong chương chuyển sang danh mục tài liệu tham khảo khi dàn Word.

**Bản 2 (sửa theo DOI_CHIEU_CODEX_V6.md và DOI_CHIEU_ANTIGRAVITY_V6.md):**
- Mở đầu: nối từ giới hạn của C5 sang ba câu hỏi của chương.
- 6.1: ghi warm-up; Bảng 6.1 rút từ 9 xuống 7 cột; nêu nhãn R do script gán; hạ mức khẳng định về CI rộng của R, chi phí theo quy mô và việc R có dùng được cho tra cứu trực tuyến không; thêm tỷ số index của D và H; giải thích 0,02% của R.
- 6.2: thêm hệ quả của crypto-shredding với trường tag của H (suy luận).
- 6.3: thêm `allowConnectionsWithoutCertificates: true` và tài khoản `root` khi đo; viết lại RS05; thay [CẦN KIỂM CHỨNG] bằng trang Write Concern v8.0 (Claude đã mở trang); bỏ câu khẳng định không mất dữ liệu khi failover vì lab không chạy failover.
- 6.4: 1.501,3 là trung bình của 50 dải đầu, không phải cả 500 truy vấn; insert đơn đo sau khi nạp cả ba phương án và tạo index; bỏ hàng thời gian nạp (số vẫn ở lời văn); câu "QE là phương án duy nhất" giới hạn trong các phương án đã thử; thêm giới hạn không đọc từ secondary.
- Bảng 6.7: bỏ tiêu chí "tần suất ghi cao" (chưa đo), thêm rủi ro khóa HMAC.
- 6.5: bớt số lặp, thêm giới hạn rò rỉ động của QE.

**Phát hiện thêm của Claude, hai bên chưa nêu:** 163.150 = (10.000 + 2.550) × 13. 2.550 là số bản ghi thử của phép đo insert (5 × (10 warm-up + 500)), đã bị xóa trước khi lấy số liệu lưu trữ. Vì vậy 17,47 lần gồm cả metadata của bản ghi đã xóa. Quy ESC và ECOC về 10.000 document theo tỷ lệ thì tỷ số khoảng 16,18. Index của ba phương án cũng có thể còn phần dư sau khi xóa; không tách được.

**Góp ý không nhận, kèm lý do:**
- Antigravity diễn giải ECOC là "Encrypted Count and Object Collection" và nói `compactStructuredEncryptionData` có từ 8.0. Không thấy hai ý này trong các trang đã mở, nên không dùng.
- Antigravity viết lab chứng minh cả compaction chạy trên Community. Lab chưa chạy compaction.
- Antigravity đề xuất thêm điều kiện "đồng hạng tần suất" cho suy luận 1/e. Câu hiện tại đã có điều kiện "gần như một hoán vị ngẫu nhiên".

**Câu đã chốt theo ý kiến phản biện (nhóm có thể đổi):**
1. Giữ suy luận 37% (≈ 1/e), có nhãn "theo suy luận, không đo".
2. Bỏ hàng thời gian nạp khỏi Bảng 6.6.
3. Giữ hàng p95 của insert trong Bảng 6.6. Bỏ riêng hàng này có thể bị hiểu là giấu số bất lợi.
4. Giữ Bảng 6.7 ở dạng bảng.

**Còn để lại cho bước dàn Word:** như Chương 4–5 (kiểu chữ tên role và trường, ký hiệu mã bằng chứng); rút gọn tiêu đề cột của Bảng 6.2.

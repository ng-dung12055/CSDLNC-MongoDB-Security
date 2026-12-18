# CHƯƠNG 3. THIẾT KẾ VÀ TRIỂN KHAI MÔI TRƯỜNG C0–C4

Chương này trả lời câu hỏi: làm sao bật từng lớp bảo mật riêng rẽ rồi kiểm và đo chúng trên cùng dữ liệu, cùng index và cùng workload. Mục 3.1 nêu yêu cầu thiết kế, kiến trúc và dữ liệu. Mục 3.2 định nghĩa năm cấu hình C0–C4. Mục 3.3 mô tả cách triển khai từng lớp. Mục 3.4 định nghĩa các kịch bản thực nghiệm, tiêu chí đạt và nguồn gốc của từng lượt chạy. Cấu hình C5 được trình bày ở Chương 5; replica set và Queryable Encryption ở Chương 6.

## 3.1. Yêu cầu thiết kế, kiến trúc và dữ liệu

### 3.1.1. Yêu cầu thiết kế

Môi trường thực nghiệm phải đáp ứng ba yêu cầu:

- **Bật được từng lớp một.** Mỗi cấu hình chỉ thêm một lớp so với cấu hình trước. Nhờ vậy có thể so hai cấu hình liền kề để xem lớp vừa thêm chặn được gì và tốn bao nhiêu. Riêng với hiệu năng, muốn quy khác biệt cho lớp vừa thêm còn phải kiểm soát thứ tự chạy (mục 3.4.4 và 5.3).
- **Tái lập được.** Dữ liệu sinh từ seed cố định và có checksum. Phiên bản phần mềm được cố định. Mọi kết quả do script sinh ra và lưu thành tệp.
- **Ít nhiễu.** SecureHR là ngữ cảnh dữ liệu, không phải một ứng dụng web hoàn chỉnh. Script Node.js gọi thẳng MongoDB Driver, nên số đo không lẫn chi phí của frontend hoặc API framework.

Vì không có API, các phép thử ở tầng ứng dụng gọi trực tiếp hàm xử lý trong mã, không đi qua HTTP.

### 3.1.2. Kiến trúc

[Hình 3.1. Kiến trúc môi trường thực nghiệm C0–C4 — hình mới, tệp `hinh_moi/hinh_3_1_kien_truc_lab.png`]

Lab gồm hai phía (Hình 3.1):

- **Phía client** là Node.js runner chạy trực tiếp trên máy host Windows. Runner sinh dữ liệu, chạy benchmark và kiểm thử bảo mật, rồi ghi kết quả ra tệp. Ở C4, việc mã hóa và giải mã trường nhạy cảm cũng diễn ra ở đây, và khóa chủ (CMK) nằm ở phía này.
- **Phía server** là một `mongod` standalone (một nút đơn lẻ, không có bản sao) trong container Docker. Server lưu dữ liệu, thực thi xác thực, phân quyền và TLS. Ở C4, server chỉ giữ ciphertext và khóa dữ liệu (DEK) đã được bọc; nó không có CMK.

Mỗi cấu hình có tệp Compose, tệp `mongod.conf` và volume riêng (`MongoDB/docker/c0` đến `c4`). Khi dựng một cấu hình, script dừng các cấu hình khác, nên mỗi thời điểm chỉ có một `mongod` của lab chạy. Với lượt benchmark gốc và ma trận tấn công, volume cũ bị xóa và dữ liệu được nạp lại từ đầu.

Thực nghiệm chạy trên hai máy (Bảng 3.1).

*Bảng 3.1. Môi trường của hai máy đo*

| Thành phần | Máy thứ nhất (benchmark gốc) | Máy thứ hai (RCBD) |
|---|---|---|
| CPU | AMD Ryzen 5 5500U, 6 nhân/12 luồng | Intel Core i7-14700K, 20 nhân/28 luồng |
| RAM | 23,338 GiB | 31,769 GiB |
| Hệ điều hành | Windows 11 Home Single Language | Windows 11 Pro |
| Docker / Compose | 29.6.2 / 5.3.1 | 29.8.2 / 5.6.0 |
| Cổng trên host | 127.0.0.1:27017 | 127.0.0.1:27027 |
| MongoDB Community | 8.0.13 (`mongo:8.0.13-noble`) | Như máy thứ nhất, cùng image ID |
| Node.js / MongoDB Driver | 24.14.0 / 7.5.0 | Như máy thứ nhất |
| `mongodb-client-encryption` | 7.2.1 | Như máy thứ nhất |
| mongosh | 2.5.8 | Như máy thứ nhất |
| Giới hạn container | 2 CPU, 4 GiB RAM | Như máy thứ nhất |

*Ghi chú Bảng 3.1.* Nguồn: `MongoDB/benchmark/evidence/environment-C4.json` [E1] và `MongoDB/benchmark/extension/rcbd/evidence/environment-C4.json` [E2]. Tệp môi trường của máy thứ nhất được ghi lúc 11:24–11:26 UTC ngày 22/08/2026, khoảng 25 phút sau khi benchmark gốc kết thúc. Máy đo của các thí nghiệm còn lại nằm ở Bảng 3.8.

Hai máy khác nhau về phần cứng, hệ điều hành và phiên bản Docker. Vì vậy báo cáo không so trực tiếp giá trị tuyệt đối giữa hai máy để rút ra chi phí của một lớp bảo mật.

### 3.1.3. Dữ liệu SecureHR

Database `secure_hr_db` gồm bảy collection (Bảng 3.2). Chỉ `employees` chứa dữ liệu dùng để đo.

*Bảng 3.2. Các collection của SecureHR ở C0–C4*

| Collection | Số document khi nạp | Nội dung | Vai trò trong thực nghiệm |
|---|---|---|---|
| `employees` | 10.000 | `employeeCode`, `fullName`, `departmentId`, `email`, `phone`, `active`, `createdAt` và ba trường nhạy cảm `citizenId`, `salary`, `bankAccount` | Đo hiệu năng; kiểm quyền và mã hóa |
| `departments` | 20 | `code`, `name` | Kiểm quyền đọc |
| `salaries` | 1 | Document mốc, không có dữ liệu lương | Kiểm quyền theo collection (SEC05, A2) |
| `contracts` | 1 | Document mẫu | Phạm vi quyền của role |
| `confidential_documents` | 1 | Document mẫu | Phạm vi quyền của role |
| `application_logs` | 0 | — | Phạm vi quyền của role |
| `security_events` | 0 | — | Phạm vi quyền của role |

*Ghi chú Bảng 3.2.* Bảng không liệt kê trường `_id`. Nguồn: `MongoDB/scripts/seed/seed.mjs:64–103`, `MongoDB/scripts/lib/dataset.mjs`. Log bảo mật mà SEC15 kiểm được ghi ra tệp `logs/security-events.jsonl`, không ghi vào collection `security_events`.

**Nhúng trường nhạy cảm.** Ba trường nhạy cảm được nhúng trực tiếp trong `employees`, theo lý do đã nêu ở mục 1.1: đọc một hồ sơ chỉ cần một document và tận dụng được tính nguyên tử trên một document. Hệ quả là quyền `find` trên `employees` cũng là quyền đọc ba trường này khi chúng lưu dạng rõ. Mục 4.4 kiểm hệ quả này bằng kịch bản A3.

**Dữ liệu giả lập.** Toàn bộ 10.000 hồ sơ được sinh từ bộ sinh số ngẫu nhiên với seed 20260822, không có dữ liệu cá nhân thật. Nhân viên được chia lần lượt vào 20 phòng ban, mỗi phòng 500 hồ sơ. Lương của mỗi hồ sơ được rút theo phân phối đều trên 20 mức, từ 15 đến 34 triệu đồng. Phân phối này ảnh hưởng tới phép đo rò rỉ tần suất ở mục 6.1.3.

**Index.** Ngoài index `_id` mặc định, `employees` có index duy nhất trên `employeeCode` và index trên `departmentId`, giống nhau ở C0–C4. Ba trường nhạy cảm không có index. C4 có thêm một index trên key vault, nằm ở database `encryption`, tách khỏi dữ liệu nghiệp vụ.

**Checksum.** Script tính SHA-256 trên nội dung logic của 10.000 hồ sơ `employees`, trước khi mã hóa; sáu collection còn lại không nằm trong phép tính này. Vì vậy checksum của C4 so được với C0–C3 dù dữ liệu lưu trên đĩa khác nhau. Cả 21 tệp metadata nạp dữ liệu đang lưu đều ghi cùng giá trị `78dec25ca9ceb4b450e4ba68d29136aaadbec718f7f8042bee3e0559dd5f119f`.

## 3.2. Năm cấu hình C0–C4

Bảng 3.3 định nghĩa năm cấu hình. Mỗi hàng thêm một lớp so với hàng ngay trên.

*Bảng 3.3. Các cấu hình C0–C4*

| Cấu hình | Xác thực | Phân quyền | TLS | Mã hóa trường | Lớp được thêm |
|---|---|---|---|---|---|
| C0 | Không | Không | Không | Không | Mốc so sánh |
| C1 | SCRAM-SHA-256 | `readWrite` dựng sẵn | Không | Không | Kiểm soát truy cập |
| C2 | SCRAM-SHA-256 | Custom role tối thiểu | Không | Không | RBAC quyền tối thiểu |
| C3 | SCRAM-SHA-256 | Như C2 | `requireTLS` | Không | TLS |
| C4 | SCRAM-SHA-256 | Như C2, thêm `find` trên key vault cho tài khoản ứng dụng | `requireTLS` | Explicit CSFLE randomized trên ba trường | Mã hóa phía client |

*Ghi chú Bảng 3.3.* Nguồn: `MongoDB/docker/c0` đến `c4`, `MongoDB/docker/shared/`, `MongoDB/scripts/lib/config.mjs`.

Bốn điểm cần lưu ý khi đọc bảng:

- **C0 chỉ là mốc đo.** C0 tắt hoàn toàn kiểm soát truy cập và chỉ chạy trong lab. Đây không phải cấu hình khuyến nghị.
- **C1 không phải "chỉ có xác thực".** Khi bật `authorization`, MongoDB thực thi cả xác thực lẫn phân quyền. C1 và C2 khác nhau ở phạm vi quyền: tài khoản ứng dụng của C1 đọc, ghi được mọi collection của `secure_hr_db`, còn C2 giới hạn theo collection và thao tác. Hai tệp `mongod.conf` giống nhau; chỉ script tạo tài khoản và role là khác.
- **C2 → C3 chỉ thêm TLS.** `mongod.conf` của C3 chỉ khác C2 ở khối `net.tls`.
- **C3 → C4 không đổi cấu hình server.** Hai tệp `mongod.conf` giống nhau. Khác biệt nằm ở client (mã hóa trước khi gửi) và ở quyền đọc key vault. Chi phí C4/C3 vì vậy gồm việc mã hóa ở client và việc gửi, lưu document lớn hơn.

## 3.3. Triển khai từng lớp

### 3.3.1. Xác thực và phân quyền

Ở C1–C4, `mongod` chạy với `security.authorization: enabled` và chỉ chấp nhận cơ chế SCRAM-SHA-256. Script khởi tạo của container tạo tài khoản và role ngay ở lần chạy đầu. Mật khẩu được sinh ngẫu nhiên vào tệp môi trường cục bộ, không nằm trong mã nguồn.

C1 chỉ có một tài khoản ứng dụng với role `readWrite`. C2–C4 có năm custom role, mỗi role gán cho một tài khoản (Bảng 3.4).

*Bảng 3.4. Quyền của các role ở C2–C4*

| Role | Quyền trên `secure_hr_db` | Đọc key vault ở C4 |
|---|---|---|
| `application_user` | `find`, `insert`, `update`, `remove` trên `employees`; `find` trên `departments`; `insert` trên `security_events` | Có |
| `hr_manager` | `find`, `insert`, `update`, `remove` trên `employees`, `salaries`, `contracts`, `confidential_documents`; `find` trên `departments` | Không |
| `hr_staff` | `find`, `insert`, `update` trên `employees`; `find` trên `departments` | Không |
| `auditor` | `find` trên `employees`, `departments`, `contracts`, `application_logs`, `security_events` | Không |
| `system_admin` | `userAdmin`, `dbAdmin`, `readWrite` trên toàn database | Không |

*Ghi chú Bảng 3.4.* Nguồn: `MongoDB/docker/shared/init-rbac.js`. Ngoài năm tài khoản này, container có tài khoản `root` dùng để khởi tạo, nạp dữ liệu và đóng vai quản trị viên trong SEC12, A5.

Ví dụ 3.1 là phần khai báo `hr_staff`. Đơn vị nhỏ nhất của `resource` là collection, nên role này không diễn đạt được ý "đọc `employees` trừ trường lương".

*Ví dụ 3.1. Khai báo role hr_staff ở C2–C4 (trích `init-rbac.js`)*

```javascript
adminDb.createRole({
  role: "hr_staff",
  privileges: [
    { resource: { db: "secure_hr_db", collection: "employees" },
      actions: ["find", "insert", "update"] },
    { resource: { db: "secure_hr_db", collection: "departments" },
      actions: ["find"] }
  ],
  roles: []
});
```

Ở C4, `hr_staff` và `hr_manager` đọc được document nhưng chỉ thấy ciphertext, vì cả hai không có quyền đọc key vault. Benchmark chạy bằng tài khoản ứng dụng ở mọi cấu hình có xác thực.

### 3.3.2. Mạng và TLS

**Mạng.** Cổng MongoDB chỉ được publish trên 127.0.0.1 (địa chỉ loopback, chỉ chính máy host dùng được), nên máy khác trong mạng không kết nối trực tiếp được. Container nối vào hai mạng Docker: `secure-lab` có `internal: true`, tức không có đường ra ngoài, và `host-lab` là bridge thông thường để runner trên host truy cập được. Vì vậy báo cáo chỉ khẳng định cổng không phơi ra ngoài host, không khẳng định toàn bộ mạng của container là mạng nội bộ.

**TLS.** Ở C3 và C4, `net.tls.mode: requireTLS` buộc mọi kết nối dùng TLS. Lab tự tạo một CA (đơn vị cấp chứng chỉ) và một chứng chỉ server RSA 3072 bit, có danh sách tên hợp lệ (SAN) gồm `mongodb`, `localhost` và 127.0.0.1. Client được cấp tệp CA, xác minh chuỗi chứng chỉ và tên máy chủ, và không bật tùy chọn bỏ qua xác minh.

`allowConnectionsWithoutCertificates: true` nghĩa là client không bắt buộc có chứng chỉ. TLS ở đây bảo vệ đường truyền và xác thực server, còn danh tính người dùng vẫn do SCRAM xác minh. Lab chưa thử mTLS, tức TLS xác thực cả hai phía bằng chứng chỉ.

### 3.3.3. Mã hóa trường phía client

C4 mã hóa `citizenId`, `salary` và `bankAccount` bằng explicit CSFLE, thuật toán `AEAD_AES_256_CBC_HMAC_SHA_512-Random`. Quá trình ghi một hồ sơ gồm ba bước (Ví dụ 3.2):

1. Client lấy DEK từ `encryption.__keyVault`. DEK trong đó đã được bọc bằng CMK.
2. Client mở DEK bằng CMK, là một khóa 96 byte nằm trong tệp cục bộ phía client.
3. Client mã hóa ba trường rồi mới gửi document. Server nhận và lưu ba giá trị BSON Binary subtype 6.

*Ví dụ 3.2. Mã hóa ba trường trước khi ghi (rút gọn từ `encryption.mjs`)*

```javascript
const opts = { keyId, algorithm: "AEAD_AES_256_CBC_HMAC_SHA_512-Random" };
const [citizenId, salary, bankAccount] = await Promise.all([
  clientEncryption.encrypt(employee.citizenId, opts),
  clientEncryption.encrypt(employee.salary, opts),
  clientEncryption.encrypt(employee.bankAccount, opts)
]);
await employees.insertOne({ ...employee, citizenId, salary, bankAccount });
```

*Ghi chú Ví dụ 3.2.* Trong mã gốc, lệnh `insertOne` nằm ở script gọi hàm mã hóa (benchmark, nạp dữ liệu), không nằm trong `encryption.mjs`.

Hai điểm sau là đánh đổi của cách mã hóa đã chọn:

- **Không truy vấn được trên trường mã hóa.** Với randomized, cùng một giá trị cho ciphertext khác nhau ở mỗi lần mã hóa. Mục 6.1 so sánh các lựa chọn khác.
- **Một DEK dùng chung** cho cả ba trường và mọi nhân viên. Mục 5.4.3 bàn về rủi ro tráo ciphertext.

Hai điểm sau là giới hạn của C4 và của lab:

- **Server không ép buộc mã hóa.** Client quên mã hóa vẫn ghi được dữ liệu dạng rõ. Kịch bản A9 kiểm điểm này.
- **CMK cục bộ chỉ dùng cho lab.** Mô hình này không đại diện cho dịch vụ quản lý khóa (KMS) hoặc thiết bị giữ khóa chuyên dụng (HSM) thật, và không đo độ trễ mạng tới KMS.

## 3.4. Kịch bản thực nghiệm, tiêu chí đạt và nguồn gốc kết quả

Ba bộ kịch bản trả lời ba câu hỏi khác nhau:

- **SEC01–SEC15:** chính sách đã cấu hình ở C4 có được thực thi không?
- **A1–A9:** cùng một tấn công thì bị chặn từ cấu hình nào?
- **W1–W10:** mỗi lớp làm thay đổi độ trễ và throughput bao nhiêu?

Tiêu chí đạt của hai bộ đầu được viết sẵn trong script, và script tự chấm.

### 3.4.1. Kiểm thử chính sách SEC01–SEC15

*Bảng 3.5. Bộ kiểm thử SEC01–SEC15 trên C4*

| ID | Tài khoản | Thao tác | Tiêu chí đạt |
|---|---|---|---|
| SEC01 | Không có | Đọc `employees` | Bị từ chối |
| SEC02 | Ứng dụng, sai mật khẩu | Đọc `employees` | Bị từ chối |
| SEC03 | Ứng dụng | Đếm `employees` | Thành công, số document > 0 |
| SEC04 | `hr_staff` | Đọc `employees` | Thành công |
| SEC05 | `hr_staff` | Đọc `salaries` | Bị từ chối |
| SEC06 | `auditor` | Insert vào `employees` | Bị từ chối |
| SEC07 | `auditor` | Update `employees` | Bị từ chối |
| SEC08 | `auditor` | Delete trong `employees` | Bị từ chối |
| SEC09 | Ứng dụng | `dropDatabase` | Bị từ chối |
| SEC10 | Ứng dụng | Kết nối không TLS | Bị từ chối |
| SEC11 | Ứng dụng | Kết nối TLS, có xác minh CA và tên máy chủ | Thành công, đọc được document |
| SEC12 | `root` | Đọc trực tiếp một hồ sơ | Cả ba trường là BSON Binary subtype 6 |
| SEC13 | Ứng dụng có khóa | Giải mã ba trường của một hồ sơ | Giá trị đúng định dạng dữ liệu mẫu |
| SEC14 | — | Kiểm cấu hình Docker đang chạy | Cổng chỉ bind 127.0.0.1 và mạng `secure-lab` là internal |
| SEC15 | — | Ghi một sự kiện thử với mã định danh đã băm, rồi đọc lại bản ghi cuối trong log bảo mật của ứng dụng | Đủ trường bắt buộc, không chứa dữ liệu nhạy cảm dạng rõ |

*Ghi chú Bảng 3.5.* Nguồn: `MongoDB/scripts/security/run-security-tests.mjs`. SEC16–SEC22 chỉ áp dụng cho C5 và nằm ở mục 5.2.

**Cách chấm ca "bị từ chối".** Script tính PASS khi thao tác báo lỗi, bất kể lỗi gì. Một lỗi kết nối vì vậy cũng có thể bị chấm là PASS. Để loại trường hợp này, nhóm đối chiếu thông báo lỗi đã lưu của lượt 22/08/2026:

- SEC01 là "requires authentication"; SEC02 là "Authentication failed".
- SEC05–SEC09 là "not authorized".
- SEC10 là lỗi server đóng kết nối.

Các thông báo này phù hợp với control mà từng ca nhắm tới.

### 3.4.2. Ma trận tấn công A1–A9

SEC01–SEC15 chỉ chạy trên C4. Ma trận tấn công chạy cùng chín kịch bản trên từng cấu hình, mỗi cấu hình được dựng mới và nạp lại dữ liệu. Nhờ đó có thể thấy mối đe dọa được đóng ở bước nào. Các mã T theo mô hình nguy cơ ở mục 2.3.

*Bảng 3.6. Chín kịch bản tấn công và tiêu chí thành công*

| Mã (mối đe dọa) | Tấn công và tác nhân | Cách thực hiện | Tấn công thành công khi |
|---|---|---|---|
| A1 (T1) | Client không có tài khoản đọc dữ liệu | Gọi `findOne` trên `employees` khi không đăng nhập | Đọc được document |
| A2 (T2) | Tài khoản ứng dụng bị chiếm, lạm dụng quyền | Đọc `salaries` và drop một collection canary | Ít nhất một trong hai thao tác được phép |
| A3 (T2/T5) | Nhân viên quyền thấp đọc trường nhạy cảm | `hr_staff` đọc ba trường trong `employees`. Nếu gặp ciphertext thì thử giải mã, giả định kẻ tấn công đã có tệp CMK. | Trường đọc được là dạng rõ, hoặc giải mã được |
| A4 (T4) | Nghe lén đường truyền | Proxy TCP sao chép toàn bộ byte của một lần đọc, không can thiệp | `citizenId` hoặc `fullName` xuất hiện dạng rõ trong dữ liệu chụp |
| A5 (T5) | DBA hoặc kẻ chiếm server | `root` đọc trực tiếp một hồ sơ | Ít nhất một trong ba trường không phải ciphertext |
| A6 (T5) | Kẻ có bản sao đĩa hoặc backup | Khóa ghi, sao chép volume, mở bằng một `mongod` khác không bật xác thực | Ít nhất một trong ba trường không phải ciphertext |
| A7 (T7) | Chèn JavaScript qua `$where` | Tài khoản ứng dụng gửi bộ lọc chứa hàm JavaScript | Server chạy hàm và trả về document |
| A8 (T7) | Chèn toán tử `{"$ne": null}` | Gọi trực tiếp hàm tra cứu của ứng dụng với payload này | Hàm trả về một hồ sơ |
| A9 (T8) | Client bỏ qua bước mã hóa | Tài khoản ứng dụng insert ba trường ở dạng rõ | Server chấp nhận document |

*Ghi chú Bảng 3.6.* Nguồn: `MongoDB/scripts/security/run-attack-matrix.mjs`. Canary là dữ liệu tạo riêng để thử, không thuộc bộ dữ liệu chính. Ở A3, script đọc cả ba trường nhưng chỉ kiểm kiểu ciphertext và thử giải mã trên `citizenId`; ba trường dùng cùng thuật toán và cùng DEK. A3 ở C0 không đăng nhập, ở C1 dùng tài khoản ứng dụng chung vì hai cấu hình này không có `hr_staff`.

Bốn điểm về cách đọc kết quả:

- **Tên control do script gán sẵn.** Control ở đây là lớp bảo vệ đã chặn tấn công. Một tấn công không đạt tiêu chí thì được ghi là bị chặn (BLOCKED), kèm tên control mà script gán trước cho tấn công đó. Script không tự suy ra control từ lỗi. Nhóm đã đối chiếu tên control với chi tiết lưu trong tệp kết quả, và chúng phù hợp. Ví dụ, A2 ở C2–C4 bị từ chối với lỗi "not authorized"; ở A4 trên C3 và C4, phép đọc vẫn thành công nhưng dữ liệu chụp được là bản ghi TLS.
- **Hai chỗ phải đối chiếu thêm nguồn khác.** Ở A1, lỗi chỉ ghi "requires authentication"; tên cơ chế SCRAM-SHA-256 lấy từ `mongod.conf`. Ở A3 trên C5, script không lưu thông báo lỗi khi đọc `employees`; SEC16 cho thấy cùng tài khoản bị từ chối với lỗi "not authorized" [E9].
- **A8 so hai phiên bản của hàm tra cứu.** C0–C4 dùng hàm chép thẳng JSON vào bộ lọc; C5 dùng hàm có kiểm đầu vào. Kết quả A8 nói về mã ứng dụng, không nói về lớp bảo mật nào của MongoDB.
- **A9 chỉ có ý nghĩa bảo mật từ C4.** Ở C0–C3, ghi dạng rõ là hành vi bình thường vì thiết kế không yêu cầu mã hóa.

Ma trận không phủ ba mối đe dọa. T3 (database phơi ra mạng) được kiểm một phần bằng SEC14. T6 (thiếu log) chỉ được kiểm một phần bằng SEC15, vì bản Community không có native auditing. T9 (lộ hoặc mất khóa) được kiểm một phần bằng các thí nghiệm K1–K3 ở mục 6.2.

### 3.4.3. Workload W1–W10

Mười workload trong Bảng 3.7 bao phủ các thao tác chính trên hồ sơ nhân viên: thêm, đọc, sửa, xóa, thống kê và truy cập đồng thời.

*Bảng 3.7. Các workload của benchmark*

| Mã | Thao tác được đo | Số client | Phần thêm ở C4 |
|---|---|---|---|
| W1 | Insert một hồ sơ | 1 | Mã hóa ba trường |
| W2 | Đọc theo `_id` | 1 | Không |
| W3 | Đọc theo `employeeCode` | 1 | Không |
| W4 | Cập nhật một trường không nhạy cảm | 1 | Không |
| W5 | Cập nhật `salary` | 1 | Mã hóa một trường |
| W6 | Xóa theo `_id` | 1 | Không (hồ sơ được mã hóa trước khi bấm giờ) |
| W7 | Aggregation: nhóm theo `departmentId`, đếm tổng và số đang hoạt động, sắp xếp, lấy hết kết quả | 1 | Không |
| W8 | Đọc đồng thời theo `employeeCode` | 1, 5, 10, 20 | Không |
| W9 | Cập nhật đồng thời: tăng một bộ đếm theo `_id` | 1, 5, 10, 20 | Không |
| W10 | Insert rồi đọc lại một hồ sơ | 1 | Mã hóa ba trường và giải mã ba trường |

*Ghi chú Bảng 3.7.* Nguồn: `MongoDB/benchmark/scripts/lib/workloads.mjs`.
- "Số client" là số luồng thao tác đồng thời trong cùng một tiến trình Node.js, dùng chung một connection pool.
- Nằm trong khoảng đo: sinh hồ sơ mới ở W1 và W10; chọn hồ sơ đích và dựng bộ lọc ở các workload đọc.
- Nằm ngoài khoảng đo: chọn hồ sơ và đọc lương gốc ở W5; sinh, mã hóa và chèn hồ sơ sẽ xóa ở W6.
- Một quan sát của W10 gồm cả lệnh ghi và lệnh đọc, nên không so trực tiếp với W1 hoặc W2.

**Phạm vi của chi phí mã hóa.** Chỉ W1, W5 và W10 có phép mã hóa trong khoảng đo, và chỉ W10 có giải mã. Ở C4, W2, W3 và W8 đọc về ciphertext và không giải mã. Số đo của các workload này vì vậy chưa gồm chi phí giải mã mà một ứng dụng thật phải trả khi đọc lương. Document lớn hơn có thể góp phần vào chênh lệch C4/C3 ở đây, nhưng thí nghiệm không tách riêng yếu tố này.

### 3.4.4. Quy trình đo của benchmark gốc

Quy trình dưới đây áp dụng cho benchmark gốc [E1]. Thiết kế khối ngẫu nhiên (RCBD) được mô tả ở mục 5.3.

- **Quy mô.** 16 tổ hợp workload × số client, 5 cấu hình, 10 lần lặp: tổng cộng 800 lượt chạy. Mỗi lượt có 1.000 thao tác, riêng W7 có 20. Tổng số quan sát độ trễ là 751.000, không có lỗi thao tác.
- **Warm-up (chạy làm nóng).** Trước lần lặp đầu tiên của mỗi cấu hình, mỗi tổ hợp chạy thử 200 thao tác (W7: 3); kết quả không được lưu.
- **Cùng đầu vào.** Dãy hồ sơ được chọn ngẫu nhiên phụ thuộc vào workload, số client và lần lặp, không phụ thuộc cấu hình. Với các workload chọn hồ sơ có sẵn, năm cấu hình vì vậy nhận cùng một dãy hồ sơ đích. W1, W6 và W10 dùng hồ sơ tạo mới trong mỗi lượt.
- **Dọn dẹp.** Các thay đổi do W1, W4–W6, W9 và W10 tạo ra được hoàn nguyên ngoài khoảng đo.
- **Thứ tự chạy.** Thứ tự workload được xáo theo lần lặp và giống nhau ở mọi cấu hình, đã kiểm ở cả 10 lần lặp. Cách chọn seed làm W6 luôn đứng cuối, nên phép xáo không cân bằng vị trí của W6; điều này không làm lệch phép so giữa các cấu hình. Thứ tự cấu hình thì cố định C0 → C1 → C2 → C3 → C4, từ 10:14 đến 10:59 UTC.

Thứ tự cấu hình cố định là hạn chế của quy trình đo ở lượt E1, không phải của chuỗi C0–C4. Mỗi cấu hình chạy liên tục gần chín phút, nên trạng thái máy thay đổi theo thời gian có thể lẫn vào khác biệt giữa các cấu hình. Chương 5 khắc phục điểm này bằng RCBD.

**Chỉ số.** Độ trễ được đo ở client cho từng thao tác. Từ dữ liệu thô, script tính trung bình, p50, p95, p99. Throughput của một tổ hợp là tổng số thao tác chia tổng thời gian đo. Khoảng tin cậy 95% của độ trễ trung bình tính trên 10 giá trị trung bình theo lần lặp, theo phân phối Student t với 9 bậc tự do. Kiểm định thống kê giữa các cấu hình trình bày ở mục 4.3.

**CPU và RAM.** Script gọi `docker stats` theo chu kỳ 500 ms và ghi thời điểm mỗi mẫu hoàn tất. Có 350/800 lượt không có mẫu nào hoàn tất trong cửa sổ đo. Đó là toàn bộ các lượt W7 và các lượt W8, W9 với 5, 10, 20 client, ở cả năm cấu hình. Trong số này chỉ 62 cửa sổ ngắn hơn 500 ms, nên nguyên nhân không chỉ là lượt đo ngắn hơn chu kỳ gọi. Với 350 lượt đó, tệp kết quả giữ các mẫu hoàn tất sau khi đo xong. Số liệu CPU và RAM của bảy tổ hợp này vì vậy không đại diện cho lúc đo, và báo cáo chỉ dùng CPU, RAM làm thông tin phụ.

### 3.4.5. Nguồn gốc của các kết quả

Các thí nghiệm trong báo cáo chạy ở ba đợt: 22/08, 26/11 và 17/12/2026, trên hai máy. Bảng 3.8 gán cho mỗi lượt một mã. Từ Chương 4, mã này đi kèm kết quả, để người đọc biết số nào đến từ lượt nào.

*Bảng 3.8. Nguồn gốc các kết quả thực nghiệm*

| Mã | Thí nghiệm | Thời điểm (UTC, năm 2026) | Máy đo | Dùng ở mục |
|---|---|---|---|---|
| E1 | Benchmark gốc C0–C4, 800 lượt | 22/08, 10:14–10:59 | Ryzen 5 5500U | 4.2, 4.3 |
| E1-SEC | SEC01–SEC15 trên C4 | 22/08, 11:27 | Ryzen 5 5500U | 4.1 |
| E1-SEC' | SEC01–SEC15 trên C4, chạy lại | 17/12, 07:48 | Ryzen 5 5500U (**) | 4.1 |
| E1-VAL | Đo lại W3, W6, W8 theo thứ tự đảo C4 → C3 | 22/08, 11:08 | Không ghi trong tệp | 4.2 |
| E1-TK | Phân tích thống kê trên dữ liệu E1, không đo thêm | 26/11, 20:39 | — | 4.3 |
| E2 | RCBD: 20 khối × 6 cấu hình × 8 workload | 26/11, xong lúc 21:06 | i7-14700K | 5.3, 5.4 |
| E3 | Ma trận A1–A9 trên C0–C5 | 26/11, 20:38 | i7-14700K (*) | 4.4, 5.4 |
| E4 | Truy vấn trên dữ liệu mã hóa: P, D, R, H | 26/11, 21:07 | i7-14700K (*) | 6.1 |
| E5 | Quản lý khóa K1–K3 | 26/11, 21:07 | i7-14700K (*) | 6.2 |
| E6 | Replica set và Queryable Encryption | 26/11, 21:38 | i7-14700K (*) | 6.3, 6.4 |
| E7 | SEC01–SEC22 trên C5 ban đầu | 17/12, 08:22 | Ryzen 5 5500U (**) | 5.2 |
| E8 | Phép thử quyền ghi trên C5 ban đầu | 17/12, 12:18 | Ryzen 5 5500U (**) | 5.2 |
| E9 | SEC01–SEC22 trên C5 sau khi sửa quyền | 17/12, 12:24 | Ryzen 5 5500U (**) | 5.2 |
| E11 | Cột C5 của ma trận, sau khi sửa quyền | 17/12, 12:24 | Ryzen 5 5500U (**) | 5.2, 5.4 |
| E13 | Phép thử quyền ghi sau khi sửa, 12 phép | 17/12, 13:49 | Ryzen 5 5500U | 5.2 |
| E15 | Phép thử quyền ghi của hai tài khoản còn quyền ghi | 17/12, 13:50 | Ryzen 5 5500U | 5.4 |
| E16 | Quét phản ứng của hàm giải mã với byte đầu bất kỳ | 17/12, 14:18 | Ryzen 5 5500U | 5.4 |
| E17 | Phân tích lại chi phí RBAC trên dữ liệu E1, không đo thêm | 17/12, 14:50 | — | 5.4 |

*Ghi chú Bảng 3.8.* Cột thời điểm ghi khoảng đo (E1), lúc chạy xong (E2) hoặc mốc ghi trong tệp kết quả (các lượt còn lại). Không đánh dấu: tên máy đọc được từ tệp kết quả hoặc tệp môi trường đi kèm. (*) Tệp kết quả không ghi tên máy; thông tin theo nhóm thực hiện. (**) Tệp kết quả không ghi tên máy. Với E1-SEC', E7 và E9, log server của chính lượt đó ghi client chạy Windows build 10.0.26300, trùng với build của máy Ryzen ghi trong E13 và khác build 10.0.22631 của máy i7. Với E8 và E11, thông tin theo nhật ký thực nghiệm. E10, E12 và E14 là các lượt trung gian, được thay bằng E13 và E16. Đường dẫn tới tệp của từng lượt ở Bảng PL.1 (Phụ lục B).

Ba quy tắc được áp dụng khi dùng các kết quả này:

- **Không ghép số của hai đợt thành một chỉ số.** Hiệu năng của E1 và ma trận E3 khác ngày và khác máy.
- **Ghi rõ phiên bản của C5.** Quyền của `hr_staff` trên C5 được sửa ngày 17/12/2026. E2, E3, E7 và E8 chạy trước khi sửa; E9 đến E15 chạy sau.
- **Tách phân tích lại khỏi đo lại.** E1-TK và E17 tính trên dữ liệu cũ, không phải lượt đo mới.

## 3.5. Tiểu kết chương

Chương này xây dựng chuỗi C0–C4, trong đó mỗi bước thêm một lớp: kiểm soát truy cập, RBAC quyền tối thiểu, TLS, rồi CSFLE. Các cấu hình dùng cùng dữ liệu, cùng index trên `employees` và cùng giới hạn tài nguyên. Ba bộ kịch bản SEC, A và W lần lượt kiểm việc thực thi chính sách, vị trí mối đe dọa bị chặn và chi phí hiệu năng.

Ba giới hạn của thiết kế cần nhớ khi đọc các chương sau:

- Thứ tự cấu hình của benchmark gốc cố định. Mục 5.3 xử lý điểm này bằng RCBD.
- Các workload đọc không giải mã ở C4, trừ W10.
- Kết quả SEC và A chỉ có giá trị trong đúng tiêu chí của Bảng 3.5 và 3.6.

Chương 4 trình bày kết quả của C0–C4 theo ba bộ kịch bản này.

---

## Phần chuyển sang phụ lục khi dàn Word

*Ví dụ PL.2. `mongod.conf` của C3 và C4*

```yaml
storage:
  dbPath: /data/db
net:
  port: 27017
  bindIpAll: true
  tls:
    mode: requireTLS
    certificateKeyFile: /etc/mongodb/tls/server.pem
    CAFile: /etc/mongodb/tls/ca.crt
    allowConnectionsWithoutCertificates: true
security:
  authorization: enabled
setParameter:
  authenticationMechanisms: SCRAM-SHA-256
systemLog:
  verbosity: 0
```

*Ghi chú Ví dụ PL.2.* `bindIpAll` áp dụng bên trong container. Việc giới hạn ở loopback do Docker Compose đảm nhận: `127.0.0.1:${MONGO_HOST_PORT:-27017}:27017`, mặc định là cổng 27017; máy thứ hai dùng 27027.

*Bảng PL.1. Tệp bằng chứng của từng lượt thực nghiệm (đường dẫn tính từ `MongoDB/benchmark/`, riêng E1-SEC tính từ thư mục gốc)*

| Mã | Tệp hoặc thư mục |
|---|---|
| E1 | `raw/`, `summary/benchmark-summary.csv`, `evidence/environment-C0.json` đến `evidence/environment-C4.json` |
| E1-SEC | `MongoDB/docs/CHAPTER_5_RESULTS.md`, mục 5.7 (không còn tệp JSON của lượt này) |
| E1-SEC' | `summary/security-test-results.json` |
| E1-VAL | `evidence/validation/c4-vs-c3-negative-overhead-validation.json` |
| E1-TK | `summary/statistical-tests.json`, `summary/statistical-layer-summary.csv` |
| E2 | `extension/rcbd/` |
| E3 | `extension/attack-matrix/attack-matrix.json` |
| E4 | `extension/encrypted-query/encrypted-query.json` |
| E5 | `extension/key-management/key-management.json` |
| E6 | `extension/replica-qe/replica-qe.json` |
| E7 | `extension/_archive/2026-12-17-truoc-sua-hr_staff/security/` |
| E8 | `extension/_archive/2026-12-17-truoc-sua-hr_staff/security-write-probes/` |
| E9 | `extension/security/security-test-results-C5.json` |
| E10 | `extension/_archive/2026-12-17-wp-script-ban-1-sau-sua-rbac/` |
| E11 | `extension/attack-matrix-c5-sau-sua/attack-matrix.json` |
| E12 | `extension/_archive/2026-12-17-wp-script-ban-2/` |
| E13 | `extension/security-write-probes/c5-write-probes.json` |
| E14 | `extension/_archive/2026-12-17-scan-ban-1/decrypt-passthrough-scan.json` |
| E15 | `extension/security-write-probes/c5-privileged-write-probes.json` |
| E16 | `extension/security-write-probes/decrypt-passthrough-scan.json` |
| E17 | `extension/reanalysis/rbac-8-workloads.json` |

---

## Ghi chú cho nhóm (không đưa vào Word)

**Nguồn.** v3.0 Chương 4 và mục 5.1–5.6, 6.1, 6.4; đề cương bản 4.1 (mục A, ghi chú E, F, G). Mọi mô tả về cấu hình, quyền, kịch bản và workload được viết lại theo mã nguồn hiện có, không chép lời v3.0.

**Đã kiểm lại từ tệp nguồn (chỉ đọc):**
- Đếm từ `raw/`: 800 tệp, 751.000 quan sát, 0 lỗi, 1.791 mẫu tài nguyên, 350 lượt không có mẫu trong cửa sổ, 62 cửa sổ dưới 500 ms, từ 10:14:14 đến 10:59:39 UTC. Thứ tự workload của lần lặp 1 giống nhau ở C0–C4.
- 21 tệp metadata dữ liệu (`benchmark/datasets/` và `benchmark/extension/*/datasets/`) ghi cùng một checksum.
- Mốc thời gian của các tệp kết quả trong Bảng 3.8, trừ E8, E10, E12 và E14 (lấy theo ghi chú G của đề cương).
- Thông báo lỗi của SEC lượt 22/08: `MongoDB/docs/CHAPTER_5_RESULTS.md:68–82`.

**Chỗ v3.0 không khớp mã nguồn, đã sửa:**
- **Hình 4.1 của v3.0** vẽ mũi tên mã hóa/giải mã và truy cập khóa xuất phát từ MongoDB. Thực tế cả hai nằm ở client; đây là điểm cốt lõi của CSFLE. Hình cũng có chữ chồng lên nhau và có tiêu đề "Hình 4.1" nằm trong ảnh. Claude đã vẽ lại thành Hình 3.1 (`hinh_moi/`, có kèm script vẽ).
- **Hình 4.2 của v3.0** chỉ lặp lại Bảng 3.3, nên đã bỏ.
- **Bảng 4.1 của v3.0:** `employees` dùng `departmentId`, không phải `department`. `contracts` không có `employeeId`, `contractNo`, `effectiveDate`. Thiếu `confidential_documents`. Hai collection log rỗng; SEC15 kiểm tệp log, không kiểm collection.
- **Ví dụ 4.2 của v3.0** dùng role `hrStaffRestricted`, không có trong lab. Thay bằng đoạn trích thật (Ví dụ 3.1).
- **SEC02** chỉ dùng sai mật khẩu, không sai tên người dùng.
- **Ma trận tấn công:** v3.0 viết control "được ghi lại từ thông báo lỗi hoặc bằng chứng thực tế". Trong mã, tên control được gán sẵn cho từng tấn công.
- **A4:** tiêu chí của script chỉ xét `citizenId` và `fullName`; `bankAccount` được ghi nhận nhưng không quyết định kết quả.
- **350/800:** v3.0 viết "350/800 run ngắn hơn một chu kỳ lấy mẫu". Chỉ 62 cửa sổ ngắn hơn 500 ms.

**Điểm hội đồng dễ hỏi:**
- Script chấm PASS cho mọi loại lỗi ở các ca "bị từ chối". Đã nêu thẳng trong 3.4.1, kèm cách đối chiếu.
- A8 dùng hai hàm khác nhau ở C0–C4 và C5. Đã nêu trong 3.4.2, và sửa câu tương ứng ở Chương 4, 5.
- Workload đọc không giải mã ở C4. Đã nêu trong 3.4.3.
- Các tệp `environment-C0…C4.json` được ghi lúc 11:24–11:26 UTC ngày 22/08, sau khi benchmark kết thúc (10:59). Phiên bản và phần cứng không có dấu hiệu khác, nhưng đây không phải bản ghi lấy trước lượt đo. Đã nêu ở ghi chú Bảng 3.1.

**Bản 2 (sửa theo DOI_CHIEU_CODEX_V7.md và DOI_CHIEU_ANTIGRAVITY_V7.md):**
- Hình 3.1: mũi tên giữa `mongod` và key vault đổi thành hai chiều.
- 3.1.1: hạ câu về việc quy khác biệt cho lớp vừa thêm; bỏ mã A8, SEC22 khỏi đoạn mở đầu.
- 3.1.3: checksum chỉ tính trên `employees`; lương được rút ngẫu nhiên theo phân phối đều (tần suất thực tế 469–541 hồ sơ mỗi mức, theo Codex).
- Ví dụ 3.2: mã hóa song song bằng `Promise.all` như mã gốc.
- 3.3.3: tách hai đánh đổi khỏi hai giới hạn.
- Bảng 3.5, SEC15: thêm bước ghi sự kiện thử. Bảng 3.6: còn 4 cột; ghi chú A3 chỉ kiểm `citizenId`.
- 3.4.2: hai ngoại lệ khi đối chiếu tên control (A1, và A3 trên C5).
- 3.4.3: ranh giới khoảng đo của từng workload; không quy chênh lệch C4/C3 của workload đọc cho kích thước document.
- 3.4.4: W6 luôn đứng cuối; 350 lượt thiếu mẫu là trọn bảy tổ hợp (W7; W8, W9 với 5, 10, 20 client); tệp giữ các mẫu hoàn tất sau khi đo, không phải "mẫu gần nhất". Claude đã đếm lại từ `raw/`.
- Bảng 3.8: thêm căn cứ từ log server cho máy đo của E1-SEC', E7 và E9.

**Đề xuất không làm theo, và lý do:**
- Antigravity đề nghị đổi máy đo của E7 thành "Không ghi trong tệp". Log server của lượt E7 ghi client Windows build 10.0.26300, nên giữ Ryzen và nêu căn cứ này.
- Antigravity đề nghị tách Bảng 3.8. Giữ nguyên trong chương, vì Chương 4–6 dẫn các mã này liên tục. Khi dàn Word, bật lặp hàng tiêu đề.

**Câu đã chốt theo ý kiến phản biện (nhóm có thể đổi):**
1. Dùng Hình 3.1 mới thay Hình 4.1 của v3.0.
2. Giữ đủ 18 dòng của Bảng 3.8 trong chương.
3. Giữ Ví dụ 3.1 và 3.2 trong chương.

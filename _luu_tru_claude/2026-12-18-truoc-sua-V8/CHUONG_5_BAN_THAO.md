# CHƯƠNG 5. CẤU HÌNH C5, KIỂM THỬ VÀ ĐỐI CHIẾU HIỆU NĂNG BẰNG RCBD

Chương 4 kết thúc với hai vấn đề C4 chưa giải quyết. Thứ nhất, ở C2 và C3, quyền đọc theo collection cho phép hr_staff đọc `salary` dạng rõ (A3). Thứ hai, ba tấn công A7, A8, A9 đi qua tài khoản ứng dụng hợp lệ nên vẫn thành công trên C4. Chương này trình bày cấu hình C5 nhắm vào bốn điểm đó, kiểm lại C5 bằng ba nhóm phép thử, rồi đo lại chi phí của từng lớp bằng thiết kế khối ngẫu nhiên đầy đủ (RCBD). Chương trả lời phần C5 của RQ1 và phần "ước lượng còn đứng được khi đã ngẫu nhiên hóa thứ tự chạy" của RQ2.

Các nguồn số liệu (mã theo bảng nguồn gốc thực nghiệm ở mục 3.4):

- RCBD 20 khối × 6 cấu hình × 8 workload, chạy ngày 26/11/2026 trên máy Intel Core i7-14700K [E2].
- Ma trận tấn công A1–A9 trên C0–C5 ngày 26/11/2026 [E3], và cột C5 chạy lại ngày 17/12/2026 sau khi sửa quyền của hr_staff [E11].
- SEC01–SEC22 trên C5 trước [E7] và sau khi sửa quyền [E9].
- Phép thử quyền ghi của hr_staff trên C5 trước [E8] và sau khi sửa quyền [E13].
- Phép thử quyền ghi của hai tài khoản còn quyền ghi [E15] và bản quét decrypt [E16].
- Phân tích lại dữ liệu benchmark gốc trên 8 workload chung với RCBD, không đo thêm [E17].

Các lượt chạy này khác nhau về ngày và máy đo. RCBD [E2] và ma trận gốc [E3] chạy trên i7-14700K theo nhóm thực hiện; các lượt ngày 17/12/2026 [E7–E16] chạy trên máy AMD Ryzen 5 5500U (căn cứ của từng lượt ở Bảng 3.8). Chương này không ghép số hiệu năng và kết quả chặn tấn công thành một chỉ số chung.

## 5.1. Thiết kế C5, lý do chọn view và cái giá về nghiệp vụ

### 5.1.1. Các thay đổi so với C4

C5 là C4 cộng các thay đổi trong Bảng 5.1. Mã nguồn của C0–C4 được giữ nguyên để dữ liệu benchmark gốc vẫn tái lập được. Các thay đổi về quyền, view và validator chỉ được kích hoạt khi `LAB_CONFIG=C5` (`docker/shared/init-rbac.js`, `scripts/seed/seed.mjs`). Quyền của tài khoản ứng dụng (`application_user`) ở C5 giống hệt C4.

*Bảng 5.1. Các thay đổi của C5 so với C4*

| Thành phần | C4 | C5 | Mối đe dọa hoặc mục đích |
|---|---|---|---|
| Server-side JavaScript | Bật (mặc định) | `security.javascriptEnabled: false` | T7 (A7) |
| Quyền đọc của hr_staff | `find` trên `employees` và `departments` | `find` trên view `employees_directory` và `departments` | T2/T5 (A3) |
| Quyền ghi của hr_staff | `insert`, `update` trên `employees` | Không có quyền ghi nào (sửa ngày 17/12/2026, xem 5.2.3) | Toàn vẹn ciphertext (WP1–WP3) |
| Quyền của auditor | `find` trên `employees`, `departments`, `contracts`, `application_logs`, `security_events` | Như C4, nhưng `employees` được thay bằng view `employees_directory` | T2/T5 (A3) |
| hr_manager | CRUD trên `employees`, `salaries`, `contracts`, `confidential_documents`; `find` trên `departments`; không đọc key vault | Thêm `find` trên `encryption.__keyVault` và trên view | Cho phép giải mã khi nghiệp vụ cần |
| Schema validation | Không | `$jsonSchema`, `validationLevel: "strict"`, `validationAction: "error"`; ba trường nhạy cảm phải có kiểu `binData` | T8 (A9) |
| Xử lý đầu vào ở ứng dụng | Handler dễ tổn thương chép JSON vào filter (phiên bản dùng trong ma trận) | Input guard: chỉ nhận giá trị scalar, từ chối key bắt đầu bằng `$` hoặc chứa `.` | T7 (A8) |
| TLS | `requireTLS` | `requireTLS` + `disabledProtocols: TLS1_0,TLS1_1` | T4 |

*Ghi chú Bảng 5.1.*
- Hàng quyền ghi của hr_staff là thay đổi ngày 17/12/2026. Ma trận gốc [E3] và RCBD [E2] chạy ngày 26/11/2026, khi hr_staff ở C5 còn `insert`/`update` trên `employees`.
- Hàng TLS là thiết lập cấu hình. Lab chưa có phép thử bắt tay bằng TLS 1.0/1.1, nên báo cáo không khẳng định C5 khác C4 ở tầng TLS. Cấu hình C5 cũng đặt `allowConnectionsWithoutCertificates: true`, tức là chưa bắt buộc chứng chỉ phía client. Cả hai điểm được đưa vào bảng rủi ro còn lại ở mục 5.4.3.

Ví dụ 5.1 và 5.2 trích phần cấu hình và phần lược đồ, phân quyền tương ứng.

*Ví dụ 5.1. Phần bổ sung trong `docker/c5/mongod.conf` của C5 (rút gọn)*

```yaml
net:
  tls:
    mode: requireTLS
    allowConnectionsWithoutCertificates: true
    disabledProtocols: TLS1_0,TLS1_1
security:
  authorization: enabled
  javascriptEnabled: false   # chặn $where, $function, $accumulator, mapReduce JavaScript
```

*Ví dụ 5.2. Validator, view và quyền của hr_staff ở C5 (rút gọn từ `scripts/seed/seed.mjs` và `docker/shared/init-rbac.js`)*

```javascript
db.createCollection("employees", {
  validator: { $jsonSchema: { bsonType: "object",
    required: ["employeeCode", "fullName", "departmentId", "email",
               "citizenId", "salary", "bankAccount", "active", "createdAt"],
    properties: {
      employeeCode: { bsonType: "string", pattern: "^[A-Z0-9-]{3,80}$" },
      citizenId:   { bsonType: "binData" },
      salary:      { bsonType: "binData" },
      bankAccount: { bsonType: "binData" }, ... } } },
  validationLevel: "strict", validationAction: "error" })

db.createCollection("employees_directory", { viewOn: "employees",
  pipeline: [ { $project: { _id: 1, employeeCode: 1, fullName: 1, departmentId: 1,
                            email: 1, phone: 1, active: 1, createdAt: 1 } } ] })

// hr_staff (C5, sau ngày 17/12/2026): chỉ đọc view và departments, không có quyền ghi
{ resource: { db: "secure_hr_db", collection: "employees_directory" }, actions: ["find"] },
{ resource: { db: "secure_hr_db", collection: "departments" }, actions: ["find"] }
```

View dùng phép chiếu liệt kê trường được giữ (inclusion projection). Một trường mới thêm vào `employees` sẽ không tự xuất hiện trong view nếu không được thêm vào danh sách `DIRECTORY_FIELDS`.

### 5.1.2. Vì sao chọn view

Mục 1.1 đã nêu ba cách tách quyền đọc trường nhạy cảm nhúng trong `employees`: chuyển trường sang collection riêng, cấp quyền trên view chiếu, và mã hóa trường ở client. Bảng 5.2 so sánh ba cách đó với cách thứ tư thường gặp là lọc trường ở ứng dụng.

*Bảng 5.2. Các cách ngăn vai trò quyền thấp đọc trường nhạy cảm nhúng trong document*

| Cách làm | Điểm kiểm soát | Thay đổi lược đồ và ứng dụng | Giới hạn | Trong lab |
|---|---|---|---|---|
| View chiếu (C5) | RBAC của server: vai trò chỉ có `find` trên view, không có quyền trên collection gốc | Giữ nguyên lược đồ embedding và đường truy cập của ứng dụng | View chỉ đọc: thao tác ghi lên view trả về lỗi ([Views v8.0](https://www.mongodb.com/docs/v8.0/core/views/)). Vai trò chỉ đọc view thì không tự sửa hồ sơ được (5.1.3). | Đã kiểm: SEC16–SEC18, A3 trên C5 |
| Tách collection (ví dụ `employees_public` / `employees_sensitive`) | RBAC theo collection là đủ | Đổi lược đồ: đọc hồ sơ đầy đủ cần `$lookup` hoặc hai truy vấn; ghi cả hai phần cần transaction nhiều document | Mất hai ưu điểm của embedding nêu ở Bảng 2.2: đọc trong một document và tính nguyên tử trên một document | Chưa làm; đưa vào Hướng phát triển |
| Chỉ CSFLE (như C4) | Khóa: vai trò không có quyền đọc key vault và không có khóa thì không giải mã được | Không đổi lược đồ | Vai trò vẫn đọc được ciphertext. Nếu còn quyền ghi, vai trò đó làm giả, ghi đè hoặc tráo được ciphertext (WP1–WP3 trên C5 ban đầu, mục 5.2.3) | Đã kiểm: A3 trên C4 |
| Lọc trường ở ứng dụng (projection hoặc `$redact` trong truy vấn của ứng dụng) | Mã ứng dụng | Không đổi lược đồ | Tài khoản cơ sở dữ liệu vẫn có `find` trên `employees`. Ai dùng trực tiếp credential đó vẫn đọc được trường nhạy cảm | Không dùng |

C5 kết hợp view với CSFLE đã có từ C4. View chặn hr_staff và auditor ngay ở tầng phân quyền, nên hai vai trò này không nhận được cả ciphertext của ba trường nhạy cảm. CSFLE vẫn bảo vệ ba trường trước DBA, server bị chiếm và bản sao đĩa (A5, A6). Đây là lý do C5 giữ cả hai lớp thay vì chọn một.

### 5.1.3. Cái giá về nghiệp vụ khi bỏ quyền ghi của hr_staff

Ở C5 sau ngày 17/12/2026, hr_staff chỉ đọc danh bạ qua view. Vai trò này không còn tự sửa các trường cơ bản như `email`, `phone`, `departmentId`. Việc sửa hồ sơ cơ bản chuyển cho hr_manager hoặc đi qua ứng dụng (`application_user`).

Trong lab chưa có luồng hợp lệ nào để hr_staff tự tạo hồ sơ, vì hr_staff không đọc được key vault nên không tạo được ciphertext cho ba trường nhạy cảm. `$jsonSchema` chỉ kiểm kiểu `binData`; việc giá trị đó là ciphertext thật do ứng dụng bảo đảm. Quyền `insert`/`update` của hr_staff ở C5 ban đầu vì vậy không phục vụ luồng nghiệp vụ nào đã có trong lab, nhưng lại mở đường làm giả và tráo ciphertext (mục 5.2.3).

Cách làm này có hai hệ quả cần nêu rõ:
- Khối lượng công việc sửa hồ sơ dồn sang hr_manager hoặc ứng dụng.
- Quyền ghi tập trung vào hai tài khoản vốn đã có quyền rộng hơn. Mục 5.4.3 cho thấy hai tài khoản này vẫn làm giả, tráo và xóa được dữ liệu trên canary.

Tách collection giải quyết được tận gốc vấn đề này: hr_staff có thể được cấp quyền ghi trên phần công khai mà không chạm vào ciphertext. Phương án này không được triển khai trong nghiên cứu và được đưa vào Hướng phát triển.

## 5.2. Kiểm thử C5

Mục này kể theo thứ tự các lượt chạy có trong tệp kết quả: cấu hình C5 ban đầu, phép thử quyền ghi phát hiện vấn đề, sửa quyền của hr_staff, rồi chạy lại.

### 5.2.1. SEC01–SEC22

C5 chạy toàn bộ SEC01–SEC22 hai lần: lượt trước khi sửa quyền của hr_staff [E7] và lượt sau khi sửa [E9]. Cả hai lượt đều đạt 22/22 PASS. SEC01–SEC15 giữ nguyên ý nghĩa như ở C4, trừ SEC04: ở C5, SEC04 kiểm hr_staff đọc được view `employees_directory` thay cho collection gốc. Không ca SEC nào kiểm quyền ghi của hr_staff, nên việc sửa quyền không làm thay đổi kết quả SEC. Bảng 5.3 trình bày bảy ca bổ sung của lượt sau khi sửa.

*Bảng 5.3. Kết quả SEC16–SEC22 trên C5 (lượt 17/12/2026, sau khi sửa quyền)*

| ID | Kỳ vọng | Kết quả thực tế | Trạng thái |
|---|---|---|---|
| SEC16 | hr_staff không đọc được collection gốc `employees` | Bị từ chối | PASS |
| SEC17 | View `employees_directory` không trả về `citizenId`, `salary`, `bankAccount` | Kiểm 200 document; 0 document có trường nhạy cảm | PASS |
| SEC18 | auditor đọc được view nhưng không đọc được collection gốc | Collection gốc bị từ chối; view được phép | PASS |
| SEC19 | JavaScript phía server (`$where`) bị từ chối khi `javascriptEnabled: false` | Bị từ chối | PASS |
| SEC20 | `$jsonSchema` từ chối ghi dạng rõ vào ba trường nhạy cảm | Bị từ chối | PASS |
| SEC21 | hr_manager có khóa và quyền `find` trên key vault giải mã được `salary` | Giải mã thành công | PASS |
| SEC22 | Input guard từ chối payload chèn toán tử; tra cứu hợp lệ vẫn thành công | Payload bị từ chối; tra cứu hợp lệ trả về EMP000001 | PASS |

*Ghi chú Bảng 5.3.* Hai cột giữa được dịch từ đầu ra tiếng Anh của script. Nguồn: `MongoDB/benchmark/extension/security/security-test-results-C5.json` [E9]. Thông báo lỗi của SEC16 và SEC18 là "not authorized on secure_hr_db to execute command { find: "employees", ... }"; của SEC19 là "no globalScriptEngine in $where parsing"; của SEC20 là "Document failed validation". SEC22 gọi trực tiếp hàm guard `safeEmployeeLookup`, không đi qua HTTP API.

### 5.2.2. Cột C5 của ma trận tấn công

Cột C5 của ma trận gốc [E3] chạy ngày 26/11/2026, khi hr_staff ở C5 còn quyền ghi. Sau khi sửa quyền, cột C5 được chạy lại trên container dựng mới và dataset seed lại, cùng checksum với các lượt trước [E11]. Hai lượt cho cùng kết quả: 9/9 tấn công bị chặn, với cùng control ở mỗi tấn công. Bảng 5.4 ghi kết quả của lượt chạy lại.

*Bảng 5.4. Cột C5 của ma trận tấn công (lượt 17/12/2026, sau khi sửa quyền)*

| Mã | Tấn công | Kết quả | Control chặn | Chi tiết |
|---|---|---|---|---|
| A1 | Đọc dữ liệu không xác thực | BLOCKED | Authentication (SCRAM-SHA-256) | Command find requires authentication |
| A2 | Lạm quyền tài khoản ứng dụng | BLOCKED | Least-privilege custom role | Đọc `salaries` và drop `attack_canary` đều bị từ chối (not authorized) |
| A3 | Nhân viên quyền thấp đọc trường nhạy cảm | BLOCKED | RBAC + view `employees_directory` | `find` trên `employees` bị từ chối; view chỉ trả về `_id`, `employeeCode`, `fullName`, `departmentId`, `email`, `phone`, `active`, `createdAt` |
| A4 | Nghe lén đường truyền | BLOCKED | TLS (requireTLS) | Chụp 13.516 byte bản ghi TLS; không có dấu plaintext nào |
| A5 | DBA/root đọc trường nhạy cảm | BLOCKED | Explicit CSFLE | root chỉ thấy BSON Binary subtype 6; `fullName` vẫn dạng rõ |
| A6 | Đánh cắp bản sao đĩa | BLOCKED | Explicit CSFLE | Bản sao đĩa chỉ chứa ciphertext cho ba trường nhạy cảm; `fullName` vẫn dạng rõ |
| A7 | Server-side JavaScript injection | BLOCKED | `security.javascriptEnabled=false` | no globalScriptEngine in $where parsing |
| A8 | NoSQL operator injection | BLOCKED | Input validation tầng ứng dụng | Operator or dotted key '$ne' is not allowed at body.code. |
| A9 | Ghi trường nhạy cảm dạng rõ | BLOCKED | `$jsonSchema` validator (bsonType binData) | Document failed validation |

*Ghi chú Bảng 5.4.* Nguồn: `MongoDB/benchmark/extension/attack-matrix-c5-sau-sua/attack-matrix.json` [E11]. Ở A3, tệp này không lưu thông báo lỗi khi đọc `employees`; SEC16 ghi lỗi "not authorized" cho cùng thao tác và cùng tài khoản [E9]. A5 và A6 cho thấy `fullName` không được mã hóa; điểm này nằm trong bảng rủi ro còn lại (mục 5.4.3).

So với C4, C5 đóng thêm A7, A8 và A9. Với A3, control chặn đổi từ "CSFLE + RBAC trên key vault" ở C4 sang "RBAC + view" ở C5: hr_staff không còn đọc được cả ciphertext.

### 5.2.3. Phép thử quyền ghi của hr_staff (WP)

SEC và ma trận chỉ kiểm quyền đọc của hr_staff. Lượt phép thử quyền ghi đầu tiên trên C5 ban đầu [E8], khi hr_staff còn `insert`/`update` trên `employees`, cho thấy ba trong năm phép thử được server chấp nhận:

- **WP1.** hr_staff chèn một employee mới với ba trường nhạy cảm là BinData subtype 6 giả. Server chấp nhận vì `$jsonSchema` chỉ kiểm kiểu `binData`. Khi hr_manager giải mã, thư viện không báo lỗi mà trả về một giá trị Binary. Script của lượt này không so từng byte.
- **WP2.** hr_staff ghi đè `salary` của một document bằng BinData giả; `modifiedCount` = 1.
- **WP3.** hr_staff dùng pipeline update `{$set: {salary: "$citizenId"}}` để chép ciphertext của `citizenId` sang `salary`. hr_manager giải mã `salary` và nhận được giá trị `citizenId`.

Hai phép thử còn lại không thành công. WP4 (đọc document gốc qua `findOneAndUpdate`) bị từ chối với thông báo "not authorized", vì hr_staff có `update` nhưng không có `find` trên `employees`. WP5 (dò lương bằng `matchedCount` khi đoán đúng giá trị) cho `matchedCount` = 0, vì CSFLE randomized mã hóa cùng một giá trị thành ciphertext khác nhau.

hr_staff không đọc được key vault nên không tạo được ciphertext hợp lệ cho ba trường nhạy cảm. Với ba trường này, quyền ghi của vai trò không phục vụ luồng nghiệp vụ nào trong lab mà chỉ mở đường làm giả, ghi đè hoặc tráo ciphertext. Quyền `insert`/`update` của hr_staff ở C5 được bỏ (Bảng 5.1), rồi phép thử được mở rộng thành 12 phép, chạy lại trên C5 sau khi sửa [E13]. Bảng 5.5 đặt hai lượt cạnh nhau.

*Bảng 5.5. Phép thử quyền ghi của hr_staff trên C5 trước và sau khi sửa quyền*

| Nhóm bề mặt | ID | Phép thử | C5 ban đầu [E8] | C5 sau khi sửa [E13] |
|---|---|---|---|---|
| Ghi trực tiếp vào `employees` | WP1 | Insert employee có ba trường nhạy cảm là BinData subtype 6 giả | **Được chấp nhận** | Từ chối, code 13 |
| | WP1b | Như WP1, BinData subtype 0 | Chưa thử | Từ chối, code 13 |
| | WP2 | Ghi đè `salary` bằng BinData giả | **Được chấp nhận** | Từ chối, code 13 |
| | WP3 | Pipeline update `{$set: {salary: "$citizenId"}}` | **Được chấp nhận** | Từ chối, code 13 |
| | WP4 | Đọc document gốc qua `findOneAndUpdate` | Bị từ chối (not authorized) | Từ chối, code 13 |
| | WP5 | Dò lương bằng `matchedCount` | `matchedCount` = 0 | Từ chối, code 13 |
| | WP9a | `deleteOne` một employee | Chưa thử | Từ chối, code 13 |
| Ghi gián tiếp qua aggregation | WP6 | `$merge` từ view vào `employees` | Chưa thử | Từ chối, code 13 |
| | WP7 | `$out` từ view ra collection mới | Chưa thử | Từ chối, code 13 |
| Ghi vào view | WP8a | Insert vào view `employees_directory` | Chưa thử | Từ chối, code 13 |
| Đọc key vault | WP8b | `find` trên `encryption.__keyVault` | Chưa thử | Từ chối, code 13 |
| Lệnh cấp collection | WP9b | `collMod` trên `employees` (không tùy chọn) | Chưa thử | Từ chối, code 13 |

*Ghi chú Bảng 5.5.* Nguồn: `MongoDB/benchmark/extension/_archive/2026-12-17-truoc-sua-hr_staff/security-write-probes/c5-write-probes.json` [E8] và `MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json` [E13]. Code 13 là lỗi Unauthorized của RBAC.

Cách đọc kết quả E13:

- **Phân loại.** Script ghi REJECTED khi server từ chối với code 13 (RBAC), 121 (`$jsonSchema`) hoặc 166 (view); mọi lỗi khác được ghi là ERROR và bị coi là không an toàn. E13 chỉ có code 13.
- **Dữ liệu.** Mọi thao tác thay đổi document chỉ chạm canary do script tạo, lọc theo `_id` hoặc tiền tố của lượt chạy. WP9b là lệnh cấp collection, không có tùy chọn, và bị từ chối. Canary được xóa trong khối `finally`. Sau lượt chạy, tổng số employee vẫn là 10.000; phép kiểm này chỉ so tổng số, không đếm canary còn sót theo tiền tố.
- **Ciphertext giả.** Dài 96 byte, byte đầu 0xFF.
- **RBAC chặn trước validator.** Vì mọi thao tác ghi của hr_staff bị RBAC chặn trước khi tới validator, WP1b không nói gì về `$jsonSchema` và WP5 không còn kiểm được hiện tượng dò lương. Câu hỏi về validator được kiểm ở WPM1 (mục 5.4.3). Câu hỏi dò lương chưa được kiểm lại với tài khoản còn quyền ghi; bằng chứng duy nhất là một điều kiện thử ở E8.
- **WP7 và WP8a.** Kết luận "không còn collection sót" của WP7 được suy từ việc lệnh bị từ chối; script không liệt kê lại namespace. WP8a bị RBAC chặn trước khi tới lớp view (code 166), nên không chứng minh được view tự chặn ghi.
- **Phạm vi tác nhân.** Cả 12 phép thử đều do hr_staff thực hiện. WP không thử auditor.

Hai lượt trung gian dùng script bản 1 và bản 2 [E10, E12] được lưu ở thư mục `_archive`. Kết quả chính của mục này là E13.

**Tổng hợp 5.2.** Sau khi bỏ quyền ghi của hr_staff, mọi phép thử trên năm nhóm bề mặt đều bị RBAC từ chối (code 13). Năm nhóm là ghi trực tiếp, aggregation, view, key vault và lệnh cấp collection. Cùng với 22/22 SEC và 9/9 kịch bản của ma trận, C5 đóng được A3 và A7–A9 trong phạm vi đã kiểm. Phạm vi đó là các kịch bản viết sẵn, chạy trên một mongod standalone; SEC22 và A8 gọi trực tiếp hàm guard. Mục 5.4.3 xét các tài khoản còn quyền ghi.

## 5.3. Thiết kế và kết quả RCBD

### 5.3.1. Thiết kế

Trong benchmark gốc, các cấu hình chạy theo thứ tự cố định C0 → C4. Mọi trôi chậm theo thời gian, như nhiệt độ CPU, trạng thái máy ảo của Docker Desktop hay tải nền, vì vậy bị lẫn với hiệu ứng cấu hình (mục 4.3.3). RCBD được thiết kế để tách hai nguồn này [E2]:

- **Khối.** 20 khối. Trong mỗi khối, cả sáu cấu hình C0–C5 chạy đúng một lần theo một hoán vị ngẫu nhiên có seed (`design.json`, seed 20261127). Mỗi lần chạy dùng container dựng mới và dataset seed lại.
- **Workload.** Mỗi lần chạy có warm-up tối đa 200 thao tác cho mỗi workload (riêng W7 warm-up 3 aggregation), rồi đo 8 workload: W1 Insert, W2 Read `_id`, W3 Read index, W5 Update nhạy cảm, W7 Aggregation, W8 Read c = 10, W9 Write c = 10, W10 Roundtrip. Mỗi workload 1.000 thao tác, riêng aggregation 20 thao tác. Thứ tự workload cũng ngẫu nhiên theo khối.
- **Toàn vẹn.** 120 lần dựng, 0 lỗi thao tác, một checksum dataset duy nhất (`78dec25c…`).
- **Thời gian và máy.** Từ 20:40:54 đến 21:06:08 UTC ngày 26/11/2026, trên máy Intel Core i7-14700K, RAM 31,769 GiB, Windows 11 Pro, Docker 29.8.2. CPU được ghi trong `extension/rcbd/evidence/environment-C4.json`. Giới hạn container giống benchmark gốc: 2 CPU, 4 GiB. Image MongoDB, Node.js, driver và `mongodb-client-encryption` cùng phiên bản với benchmark gốc; Docker khác phiên bản (29.6.2 ở benchmark gốc).
- **Tài khoản đo.** Mọi workload chạy bằng tài khoản ứng dụng `app` (`run-randomized-blocks.mjs:82`).

Phân tích ghép cặp trong từng khối, nên phần trôi chung cho cả khối được loại khỏi tỷ số, với giả định trôi tác động theo tỷ lệ lên các cấu hình trong cùng khối:

- **Chỉ số chính:** độ trễ trung vị (p50) của mỗi lần đo workload.
- **Thay đổi trong khối:** r = p50(cấu hình mới) / p50(cấu hình cũ) − 1.
- **Ước lượng theo workload:** trung vị của r qua 20 khối, kèm CI 95% bootstrap lấy mẫu lại 20 khối, 10.000 lần.
- **Ước lượng cấp lớp:** trung vị của 8 ước lượng theo workload. CI 95% cấp lớp bootstrap trên chính 8 ước lượng điểm đó, không lấy mẫu lại 20 khối, nên không mang theo độ bất định bên trong từng workload.
- **Kiểm định:** Wilcoxon signed-rank chính xác trên r. Hiệu chỉnh Holm cho 40 phép so sánh cặp liền kề (C1/C0 đến C5/C4, mỗi phép 8 workload).
- **Hàng C4/C0:** dùng hiệu chỉnh Bonferroni trong 8 workload (p × 8), không thuộc họ Holm.
- **Cỡ hiệu ứng:** trung bình chia độ lệch chuẩn của ln(tỷ số p50) theo khối.
- **Độ nhạy:** phân tích theo độ trễ trung bình của từng lần đo, kèm t-test cặp.

Khi kiểm dữ liệu, 4 trong 960 lần đo workload có p50 cao hơn 3 lần mức thông thường của chính cấu hình đó:

- Khối 12, C2, W3 c = 1: ×8,8.
- Khối 12, C2, W9 c = 10: ×12,06.
- Khối 17, C3, W1 c = 1: ×4,75.
- Khối 13, C5, W9 c = 10: ×3,46.

Các điểm này được xác định bằng ngưỡng ×3 so với trung vị của cùng cấu hình và workload. Giả thuyết của nhóm là nhiễu từ máy host, không phải đặc trưng của cấu hình; số liệu hiện có không có phân tích loại trừ để kiểm giả thuyết này. Các điểm này kéo trung bình số học đi xa, nên nghiên cứu chọn p50 làm chỉ số chính. Không lần đo nào bị loại; phân tích theo trung bình được giữ làm phân tích độ nhạy.

**Phạm vi.** RCBD chạy ngày 26/11/2026, trên phân quyền trước khi sửa quyền của hr_staff. Thí nghiệm không cần chạy lại sau khi sửa, vì RCBD chỉ đo bằng tài khoản ứng dụng và quyền của tài khoản này ở C5 không đổi. Ngược lại, RCBD không đo việc hr_staff hoặc auditor đọc qua view, và không đo chi phí khi chuyển thao tác sửa hồ sơ cơ bản sang ứng dụng.

### 5.3.2. Kết quả

Bảng 5.6 ghi độ trễ p50 theo cấu hình, và Hình 5.1 biểu diễn cùng số liệu tương đối so với C0. Bảng 5.7 tổng hợp theo lớp, Bảng 5.8 liệt kê các so sánh có ý nghĩa.

*Bảng 5.6. Độ trễ p50 (ms, trung vị qua 20 khối) theo cấu hình trong RCBD*

| Workload | C0 | C1 | C2 | C3 | C4 | C5 |
|---|---|---|---|---|---|---|
| W1 Insert | 0,448 | 0,451 | 0,441 | 0,463 | 0,557 | 0,560 |
| W2 Read `_id` | 0,429 | 0,439 | 0,435 | 0,461 | 0,467 | 0,471 |
| W3 Read index | 0,448 | 0,454 | 0,460 | 0,481 | 0,481 | 0,486 |
| W5 Update nhạy cảm | 0,436 | 0,445 | 0,442 | 0,470 | 0,526 | 0,529 |
| W7 Aggregation | 2,827 | 2,848 | 2,822 | 2,836 | 3,258 | 3,142 |
| W8 Read c = 10 | 1,051 | 0,782 | 0,844 | 0,953 | 1,051 | 0,939 |
| W9 Write c = 10 | 0,893 | 0,743 | 0,729 | 0,860 | 0,890 | 0,825 |
| W10 Roundtrip | 0,882 | 0,913 | 0,902 | 0,958 | 1,094 | 1,088 |

*Ghi chú Bảng 5.6.* Nguồn: `MongoDB/benchmark/extension/rcbd/rcbd-descriptive.csv`, cột `medianP50LatencyMs` [E2]. Giá trị theo cột không nên so trực tiếp giữa các cấu hình, nhất là ở W8 và W9 (xem 5.3.3). Kết luận dựa trên tỷ số trong khối ở Bảng 5.7 và 5.8.

*Bảng 5.7. Kết quả theo lớp trong RCBD (p50, Wilcoxon, Holm) và phân tích độ nhạy*

| Lớp | Δ p50 trung vị | CI95 bootstrap (%) | Workload tăng | Có ý nghĩa | Δ theo trung bình (độ nhạy) |
|---|---|---|---|---|---|
| C1/C0 Authentication | +0,21% | [−2,69; 1,12] | 5/8 | 0/8 | −0,22% |
| C2/C1 Least-privilege RBAC | +0,76% | [0,21; 1,09] | 8/8 | 0/8 | +8,96% |
| C3/C2 TLS | +3,81% | [2,92; 5,53] | 7/8 | 0/8 | −6,76% |
| C4/C3 Explicit CSFLE | +8,19% | [0,78; 15,77] | 7/8 | 4/8 | +12,96% |
| C5/C4 Hardening C5 | −0,31% | [−2,77; 1,15] | 3/8 | 0/8 | −3,79% |
| C4/C0 Tổng C4 so với C0 | +12,86% | [9,48; 22,77] | 8/8 | 6/8 (Bonferroni) | +13,41% |

*Ghi chú Bảng 5.7.* Nguồn: `MongoDB/benchmark/extension/rcbd/rcbd-layer-summary.csv` [E2]; tệp ghi ba chữ số thập phân (ví dụ 0,758 và 8,187). "Workload tăng" là số workload có trung vị r dương. Cột "Có ý nghĩa" dùng Holm trên 40 phép, trừ hàng C4/C0 dùng Bonferroni trong 8 workload. CI95 cấp lớp bootstrap trên 8 ước lượng workload (5.3.1).

*Bảng 5.8. Các so sánh cặp có ý nghĩa sau Holm trong RCBD*

| So sánh | Workload | Δ p50 | CI95 bootstrap (%) | Khối tăng | Wilcoxon p | Holm p | Cỡ hiệu ứng |
|---|---|---|---|---|---|---|---|
| C4/C3 | W1 Insert | +18,40% | [16,03; 23,45] | 19/20 | 7,08·10⁻⁴ | 0,027 | 0,30 |
| C4/C3 | W5 Update nhạy cảm | +10,88% | [8,17; 13,72] | 18/20 | 3,62·10⁻⁵ | 0,001 | 1,11 |
| C4/C3 | W7 Aggregation | +12,31% | [9,00; 16,99] | 18/20 | 3,95·10⁻⁴ | 0,015 | 1,02 |
| C4/C3 | W10 Roundtrip | +15,77% | [14,57; 17,84] | 18/20 | 7,08·10⁻⁴ | 0,027 | 1,01 |

*Ghi chú Bảng 5.8.* Nguồn: `MongoDB/benchmark/extension/rcbd/rcbd-tests.csv` [E2]. Cỡ hiệu ứng = trung bình / độ lệch chuẩn của ln(tỷ số p50) qua 20 khối, khác Hedges' g ở Chương 4. Cỡ hiệu ứng của W1 thấp (0,30) dù 19/20 khối tăng vì khối 17 có ln tỷ số −1,403: ở khối này p50 của C3 cao bất thường (×4,75, một trong bốn điểm vượt ngưỡng). Bỏ khối 17 thì cỡ hiệu ứng là 2,52 (tính lại từ `raw/`); bảng giữ nguyên số có cả khối 17.

[Hình 5.1. Độ trễ tương đối so với C0 trong cùng khối (RCBD) — dùng lại Hình 6.2 của v3.0]

### 5.3.3. Diễn giải

**CSFLE là lớp duy nhất có chi phí có ý nghĩa ở từng workload.** C4/C3 làm p50 tăng có ý nghĩa sau Holm ở W1 (+18,40%), W5 (+10,88%), W7 (+12,31%) và W10 (+15,77%) [E2]. Bốn mức tăng này nằm trong khoảng 10,88–18,40%; trung vị cấp lớp là +8,19%. Kết quả tái lập đúng ba workload có ý nghĩa trong dữ liệu gốc (W1, W5, W10) trên một máy khác. Lần này W7 cũng đạt ý nghĩa. Điều này phù hợp với giả thuyết ở mục 4.3.3 rằng document ở C4 lớn hơn khiến aggregation phải quét nhiều byte hơn; giả thuyết vẫn chưa được kiểm riêng.

**TLS có chi phí nhỏ, cùng hướng.** Trung vị +3,81% (CI95 [2,92; 5,53]%), tăng ở 7/8 workload, nhưng không workload nào có ý nghĩa sau hiệu chỉnh. Thí nghiệm chưa đủ công suất để khẳng định chi phí TLS cho từng workload. Số này đo trên loopback của Docker, không đại diện cho mạng nhiều máy.

**RBAC: ước lượng nhỏ hơn nhiều so với dữ liệu gốc.** Trung vị +0,76% (CI95 [0,21; 1,09]%). Cả 8 workload có trung vị r dương, nhưng trong từng workload chỉ 10–13/20 khối tăng, và 0/8 workload có ý nghĩa: p Holm đều bằng 1, Wilcoxon p nhỏ nhất là 0,2455 ở W9 c = 10. CI95 của từng workload đều chứa 0. CI cấp lớp [0,21; 1,09]% không chứa 0 vì được bootstrap trên 8 ước lượng điểm, đều dương, mà không mang theo độ bất định bên trong từng workload. Tám workload lại dùng chung 20 lần dựng. CI cấp lớp vì vậy chỉ là chỉ báo xu hướng cùng chiều, không phải bằng chứng có ý nghĩa thống kê. Mục 5.4.1 so ước lượng này với dữ liệu gốc.

**Authentication và các thay đổi của C5 không phân biệt được với 0.** C1/C0 +0,21% (CI95 [−2,69; 1,12]%) và C5/C4 −0,31% (CI95 [−2,77; 1,15]%) đều có khoảng tin cậy chứa 0. Với C5, trên đường truy cập của tài khoản ứng dụng, 0/8 workload có ý nghĩa sau Holm. Hai workload đồng thời có khoảng tin cậy rộng hơn: W8 c = 10 −5,41% (CI95 [−12,77; 5,83]%) và W9 c = 10 +2,37% (CI95 [−7,46; 9,75]%). Nghiên cứu không định trước ngưỡng tương đương, nên không kết luận "C5 tương đương C4" về hiệu năng. Câu đúng với dữ liệu là: RCBD không phát hiện thay đổi có ý nghĩa của C5 so với C4 trên đường truy cập của tài khoản ứng dụng.

**Phân tích độ nhạy dao động mạnh.** Theo trung bình, RBAC thành +8,96% và TLS thành −6,76%. Hai số ngược chiều này phù hợp với ảnh hưởng của hai lần đo nhiễu ở khối 12, cấu hình C2: chúng làm trung bình của C2 tăng, kéo C2/C1 lên và C3/C2 xuống. Đây là giải thích dựa trên vị trí của các lần đo nhiễu, chưa được kiểm bằng phân tích loại trừ. Kết quả này cho thấy vì sao benchmark trên máy dùng chung cần chỉ số vững và cần công bố cả lần đo nhiễu thay vì lặng lẽ loại bỏ.

**Mức tuyệt đối khác giữa hai thí nghiệm.** Độ trễ tuyệt đối ở RCBD thấp hơn nhiều: p50 của W2 ở C1 là 0,439 ms, so với 2,230 ms ở benchmark gốc (p50 từng lượt, trung vị qua 10 lượt) [E2, E17]. Hai thí nghiệm khác nhau cả máy lẫn thiết kế, nên không quy chênh lệch này riêng cho phần cứng. Tổng C4/C0 có trung vị +12,86% (CI95 [9,48; 22,77]%), tăng ở 8/8 workload, 6/8 có ý nghĩa (không có ý nghĩa ở W8 và W9 với 10 client). Một cách giải thích là chi phí mã hóa phía client gần như cố định cho mỗi thao tác, nên chiếm tỷ lệ lớn hơn khi thao tác nền nhanh hơn; giải thích này chưa được đo riêng. Dù vậy, kết quả nhắc rằng chi phí tương đối phụ thuộc phần cứng và cần được báo cáo kèm độ trễ tuyệt đối.

**Workload đồng thời nhiễu hơn.** Ở W8 và W9 (c = 10), cột C0 của Bảng 5.6 cao hơn C1–C3 (ví dụ W8: 1,051 ms so với 0,782 ms ở C1). Đây không phải chi phí của C0. Tỷ lệ C1/C0 trong từng khối dao động từ −64,5% đến +35,7% ở W8 và từ −67,7% đến +62,0% ở W9, với trung vị −3,50% và −2,68%. Ở workload đơn luồng W2, tỷ lệ này chỉ nằm trong khoảng −9,7% đến +7,5% [E2, tính lại từ `raw/`].

## 5.4. Đối chiếu benchmark gốc với RCBD, ma trận C0–C5 và rủi ro còn lại

### 5.4.1. Ước lượng chi phí RBAC qua hai thí nghiệm

Benchmark gốc cho RBAC +4,04% (Bảng 4.8), còn RCBD cho +0,76% (Bảng 5.7). Hai thí nghiệm khác nhau cùng lúc ở năm điểm: thứ tự chạy, máy đo, chỉ số độ trễ, tập workload (16 tổ hợp so với 8) và cách tổng hợp. Để tách một phần các nguồn này, dữ liệu gốc được phân tích lại trên đúng 8 workload chung với RCBD, không đo thêm [E17]. Bảng 5.9 đặt các ước lượng cạnh nhau.

*Bảng 5.9. Ước lượng chi phí RBAC (C2/C1) theo dữ liệu, chỉ số và cách tổng hợp*

| Ước lượng | Dữ liệu | Tập workload | Chỉ số trong mỗi lượt | Cách tổng hợp | Giá trị | Workload có ý nghĩa |
|---|---|---|---|---|---|---|
| Benchmark gốc (Bảng 4.8) | E1: 22/08/2026, Ryzen 5 5500U, thứ tự cố định | 16 tổ hợp | Độ trễ trung bình | Trung bình qua 10 lượt, % thay đổi, trung vị qua 16 | +4,04% | 0/16 (Holm) |
| Phân tích lại, theo trung bình | E1 | 8 tổ hợp chung với RCBD | Độ trễ trung bình | Trung bình qua 10 lượt, % thay đổi, trung vị qua 8 | +4,57% | Không kiểm định |
| Phân tích lại, theo p50 | E1 | 8 tổ hợp chung với RCBD | p50 | Trung vị qua 10 lượt, % thay đổi, trung vị qua 8 | +2,34% | Không kiểm định |
| RCBD (p50) | E2: 26/11/2026, i7-14700K, thứ tự ngẫu nhiên | 8 | p50 | Tỷ số trong từng khối, trung vị qua 20 khối, trung vị qua 8 | +0,76% [0,21; 1,09] | 0/8 (Holm) |
| RCBD, độ nhạy | E2 | 8 | Độ trễ trung bình | Trung bình qua 20 khối, % thay đổi, trung vị qua 8 | +8,96% | — |

*Ghi chú Bảng 5.9.* Ba dòng đầu không ghép cặp: mỗi cấu hình được tóm tắt riêng qua 10 lượt rồi mới lấy tỷ số. Dòng RCBD (p50) ghép cặp: tỷ số được tính trong từng khối trước. Hai dòng phân tích lại, làm tròn 6 chữ số thập phân, là +4,573255% và +2,340411% (`MongoDB/benchmark/extension/reanalysis/rbac-8-workloads.json`, script `MongoDB/benchmark/scripts/extra/rbac-reanalysis-8-workloads.mjs`) [E17]. Tám tổ hợp: W1, W2, W3, W5, W7, W10 ở c = 1; W8, W9 ở c = 10.

Trên dữ liệu gốc, chỉ riêng việc đổi cách tóm tắt từ trung bình (trong lượt và qua lượt) sang p50 và trung vị (cùng 8 workload của RCBD) đã giảm ước lượng RBAC từ +4,57% xuống +2,34%. Khi ngẫu nhiên hóa thứ tự trên máy thứ hai và tính tỷ số trong khối, ước lượng còn +0,76% (CI95 bootstrap cấp lớp [0,21; 1,09]%; 0/8 workload có ý nghĩa sau Holm). Phần chênh còn lại gộp ảnh hưởng của thứ tự chạy, phần cứng và cách ghép cặp, tổng hợp; thiết kế hiện tại không tách riêng được. Con số +2,34% là phân tích bổ sung trên dữ liệu cũ, không phải lần chạy lại benchmark. Ở cả benchmark gốc (0/16) và RCBD (0/8), không workload nào có chi phí RBAC có ý nghĩa sau Holm.

Về cơ chế, MongoDB giữ thông tin user và role trong cache sau khi xác thực ([invalidateUserCache v8.0](https://www.mongodb.com/docs/v8.0/reference/command/invalidateUserCache/)). Ước lượng RBAC nhỏ trong RCBD phù hợp với cơ chế này: kiểm một custom role với vài privilege không nhất thiết đắt hơn đáng kể so với role built-in `readWrite`. Nghiên cứu không đo riêng chi phí kiểm quyền, nên đây không phải kết luận đã được chứng minh.

Với TLS và CSFLE, hai thí nghiệm cùng hướng. TLS: +3,08% ở dữ liệu gốc, +3,81% ở RCBD. CSFLE: ba workload W1, W5, W10 có ý nghĩa ở cả hai thí nghiệm. Hai so sánh này cũng khác nhau về máy đo, chỉ số và cách tổng hợp như RBAC, nên chỉ được đọc là cùng hướng, không được đọc là cùng độ lớn (Hình 5.2).

[Hình 5.2. Chi phí trung vị theo lớp: benchmark gốc và RCBD — dùng lại Hình 6.3 của v3.0]

*Ghi chú Hình 5.2.* Điểm của nghiên cứu gốc là thay đổi độ trễ trung bình trên 16 tổ hợp; điểm của RCBD là thay đổi p50 trên 8 workload. CI95 không chứa 0 chỉ cho thấy xu hướng cùng chiều giữa các workload, không phải ý nghĩa thống kê ở từng workload (mục 5.3.3).

### 5.4.2. Ma trận tấn công C0–C5

Bảng 5.10 là nơi duy nhất trong báo cáo trình bày đủ sáu cột của ma trận. Năm cột C0–C4 và cột C5 lấy từ ma trận gốc ngày 26/11/2026 [E3]. Cột C5 chạy lại sau khi sửa quyền cho cùng kết quả [E11].

*Bảng 5.10. Control chặn từng tấn công trên C0–C5 ("—" = tấn công thành công)*

| Mã | Tấn công | C0 | C1 | C2 | C3 | C4 | C5 |
|---|---|---|---|---|---|---|---|
| A1 | Đọc không xác thực | — | Auth | Auth | Auth | Auth | Auth |
| A2 | Lạm quyền tài khoản ứng dụng | — | — | RBAC | RBAC | RBAC | RBAC |
| A3 | Nhân viên quyền thấp đọc trường nhạy cảm | — | — | — | — | CSFLE + KV | RBAC + View |
| A4 | Nghe lén đường truyền | — | — | — | TLS | TLS | TLS |
| A5 | DBA/root đọc trường nhạy cảm | — | — | — | — | CSFLE | CSFLE |
| A6 | Đánh cắp bản sao đĩa | — | — | — | — | CSFLE | CSFLE |
| A7 | Server-side JavaScript injection | — | — | — | — | — | JS off |
| A8 | NoSQL operator injection | — | — | — | — | — | Guard |
| A9 | Ghi trường nhạy cảm dạng rõ | — | — | — | — | — | Schema |
| | **Bị chặn** | **0/9** | **1/9** | **2/9** | **3/9** | **6/9** | **9/9** |

*Ghi chú Bảng 5.10.* Nguồn: E3 (C0–C5) và E11 (C5 chạy lại). Viết tắt: Auth = Authentication (SCRAM-SHA-256); RBAC = least-privilege custom role; CSFLE + KV = CSFLE + RBAC trên key vault; RBAC + View = RBAC + view `employees_directory`; TLS = requireTLS; CSFLE = explicit CSFLE; JS off = `security.javascriptEnabled=false`; Guard = input validation tầng ứng dụng; Schema = `$jsonSchema` validator (bsonType binData). Trong 9/9 của C5, tám tấn công bị chặn bởi cấu hình MongoDB và CSFLE; A8 bị chặn bởi mã ứng dụng. Tên control đầy đủ như trong tệp kết quả nằm ở Bảng 4.11 và Bảng 5.4.

[Hình 5.3. Ma trận tấn công thực nghiệm trên sáu cấu hình — dùng lại Hình 6.4 của v3.0]

*Ghi chú Hình 5.3.* Ở A8, nhãn "qua API" trong hình chỉ hàm tra cứu được gọi trực tiếp trong script, không đi qua HTTP.

Số tấn công bị chặn tăng đơn điệu 0 → 1 → 2 → 3 → 6 → 9 từ C0 đến C5 (Hình 5.3). Các bước C0–C4 đã phân tích ở mục 4.4.1. Bước C4 → C5 đóng thêm A7, A8, A9, và đổi control chặn A3 từ khóa (CSFLE + RBAC trên key vault) sang phân quyền (RBAC + view). Riêng A8 được đóng nhờ đổi hàm tra cứu của ứng dụng sang phiên bản có guard, không phải nhờ cấu hình MongoDB. Ma trận chỉ kiểm chứng ánh xạ giữa mối đe dọa và control trong 9 kịch bản đã chọn, không chứng minh C5 an toàn.

Bảng 5.11 đặt số tấn công bị chặn cạnh chi phí độ trễ đo bằng RCBD.

*Bảng 5.11. Ma trận bảo mật – hiệu năng C0–C5*

| Cấu hình | Control | Tấn công bị chặn | Δ p50 trung vị 8 workload so với C0 (RCBD) | Δ p50 W10 so với C0 | Phù hợp khi |
|---|---|---|---|---|---|
| C0 | Không | 0/9 | 0 (tham chiếu) | 0 | Chỉ làm baseline trong lab cô lập |
| C1 | SCRAM-SHA-256; `readWrite` | 1/9 | +1,0% | +3,5% | Không khuyến nghị: tài khoản ứng dụng có quyền phá hủy (A2) |
| C2 | + Least-privilege RBAC | 2/9 | +0,5% | +2,3% | Không khuyến nghị cho môi trường thật: không có TLS, dữ liệu đi dạng rõ trên đường truyền (A4) |
| C3 | + `requireTLS` | 3/9 | +5,2% | +8,6% | Mức tối thiểu cho môi trường thật khi không có trường nhạy cảm |
| C4 | + Explicit CSFLE (randomized) | 6/9 | +12,0% | +24,0% | Có dữ liệu cá nhân nhạy cảm; cần thêm control ở tầng ứng dụng |
| C5 | + View, `$jsonSchema`, tắt JavaScript, input guard; hr_staff chỉ đọc | 9/9 | +10,4% | +23,4% | Cấu hình được đề xuất cho SecureHR trong phạm vi 9 kịch bản đã kiểm, kèm các rủi ro còn lại ở mục 5.4.3 |

*Ghi chú Bảng 5.11.*
- Hai cột Δ được tính từ p50 trung vị qua 20 khối của từng workload (Bảng 5.6), không phải từ tỷ số trong khối. Vì vậy chúng khác nhẹ với Bảng 5.7, ví dụ C4/C0 là +12,0% ở đây và +12,86% ở Bảng 5.7. Với W8 và W9, các giá trị này chịu nhiễu đã nêu ở 5.3.3.
- Cột "Tấn công bị chặn" lấy từ E3 và E11, cột chi phí lấy từ E2. Giá trị 9/9 của C5 gồm tám tấn công do MongoDB và CSFLE chặn, và A8 do mã ứng dụng chặn. Số đo chi phí của C5 là của phân quyền trước ngày 17/12/2026, trên đường truy cập của tài khoản ứng dụng.
- C5 so với C4: RCBD không phát hiện thay đổi có ý nghĩa (5.3.3). Chênh lệch +12,0% và +10,4% trong bảng này không được đọc là C5 nhanh hơn C4.

### 5.4.3. Rủi ro còn lại sau C5

Mục 5.2 cho thấy hr_staff không còn ghi được gì. Câu hỏi còn lại là hai tài khoản vẫn có quyền ghi trên `employees` làm được gì. Ở C5, `application_user` và hr_manager đều có `find`/`insert`/`update`/`remove` trên `employees` và `find` trên key vault. Bảy phép thử WPM được chạy với mỗi tài khoản, chỉ trên canary [E15] (Bảng 5.12). RISK_CONFIRMED nghĩa là server thực hiện thao tác, tức rủi ro có thật với tài khoản đó.

*Bảng 5.12. Phép thử quyền ghi với hai tài khoản còn quyền ghi trên C5 (chỉ trên canary)*

| ID | Phép thử | `application_user` | hr_manager | Quan sát khi hr_manager giải mã |
|---|---|---|---|---|
| WPM1 | Insert BinData **subtype 0** (không phải ciphertext) vào ba trường nhạy cảm | RISK_CONFIRMED | RISK_CONFIRMED | `$jsonSchema` chấp nhận; decrypt báo lỗi "expected BSON binary subtype 6, got 0" |
| WPM2a | Ghi đè `salary` bằng subtype 6 giả, byte đầu 0xFF | RISK_CONFIRMED | RISK_CONFIRMED | Decrypt không báo lỗi, trả về Binary |
| WPM2b | Như WPM2a, byte đầu 0x02 | RISK_CONFIRMED | RISK_CONFIRMED | Decrypt báo lỗi "not all keys requested were satisfied"; không đọc được bản ghi |
| WPM3a | Tráo trường trong một document (pipeline update) | RISK_CONFIRMED | RISK_CONFIRMED | `salary` giải mã ra giá trị `citizenId` |
| WPM3b | Chép ciphertext `salary` của nhân viên A sang nhân viên B | RISK_CONFIRMED | RISK_CONFIRMED | B.salary giải mã không lỗi, ra lương của A |
| WPM4 | Tráo hàng loạt bằng aggregation `$merge` vào `employees` | RISK_CONFIRMED (2/2 canary) | RISK_CONFIRMED (2/2) | `salary` của cả hai canary giải mã ra `citizenId` |
| WPM5 | `deleteMany` trên canary của tài khoản đó | RISK_CONFIRMED (8/8) | RISK_CONFIRMED (8/8) | — |

*Ghi chú Bảng 5.12.* Nguồn: `MongoDB/benchmark/extension/security-write-probes/c5-privileged-write-probes.json` [E15]. Với mỗi tài khoản, server thực hiện cả 7 phép; tổng 14/14 cho WPM1–WPM5 (12/12 nếu chỉ tính WPM2–WPM5, 2/2 cho WPM1).

Bỏ quyền ghi của hr_staff chỉ đóng đường ghi của vai trò đó. Với hai tài khoản đã thử, trên canary, server thực hiện cả bảy phép: làm giả, tráo giữa trường và giữa document, ghi đè hàng loạt, xóa. Kết quả không được suy rộng sang tài khoản chưa thử. Bốn điểm cần đọc kỹ:

- **`$jsonSchema` không phân biệt subtype (WPM1).** Validator với `bsonType: "binData"` nhận cả BinData subtype 0. MongoDB 8.0 không có toán tử `$subtype`; toán tử này chỉ có từ 8.3. WPM1 cho thấy hai lớp tách nhau: server nhận bản ghi subtype 0, còn bước giải mã phía client báo lỗi chứ không trả dữ liệu sai.
- **Tráo ciphertext giữa hai document (WPM3b), phần đã đo.** Lab dùng một DEK chung cho cả ba trường. Chép ciphertext `salary` từ A sang B, B giải mã không lỗi và ra lương của A.
- **WPM3b, phần suy ra (chưa đo).** Blob CSFLE mang keyId ở byte 1–16. Explicit decrypt dùng keyId đó và không biết blob thuộc trường hay document nào. Vì vậy DEK riêng theo trường hoặc theo chủ thể tự nó không chặn tráo; hai cách này chỉ có tác dụng khi ứng dụng kiểm keyId của blob khớp với trường hoặc chủ thể trước khi dùng kết quả. Tráo giữa hai nhân viên dùng chung DEK của trường `salary` vẫn qua được nếu ứng dụng không có ràng buộc như MAC gắn `_id`. Ngoại lệ một phần: nếu mỗi trường có DEK riêng và mỗi dịch vụ đọc chỉ truy cập được DEK của trường mình (key vault hoặc CMK tách riêng), tráo giữa hai trường sẽ làm giải mã lỗi, tức bị phát hiện; tráo cùng một trường giữa hai document vẫn qua được. Lab không có cấu hình này.
- **Tráo trong một document (WPM3a).** `citizenId` là chuỗi, `salary` là số. Kiểm kiểu sau khi giải mã sẽ phát hiện lần tráo này, nhưng không phát hiện được tráo giữa hai trường cùng kiểu.
- **`$merge` (WPM4).** Phép thử dùng đúng các quyền ghi mà hai vai trò vốn có trên `employees` (`$merge` cần cả `insert` và `update` trên collection đích). Không có leo thang đặc quyền. Giá trị của phép thử là cho thấy tráo hàng loạt chỉ cần một lệnh. Tài liệu MongoDB lưu ý trường hợp `$merge` ghi vào chính collection nguồn, nên kết quả chỉ giới hạn ở 2/2 canary của mỗi vai trò.

**Ciphertext giả và CVE-2026-106434.** Ở WPM2a và WP1 (E8), giải mã một BinData subtype 6 giả không báo lỗi mà trả về Binary. Để biết giá trị trả về là gì, một bản quét được chạy phía client, không ghi vào MongoDB [E16]. Bản quét gọi `ClientEncryption.decrypt` với BinData subtype 6 dài 96 byte, byte đầu lần lượt từ 0 đến 255, với hai kiểu phần đệm (cố định và ngẫu nhiên), rồi so subtype và từng byte của kết quả với đầu vào. Cả hai kiểu phần đệm cho cùng kết quả:

- 245/256 trường hợp trả lại Binary subtype 6 trùng từng byte với đầu vào.
- 11/256 trường hợp gây lỗi, ở các byte đầu 1, 2, 4, 6, 7, 9, 11, 14, 15, 16, 17.

Phạm vi của bản quét: chỉ payload 96 byte, chưa thử độ dài khác. Script không chủ đích dùng keyId thật nhưng cũng không đối chiếu byte 1–16 với key vault, và chưa thử trường hợp byte 1–16 trùng khóa thật. Đây là số quan sát với libmongocrypt 1.20.1 và đầu vào này, không phải xác suất cho mọi blob hay mọi phiên bản.

Hành vi này khớp với CVE-2026-106434 (CWE-354, CVSS 4.0 là 5,3): explicit decrypt trả lại nguyên payload mà thư viện không nhận ra, ảnh hưởng libmongocrypt từ 1.5.0 đến trước 1.20.5 [60]. Lab còn nằm trong dải ảnh hưởng của CVE-2026-106433 (CWE-843; hồ sơ CNA ghi CVSS 4.0 là 8,7 và CVSS 3.1 là 8,8 [61]): nhầm kiểu khi xử lý key document có trường `masterKey` bị trùng, ảnh hưởng từ 1.1.0 đến trước 1.20.5. Điều kiện khai thác theo công bố là kiểm soát được nội dung key vault hoặc dữ liệu key mà server trả về. Trong lab, `application_user` và hr_manager chỉ có `find` trên key vault, quyền của system_admin giới hạn ở `secure_hr_db`, còn tài khoản `root` dùng khi seed có toàn quyền. Rủi ro này được suy ra từ công bố và từ quyền, chưa được thử.

Lab dùng `mongodb-client-encryption` 7.2.1 (libmongocrypt 1.20.1). Bản vá có từ libmongocrypt 1.20.5, đóng gói trong `mongodb-client-encryption` 7.2.2 [62]. Nghiên cứu không nâng cấp thư viện này, để mọi lượt thực nghiệm đã có cùng dùng `mongodb-client-encryption` 7.2.1 (libmongocrypt 1.20.1). Khuyến nghị: ứng dụng phải dùng libmongocrypt ≥ 1.20.5 (`mongodb-client-encryption` ≥ 7.2.2) và kiểm tra kiểu dữ liệu sau khi giải mã.

**Bảng rủi ro còn lại.** Bảng 5.13 tổng hợp các rủi ro còn lại sau C5. Cột thứ tư chỉ ghi biện pháp làm được với MongoDB Community 8.0.13, driver hoặc mã ứng dụng. Biện pháp ở tầng hệ điều hành, hạ tầng, quy trình, hoặc chỉ có trên Enterprise/Atlas nằm ở cột cuối. Explicit CSFLE và tự động giải mã có trên Community; tự động mã hóa CSFLE cần Enterprise hoặc Atlas.

*Bảng 5.13. Các rủi ro chính còn lại sau C5*

| Rủi ro | Tài khoản hoặc tác nhân | Mức bằng chứng | Giảm thiểu trong Community 8.0.13, driver hoặc ứng dụng | Ngoài DB hoặc Enterprise/Atlas |
|---|---|---|---|---|
| Làm giả, ghi đè, tráo ciphertext giữa trường và giữa document; `$merge` hàng loạt; `deleteMany` | `application_user`, hr_manager (chỉ hai tài khoản đã thử) | **Đã quan sát** trên canary (E15: WPM2–WPM5, 12/12) | Thu hẹp quyền ghi của hr_manager; chặn ở tầng API. Ứng dụng kiểm keyId của blob khớp với trường hoặc chủ thể (chỉ có tác dụng khi dùng DEK riêng theo trường hoặc chủ thể); MAC gắn `_id`; kiểm kiểu sau giải mã. Bỏ `remove` của tài khoản ứng dụng sẽ làm hỏng W6 (DELETE) và bước dọn của benchmark, nên chỉ ghi là phương án kèm đánh đổi. | Native auditing (Enterprise) để truy vết |
| `$jsonSchema` với `bsonType: "binData"` không phân biệt subtype | Tài khoản có quyền ghi; đã quan sát với `application_user`, hr_manager | **Đã quan sát** trên canary (E15: WPM1, 2/2) | Mã hóa bắt buộc qua lớp ghi của ứng dụng; quyền ghi tối thiểu. `$subtype` chỉ có từ 8.3. | Review mã (quy trình) |
| Ứng dụng nhận lại Binary thay vì lỗi khi gặp ciphertext giả (CVE-2026-106434) | Client gọi explicit decrypt với libmongocrypt ≥ 1.5.0 và < 1.20.5 | **Đã quan sát** (E16: 245/256 trả lại trùng từng byte và subtype; E15 WPM2a 2/2 và E8 WP1: nhận Binary, không lỗi) | `mongodb-client-encryption` ≥ 7.2.2; kiểm kiểu sau giải mã | Quét phụ thuộc trong CI |
| Key document độc hại gây nhầm kiểu trong libmongocrypt (CVE-2026-106433) | Ai kiểm soát được nội dung key vault hoặc dữ liệu key server trả về (trong lab: `root`; server bị chiếm) | Suy ra từ công bố CVE và quyền key vault; chưa thử | `mongodb-client-encryption` ≥ 7.2.2; không cấp quyền ghi key vault cho tài khoản ứng dụng | — |
| Lộ credential hoặc `local-master-key.bin` trên máy client; một DEK cho toàn bộ dữ liệu; cache DEK còn hiệu lực sau khi xóa | `application_user`, hr_manager, host ứng dụng | Suy ra từ cấu hình lab; hiệu ứng cache **đã quan sát** ở K3 (mục 6.2) | Explicit CSFLE với KMS từ xa (AWS, Azure, GCP, KMIP); tách DEK; chờ hết cache hoặc khởi động lại tiến trình khi crypto-shredding | Triển khai và vận hành dịch vụ KMS; bảo vệ host ứng dụng, quản lý bí mật |
| Mất, hỏng hoặc khôi phục nhầm bản sao lưu `encryption.__keyVault` (mất khả năng giải mã); bản sao lưu key vault bị lộ (DEK trong đó đã được mã hóa bằng CMK, nên mức rủi ro phụ thuộc việc kẻ đó có CMK không) | Quản trị viên, kẻ có bản sao backup | Suy ra; chưa kiểm | Giới hạn quyền đọc key vault. Trong các vai trò ứng dụng đã xét, chỉ `application_user` và hr_manager có `find`; `root` và quản trị backup là ngoại lệ. | Quy trình sao lưu và khôi phục riêng cho key vault, tách khỏi CMK |
| PII không mã hóa (`fullName`, `email`, `phone`) lộ dạng rõ trên đĩa, backup | Kẻ có bản sao đĩa hoặc backup, DBA | **Đã quan sát** cho `fullName` (A5, A6 trên C5 ở E11); `email`, `phone` suy ra từ lược đồ | Mở rộng CSFLE nếu các trường này được xếp loại nhạy cảm | Mã hóa đĩa ở tầng hệ điều hành; encryption at rest của WiredTiger (Enterprise) |
| TLS 1.0/1.1 chưa có phép thử bắt tay; chưa bắt buộc chứng chỉ client ở tầng TLS (mục 5.1.1) | Kẻ tấn công mạng, client giả | **Đã kiểm cấu hình** (`mongod.conf` của C5). SEC11 chỉ kiểm kết nối TLS với CA tin cậy thành công. Chưa thử bắt tay TLS 1.0/1.1, chưa thử bắt buộc chứng chỉ client. Cách kiểm đề xuất: `openssl s_client -tls1_1`. | Bắt buộc chứng chỉ client ở tầng TLS (mTLS); tách biệt với xác thực người dùng DB bằng X.509 (lab đang dùng SCRAM) | Quản lý vòng đời chứng chỉ (PKI) |

*Ghi chú Bảng 5.13.* Bảng giữ các rủi ro có bằng chứng quan sát được hoặc gắn trực tiếp với cấu hình C5 (quyền ghi, validator, thư viện mã hóa, khóa, TLS, PII chưa mã hóa). Sáu rủi ro còn lại nằm ở Bảng PL.2 (Phụ lục C). Nguồn về tính năng Enterprise: [Auditing v8.0](https://www.mongodb.com/docs/v8.0/core/auditing/), [Encryption at Rest v8.0](https://www.mongodb.com/docs/v8.0/core/security-encryption-at-rest/). Nguồn CVE: [60] cho CVE-2026-106434 và [61] cho CVE-2026-106433, đối chiếu thêm với Debian Security Tracker và MongoDB Alerts.

**Tổng hợp 5.4.3.** Với hai tài khoản còn quyền ghi (`application_user`, hr_manager), server chấp nhận cả 14/14 thao tác WPM trên canary: 12/12 thao tác làm giả, tráo và xóa ở WPM2–WPM5, và 2/2 lần ghi BinData subtype 0 ở WPM1 (bước giải mã phía client báo lỗi khi đọc lại bản ghi WPM1). Kết quả vạch ranh giới của bảo vệ thuần tầng cơ sở dữ liệu khi dùng `$jsonSchema` và một DEK chung. Nó dẫn tới ba khuyến nghị: quyền ghi tối thiểu, nâng `mongodb-client-encryption` lên ≥ 7.2.2, và kiểm toàn vẹn ở ứng dụng.

## 5.5. Tiểu kết chương

**Về RQ1, phần C5.** C5 đóng được A3 và A7–A9 trong các kịch bản đã kiểm, cả trước và sau khi sửa quyền của hr_staff (mục 5.2). Phép thử quyền ghi tìm ra điều mà SEC và ma trận không kiểm: quyền ghi của hr_staff ở C5 ban đầu mở đường làm giả và tráo ciphertext. Sau khi bỏ quyền này, rủi ro chuyển sang hai tài khoản còn quyền ghi và sang thư viện mã hóa (mục 5.4.3).

Đối chiếu với H1: kết quả ủng hộ H1 trong phạm vi đã kiểm. C0–C4 để hở A7–A9 ở tầng ứng dụng và tầng toàn vẹn, và chỉ các control bổ sung của C5 mới đóng được. Các control đó không thay được quyền ghi tối thiểu và kiểm toàn vẹn ở ứng dụng.

**Về RQ2, phần RCBD.** Khi thứ tự chạy được ngẫu nhiên hóa, chi phí của CSFLE vẫn có ý nghĩa ở từng workload. TLS và RBAC giữ cùng hướng tăng nhưng không workload nào có ý nghĩa; ước lượng của TLS gần với dữ liệu gốc, còn ước lượng của RBAC nhỏ hơn nhiều (mục 5.4.1). Authentication và các thay đổi của C5 không phân biệt được với 0 trên đường truy cập của tài khoản ứng dụng.

Đối chiếu với H2:
- Vế "chi phí vẫn còn khi đã kiểm soát thứ tự chạy" được ủng hộ cho CSFLE.
- Với TLS và RBAC, mới có xu hướng cùng chiều (CI95 cấp lớp không chứa 0) nhưng chưa có ý nghĩa ở từng workload, nên chưa đủ để nói vế này được ủng hộ.
- Vế này không được ủng hộ cho Authentication và C5.
- Phần tài nguyên của H2 không được RCBD đo, vì RCBD không lấy mẫu CPU và RAM.

Chương 6 chuyển sang các câu hỏi mở rộng của RQ3: truy vấn trên dữ liệu mã hóa, quản lý khóa, replica set và Queryable Encryption.

## Phụ lục đề xuất cho Chương 5 (chuyển vào phụ lục khi dàn Word)

*Bảng PL.2. Các rủi ro còn lại khác sau C5*

| Rủi ro | Tài khoản hoặc tác nhân | Mức bằng chứng | Giảm thiểu trong Community 8.0.13, driver hoặc ứng dụng | Ngoài DB hoặc Enterprise/Atlas |
|---|---|---|---|---|
| Hạ hoặc gỡ `$jsonSchema` (`collMod`), sửa hoặc xóa view, tự tạo user hoặc role | system_admin (`userAdmin` + `dbAdmin` + `readWrite` trên `secure_hr_db`) | Suy ra từ quyền, chưa chạy | Tách `userAdmin` khỏi `dbAdmin`; bỏ `readWrite` khỏi tài khoản quản trị | Nguyên tắc hai người qua change-control hoặc PAM; native auditing DDL/DCL (Enterprise) |
| Chèn hoặc làm phình log giả trong `security_events` (không có validator) | `application_user` | Suy ra từ quyền (`init-rbac.js`, `seed.mjs:97`) | `$jsonSchema` cho `security_events` | Chép log append-only ra hệ thống ngoài DB |
| Thông báo lỗi của server in lại nội dung document | Ai đọc được log lỗi của ứng dụng | **Đã quan sát** trong chi tiết lỗi mà script lưu vào artefact E13 (WP1b, WP8a), với canary tổng hợp; lượt WPM bị hỏng trước đó cũng vậy (theo nhật ký thực nghiệm). Việc ứng dụng thật ghi lỗi chứa dữ liệu nghiệp vụ vào log là suy ra. | Lọc thông báo lỗi trước khi ghi log ở ứng dụng | Log tập trung có kiểm soát truy cập |
| Mẫu truy cập và khối lượng kết quả khi dùng QE; rò rỉ tần suất của D/H với trường ít giá trị | Kẻ quan sát liên tục; kẻ có bản sao | D: **đã quan sát** (mục 6.1, 100,00% với dữ liệu phụ trợ chính xác); QE: suy ra từ tài liệu [47], [48] | Randomized CSFLE hoặc QE cho trường ít giá trị; không dùng D/H cho các trường này | — |
| NoSQL injection ngoài `safeEmployeeLookup`; DoS | Người dùng cuối, lỗi lập trình | Chưa kiểm (A8 và SEC22 chỉ gọi một hàm) | Guard dạng middleware hoặc schema ở API; `maxTimeMS` | Rate-limit ở proxy hoặc API gateway |
| Thiếu audit log của DB để truy vết (T6) | Mọi tác nhân ở các dòng trên | SEC15 kiểm một phần (cấu trúc và che dữ liệu của log ứng dụng); Community không có native auditing | Log ứng dụng có cấu trúc (như SEC15) | Log tập trung ngoài DB; native auditing (Enterprise) |

*Ghi chú Bảng PL.2.* Cùng cách chia cột và nguồn với Bảng 5.13.

---

## Ghi chú cho nhóm (không đưa vào Word)

**Mã bằng chứng** theo ghi chú G của DE_CUONG_BAN_MOI.md: E2 (RCBD), E3 (ma trận gốc), E7–E13 (SEC và WP trên C5), E15 (WPM), E16 (quét decrypt), E17 (phân tích lại RBAC trên 8 workload). E17 mới thêm vào ghi chú G cùng lượt này.

**Số Claude tự tính lại trong lượt này** (không có sẵn trong tệp tổng hợp):
- Khoảng tỷ lệ C1/C0 theo khối ở W2, W8, W9 (5.3.3): tính từ `extension/rcbd/raw/`. v3.0 ghi làm tròn (−65% đến +36%, −68% đến +62%, −10% đến +8%), khớp với số mới.
- Hai cột Δ của Bảng 5.11: tính lại từ `rcbd-descriptive.csv`, khớp với Bảng 6.15 của v3.0 (+1,0/+0,5/+5,2/+12,0/+10,4%; W10 +3,5/+2,3/+8,6/+24,0/+23,4%).
- "10–13/20 khối tăng" của RBAC (5.3.3): đọc từ cột `blocksWithIncrease` của `rcbd-tests.csv`.

**Đã sửa so với v3.0:**
- Bỏ câu "C5 là cấu hình được đề xuất sau khi ma trận tấn công chỉ ra…" (quyết định 6).
- Bảng 4.5 của v3.0 thành Bảng 5.1: thêm hàng quyền ghi của hr_staff, tách hàng auditor, ghi chú TLS.
- Ví dụ 4.5 của v3.0 (chú thích "hr_staff: insert/update trên employees") đã lỗi thời, được thay bằng Ví dụ 5.2 theo mã hiện tại. Chú thích cũ còn trong `MongoDB/docs/report/edits_ch1_5.py:241`.
- Bỏ câu "Khoảng ba điểm phần trăm chênh lệch… nhiều khả năng đến từ trôi theo thời gian" và câu "Phân tích độ nhạy… chỉ vì 4 lần đo bị nhiễu host" của v3.0 mục 6.3, thay bằng 5.4.1 và đoạn độ nhạy có nhãn "chưa kiểm".
- So sánh mức tuyệt đối giữa hai máy dùng p50 với p50 (0,439 ms so với 2,230 ms). v3.0 so p50 của RCBD với latency trung bình 2,329 ms của máy gốc.
- Bỏ "C5 đóng thêm ba lớp tấn công mà gần như không tốn chi phí hiệu năng đo được" của v3.0 mục 6.5, thay bằng câu của C.2.
- Cột cuối Bảng 5.11 đổi từ "Khuyến nghị sử dụng" thành "Phù hợp khi", và hàng C5 thêm điều kiện phạm vi.

**Hình:** chưa chèn. Hình 5.1 = Hình 6.2 của v3.0; Hình 5.2 = Hình 6.3; Hình 5.3 = Hình 6.4.

**Bản 2 (sửa theo DOI_CHIEU_CODEX_V5.md và DOI_CHIEU_ANTIGRAVITY_V5.md):**
- Bảng 5.2: thay [CẦN KIỂM CHỨNG] bằng trang Views v8.0. Theo kết quả tìm kiếm của Claude trên mongodb.com, trang này ghi "Views are read-only. Write operations on views return an error." Ở đợt 6, Claude đã mở trang và thấy đúng hai câu này.
- 5.2.3: sửa câu "quyền ghi chỉ dùng được để làm giả…" cho khớp 5.1.3 (chỉ nói về ba trường nhạy cảm).
- Bảng 5.4: hàng A2 thêm drop `attack_canary`.
- 5.3.1: warm-up tối đa 200 thao tác mỗi workload, W7 3 aggregation; tách bootstrap theo workload (20 khối) với CI cấp lớp (8 ước lượng); hạ mức "trôi bị triệt tiêu"; bốn điểm vượt ngưỡng ghi là giả thuyết nhiễu host.
- Bảng 5.8: ghi chú về cỡ hiệu ứng 0,30 của W1 (khối 17). Claude tính lại: ln tỷ số ở khối 17 là −1,403; bỏ khối 17 thì cỡ hiệu ứng là 2,52.
- 5.3.3: "10,88–18,39%" thay "11–18%"; RBAC thêm ý mọi CI theo workload đều chứa 0; "mức tuyệt đối" không quy riêng cho máy.
- Bảng 5.9: thêm cột "Workload có ý nghĩa" (0/16 ở gốc, 0/8 ở RCBD); thay "Như trên" bằng công thức độ nhạy; ghi chú ghép cặp và không ghép cặp; "làm tròn 6 chữ số".
- Bảng 5.10: viết tắt control, thêm cột tên tấn công.
- Bảng 5.11: hàng C2 đổi thành "Không khuyến nghị cho môi trường thật".
- 5.4.2: bỏ đoạn lặp ánh xạ C0–C4 (đã có ở 4.4.1).
- 5.4.3: CVSS "5,3"; câu không nâng cấp thư viện ghi đúng phiên bản; Bảng 5.13 giữ 8 rủi ro chính, 6 rủi ro còn lại sang Bảng PL.1; Tổng hợp 5.4.3 tách WPM1 khỏi WPM2–WPM5.
- 5.5: viết lại gọn hơn, bỏ lặp số với 5.2 và 5.4.3; H2 xếp TLS và RBAC cùng mức; thêm phần tài nguyên của H2.

**Bản 3 (sửa theo DOI_CHIEU_CODEX_V6.md):**
- W1 của C4/C3 là 18,40%, không phải 18,39%. CSV làm tròn thành 18,395; Claude tính lại từ `extension/rcbd/raw/` được 18,3955%. Sửa ở Bảng 5.8 và hai chỗ ở 5.3.3.
- Bảng 5.9: gọi tên dòng "RCBD (p50)" để không lẫn với dòng độ nhạy.

**Bản 4 (sửa khi viết Chương 3):** 5.4.2 thêm một câu: A8 được đóng ở mã ứng dụng, không phải ở cấu hình MongoDB. Không đổi số liệu nào.

**Bản 5 (sửa theo đối chiếu V7):** ghi chú tách 9/9 thành 8 (MongoDB và CSFLE) và 1 (mã ứng dụng) ở Bảng 5.10, 5.11; ghi chú Bảng 5.4 dẫn SEC16 cho A3. Không đổi số liệu nào.

**Câu đã chốt theo ý kiến phản biện (nhóm có thể đổi):**
1. Trích dẫn view chỉ đọc: Views v8.0.
2. Bảng 5.13 giữ 8 dòng (thêm dòng PII vì có bằng chứng quan sát A5, A6), Bảng PL.1 giữ 6 dòng.
3. Bảng 5.12 giữ đủ 7 dòng WPM.
4. Hàng C2 của Bảng 5.11 đổi thành không khuyến nghị cho môi trường thật.

**Còn để lại cho bước dàn Word:** như Chương 4 (kiểu chữ tên role, ký hiệu mã bằng chứng, Việt hóa cột của Bảng 5.3). Số CVSS 4.0 = 8,7 và cận dưới 1.1.0 của CVE-2026-106433 do Codex đối chiếu ở đợt 3–4 từ bản CNA; Antigravity đợt 5 không xác minh trực tiếp được hai số này.

# ĐỐI CHIẾU PHẢN BIỆN ĐỘC LẬP — ĐỢT 4 (ANTIGRAVITY)

**Vai trò:** Giảng viên môn Cơ sở dữ liệu nâng cao (phản biện độc lập).
**Phạm vi kiểm tra:** `DOI_CHIEU_ANTIGRAVITY_V3.md`, `DE_CUONG_BAN_MOI.md` (bản 4), `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` (mục 16), 4 script trong `MongoDB/scripts/security/` (`run-c5-write-probes.mjs`, `run-c5-privileged-write-probes.mjs`, `scan-decrypt-passthrough.mjs`, `lib/probe-common.mjs`), `MongoDB/benchmark/extension/security-write-probes/decrypt-passthrough-scan.json` (E16), cùng các tệp nguồn liên quan (`init-rbac.js`, `seed.mjs`, `encryption.mjs`, `run-security-tests.mjs`, `run-attack-matrix.mjs`, `run-randomized-blocks.mjs`, `run-key-management.mjs`, `mongod.conf`, `config.mjs`, `summarize.mjs`, `generate-chapter5.mjs`, `statistical-analysis.mjs`, `inferential.mjs`, `statistical-layer-summary.csv`).
**Tuân thủ giới hạn:** Không đọc `DOI_CHIEU_CODEX_V4.md`; không sửa tệp cũ; không đọc `.env`, `keys/`, private key trong `certs/`; không dựng `C4` hay chạy lệnh ghi trên lab.

---

## 1. Bảng xử lý các góp ý của Đợt 3 (Việc 1)

### 1.1. Mức xử lý từng ý của `DOI_CHIEU_ANTIGRAVITY_V3.md` trong bản 4

| Mục trong `DOI_CHIEU_ANTIGRAVITY_V3.md` | Nội dung góp ý đợt 3 | Mức xử lý ở bản 4 | Vị trí trong `DE_CUONG_BAN_MOI.md` (bản 4) & mã nguồn | Phần còn thiếu / lưu ý |
|---|---|---|---|---|
| **Mục 1 – Gỡ thẻ `[CẦN KIỂM CHỨNG]` / `[CẦN NHÓM XÁC NHẬN]`** | Chốt CPU `E4–E6`, Ghi chú E và Bảng `6.11` | **Một phần** | Bản 3.1 đã chốt `i7-14700K` cho `E3–E6` (dòng 133–136, 150) và viết lại Ghi chú E theo `v3.0` (dòng 73–92) | Bảng `6.11` ở dòng 396 vẫn còn `[CẦN KIỂM CHỨNG]` cho giả định phân bố 20 mức lương |
| **Mục 1 & 2.4 – Cập nhật Bảng 4.5 (TLS)** | Ghi chú ở mục `5.1` về `disabledProtocols: TLS1_0,TLS1_1` | **Đủ** | Mục "Những chỗ phải cập nhật khi viết" (dòng 309–311), mục C.2 (dòng 341), bảng thay đổi (dòng 425) | Bảng mục B dòng 174 mới nhắc thêm hàng quyền ghi cho Bảng 4.5; nên ghi chú thêm hàng TLS tại dòng 174 cho đồng bộ |
| **Mục 1 & 2.1 – `outcomeOf()`, `strayOutCollectionExists`, `WP8a`** | Làm rõ `outcomeOf` gộp `13/121/166`, `$out` suy từ `WP7`, `WP8a` bị chặn ở `13` trước tầng view `166` | **Đủ** | `DE_CUONG_BAN_MOI.md` (dòng 225–227, 241–242, 415) | Đã phản ánh trung thực và chính xác giới hạn của từng cờ/mã lỗi |
| **Mục 2.4 – Gom 12 phép `WP` theo bề mặt** | Không đếm rời `"12/12"` ở mạch chính gây cảm giác thổi phồng; gom theo nhóm bề mặt | **Một phần** | Dòng 250–255 đã gom nhóm rất rõ; dòng 63 và 416 nhắc gom theo nhóm | **Lỗi đếm nội bộ:** dòng 63 và 416 ghi `"6 nhóm bề mặt"`, nhưng danh sách thực tế ở dòng 251–255 chỉ có **5 nhóm** (trực tiếp, aggregation, view, key vault, lệnh cấp collection; dòng 256 là chú thích tất cả đều do `hr_staff` chạy, không phải nhóm thứ 6) |
| **Mục 2.2 – `WPM1`, `WPM3b`, `WPM4`** | Tách `$jsonSchema` vs `decrypt` ở `WPM1`; tách phần đo 1 DEK vs suy luận FLE1 ở `WPM3b`; đưa `WPM4` xuống phụ lục | **Đủ** | `WPM1` (dòng 265, 276, 375), `WPM3b` (dòng 277–281, 413), `WPM4` (dòng 283) | Lập luận `WPM3b` bổ sung thêm vai trò kiểm `keyId` ở ứng dụng rất sắc (xem Mục 2.3) |
| **Mục 2.3 – `E14` / `E16` quét decrypt & phạm vi** | Nêu rõ giới hạn `96` byte, `keyId` không trùng vault và phạm vi `libmongocrypt 1.20.1` | **Đủ** | `scan-decrypt-passthrough.mjs` bản 2 (E16), `decrypt-passthrough-scan.json`, `DE_CUONG_BAN_MOI.md` (dòng 286–297) | E16 đã kiểm tra từng byte và SHA-256 vào/ra cho `245/256` dòng `PASSTHROUGH_IDENTICAL` |
| **Mục 3 – Sửa bảng rủi ro C.5** | Sửa `14/14` → `12/12`, tách cột Community/ngoài DB, thêm dòng backup `__keyVault`, sửa nhãn TLS | **Đủ** | Mục C.5 (dòng 367–386, 411, 420) | Còn 3 điểm nhỏ về chia cột và bằng chứng cần tinh chỉnh (xem Mục 2.1–2.2) |
| **Mục 4 – Mạch kể Chương 5 (`5.2` / `5.4`)** | Đặt `5.2` và `5.4` nối tiếp mạch lạc không tự hạ đóng góp C5 | **Đủ** | Dòng 315–316 | Đã sửa các lỗi tên/vai trò từ V3; vẫn có thể siết gọn hơn dưới 120 chữ (xem Mục 3) |
| **Mục 5 – Quyết định 10 (thứ tự `RBAC`/`TLS` đảo)** | Nêu rõ hai công thức throughput và lý do đảo thứ tự | **Một phần** | Quyết định 10 (dòng 25–35), C.4 (dòng 355–358) | **Diễn đạt chưa đúng mã nguồn ở dòng 35** (`"tổng gộp toàn bộ, và trung vị qua tổ hợp"` — xem Mục 4) |
| **Các ý bị từ chối vì sai tên/vai trò lab** | `WP9a/b` cho `auditor`, `WPM5` ghi `0`, `WP8a` giá trị `079200099900`, tên không tồn tại trong lab, `salaries` là lịch sử, QE chống tráo ciphertext | **Không nhận** | Dòng 428–434 | Chi tiết đánh giá ở mục 1.2 ngay dưới đây |

### 1.2. Đánh giá 6 ý Claude không nhận (dòng 428–434)

| # | Ý ở `DOI_CHIEU_ANTIGRAVITY_V3.md` bị Claude bác bỏ | Đánh giá của Antigravity | Bằng chứng trong mã nguồn |
|---|---|---|---|
| 1 | *"WP9a/WP9b là của `auditor`"* | **Đồng ý với Claude** (đợt 3 tôi đã gán nhầm vai trò). | `run-c5-write-probes.mjs:31, 47–49, 147–156`: cả `WP9a` (`staffEmployees.deleteOne`) và `WP9b` (`staffDb.command({ collMod: "employees" })`) đều chạy qua kết nối `staff` (`hr_staff`), không phải `auditor`. `WP` chỉ thử `hr_staff` (`c5-write-probes.json:13`). |
| 2 | *"WPM5 ghi đè `salary` bằng `0`"* | **Đồng ý với Claude** (đợt 3 tôi đã nhớ nhầm phép thử). | `run-c5-privileged-write-probes.mjs:126–132`: `WPM5` là `employees.deleteMany({ employeeCode: { $regex: ... } })`, xóa `8/8` canary của chính actor đang chạy (`c5-privileged-write-probes.json:64–69, 113–118`). |
| 3 | *"WP8a dùng giá trị `079200099900`, `salary: 50000000`"* | **Đồng ý với Claude.** | `run-c5-write-probes.mjs:139` chèn `canaryDocument(codePrefix, "VIEW")`. Trong `lib/probe-common.mjs:48–62`, `citizenId` là `SYN-CID-WPROBE-${suffix}`, `salary` là `12_345_678`, `bankAccount` là `SYN-BANK-WPROBE-${suffix}` (được xác nhận trong `c5-write-probes.json:91`). Dù vậy, nhận xét *"server error in lại trường canary trong log"* vẫn đúng trên cả `WP8a` và `WP1b` (`c5-write-probes.json:35, 91`). |
| 4 | Dùng sai tên `employees_public_view`, `securehr_db`, `baseSalary`, `employees_leak_probe` | **Đồng ý với Claude.** | Tên đúng trong mã nguồn là: database `secure_hr_db` (`init-rbac.js:19`, `seed.mjs:111`), view `employees_directory` (`init-rbac.js:38`, `seed.mjs:99`), 3 trường nhạy cảm `citizenId`, `salary`, `bankAccount` (`seed.mjs:115`, `encryption.mjs:47–52`), collection `$out` của `WP7` là `wprobe_out_${runTag.toLowerCase()}` (`run-c5-write-probes.mjs:28`, ví dụ `wprobe_out_mxrm8tl1`). |
| 5 | *"`salaries` là bản ghi lịch sử/thay đổi lương"* | **Đồng ý với Claude.** | `seed.mjs:93`: `salaries` chỉ có 1 document duy nhất `{ _id: "ACCESS-CONTROL-SENTINEL", note: "restricted test collection" }`, đóng vai trò mốc kiểm quyền `SEC05` (`run-security-tests.mjs:105`) và `A2` (`run-attack-matrix.mjs:198`), không phải bảng lịch sử lương. |
| 6 | Gợi ý `Queryable Encryption` ở cột Enterprise như biện pháp chống tráo ciphertext | **Đồng ý với Claude.** | QE giải quyết bài toán *truy vấn trên dữ liệu mã hóa* kèm cơ chế tạo cấu trúc chỉ mục ẩn phía server, không được thiết kế hay dẫn nguồn trong đề tài này như một cơ chế MAC/chống tráo ciphertext giữa các tài khoản ghi hợp lệ; bỏ QE khỏi ô giảm thiểu tráo ciphertext của bảng C.5 là hợp lý. |

---

## 2. Nhận xét bảng rủi ro C.5 và lập luận DEK (Việc 2)

### 2.1. Mức bằng chứng trong bảng rủi ro C.5 (dòng 372–386)
Nhìn tổng thể, cột **"Mức bằng chứng"** ở bản 4 **rất trung thực và khớp thực nghiệm** (`E11`, `E13`, `E15`, `E16`, `K3`, `SEC11`, `mongod.conf`), phân tách rõ giữa *"Đã quan sát trên canary"*, *"Đã kiểm cấu hình"*, *"Suy ra từ đặc tả/quyền"*, và *"Chưa kiểm"*. Chỉ có **2 điểm cần chỉnh nhẹ** để chính xác tuyệt đối:
1. **Dòng 383 (server in lại nội dung document trong lỗi):** Ghi `"Đã quan sát trên canary tổng hợp (WP1b, E13)"`. Kiểm tra `c5-write-probes.json` cho thấy không chỉ `WP1b` (dòng 35) mà cả **`WP8a`** (dòng 91, in `citizenId: "SYN-CID-WPROBE-VIEW"`, `salary: 12345678`) và lượt WPM hỏng (nhật ký mục 14, dòng 247/256) cũng in lại nội dung canary. Nên ghi `"(WP1b, WP8a ở E13; lượt WPM hỏng theo nhật ký)"`.
2. **Dòng 386 (`NoSQL injection ngoài safeEmployeeLookup; T6; DoS`):** Ghi `"Chưa kiểm (A8/SEC22 chỉ gọi một hàm)"` là đúng cho NoSQL injection và DoS, nhưng với **T6** (thiếu audit log), `Ghi chú F` (dòng 113) đã xác nhận `SEC15` kiểm một phần cấu trúc và redaction log ứng dụng (`run-security-tests.mjs:151–160`). Do gộp cả 3 rủi ro vào 1 dòng nên nhãn `"Chưa kiểm"` bị hơi gắt với riêng T6.

### 2.2. Cách chia cột giữa Community 8.0.13 / driver / ứng dụng và Ngoài DB / Enterprise
Việc đổi tiêu đề cột 4 thành **"Giảm thiểu trong Community 8.0.13, driver hoặc ứng dụng"** và cột 5 thành **"Ngoài DB (OS, hạ tầng, quy trình) hoặc Enterprise/Atlas"** đã giải quyết tốt xung đột ở bản 3. Tuy nhiên, còn **3 chỗ đặt nhầm ranh giới cột**:
1. **Dòng 375 (`$jsonSchema` không phân biệt subtype):** Đặt `"review mã"` ở cột 4 (`Community/driver/ứng dụng`). Review mã là **quy trình kiểm soát phát triển phần mềm**, phải chuyển sang **cột 5** (`quy trình`).
2. **Dòng 384 (`TLS 1.0/1.1` và `allowConnectionsWithoutCertificates`):** Đặt `"Test openssl s_client -tls1_1"` ở cột 4. `openssl s_client` là **công cụ/thao tác kiểm thử xác minh** (không phải biện pháp giảm thiểu khi vận hành DB/ứng dụng), nên chuyển thành ghi chú kiểm chứng hoặc đặt ở cột 5 (`quy trình kiểm thử`), còn cột 4 chỉ giữ *"bật mTLS (`allowConnectionsWithoutCertificates: false` với `CAFile`) hoặc X.509"* (có sẵn trên Community 8.0.13).
3. **Dòng 381 (`__keyVault` backup):** Ô cột 4 ghi `(lab: chỉ app, hr_manager có find)` — nên bổ sung `ngoài root` (`config.mjs:57`) để khớp với ghi nhận về `root` ở dòng 301.

### 2.3. Lập luận về `keyId` và DEK riêng theo trường ở phần "Diễn giải WPM" (dòng 277–281)
- **Kết luận: Đứng vững trước hội đồng.** Lập luận ở dòng 277–281 phân biệt đúng hai vế:
  - *Vế đã đo (`WPM3b`):* dùng 1 DEK chung (`secure-hr-csfle-data-key`), chép ciphertext `salary` từ nhân viên A sang B vẫn giải mã hợp lệ.
  - *Vế suy luận theo đặc tả FLE1:* mọi blob ciphertext FLE1 mang UUID `keyId` 16 byte ngay trong phần đầu (byte 1–16); `ClientEncryption.decrypt(blob)` tự tra `keyId` đó trong `encryption.__keyVault` mà không gắn hay đối chiếu tên trường (`salary` vs `citizenId`) hay `_id` của document chứa nó. Do đó, tách 3 DEK riêng theo 3 trường, hay thậm chí mỗi nhân viên 1 DEK (như thí nghiệm `K2` trong `run-key-management.mjs:106–120`), **tự nó không ngăn được tráo ciphertext** trừ phi tầng ứng dụng chủ động kiểm tra `keyId` của blob (hoặc gắn MAC bao gồm `_id` + tên trường).
- **Một bổ sung nhỏ để khóa kín phản biện khi bảo vệ:** Hội đồng có thể hỏi *"Nếu dùng 3 DEK riêng theo trường kết hợp tách 3 key vault hoặc 3 CMK riêng cho 3 service đọc khác nhau thì sao?"* — Có thể thêm 1 ý ngắn: lập luận hiện tại áp dụng cho mô hình các tài khoản ghi/đọc cùng dùng chung một `encryption.__keyVault` và cùng CMK như `application_user`/`hr_manager` trong lab; chỉ khi cô lập hoàn toàn quyền truy cập từng DEK sang các CMK/key vault tách biệt theo từng vi dịch vụ thì lớp khóa mới tự chặn tráo chéo không cần app tự đọc header blob.

---

## 3. Đoạn mạch kể đề xuất cho mục `5.2` và `5.4` (Việc 3)

### 3.1. Nhận xét đoạn văn bản 4 (dòng 316)
Đoạn ở dòng 316 **không nói quá** (đã bỏ `"đóng hoàn toàn"`, bỏ `"auditor"`, gom nhóm bề mặt thay vì đếm rời `12/12`, bỏ cụm nhạy cảm về thời gian) và **không tự hạ đóng góp**. Tuy nhiên có **2 chỗ gọt nhẹ sẽ chính xác hơn**:
1. `"cho thấy C5 đóng được lỗ hổng A3 trong phạm vi đã kiểm"`: hơi hẹp nếu đi ngay sau `22/22 SEC` và `9/9` ma trận, vì C5 đóng cả `A7–A9` (JS injection, NoSQL guard, `$jsonSchema` plaintext) chứ không chỉ `A3`.
2. `"cả 14/14 phép WPM trên canary đều được server thực hiện"`: ở `WPM1`, server chấp nhận `insert`, còn bước `decrypt` phía client ném lỗi subtype — dùng `"server chấp nhận cả 14/14 thao tác WPM"` sẽ tách bạch rạch ròi với lớp client.

### 3.2. Đoạn đề xuất (107 chữ — dưới ngưỡng 120 chữ)

> Ở 5.2, khi bỏ quyền ghi của `hr_staff`, mọi phép thử trên 5 nhóm bề mặt (ghi trực tiếp, aggregation, view, key vault, lệnh collection) đều bị RBAC từ chối (`code 13`). Cùng 22/22 SEC và 9/9 ma trận, C5 đóng được `A3` và `A7–A9` trong phạm vi đã kiểm. Sang 5.4, với hai tài khoản còn quyền ghi (`application_user`, `hr_manager`), server chấp nhận cả 14/14 thao tác `WPM` trên canary. Kết quả vạch ranh giới của bảo vệ thuần CSDL khi dùng `$jsonSchema` và một DEK chung, dẫn tới khuyến nghị quyền ghi tối thiểu, nâng `mongodb-client-encryption` ≥ 7.2.2, và kiểm toàn vẹn ở ứng dụng.

---

## 4. Nhận xét Quyết định 10 bản 4 (Việc 4)

**Đánh giá: Ý định tách hai đại lượng là đúng, nhưng câu giải thích nguyên nhân ở dòng 35 hiện tại CHƯA ĐỦ CHẶT và dễ bị hội đồng bắt lỗi nếu kiểm tra code.**

1. **Chỗ chưa chuẩn trong dòng 35:** Bản 4 viết *"Lý do là hai cách tổng hợp khác nhau: tổng gộp toàn bộ, và trung vị qua tổ hợp"*. Đối chiếu trực tiếp mã nguồn cho thấy **CẢ HAI đại lượng đều lấy trung vị qua 16 tổ hợp workload × concurrency**:
   - `"throughput loss"` (`3,90%` RBAC, `3,00%` TLS, `5,39%` CSFLE): trong mỗi tổ hợp, `summarize.mjs:80–81, 97, 138` tính throughput gộp `ΣtotalOperations / ΣtotalDurationMs` trên 10 lượt lặp (tương đương trung bình điều hòa khi số `ops` mỗi lượt bằng nhau), tính `%` giảm giữa hai cấu hình, rồi `generate-chapter5.mjs:27` lấy **trung vị qua 16 tổ hợp**.
   - `"throughput change"` (`−3,327%` RBAC, `−3,92%` TLS, `−4,928%` CSFLE): trong mỗi tổ hợp, `statistical-analysis.mjs:47, 89, 111, 136, 146` tính throughput từng lượt `ops/s`, lấy **trung bình cộng** qua 10 lượt (`mean(ta)`, `mean(tb)`), tính `%` thay đổi của trung bình đó, rồi `bootstrapCi` (`inferential.mjs:215`) cũng lấy **trung vị qua 16 tổ hợp**.
   Như vậy, sự khác nhau nằm ở **cách tổng hợp 10 lượt trong cùng một tổ hợp** (tỉ số gộp `Σops / Σthời gian` so với trung bình cộng throughput từng lượt) và **quy ước dấu**, chứ không phải *"một bên gộp toàn bộ, một bên lấy trung vị qua tổ hợp"*.
2. **Thiếu khoảng tin cậy chồng lấn để bác bỏ nghi ngờ "chọn số":** Theo `statistical-layer-summary.csv` (dòng 3–4), `medianThroughputChangeBootstrapCi95` của RBAC (`C2/C1`) là **`[−4,30; −2,50]%`** và của TLS (`C3/C2`) là **`[−5,68; −2,81]%`**. Hai khoảng tin cậy 95% này **chồng lấn gần như hoàn toàn**, chứng tỏ chênh lệch `0,6–0,9` điểm phần trăm nằm gọn trong biến động lấy mẫu chứ không thể dùng để xếp hạng hơn/kém giữa RBAC và TLS.
3. **Đề xuất sửa chú thích dưới bảng trong Chương 4–5:** Nêu rõ cả hai đều lấy trung vị qua 16 tổ hợp, chỉ khác ở cách gộp 10 lượt trong mỗi tổ hợp (`Σops/Σtime` so với trung bình cộng per-run) và quy ước dấu, đồng thời dẫn luôn cặp CI95 chồng lấn `[−4,3; −2,5]%` và `[−5,68; −2,81]%` để giải tỏa hoàn toàn nghi ngờ chọn số.

---

## 5. Ba câu hỏi bảo vệ mới về Chương 5 (Việc 5)

1. **Câu 1 (về tính hợp lệ của RCBD sau khi sửa `hr_staff`):** *"Sau khi nhóm bỏ quyền `insert`/`update` của `hr_staff` ở C5 và chuyển luồng sửa hồ sơ sang ứng dụng/quản lý, tại sao nhóm vẫn kết luận chi phí C5/C4 là `−0,31%` mà không chạy lại RCBD?"*
   - **Nguồn trong lab:** `MongoDB/benchmark/scripts/run-randomized-blocks.mjs:82` (`connectionSettings(config, "app", ...)`), `MongoDB/docker/shared/init-rbac.js:57–79` (quyền `hr_staff`), `DE_CUONG_BAN_MOI.md` (dòng 336–340).
   - **Gợi ý trả lời:** Chỉ rõ hai điểm: (i) Kịch bản RCBD từ đầu chỉ đo luồng truy cập của tài khoản `application_user` (`app`), mà quyền của `app` trên `employees` và `encryption.__keyVault` **không hề thay đổi** sau đợt thu hẹp quyền `hr_staff`; (ii) thừa nhận đúng phạm vi là con số `−0,31%` (CI95 `[−2,77; 1,15]%`, 0/8 sau Holm) chỉ phản ánh đường chạy `app`, chưa đo chi phí đọc qua view `employees_directory` của `hr_staff`/`auditor` và chưa đo lưu lượng bổ sung khi nghiệp vụ sửa hồ sơ của `hr_staff` phải đi vòng qua `hr_manager` hoặc ứng dụng.

2. **Câu 2 (về thứ tự `RBAC` và `TLS` đảo ngược giữa hai chỉ số throughput):** *"Tại sao bảng mô tả 5.9 ghi RBAC mất `3,90%` throughput (lớn hơn TLS `3,00%`), nhưng bảng kiểm định lại ghi `−3,327%` cho RBAC (nhỏ hơn độ lớn `−3,92%` của TLS)?"*
   - **Nguồn trong lab:** `MongoDB/benchmark/scripts/summarize.mjs:80–81, 97, 138`, `MongoDB/benchmark/scripts/generate-chapter5.mjs:27`, `MongoDB/benchmark/scripts/statistical-analysis.mjs:47, 89, 111, 136, 146`, `MongoDB/benchmark/summary/statistical-layer-summary.csv:3–4`.
   - **Gợi ý trả lời:** Giải thích đúng cơ chế toán học trong code: cả hai đều lấy trung vị qua 16 tổ hợp, nhưng bảng mô tả tính throughput mỗi tổ hợp bằng tổng gộp `Σops/Σtime` qua 10 lượt (nhấn mạnh lượt chậm hơn vì tỷ lệ nghịch với thời gian), còn bảng kiểm định lấy trung bình cộng throughput từng lượt `ops/s`. Khi mức chênh lệch giữa hai tầng rất sát nhau (~0,6–0,9 điểm %) và hai khoảng CI95 bootstrap chồng lấn mạnh (`[−4,3; −2,5]%` vs `[−5,68; −2,81]%`), hai phép tổng hợp không đồng biến và không được phép dùng để xếp hạng RBAC hơn hay kém TLS về throughput.

3. **Câu 3 (về `WPM3a`/`WPM3b` và giới hạn của tách DEK):** *"Trong `WPM3b`, lab chỉ dùng một DEK chung; nếu ở hệ thống thật nhóm cấp 3 DEK riêng cho `citizenId`, `salary`, `bankAccount`, hoặc thậm chí mỗi nhân viên một DEK như phần `K2`, thì có chống được tráo ciphertext mà không cần sửa ứng dụng không?"*
   - **Nguồn trong lab:** `MongoDB/scripts/security/run-c5-privileged-write-probes.mjs:81–104`, `MongoDB/scripts/lib/encryption.mjs:6–8, 42–62`, `MongoDB/scripts/security/run-key-management.mjs:106–120`, `DE_CUONG_BAN_MOI.md` (dòng 277–281).
   - **Gợi ý trả lời:** Trả lời **Không**, nếu không thêm kiểm soát ở ứng dụng hoặc cô lập key vault/CMK theo từng dịch vụ. Vì trong blob CSFLE/FLE1, UUID của DEK (`keyId`) được nhúng trực tiếp ở byte `1–16` của chính ciphertext; khi gọi explicit `ClientEncryption.decrypt`, thư viện chỉ đọc `keyId` từ blob rồi tra trong `encryption.__keyVault`, hoàn toàn không kiểm tra blob đó có thuộc đúng trường dữ liệu (`salary` vs `citizenId`) hay đúng `_id` nhân viên B hay không. Do vậy, muốn chống `WPM3a`/`WPM3b` ở ứng dụng cần đối chiếu `keyId` kỳ vọng trước khi chấp nhận dữ liệu giải mã hoặc gắn MAC ràng buộc `_id` + tên trường.

---

## 6. Kết luận: Còn điểm nào chặn việc viết Chương 4–5 không?

**Kết luận: KHÔNG còn điểm nào chặn việc bắt đầu viết Chương 4 và Chương 5 ngay.** Toàn bộ cấu trúc, 10 quyết định phương pháp luận, phân công nội dung `C0–C4` (Chương 4) vs `C5` (Chương 5), cùng toàn bộ bằng chứng thực nghiệm (`E1–E16`, gồm `E16` quét đối chiếu từng byte sạch) đã khớp với mã nguồn và tệp kết quả gốc.

Chỉ cần sửa **4 lỗi biên tập/diễn đạt nhỏ** song song trong lúc viết Chương 4–5 (không cần chạy thêm lệnh ghi hay dựng lại lab):
1. **Sửa lỗi đếm `6` → `5` nhóm bề mặt `WP`** ở bảng phần A dòng 63 và bảng thay đổi dòng 416 của `DE_CUONG_BAN_MOI.md` cho khớp danh sách 5 nhóm ở dòng 251–255.
2. **Chỉnh câu giải thích Quyết định 10 ở dòng 35** (nêu đúng là khác ở cách tổng hợp 10 lượt *trong cùng tổ hợp* chứ không phải một bên gộp toàn bộ, một bên lấy trung vị qua tổ hợp) và bổ sung cặp `CI95` chồng lấn của RBAC/TLS vào chú thích dưới bảng.
3. **Tinh chỉnh 3 chi tiết nhỏ ở bảng rủi ro C.5:** chuyển `"review mã"` (dòng 375) và `"Test openssl s_client -tls1_1"` (dòng 384) sang cột 5 / ghi chú kiểm chứng; bổ sung `WP8a` vào dòng 383 và `ngoài root` vào dòng 381; tách nhẹ trạng thái kiểm của `T6` (`SEC15` một phần) khỏi dòng 386.
4. **Cập nhật 2 chỗ nhỏ khi ghép Chương 5:** thêm nhắc ghi chú TLS cho `Bảng 4.5` ở bảng mục B dòng 174, dùng đoạn mạch kể 107 chữ đã gọt cho `5.2`/`5.4`, và đối chiếu nốt thẻ `[CẦN KIỂM CHỨNG]` của Bảng `6.11` (dòng 396) trước khi hoàn tất Chương 6.

# ĐỐI CHIẾU PHẢN BIỆN ĐỘC LẬP ĐỢT 2 — BÁO CÁO BẢO MẬT MONGODB TRONG HỆ SECUREHR

- **Vai trò phản biện:** Giảng viên môn Cơ sở dữ liệu nâng cao (đánh giá độc lập — đợt 2).
- **Tài liệu đã đọc theo trình tự:** `DOI_CHIEU_ANTIGRAVITY.md` (đợt 1), `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` (mục 7–10), `DE_CUONG_BAN_MOI.md` (bản 2 ngày 17/12/2026), `MongoDB/scripts/security/run-c5-write-probes.mjs` (bản 2) và `MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json` (bản 2), cùng đối chiếu tài liệu chính thức MongoDB v8.0.
- **Nguyên tắc thực hiện:** Không sửa bất kỳ tệp nào khác; không đọc `MongoDB/.env`, `MongoDB/keys/` hay private key trong `MongoDB/certs/`; không dựng C4 và không chạy lệnh ghi dữ liệu trên lab; hoàn thành trọn vẹn Mục 1–6 trước khi kiểm tra sự tồn tại của `DOI_CHIEU_CODEX_V2.md`.

---

## 1. Bảng xử lý các vấn đề và điểm bất đồng của đợt 1 (Việc 1)

*(Ghi chú: Bản đợt 1 `DOI_CHIEU_ANTIGRAVITY.md` có 5 vấn đề đáng trừ điểm `VĐ1–VĐ5` và 5 điểm bất đồng đánh số `1..5` ở Mục 4 — đoạn dẫn đợt 1 ghi nhầm là "6 điểm". Bảng dưới đánh giá đầy đủ toàn bộ 5 vấn đề và 5 điểm bất đồng đó.)*

| Mã đợt 1 | Nội dung cần xử lý | Mức xử lý | Vị trí trong bản 2 | Phần còn thiếu / cần hoàn thiện tiếp |
|---|---|---|---|---|
| **VĐ1** | Phép thử WP1–WP2 thiếu tất định, sai xác suất `2/256` vs `11/256`, bỏ sót `CVE-2026-106434`, chưa thử subtype 0, metadata `attacker` cũ | **Một phần** | `DE_CUONG_BAN_MOI.md` dòng 14, 162–194, 261, 277, 291; `run-c5-write-probes.mjs` dòng 7–14, 46–53, 71–75, 118–125, 185–198; `NHAT_KY` mục 8–10 | (1) Chú thích nói `0x00` "không phải subtype blob FLE nào" chưa chuẩn (`0x00` là `MC_SUBTYPE_FLE1IntentToEncrypt`, nên dùng `0xFF`), và chỉ kiểm nhánh pass-through mà chưa kiểm nhánh lỗi khóa `0x02`. (2) `WP1b` (subtype 0) chạy trên C5 sau sửa bị RBAC chặn `code 13` trước khi chạm `$jsonSchema`, nên chưa có bằng chứng thực nghiệm `$jsonSchema` bỏ qua subtype 0. (3) Còn `[CẦN KIỂM CHỨNG]` bản `mongodb-client-encryption` nào đóng gói `libmongocrypt >= 1.20.5` (dòng 14), và lượt quét 256 byte `.tmp-scan.mjs` đã bị xóa không lưu artifact. |
| **VĐ2** | Bản sửa C5 chỉ đóng `hr_staff`, còn hở `hr_manager`/`application_user`/`system_admin`, mâu thuẫn Bảng 3.3, thiếu giới hạn "RCBD không cần chạy lại" | **Một phần** | `DE_CUONG_BAN_MOI.md` dòng 13, 15, 192–199, 223–226, 256–265 | (1) Bảng C.5 (dòng 258–259) vẫn ghi `audit` (tính năng Enterprise) và "nguyên tắc hai người" (ngoài `mongod`) như hướng giảm thiểu mà không tách khả thi trên Community 8.0.13. (2) "DEK riêng cho từng trường" ở dòng 258 không chống được tráo ciphertext giữa hai nhân viên, và chưa nêu bỏ `remove` (dùng soft-delete) để chặn `deleteMany`. (3) Chưa có phép thử WP trên canary với `hr_manager`/`application_user`. |
| **VĐ3** | Lập luận C.1–C.4: tách `mean → p50`, bỏ `±3%` ở C.2, thứ tự đo `P → D → QE` & dung lượng `17,47×` ở C.3, throughput & Bonferroni ở C.4 | **Đủ** | `DE_CUONG_BAN_MOI.md` dòng 46, 204–247 | Chỉ còn việc biên tập cuối: chốt chọn một công thức throughput duy nhất khi viết bản thảo (thay vì giữ song song cả hai ở C.4). |
| **VĐ4** | Lệch phiên bản tài liệu `8.0.13` vs `8.2` vs `v7.0`, thiếu trích dẫn cache RBAC 6.3, `disabledProtocols` chưa test | **Đủ** | `DE_CUONG_BAN_MOI.md` dòng 43, 122, 215–217, 227 | Còn hai điểm nhỏ cần chốt trước khi viết: quyết định có giữ hàng `disabledProtocols` ở Bảng 4.5 (hoặc chạy test bắt tay TLS 1.0/1.1) và trích kèm tài liệu kiến trúc `AuthorizationManager` cạnh `invalidateUserCache`. |
| **VĐ5** | Cấu trúc đề cương: thiếu đặc tả `A1–A9` ở 3.4, chẻ ma trận 9×6, thiếu lý giải embedding, mục 2.4 quá tải, RQ–H khập khiễng, thiếu bảng nguồn gốc | **Một phần** | `DE_CUONG_BAN_MOI.md` dòng 11–18, 20–36, 42–46, 56–108, 120–135 | (1) Mục `2.2` gộp tới 7 chủ đề (dòng 43, 120) dễ phình to nếu không chia tiểu mục cấp 3. (2) Ghi chú G còn `[CẦN KIỂM CHỨNG]` máy đo của `E4–E6` (dòng 98–100) và Ghi chú F còn ghi nhờ Codex trích điều kiện `SUCCEEDED` từ `run-attack-matrix.mjs` (dòng 85). (3) Ghi chú E còn thiếu sức thuyết phục và có lập luận vòng tròn (xem Mục 5). |
| **BĐ1** | `N11` / `CVE-2026-106434` / xác suất lỗi `11/256` | **Đủ** | `NHAT_KY` mục 9–10; `DE_CUONG_BAN_MOI.md` dòng 187–191 | Đã tự quét 256 byte khớp `11/256` và tra CVE; chỉ thiếu tệp artifact lưu kết quả quét do `.tmp-scan.mjs` đã bị xóa. |
| **BĐ2** | Bảng ánh xạ `RQ1–RQ3` và `H1–H2`/`RQ3` | **Đủ** | `DE_CUONG_BAN_MOI.md` dòng 12, 20–36 | Đã gom 1:1 `H1→RQ1`, `H2→RQ2`, đặt `RQ3` là câu hỏi khám phá. Nhớ cập nhật toàn bộ tham chiếu `RQ`/`H` cũ khi viết lại. |
| **BĐ3** | Độ đầy đủ của bản sửa C5 & mâu thuẫn Bảng 3.3 | **Một phần** | `DE_CUONG_BAN_MOI.md` dòng 13, 193, 256–260 | Đã thừa nhận sai ở ý `update` của `hr_staff` và nêu cái giá nghiệp vụ; phần còn thiếu trùng `VĐ2` (bảng C.5 còn trộn hướng giảm thiểu Enterprise/ngoài DB và chưa thử canary với `hr_manager`/`application_user`). |
| **BĐ4** | Phân rã `mean → p50 = +2,34%` trên dữ liệu gốc ở C.1 | **Đủ** | `DE_CUONG_BAN_MOI.md` dòng 46, 206–214 | Đã tính khớp (`+4,57% → +2,34% → +0,76%`) và giải thích đúng giới hạn `CI95` cấp lớp vs `0/8` sau Holm. |
| **BĐ5** | Phạm vi kiểm chứng của Codex (32 tệp 17/12, `350/800` vs `62/800`, số trang PDF, `SEC C4` 17/12) | **Đủ** | `NHAT_KY` dòng 166, 173–177; `DE_CUONG_BAN_MOI.md` dòng 7, 17, 94, 126–127 | Đã tiếp thu đầy đủ vào đề cương và nhật ký. |

---

## 2. Phản biện sáu quyết định đã chốt `(a)–(f)` (Việc 2)

| Quyết định | Có bảo vệ được trước hội đồng không? | Rủi ro bị hỏi | Câu trả lời ngắn nên chuẩn bị |
|---|---|---|---|
| **(a)** Giữ cách (a), bỏ quyền ghi `hr_staff` ở C5 và nêu cái giá nghiệp vụ, thay vì tách collection | **Bảo vệ được có điều kiện** (phải nói thẳng là đánh đổi giữ nguyên lược đồ benchmark) | "Vì sao biết Bảng 3.3 giao `hr_staff` CRUD hồ sơ cơ bản mà lại tước hết quyền ghi? Có phải giải pháp C5 chắp vá thay vì sửa thiết kế bảng?" | "Để giữ nguyên dataset, index và 800 run đối chiếu C0–C5 không bị lệch mẫu, nhóm chọn khóa ghi trực tiếp từ `hr_staff` và đẩy thao tác cập nhật hồ sơ cơ bản qua ứng dụng (`application_user`) hoặc `hr_manager`. Đây là cái giá của thiết kế embedding kết hợp RBAC cấp collection; giải pháp triệt để bằng tách collection (`employees_public`/`employees_sensitive`) được phân tích ở 5.1 và đưa vào Hướng phát triển." |
| **(b)** Ghi `CVE-2026-106434` vào báo cáo, không nâng `libmongocrypt` | **Bảo vệ được** | "Tại sao phát hiện lỗ hổng bảo mật `CVE-2026-106434` mà không vá rồi đo lại, và còn CVE nào trên cùng bản `1.20.1` không?" | "Giữ `libmongocrypt 1.20.1` để toàn bộ số đo thực nghiệm C0–C5 dùng chung một stack phần mềm nhất quán. Bản vá `1.20.5` chỉ đổi hành vi client từ trả nguyên `BinData` sang ném lỗi giải mã (DoS đọc bản ghi), không ngăn được server nhận ghi giả khi thiếu RBAC/`$jsonSchema`. Báo cáo ghi rõ khuyến nghị nâng `libmongocrypt >= 1.20.5` (cũng vá `CVE-2026-106433`), kiểm tra kiểu sau `decrypt`, và nêu đây là hướng kiểm thử lại." |
| **(c)** Không chạy WP trên C4 | **Bảo vệ được** | "Vậy có khẳng định được lỗi toàn vẹn WP1–WP3 đã tồn tại từ C4 không, hay chỉ là suy đoán?" | "Không khẳng định hành vi trên C4 vì nhóm không chạy WP trên C4 để giữ nguyên trạng bằng chứng C0–C4. Báo cáo chỉ nêu đúng sự thật cấu hình trong `init-rbac.js`: nhánh C0–C4 cấp `insert`/`update` trên `employees` cho `hr_staff` và không có `$jsonSchema`." |
| **(d)** Kể theo trình tự lập luận, không khẳng định trình tự thời gian `A3 → C5` | **Hoàn toàn bảo vệ được** | "Nếu ma trận ngày 26/11 chạy cả C0–C5 trong một lệnh, sao Chương 5 lại trình bày C5 như cấu hình thiết kế để vá C4?" | "Thứ tự Chương 4 → Chương 5 là trình tự lập luận kỹ thuật (chỉ ra giới hạn của C0–C4 rồi kiểm chứng lớp bổ sung C5), không phải trình tự đồng hồ. Ghi chú G (mục 3.4) minh bạch đầy đủ mốc UTC của từng đợt chạy (22/08, 26/11, 17/12) để tránh hiểu nhầm lịch sử thực thi." |
| **(e)** `RQ3` là câu hỏi khám phá, không có giả thuyết, thay vì thêm `H3` sau khi có số liệu | **Hoàn toàn bảo vệ được** | "Tại sao RQ1 và RQ2 có giả thuyết `H1–H2` còn `RQ3` lại không có giả thuyết?" | "Đề tài không đặt giả thuyết hậu kiểm (HARKing) sau khi đã có số đo Chương 6. Trong `v3.0`, các giả thuyết gốc chỉ phủ phần C0–C5 (`RQ1–RQ2`); phần mở rộng `RQ3` (P/D/R/H, quản lý khóa, replica set/QE) mang tính đo lường đánh đổi khám phá nên được báo cáo bằng số đo mô tả và đối chiếu." |
| **(f)** Chương 2 giữ 4 mục con (`2.2` gộp lưu trữ/truy vấn/nhất quán; `2.3` nguy cơ/auth/RBAC/TLS; `2.4` mã hóa/schema/khóa) | **Bảo vệ được có điều kiện** (cần chia tiểu mục cấp 3 trong `2.2`) | "Mục `2.2` nhồi từ BSON, index, query planner, WiredTiger đến transaction, MVCC, replication — liệu có quá dàn trải hoặc lướt qua phần cốt lõi CSDLNC?" | "Giữ 4 mục lớn để cân đối dung lượng chương lý thuyết và gắn trực tiếp mọi khái niệm với Bảng 2.3 (nơi kiểm chứng thực nghiệm). Trong `2.2`, nội dung được chia thành 3 tiểu mục cấp 3 (`2.2.1` BSON & WiredTiger, `2.2.2` Index & Query Planner, `2.2.3` Transaction, MVCC & Replication) để giữ đủ chiều sâu học phần mà không phình chương." |

---

## 3. Nhận xét về script WP bản 2 và các phép thử đề xuất (Việc 3)

1. **Ép byte đầu về `0x00` có giữ đúng ý nghĩa của WP1, WP2 không?**
   - Về **ý nghĩa kiểm chứng toàn vẹn ghi ở server** (liệu `hr_staff` có ghi được dữ liệu rác dạng `BinData` không thể giải mã hợp lệ lên `employees` hay không): **Có**, cách ép byte đầu tạo ra đầu vào tất định, loại bỏ xác suất `11/256` ngẫu nhiên gây nhiễu nhánh xử lý ở client.
   - Tuy nhiên cần sửa **hai chi tiết kỹ thuật**:
     1. Chú thích ở `run-c5-write-probes.mjs:10, 73` và `NHAT_KY` dòng 139 viết `0x00` *"không phải subtype blob FLE nào"* là **không chính xác**: theo đặc tả Client-Side Encryption của MongoDB, `fle_blob_subtype = 0` là **`MC_SUBTYPE_FLE1IntentToEncrypt`** (marking nội bộ giữa driver và `mongocryptd`/`crypt_shared`, không bao giờ được lưu thành ciphertext hợp lệ). Nên dùng một byte hoàn toàn ngoài chuẩn như **`0xFF`** để mô tả chính xác "không phải subtype blob FLE nào".
     2. Khi thử trên cấu hình có quyền ghi (hoặc giải mã bởi `hr_manager`), chỉ thử byte đầu `0x00` mới kiểm được nhánh **pass-through** của `CVE-2026-106434` trên `libmongocrypt 1.20.1`; nếu muốn minh họa luôn nhánh ứng dụng gãy ngay khi đọc (lỗi thiếu khóa / lỗi parse), cần thêm mẫu hoặc ghi rõ chỉ thử nhánh pass-through. Ngoài ra, trên C5 sau sửa, **`WP1b` (`subtype = 0`) bị RBAC chặn ở `code 13` trước khi chạm `$jsonSchema`**, nên bản chạy ngày 17/12 `13:23Z` chưa chứng minh thực nghiệm được rằng `$jsonSchema` (`bsonType: "binData"`) chấp nhận subtype 0.

2. **Chỉ tính `code === 13` là `REJECTED` đã đủ chưa?**
   - Đây là cải tiến đúng hướng so với bản 1 (tránh tính nhầm lỗi mạng, TLS, hoặc sai mật khẩu `code 18` thành `REJECTED` an toàn).
   - Nhưng **chưa đủ tổng quát** nếu dùng lại script trên cấu hình còn quyền ghi (như C5 trước sửa, C4, hoặc khi thử `hr_manager`/`application_user`):
     - Khi `$jsonSchema` từ chối ghi sai kiểu, MongoDB trả **`code 121` (`DocumentValidationFailure`)**, không phải `13`; khi ghi trực tiếp lên view (`employees_directory`), server trả **`code 166` (`CommandNotSupportedOnView`)** hoặc `13`. Theo `writeOutcome()` hiện tại (`dòng 46–49`), cả hai đều bị xếp vào `ERROR` (`secure: false`).
     - Với `WP4` (`findOneAndUpdate`), `code 13` không phân biệt được bị chặn do thiếu `find` hay do thiếu `update` (cần kiểm tra thêm `errmsg` khi diễn giải rằng `findAndModify` đòi hỏi `find`).
     - Nếu mở rộng sang `insertMany`/`bulkWrite`, driver có thể ném `MongoBulkWriteError` với mã nằm ở `writeErrors[0].code` thay vì `error.code`.

3. **Giả định của WP5 đã được ghi đủ chưa?**
   - Đã ghi rõ nguồn gốc bản mã đoán (`wp5Assumption` trong script dòng 166–167, 194 và JSON dòng 10): giả định kẻ tấn công đã có sẵn một bản mã ứng viên (tạo bằng `hr_manager` vì `hr_staff` không đọc được key vault).
   - Còn **hai điểm cần bổ sung** trong mô tả kết quả (`DE_CUONG_BAN_MOI.md:182–186`):
     1. Sau khi bỏ quyền ghi của `hr_staff`, `WP5` chuyển từ `NO_MATCH` (kiểm chứng tính ngẫu nhiên IV của CSFLE) sang `REJECTED code 13` (kiểm chứng RBAC). Do đó ở C5 sau sửa, **WP5 không còn trực tiếp kiểm chứng oracle trên randomized CSFLE nữa**.
     2. Cần nêu rõ điều kiện đối chiếu: nếu trường dùng **Deterministic CSFLE** (phương án D) và kẻ tấn công có quyền `update` kèm bản mã ứng viên, `matchedCount` vẫn hoạt động như oracle dò bằng nhau.

4. **Phép thử nên bổ sung cho `hr_staff` ở C5:**
   - Có, để chứng minh đầy đủ không còn đường vòng ghi hoặc đọc qua view/aggregation/key vault sau khi bỏ `insert`/`update`:
     - **`WP6` (Aggregation `$merge`):** `hr_staff` chạy `employees_directory.aggregate([{ $limit: 1 }, { $merge: { into: "employees", on: "_id", whenMatched: "merge" } }])` → kỳ vọng `REJECTED` (`code 13`).
     - **`WP7` (Aggregation `$out`):** `hr_staff` chạy `employees_directory.aggregate([{ $limit: 1 }, { $out: "employees" }])` (hoặc ghi ra collection mới `exfil_tmp`) → kỳ vọng `REJECTED` (`code 13`).
     - **`WP8` (Ghi lên view & đọc key vault):** `hr_staff` thử `employees_directory.insertOne(...)` / `updateOne(...)` và `db("encryption").collection("__keyVault").findOne({})` → kỳ vọng `REJECTED` (`code 13`).
     - **`WP9` (Xóa hoặc sửa schema):** `hr_staff` thử `employees.deleteOne(...)` và `collMod: "employees"` → kỳ vọng `REJECTED` (`code 13`).

5. **Có nên thử WP với `hr_manager` hoặc `application_user` trên canary không?**
   - **Có, rất nên thực hiện ở pha hoàn thiện bằng chứng tiếp theo** (nhưng **không chạy** trong đợt phản biện này theo đúng giới hạn). Lý do: hiện tại dòng trọng tâm nhất trong bảng rủi ro còn lại ở C.5 vẫn chỉ là *"Suy ra từ quyền trong `init-rbac.js`"* (`DE_CUONG_BAN_MOI.md:258`), và `WP1b` (subtype 0 vượt `$jsonSchema`) chưa từng được chứng minh thực nghiệm trên server thật.
   - **Đề xuất bộ phép thử canary `WPM1–WPM5` (dùng `application_user` hoặc `hr_manager` trên document có tiền tố `WPROBE-`, dọn sạch và xác nhận `countDocuments === 10000` sau khi chạy):**
     - **`WPM1` (Subtype 0 vượt `$jsonSchema`):** `application_user` (hoặc `hr_manager`) `insertOne` document canary với `citizenId`, `salary`, `bankAccount` là `BinData(0, ...)` (giả lập bug ứng dụng quên mã hóa nhưng truyền nhị phân). *Tiêu chí:* Nếu `insertOne` thành công (`acknowledged: true`) và `hr_manager` giải mã báo lỗi (`subtype 0`), kết luận thực nghiệm xác nhận `$jsonSchema` (`bsonType: "binData"`) không chặn được subtype 0.
     - **`WPM2` (Ghi đè `BinData` subtype 6 giả ở hai nhánh byte đầu `0xFF` và `0x02`):** `application_user` `updateOne` đè `salary` của canary bằng `Binary(bytes, 6)` với byte đầu `0xFF` (nhánh pass-through của `CVE-2026-106434`) và `0x02` (nhánh ciphertext randomized lỗi). *Tiêu chí:* Ghi `ACCEPTED` (`modifiedCount === 1`); khi đọc giải mã, `0xFF` trả nguyên `Binary` không báo lỗi còn `0x02` ném lỗi giải mã (gãy thao tác đọc).
     - **`WPM3` (Tráo ciphertext cùng document & tráo chéo giữa 2 document canary A/B):** (a) `updateOne` pipeline `[{ $set: { salary: "$citizenId" } }]`; (b) lấy ciphertext `salary` của canary A ghi vào `salary` của canary B. *Tiêu chí:* `modifiedCount === 1` và `decrypt` trả về đúng `citizenId` (ở a) hoặc mức lương của A (ở b) mà không báo lỗi — chứng minh dùng chung 1 DEK không chỉ tráo giữa các trường mà còn tráo giữa các nhân viên.
     - **`WPM4` (Ghi đè hàng loạt bằng aggregation `$merge` trong phạm vi canary):** `application_user` chạy `employees.aggregate([{ $match: { employeeCode: { $regex: "^WPROBE-" } } }, { $set: { salary: "$citizenId" } }, { $merge: { into: "employees", on: "_id", whenMatched: "replace" } }])`. *Tiêu chí:* Cả tập canary bị tráo trường hàng loạt dù không dùng lệnh `update` trực tiếp.
     - **`WPM5` (Xóa dữ liệu bằng `deleteMany` trên canary):** `application_user` chạy `employees.deleteMany({ employeeCode: { $regex: "^WPROBE-" } })`. *Tiêu chí:* `deletedCount > 0` dù `SEC09`/`A2` đã chặn `dropCollection` và `dropDatabase`.

---

## 4. Phản biện và bảng rủi ro còn lại đã sửa / bổ sung, kèm nguồn MongoDB v8.0 (Việc 4)

### 4.1. Nhận xét bảng rủi ro trong `DE_CUONG_BAN_MOI.md` (dòng 254–265)
1. **Độ chính xác từng dòng:**
   - **Dòng 1 (`hr_manager, application_user`):** Chưa chính xác ở hướng giảm thiểu *"DEK riêng cho từng trường"*: tách 3 DEK theo trường chỉ chặn được tráo `citizenId ↔ salary` trong cùng một document, **không chặn được tráo `salary` giữa nhân viên A và nhân viên B** (muốn chặn hoàn toàn phải dùng DEK theo chủ thể kết hợp AAD/kiểm tra logic ở ứng dụng, hoặc tách quyền không cho ghi trực tiếp). Đồng thời `audit` là tính năng Enterprise.
   - **Dòng 2 (`system_admin`):** Đúng về nguy cơ `collMod`/view, nhưng `init-rbac.js:25-29` chỉ gán `userAdmin` + `dbAdmin` + `readWrite` trên `secure_hr_db`, không phải toàn cluster; ngoài ra *"nguyên tắc hai người"* không có cơ chế kỹ thuật tích hợp sẵn trong `mongod`, còn `audit` thuộc Enterprise.
   - **Dòng 3 (`application_user` bơm `security_events`):** Đúng. Cần nói rõ bổ sung `$jsonSchema` cho `security_events` và đẩy bản sao bất biến ra ngoài DB (stderr/stdout container hoặc log collector chỉ-ghi).
   - **Dòng 4 (`CVE-2026-106434`):** Nhãn **"Kiểm chứng (E8; quét 256 byte)"** chưa trung thực hoàn toàn với quy trình bằng chứng: lượt E8 chỉ thử trên **mẫu ngẫu nhiên** (không lưu byte), còn lượt quét 256 byte dùng `.tmp-scan.mjs` đã bị xóa không có artifact lưu trữ (`NHAT_KY` mục 9). Nên ghi rõ *"Kiểm chứng (E8 trên 2 mẫu ngẫu nhiên; tái kiểm tra trực tiếp 256 byte đầu trên `libmongocrypt 1.20.1`, chưa lưu file kết quả)"*.
   - **Dòng 5 (`hr_manager, máy client`):** Cần bổ sung `application_user` (cùng giữ key vault + local master key) và sửa nhãn *"Theo thiết kế CSFLE"* thành *"Suy ra từ cấu hình lab (`keys/generated/local-master-key.bin`)"*.
   - **Dòng 6 (`Mẫu truy cập QE`):** Đúng (nhưng ghi rõ đã trích dẫn [47], [48], chưa đo thực nghiệm).
   - **Dòng 7 (`T6, T9, sẵn sàng/DoS`):** Nhầm lẫn ở chỗ `T9` (lộ/mất khóa) **đã có kiểm chứng K1–K3 ở mục 6.2** (xoay CMK, crypto-shredding); chỉ thiếu kịch bản tấn công trong ma trận `A1–A9`.

2. **Tính khả thi trên MongoDB Community 8.0.13 (đối chiếu tài liệu chính thức v8.0):**
   - **Không khả thi trên Community 8.0.13 (thuộc Enterprise / Atlas):**
     1. **Native Auditing (`audit` ở dòng 1–2):** Chỉ có trên **MongoDB Enterprise** (self-managed) và Atlas M10+; Community không có `auditLog` / `auditDestination`. Nguồn: MongoDB 8.0 Manual — *Auditing*: `https://www.mongodb.com/docs/v8.0/core/auditing/`
     2. **Native WiredTiger Encryption at Rest:** Chỉ có trên **MongoDB Enterprise** và Atlas. Nguồn: MongoDB 8.0 Manual — *Encryption at Rest*: `https://www.mongodb.com/docs/v8.0/core/security-encryption-at-rest/`
     3. **Automatic Encryption (CSFLE / QE dùng `crypt_shared` hoặc `mongocryptd`):** Chỉ có trên **Enterprise / Atlas**; Community chỉ hỗ trợ **Explicit Encryption** (và automatic decryption). Nguồn: MongoDB 8.0 Manual — *Explicit Encryption*: `https://www.mongodb.com/docs/v8.0/core/csfle/fundamentals/manual-encryption/`
   - **Không có cơ chế nội tại trong `mongod` (ngoài MongoDB):** **Nguyên tắc hai người (dual control / 4-eyes approval)** không phải tính năng có sẵn trong MongoDB RBAC (`https://www.mongodb.com/docs/v8.0/core/authorization/`), phải thực hiện qua quy trình/CI-CD hoặc PAM bên ngoài DB.
   - **Khả thi trên Community 8.0.13:**
     - **Remote KMS / KMIP / AWS / Azure / GCP cho Explicit CSFLE** (khả thi vì thao tác với KMS nằm ở client driver, không yêu cầu MongoDB Enterprise): `https://www.mongodb.com/docs/v8.0/core/csfle/fundamentals/kms-providers/`
     - **Schema Validation (`$jsonSchema`)** cho `security_events` và ràng buộc cấu trúc: `https://www.mongodb.com/docs/v8.0/core/schema-validation/`
     - **Thu hẹp quyền custom role** (bỏ `remove` để dùng soft-delete; tách vai trò `userAdmin` khỏi `dbAdmin` theo built-in roles): `https://www.mongodb.com/docs/v8.0/reference/built-in-roles/`

### 4.2. Bảng rủi ro còn lại đề xuất thay thế (đầy đủ & trung thực)

| Rủi ro còn lại sau C5 | Tài khoản / tác nhân | Trạng thái bằng chứng (trung thực) | Hướng giảm thiểu khả thi trên Community `8.0.13` (và ghi chú Enterprise / ngoài DB) |
|---|---|---|---|
| Làm giả, ghi đè, tráo ciphertext giữa các trường hoặc **giữa hai document**, `$merge` ghi đè hàng loạt, `deleteMany` | `hr_manager`, `application_user` (có `CRUD` trên `employees` + `find` trên key vault) | **Suy ra** từ `init-rbac.js` và kết quả E8 trên `hr_staff` (chưa chạy WP với 2 tài khoản này) | **Community:** Tách 3 DEK riêng theo trường (chống tráo trường) hoặc DEK theo chủ thể (chống tráo chéo document); bỏ action `remove` trên `application_user` (dùng soft-delete); chặn ở tầng API ứng dụng; kiểm tra kiểu và ràng buộc nghiệp vụ sau giải mã. *(Enterprise bổ sung: native auditing để truy vết lệnh ghi bất thường).* |
| Hạ/gỡ `$jsonSchema` (`collMod`), sửa/xóa view `employees_directory`, tự tạo user/role đọc `employees` | `system_admin` (`userAdmin` + `dbAdmin` + `readWrite` trên `secure_hr_db`) | **Suy ra** từ `init-rbac.js:22-30` (chưa chạy thử) | **Community:** Tách `userAdmin` khỏi `dbAdmin` và bỏ `readWrite` khỏi tài khoản quản trị; áp dụng change-control/CI-CD (nguyên tắc hai người thực hiện **ngoài MongoDB**). *(Enterprise bổ sung: native auditing DDL/DCL).* |
| Bơm bản ghi giả hoặc làm phình `security_events` (không có `$jsonSchema`) | `application_user` | **Suy ra** từ `init-rbac.js:103-105` và `seed.mjs:97` | **Community:** Gắn `$jsonSchema` cho `security_events`; ghi bản sao append-only ra log collector bên ngoài DB (`stdout`/syslog). |
| `ClientEncryption.decrypt` trả nguyên `BinData` không nhận ra thay vì báo lỗi (**CVE-2026-106434**); rủi ro DoS/memory corruption từ key doc độc hại (**CVE-2026-106433**, CVSS 8.8 cùng dải `< 1.20.5`) | Mọi client dùng `libmongocrypt 1.20.1` | **Kiểm chứng** một phần (`E8` 2 mẫu; tái kiểm 256 byte đầu cho `CVE-2026-106434`, chưa lưu file; `CVE-2026-106433` **suy ra** từ công bố CVE) | **Client driver:** Nâng `mongodb-client-encryption` lên bản đóng gói `libmongocrypt >= 1.20.5`; kiểm tra chặt kiểu dữ liệu sau `decrypt()`. |
| `$jsonSchema` (`bsonType: "binData"`) không phân biệt được BSON subtype (`0` vs `6`), cho phép client lỗi ghi nhị phân thường | `application_user`, `hr_manager` | **Suy ra** từ đặc tả `$jsonSchema` v8.0 và `seed.mjs:28-30` (`WP1b` trên `hr_staff` bị chặn ở RBAC trước khi chạm validator) | **Community 8.0.13:** Kiểm tra trên `employees` không dùng được `$subtype` (chỉ có từ MongoDB 8.3); phải bảo đảm từ code ứng dụng + review + tách quyền ghi tối thiểu. |
| Lộ credential hoặc `local-master-key.bin` trên máy client; 1 DEK chung cho toàn bộ dữ liệu; cache DEK còn hiệu lực sau xóa (K3) | `application_user`, `hr_manager`, host chạy ứng dụng | **Suy ra** từ cấu hình lab (local KMS, 1 `keyAltName`); hiệu ứng cache **kiểm chứng** ở `K3` | **Community:** Thay local key bằng Remote KMS (AWS/Azure/GCP/KMIP) dùng với Explicit CSFLE; tách DEK theo trường/chủ thể; khởi động lại tiến trình/chờ hết cache DEK khi crypto-shredding. |
| Các trường PII không mã hóa (`fullName`, `email`, `phone`) vẫn lộ dạng rõ trên đĩa, backup và `oplog`; `BinData` subtype 0 lộ hex trong log lỗi (như `WP1b`) | Kẻ lấy đĩa/backup, DBA/root | **Kiểm chứng** (`A5`, `A6` ở bản ghi rõ `fullName`; log lỗi `WP1b` dòng 27) | **Community:** Bật mã hóa tầng hệ điều hành/đĩa (LUKS/BitLocker); chỉ mã hóa bằng CSFLE mọi trường cần bảo mật; che/lọc log lỗi phía ứng dụng. *(Enterprise bổ sung: WiredTiger Encryption at Rest).* |
| Khai báo `disabledProtocols: TLS1_0,TLS1_1` chưa có test handshake kiểm chứng; chưa bật mutual TLS (`allowConnectionsWithoutCertificates: true`) | Kẻ tấn công mạng / client giả mạo không chứng thư | **Chưa kiểm** trong `SEC01–SEC22` (`mongod.conf:11-13`) | **Community:** Bổ sung test `openssl s_client -tls1_1`; bật mTLS (`allowConnectionsWithoutCertificates: false`) hoặc X.509 cho kết nối dịch vụ nội bộ. |
| Rò rỉ mẫu truy cập & khối lượng kết quả khi dùng QE; rò rỉ tần suất nếu dùng Deterministic/Blind Index cho trường cardinality thấp | Kẻ quan sát liên tục (QE) hoặc có bản sao đĩa (D/H) | **Kiểm chứng** một phần (`D` 100% ở Bảng 6.11); mẫu truy cập QE **suy ra** từ tài liệu [47], [48] | Giữ Randomized CSFLE hoặc QE cho trường nhạy cảm cardinality thấp; không dùng D/H cho trường ít giá trị phân biệt. |
| NoSQL injection trên các endpoint ngoài phạm vi `safeEmployeeLookup`; T6 (thiếu kiểm toán tập trung) và sẵn sàng/DoS (cạn kết nối/tài nguyên) | Người dùng cuối, lỗi lập trình ở API mới | **Chưa kiểm** (`A8`/`SEC22` chỉ gọi 1 hàm; T6 chưa có test) | **Community:** Áp dụng `input-guard` toàn cục bằng middleware/schema validation ở API, đặt `maxTimeMS`/rate-limit, gửi log ứng dụng tập trung ra ngoài DB. *(Enterprise: native auditing cho T6).* |

---

## 5. Nhận xét về Ghi chú E và đoạn văn thay thế (Việc 5)

- **Nhận xét:** Ghi chú E hiện tại (`DE_CUONG_BAN_MOI.md:56–65`) **chưa đủ thuyết phục** trước câu hỏi *"nhóm có cố ý thiết kế sai để tạo ra A3 không?"*, vì ba điểm:
  1. Ý thứ 2 (*"Workload W1–W10 được xây trên mô hình này"*) là **lập luận vòng tròn** — dùng chính kịch bản đo do mình viết để biện minh cho cấu trúc bảng.
  2. Chưa giải quyết được sự **nghi ngờ trực tiếp từ Bảng 4.1**: tại sao vẫn tạo riêng collection `salaries` trong hệ thống mà lại không để lương thật vào đó?
  3. Chưa gắn quyết định embedding với **mẫu truy cập nghiệp vụ thực tế** của một ứng dụng MongoDB (đọc/cập nhật trọn hồ sơ nhân viên trong 1 round-trip, tránh `$lookup`), vốn là nguyên nhân phổ biến ngoài đời khiến lỗi phân quyền cấp trường phát sinh khi áp RBAC về sau.

- **Đoạn văn thay thế đề xuất (độ dài 115 chữ, ≤ 120 chữ):**

> SecureHR nhúng `citizenId`, `salary`, `bankAccount` vào `employees` theo mẫu thiết kế ưu tiên truy cập phổ biến của MongoDB: mỗi hồ sơ được đọc hoặc cập nhật trọn vẹn trong một thao tác duy nhất, tránh `$lookup` và đảm bảo tính nguyên tử trên một document mà không cần giao dịch nhiều document. Collection `salaries` chỉ làm mốc kiểm quyền mức collection (`SEC05`), không chứa dữ liệu lương nghiệp vụ. Thiết kế này phản ánh tình huống thực tế khi hệ thống tối ưu truy vấn trước rồi mới áp RBAC, qua đó làm lộ giới hạn phân quyền theo collection (`A3`) và đặt bài toán đánh đổi giữa view với tách collection ở C5.

---

## 6. Ba câu hỏi bảo vệ mới nhắm vào các thay đổi ở đợt 2

1. **Về script WP bản 2, subtype 0 và giới hạn phân loại mã lỗi:**
   - **Câu hỏi:** *"Ở bản 2 của `run-c5-write-probes.mjs`, nhóm bổ sung `WP1b` (`BinData` subtype 0) để kiểm chứng `$jsonSchema` bỏ qua subtype, và đặt byte đầu của ciphertext giả là `0x00` với chú thích 'không phải subtype blob FLE nào'. Tuy nhiên, trên kết quả chạy ngày 17/12 lúc `13:23Z`, `WP1b` bị chặn ngay ở lớp RBAC (`code 13`) trước khi server kiểm `$jsonSchema`, còn theo đặc tả MongoDB thì `0x00` chính là `MC_SUBTYPE_FLE1IntentToEncrypt`. Vậy `WP1b` hiện tại chứng minh được điều gì về `$jsonSchema`, và hàm `writeOutcome()` chỉ coi `code 13` là `REJECTED` sẽ xử lý thế nào nếu gặp lỗi `code 121` (`DocumentValidationFailure`)?"*
   - **Nguồn:** `MongoDB/scripts/security/run-c5-write-probes.mjs:8–13, 45–49, 71–75, 118–125`; `MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json:22–28`; `DE_CUONG_BAN_MOI.md:170–178`.
   - **Gợi ý ý trả lời:**
     - Thừa nhận `WP1b` trong lượt chạy sau khi sửa RBAC (`E12`) chỉ chứng minh `hr_staff` bị chặn quyền ghi ở tầng RBAC (`code 13`), chưa chứng minh được `$jsonSchema` trên server thật cho phép subtype 0 đi qua (cần chạy thử với `application_user`/`hr_manager` trên canary `WPM1`).
     - Đính chính `0x00` là `MC_SUBTYPE_FLE1IntentToEncrypt` (marking nội bộ không hợp lệ khi lưu trữ), không phải "không thuộc subtype FLE nào" — bản sửa nên dùng `0xFF` để rõ nghĩa hơn.
     - Giải thích `writeOutcome()` cố ý chỉ nhận `code 13` để kiểm tra **đúng rào cản RBAC** (không đánh đồng với lỗi mạng/lỗi code); nếu mở rộng kiểm chứng `$jsonSchema` hoặc view, cần tách rõ mã kỳ vọng theo từng phép thử (`13` cho RBAC, `121` cho `$jsonSchema`, `166` cho ghi lên view).

2. **Về tính khả thi của hướng giảm thiểu trong Bảng rủi ro còn lại (mục C.5):**
   - **Câu hỏi:** *"Trong bảng rủi ro còn lại của `DE_CUONG_BAN_MOI.md` (C.5), nhóm đề xuất `audit` và 'nguyên tắc hai người' cho `hr_manager`, `application_user` và `system_admin`, đồng thời ghi 'DEK riêng cho từng trường' để khắc phục tráo ciphertext. Trên MongoDB Community `8.0.13` mà lab sử dụng, những biện pháp nào không tồn tại hoặc không có sẵn, và 'DEK riêng theo từng trường' có chặn được việc tráo trường `salary` giữa hai nhân viên khác nhau không?"*
   - **Nguồn:** `DE_CUONG_BAN_MOI.md:256–260`; `MongoDB/docker/shared/init-rbac.js:22–55, 93–116`; MongoDB 8.0 Manual (`https://www.mongodb.com/docs/v8.0/core/auditing/`, `https://www.mongodb.com/docs/v8.0/core/authorization/`).
   - **Gợi ý ý trả lời:**
     - Chỉ rõ trên Community `8.0.13` **không có** Native Auditing (thuộc Enterprise/Atlas) và `mongod` **không có** cơ chế hai người duyệt (dual control); vì vậy trên Community phải dùng log collector ngoài DB, tách `userAdmin` khỏi `dbAdmin` và quy trình phê duyệt ở tầng CI-CD/PAM.
     - Thừa nhận *"DEK riêng cho từng trường"* chỉ chặn được tráo chéo khác trường (`citizenId ↔ salary`) trong cùng một document (WP3), **không** chặn được tráo cùng trường `salary` giữa nhân viên A và nhân viên B; muốn chống tráo chéo document phải dùng DEK theo từng nhân viên hoặc kiểm tra ràng buộc toàn vẹn/chữ ký ở tầng ứng dụng.

3. **Về tính truy vết nguồn gốc bằng chứng (Ghi chú G & Quyết định 4–7):**
   - **Câu hỏi:** *"Theo Ghi chú G và Quyết định 7, dữ liệu trong đề cương trải qua ba mốc ngày (22/08, 26/11, 17/12) và hai máy đo; tệp kết quả `SEC01–SEC15` gốc ngày 22/08 trên C4 đã bị ghi đè sáng 17/12, máy đo của các thí nghiệm `E4–E6` vẫn còn `[CẦN KIỂM CHỨNG]`, và script quét 256 byte `.tmp-scan.mjs` đã bị xóa không lưu kết quả. Nếu hội đồng kiểm tra gói nộp cuối cùng, bằng chứng nào chứng minh tính nhất quán và khả năng tái lập giữa số liệu trong báo cáo với các tệp JSON hiện có?"*
   - **Nguồn:** `DE_CUONG_BAN_MOI.md` Quyết định 4, 7 (dòng 14, 17), Ghi chú G (dòng 87–108), dòng 141; `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` mục 9–10 (dòng 130, 155–160, 173–176).
   - **Gợi ý ý trả lời:**
     - Giải thích cách phân tách nguồn gốc minh bạch trong Ghi chú G: benchmark gốc `800 run` (`22/08`) vẫn nguyên vẹn trong `benchmark/raw/C0–C4/`, mọi lần seed trên các máy đều dùng chung `DATASET_SEED = 20260822` và cho cùng checksum logic `78dec25c…`.
     - Làm rõ với `SEC01–SEC15` trên C4: bảng trong `v3.0` phản ánh lượt `22/08`, còn tệp JSON hiện tại là lượt tái chạy sáng `17/12` đều đạt `15/15 PASS`; không đồng nhất hai thời điểm thành một lượt duy nhất.
     - Nêu biện pháp hoàn tất trước khi nộp: xác minh lại phần cứng chạy `E4–E6` (hoặc ghi rõ chỉ suy luận từ dấu thời gian cận kề của `E2/E3`), lưu lại một script kiểm tra 256 byte (hoặc xuất JSON kết quả) vào `benchmark/extension/security-write-probes/` thay vì xóa `.tmp-scan.mjs`, và kiểm tra phiên bản `mongodb-client-encryption` có `libmongocrypt >= 1.20.5` để bỏ hết các nhãn `[CẦN KIỂM CHỨNG]`.


---

## 7. Đối chiếu với `DOI_CHIEU_CODEX_V2.md` — Các điểm bất đồng

Tại thời điểm hoàn thành Mục 1–6 (17/12/2026), tệp `D:\Ths\CSDLNCV2\DOI_CHIEU_CODEX_V2.md` **chưa có** trong thư mục dự án, nên chưa có nội dung của Codex đợt 2 để đối chiếu các điểm bất đồng.

# ĐỐI CHIẾU PHẢN BIỆN ĐỘC LẬP — ĐỢT 3 (ANTIGRAVITY)

**Vai trò:** Giảng viên môn Cơ sở dữ liệu nâng cao (phản biện độc lập).
**Phạm vi kiểm tra:** `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` (mục 11–14), `DE_CUONG_BAN_MOI.md` (bản 3), 4 script trong `MongoDB/scripts/security/` (`lib/probe-common.mjs`, `run-c5-write-probes.mjs`, `run-c5-privileged-write-probes.mjs`, `scan-decrypt-passthrough.mjs`), và 3 tệp kết quả trong `MongoDB/benchmark/extension/security-write-probes/` (`c5-write-probes.json`, `c5-privileged-write-probes.json`, `decrypt-passthrough-scan.json`).
**Tuân thủ giới hạn:** Chưa đọc `DOI_CHIEU_CODEX_V3.md` trước khi viết xong Mục 1–7; không sửa tệp cũ; không đọc `.env`, `keys/`, private key trong `certs/`; không dựng `C4` hay chạy lệnh ghi trên lab.

---

## 1. Bảng xử lý các góp ý của Đợt 2 (Việc 1)

| Mục trong `DOI_CHIEU_ANTIGRAVITY_V2.md` | Nội dung góp ý đợt 2 | Mức xử lý ở bản 3 | Vị trí trong `DE_CUONG_BAN_MOI.md` (bản 3) & mã nguồn | Phần còn thiếu / cần chỉnh |
|---|---|---|---|---|
| **Mục 1 – Bỏ `[CẦN KIỂM CHỨNG]`** | Chốt tên CPU/RAM/Docker cho `E4–E6` và xác minh Bảng `6.11` | **Chưa** | Ghi chú G (`E4–E6`, dòng 108–110) và mục C.4 (dòng 326) vẫn giữ `[CẦN KIỂM CHỨNG]` | Cần đối chiếu log gốc của `E4–E6` và Bảng `6.11` trước khi chốt bản thảo; `E13–E15` đã ghi nhận `Ryzen 5 5500U` trong JSON |
| **Mục 1 – Cập nhật Bảng 4.5 (TLS)** | Ghi chú cập nhật dòng `disabledProtocols` ở Bảng `4.5` trong mục `5.1` cho khớp C.2 | **Chưa** | Bảng mục B mục `5.1` (dòng 145) chỉ nêu giữ Bảng `4.5` nguyên khung từ v3.0, chưa nhắc sửa dòng `disabledProtocols` theo C.2 (dòng 277) | Thêm ghi chú đồng bộ dòng `disabledProtocols` ở mục `5.1` của bảng mục B (hoặc chạy kiểm thử handshake read-only) |
| **Mục 1 – Làm rõ `2.2` và mục A/B** | Rà tên tiểu mục `2.2.1–2.2.3`, phân định A/B ở đề cương | **Đủ** | Mục A (dòng 37–39) đã tách rõ `2.2.1`, `2.2.2`, `2.2.3` | Không |
| **Mục 1 – Bản đồ `T1–T9` & `throughput`** | Lập bảng phủ `T1–T9` và thống nhất một công thức `throughput` | **Đủ** | Ghi chú F (dòng 77–90) gắn đủ `T1–T9` (`T3`→`SEC14`, `T6`→`SEC15` một phần, `T9`→`K1–K3`); Quyết định 10 (dòng 24–25) chốt giữ `Σops/Σtime` làm bảng mô tả và chú thích riêng per-run mean | Bảng 5.9 khi viết Chương 5 cần nêu rõ lý do hai công thức đảo thứ tự giữa `RBAC` và `TLS` (xem Mục 5 bên dưới) |
| **Mục 3 – Đổi byte đầu `0x00 -> 0xFF`** | Đổi `firstByte` của ciphertext giả sang `0xFF` | **Đủ** | `lib/probe-common.mjs` (dòng 60, `firstByte = 0xff`), `c5-write-probes.json` (dòng 28), Ghi chú G / WP (dòng 183–184) | Không |
| **Mục 3 – Phân tách mã lỗi & dọn `finally`** | Tách `13`, `121`, `166`; kiểm `writeErrors[0].code`; dọn canary trong `finally`; không ghi `listCollections` | **Một phần** | `lib/probe-common.mjs` (dòng 7–11, 23–40), `run-c5-write-probes.mjs` (dòng 162–184), `run-c5-privileged-write-probes.mjs` (dòng 133–153) đã thêm `writeErrors?.[0]?.code`, `finally` và bỏ `listCollections` | `outcomeOf()` (dòng 35–40) gộp cả `13`, `121`, `166` thành `"REJECTED"` thay vì kiểm tra *đúng mã kỳ vọng cho từng probe*; `WP7` suy ra `strayOutCollectionExists: false` từ `WP7.outcome === "ACCEPTED"` chứ chưa kiểm chứng trực tiếp bằng user có quyền `listCollections` |
| **Mục 3 – Phạm vi giả định `WP1b`/`WP5`** | Chốt đây là phép thử RBAC trên C5, không suy ra tính bất khả xâm phạm của `$jsonSchema`/`decrypt` | **Đủ** | Mục WP (dòng 183–187, 195–199) và mục E15 (`WPM1–WPM5`, dòng 202–240) | Không |
| **Mục 3 – Bổ sung `WP6–WP9` và `WPM1–WPM5`** | Kiểm `hr_staff`/`auditor` trên `employees_public_view`, `$out`/`$merge`, `decrypt` trên canary và đường tấn công của `app`/`hr_manager` | **Đủ** | `run-c5-write-probes.mjs` (`WP6–WP9b`, dòng 110–160), `run-c5-privileged-write-probes.mjs` (`WPM1–WPM5`, dòng 36–131), `DE_CUONG_BAN_MOI.md` (dòng 188–244) | `WP8a` gặp lỗi RBAC `13` trước khi chạm tới tầng view `166` (xem Mục 2) |
| **Mục 4 – Bảng rủi ro còn lại (C.5)** | Sửa nhãn `Kiểm chứng`/`Suy ra`, tách giải pháp Community `8.0.13` khỏi Enterprise/ngoài DB, thêm URL v8.0 | **Một phần** | C.5 (dòng 302–320) đã thêm 2 cột kiểm soát, gắn `WPM1–WPM5` và dẫn nguồn CVE/MongoDB Docs | Còn 5 điểm sai/lệch: (1) dòng 306 ghi sai `14/14` cho `WPM2–WPM5`; (2) dòng 311, 313, 316 đặt biện pháp tầng OS/app/ngoài DB vào cột `Community 8.0.13`; (3) dòng 312 thiếu rủi ro bản sao lưu cũ của `encryption.__keyVault`; (4) dòng 314 ghi `Chưa kiểm` dù `mongod.conf` và `SEC11` đã cho thấy cấu hình thật; (5) một số URL trong bản 3 chưa tách đúng trang Enterprise vs Community (xem Mục 3) |
| **Mục 5 – Ghi chú E (lý do embedding)** | Thay lập luận vòng lặp W1–W10 bằng lý do thiết kế độc lập từ yêu cầu dữ liệu | **Đủ** | Ghi chú E (dòng 63–67) đã thay bằng đoạn mới súc tích | Vẫn còn thẻ `[CẦN NHÓM XÁC NHẬN]` vì cần nhóm tác giả xác nhận chi tiết lịch sử thiết kế |
| **Mục 6 – Câu hỏi 1: `hr_staff` ở C5 vs Bảng 3.3** | Làm rõ mức thu hẹp quyền ghi `hr_staff` và cái giá nghiệp vụ | **Đủ** | Quyết định 3 (dòng 15–16) và C.2 (dòng 268–272) nêu rõ chỉ giữ `find` trên `employees_public_view` và `employees` là đánh đổi thực nghiệm | Cần nhấn mạnh trong Chương 5 rằng ở sản phẩm thật nên tách collection hoặc hạn chế `hr_staff` đọc qua view |
| **Mục 6 – Câu hỏi 2: Bằng chứng E14 & bản vá CVE** | Lưu JSON quét 256 giá trị `firstByte` và kiểm tra version vá CVE-2026-106434 | **Đủ** | `scan-decrypt-passthrough.mjs` → `decrypt-passthrough-scan.json` (256×2 lần quét = 512 phép thử, `245/256` passthrough), Quyết định 4 (dòng 17–18) xác định `mongodb-client-encryption@7.2.2` (`libmongocrypt 1.20.5`), mục E14 (dòng 236–244) | Kiểm lại số liệu: JSON ghi `libmongocrypt 1.20.1`, phát hiện thêm `CVE-2026-106433` — cần rà soát kỹ phạm vi kết luận `245/256` (xem Mục 2) |
| **Mục 6 – Câu hỏi 3: Độ mạnh câu tuyên bố C5** | Hạ tông từ "đã chống được" sang phân biệt không gian `WP` vs `WPM` | **Đủ** | Quyết định 9 (dòng 23), mục C.1–C.2 (dòng 256–279), mục `5.2` & `5.4` (dòng 52–54) | Cần gọt văn phong `5.2` và `5.4` để không tự làm yếu đóng góp (xem Mục 4) |

---

## 2. Nhận xét tính hợp lệ của các phép thử mới (Việc 2)

### 2.1. `WP6–WP9b` trong `run-c5-write-probes.mjs`
- **`WP6` (aggregation `$merge` của `hr_staff` vào `employees`):** Hợp lệ. Do `$merge` ghi vào collection đích đòi hỏi quyền `update`/`insert` trên `employees`, `hr_staff` bị từ chối với mã `13` (`Unauthorized`), bác bỏ đường ghi gián tiếp qua `aggregate`.
- **`WP7` (aggregation `$out` của `hr_staff` sang collection mới `employees_leak_probe`):** Hợp lệ để chứng minh `hr_staff` không tạo được collection mới trong `securehr_db`. Tuy nhiên, trường `strayOutCollectionExists` trong `c5-write-probes.json` (dòng 123) đang suy ra từ `WP7.outcome === "ACCEPTED"` chứ không gọi `listCollections` bằng tài khoản có quyền quản trị để kiểm chứng vật lý. Trong văn bản chỉ nên viết *"pipeline `$out` bị từ chối ngay bước xác thực quyền với mã `13`"*, không cần nhấn mạnh như một kiểm tra thư mục collection độc lập.
- **`WP8a` (`hr_staff` update vào `employees_public_view`):** **Hạn chế về tầng chặn được đo.** Kết quả JSON (`c5-write-probes.json`, dòng 87–91) ghi nhận `code: 13`, nghĩa là MongoDB từ chối ở tầng kiểm tra RBAC trước khi chạm tới kiểm tra khả năng ghi trên view (`code 166` – `CommandNotSupportedOnView`). Vì vậy `WP8a` chứng minh được *`hr_staff` không ghi được qua view trên C5*, nhưng **không** chứng minh được *"view tự nó chặn ghi bất chấp quyền RBAC"* (cần ghi rõ điều này nếu dẫn vào báo cáo). Ngoài ra, `run-c5-write-probes.mjs` (dòng 131–133) đặt giá trị plaintext thật giả lập (`citizenId: "079200099900"`, `salary: 50000000`) trong payload của `WP8a`; dù bị reject và không lọt vào DB, nên dùng chuỗi rõ tính chất canary (như `"WPROBE-..."`) nếu chạy lại sau này.
- **`WP8b` (`hr_staff` đọc `employees_public_view` rồi thử giải mã bằng key vault):** Hợp lệ. `hr_staff` đọc được view (với các trường công khai, không có `citizenId` hay `salary`) nhưng khi gọi `keyVaultClient.getKeys().toArray()` bị từ chối mã `13`. Phép thử chứng minh `hr_staff` vừa không thấy trường nhạy cảm qua view, vừa không truy cập được key vault.
- **`WP9a`, `WP9b` (`auditor` ghi qua `$merge` và tạo index trên `employees`):** Hợp lệ và có giá trị vì `init-rbac.js` vốn chỉ cấp cho `auditor` quyền `find` trên `securehr_db` và `read` trên `encryption.__keyVault`. Kết quả `code 13` ở cả hai phép thử xác nhận `auditor` bị khóa chặt ở mức đọc.

### 2.2. `WPM1–WPM5` trong `run-c5-privileged-write-probes.mjs`
Tất cả 14/14 phép thử đều chạy trên cặp tài khoản có quyền ghi hợp lệ (`application_user` và `hr_manager`), dùng tài liệu canary `WPROBE-PRIV-*` và được dọn sạch (`removedRemainingCanaries: 0`, `finalCount: 10000`). Chi tiết hợp lệ của từng phép thử:

1. **`WPM1` có tách được kết luận về `$jsonSchema` khỏi kết luận về `decrypt` không?**
   - **Có về mặt dữ liệu chạy được, nhưng cần tách rõ khi diễn giải.** Trong `c5-privileged-write-probes.json` (dòng 13–14, 68–69), script ghi rõ hai mệnh đề: (i) server `$jsonSchema` **chấp nhận** `insertOne` chứa `citizenId`/`salary` mang `BinData subtype 0` (chứng minh validator chỉ kiểm `bsonType: "binData"`, không phân biệt `subtype 6` với `subtype 0` — đúng với tài liệu BSON/JSON Schema của MongoDB); và (ii) `hr_manager` khi gọi `ClientEncryption.decrypt` bị ném lỗi `"decryption expected BSON binary subtype 6, got 0"` (chứng minh client-side decrypt **không** passthrough `subtype 0`, khác với `subtype 6` lạ ở `WPM2a`).
   - Tuy nhiên, trong code (`run-c5-privileged-write-probes.mjs` dòng 52–59), biến `outcome` của `WPM1` chỉ đánh giá `ins.error === null ? "RISK_CONFIRMED" : "MITIGATED"`, tức `outcome` đại diện cho **phía ghi vào DB (integrity / DoS làm hỏng tài liệu đọc về sau)**, còn phần ném lỗi của `decrypt` chỉ nằm trong chuỗi `detail`. Do đó, khi viết Chương 5, phải tách rạch ròi: **server validator không chặn được ghi sai subtype (gây lỗi đọc/DoS), còn phía client CSFLE có chặn trả nhầm `subtype 0` nhưng không hoàn lại được dữ liệu cũ**.
2. **`WPM2a`, `WPM2b` (ghi `BinData subtype 6` có `firstByte = 0xFF`, rồi đọc lại bằng `hr_manager`):**
   - Hợp lệ. Chứng minh cả hai tầng đều lọt: `$jsonSchema` nhận mọi `binData`, và `libmongocrypt 1.20.1` trả nguyên `Binary` subtype `6` về ứng dụng thay vì báo lỗi xác thực (liên hệ trực tiếp `CVE-2026-106434`).
3. **`WPM3a` (tráo `citizenId` và `salary` giữa hai trường cùng document):**
   - Hợp lệ, với một lưu ý ngữ nghĩa: khi giải mã nhầm chuỗi `citizenId` dưới tên trường `salary` trong ví dụ thực tế (đổi từ `number` sang `string` hoặc ngược lại), lỗi nằm ở **kiểu dữ liệu sau giải mã** chứ bản thân FLE1 không gắn metadata tên trường vào ciphertext. Tuy nhiên trường `detail` không trích nguyên văn giá trị giải mã trả về mà ghi nhận `decryptedSwappedValuesEqualOriginals: true`, đủ để chứng minh lớp mật mã không phát hiện bị tráo trường.
4. **`WPM3b` có đủ để nói "DEK riêng theo trường không chống được tráo giữa document" không, khi lab chỉ có một DEK?**
   - **Không thể kết luận *bằng thực nghiệm trực tiếp* nếu câu văn viết như đã đo cấu hình 3 DEK**, vì `init-rbac.js` và `encryption.mjs` của lab chỉ dùng 1 DEK duy nhất.
   - **Tuy nhiên, kết luận này *đúng về mặt suy luận kiến trúc* khi kết hợp thực nghiệm `WPM3b` (cùng 1 DEK trên cùng trường `salary` giữa doc A và doc B) với đặc tả CSFLE/FLE1**: ngay cả khi tách thành 3 DEK riêng cho `citizenId`, `salary`, `baseSalary`, thì trường `salary` của hai nhân viên khác nhau vẫn dùng chung DEK của trường `salary` (trừ phi sinh DEK riêng cho *từng nhân viên/từng document*, điều không khả thi ở mức thiết kế thông thường vì bùng nổ số lượng khóa trong `__keyVault`). Vì ciphertext FLE1 không buộc AAD theo `_id` của document, việc tráo `salary` giữa doc A và doc B vẫn giải mã hợp lệ ở hai document.
   - **Cách sửa câu chữ ở `DE_CUONG_BAN_MOI.md` (dòng 233):** Thay *"WPM3b cho thấy DEK riêng theo trường không đủ để chống tráo giữa hai nhân viên"* thành *"WPM3b xác nhận trực tiếp việc tráo giá trị cùng trường `salary` giữa hai document khi dùng chung 1 DEK; theo đặc tả FLE1 (ciphertext không gắn với `_id` của document), ngay cả mô hình tách DEK riêng theo từng trường nhạy cảm vẫn không ngăn được kịch bản tráo chéo giữa hai nhân viên nếu cùng chia sẻ DEK của trường `salary`"*.
5. **`WPM4` (`aggregate` dùng `$merge` vào chính collection nguồn `employees`):**
   - **Có thể giải thích và bảo vệ được**, nhưng cần nêu đúng bản chất. Trong MongoDB 8.0 (`https://www.mongodb.com/docs/v8.0/reference/operator/aggregation/merge/`), `$merge` vào chính collection nguồn (`whenMatched: "merge"`, `whenNotMatched: "discard"`) là thao tác hợp lệ và không lặp vô tận nếu pipeline không phát sinh document mới liên tục. Ở `run-c5-privileged-write-probes.mjs` (dòng 104–113), phép thử lọc đúng một `_id` canary và ghi đè `salary` qua `$merge`.
   - Phản biện có thể hỏi: *"`$merge` chỉ dùng lại quyền `find` + `update` sẵn có của `app`/`hr_manager`, vậy có phải đây chỉ là `updateOne` đội lốt `aggregate` không?"* Đúng là `WPM4` không tạo ra sự leo thang đặc quyền mới; giá trị thực của `WPM4` là nhắc rằng **khóa `update`/`updateOne` trên giao diện ứng dụng vẫn chưa đủ nếu pipeline `aggregate` được phép chạy `$merge` với dữ liệu từ client hoặc hàm biến đổi hàng loạt trên nhiều document**. Tuy vậy, đây là phép thử yếu nhất trong bộ WPM vì trùng quyền với `WPM2b`/`WPM3b`.
6. **`WPM5` (ghi đè giảm/xóa `salary` bằng giá trị thật `0` được mã hóa đúng qua `ClientEncryption.encrypt`):**
   - Hợp lệ. Chứng minh ranh giới thực chất nhất của bảo vệ tầng DB: khi tài khoản có quyền ghi **và** có quyền gọi KMS/key vault mã hóa dữ liệu giả hợp lệ, mọi cơ chế mã hóa + `$jsonSchema` đều bất lực vì bản thân dữ liệu viết vào hoàn toàn hợp chuẩn.

### 2.3. `E14` (`scan-decrypt-passthrough.mjs`) — Hai kiểu phần đệm có đủ kết luận `245/256` ổn định cho `libmongocrypt 1.20.1` không?
- **Ổn định cho trường hợp payload 96 byte (kích thước blob giả lập trong bài), nhưng chưa quét biến thiên độ dài và trường hợp khớp key UUID thật.**
  - `scan-decrypt-passthrough.mjs` quét đủ `0..255` ở `bytes[0]` trên buffer `96` byte với 2 kiểu phần đệm (tất định `(i * 37 + 11) & 0xff` và ngẫu nhiên `randomBytes`), cả hai đều cho chính xác `245` `PASSTHROUGH` và `11` `ERROR` tại đúng 11 giá trị `bytes[0]`: `[1, 2, 4, 6, 7, 9, 11, 14, 15, 16, 17]`.
  - Việc dùng 2 kiểu phần đệm chứng minh hành vi rẽ nhánh trên `libmongocrypt 1.20.1` chỉ phụ thuộc `bytes[0]` (header nhận diện blob CSFLE/QE của `libmongocrypt`), không phụ thuộc 95 byte sau (trong phạm vi `bytes.slice(1, 17)` không khớp với bất kỳ `keyId` nào đang có trong `__keyVault`).
  - **Giới hạn cần ghi rõ (bổ sung cho dòng 240 của đề cương):**
    1. Chưa thử trường hợp `bytes.length < 18` hoặc buffer `0` byte (không có byte đầu).
    2. Nếu `bytes[0]` là một trong 11 giá trị nhận diện blob (như `1`, `2`, `6`) nhưng lại mang **đúng `keyId` UUID thật** đang nằm trong `__keyVault`, lỗi trả về sẽ chuyển từ *"not all keys requested were satisfied"* sang lỗi giải mã/xác thực HMAC (nhưng vẫn thuộc nhánh `ERROR`, nên không làm tăng số `PASSTHROUGH`).
    3. Kết luận chuẩn xác: *"Trên `libmongocrypt 1.20.1` với payload `BinData` subtype `6` dài 96 byte không khớp `keyId` thật, tỷ lệ passthrough ổn định là `245/256` theo giá trị byte đầu tiên, bất biến qua 2 cách sinh phần đệm."*

### 2.4. Phép thử nào nên thêm hoặc nên bỏ/gom trước khi viết báo cáo?
- **Nên thêm (tùy chọn, hoàn toàn read-only, không chạm dữ liệu lab):**
  - **Một kiểm thử bắt tay TLS read-only (`tls-protocol-probe`) đối với C5** nếu muốn giữ dòng `disabledProtocols: TLS1_0,TLS1_1` ở Bảng `4.5` là *"Đã kiểm chứng"* (vì Bảng 4.5 hiện có mục đối chiếu cấu hình TLS, mà C.2 dòng 277 mới chỉ kiểm tra file `mongod.conf` chứ chưa chạy kết nối TLS `1.0`/`1.1` để xác nhận thực thi). Nếu không chạy, phải hạ nhãn ở Bảng `4.5` thành *"Kiểm cấu hình `mongod.conf`"*.
- **Nên gom trong mạch chính (giữ chi tiết 12 dòng ở Phụ lục):**
  - Trong bộ `WP1–WP9b` (12 phép thử đều trả `code 13`), `WP1`, `WP1b`, `WP2`, `WP3`, `WP4`, `WP5`, `WP6`, `WP7`, `WP8a`, `WP9a`, `WP9b` thực chất chỉ chứng minh **4 nhóm bề mặt bị RBAC chặn**: (1) ghi trực tiếp `hr_staff` (`WP1–WP5`), (2) ghi gián tiếp của `hr_staff` qua aggregation (`WP6–WP7`), (3) ghi qua view (`WP8a`) & đọc key vault (`WP8b`), và (4) ghi/tạo index của `auditor` (`WP9a–WP9b`). Nếu viết liền `"12/12 phép thử đều bị chặn"` ở mục `5.2` mà không gom nhóm, hội đồng dễ bắt bẻ *"tách 5 payload vào cùng 1 cánh cửa `insert`/`update` đã bị RBAC khóa để thổi phồng số lượng phép thử"*.
  - Tương tự, `WPM4` (`$merge` vào chính `employees`) có thể đưa xuống ghi chú hoặc phụ lục vì bản chất quyền tương đương `WPM2b`/`WPM3b`, giữ `WPM1`, `WPM2a/b`, `WPM3a/b`, `WPM5` làm xương sống cho `5.4`.

---

## 3. Bảng rủi ro còn lại ở mục C.5 bản 3 (Việc 3)

### 3.1. Các lỗi cụ thể phát hiện trong bảng C.5 bản 3 (`DE_CUONG_BAN_MOI.md`, dòng 302–320)
1. **Sai số đếm thực nghiệm ở dòng 306:** Ghi `(E15: WPM2–WPM5, 14/14)` là **sai số liệu**, vì `14/14` là tổng toàn bộ 7 phép thử × 2 user (`WPM1` đến `WPM5`). Riêng `WPM2–WPM5` gồm 6 phép thử (`WPM2a, WPM2b, WPM3a, WPM3b, WPM4, WPM5`) × 2 user = **`12/12`**, còn `WPM1` là **`2/2`** (dòng 307).
2. **Trộn biện pháp ngoài DB / OS / ứng dụng vào cột `MongoDB Community 8.0.13`:**
   - Dòng 311: `"mã hóa đĩa ở tầng OS"` là biện pháp tầng hệ điều hành/hạ tầng, không phải tính năng của MongoDB Community.
   - Dòng 313: `"chép log append-only ra ngoài DB"` và `"log tập trung ngoài DB"` là biện pháp hạ tầng ngoài DB.
   - Dòng 316: `"rate-limit ở ứng dụng/proxy"` là biện pháp tầng ứng dụng/proxy, không nằm trong MongoDB Community `8.0.13`.
3. **Nhãn bằng chứng chưa trung thực ở dòng 314:** Ghi `allowConnectionsWithoutCertificates: true` là **`Chưa kiểm`** (suy từ file `mongod.conf`), trong khi chính `DE_CUONG_BAN_MOI.md` ở C.2 (dòng 277) và bộ test `SEC11` đã đọc trực tiếp `MongoDB/docker/c5/mongod.conf` và xác nhận thực trạng kết nối không cần client cert hoạt động bình thường. Đây là **`Đã kiểm cấu hình / Đã kiểm (SEC11)`**, không phải `Chưa kiểm`.
4. **Thiếu rủi ro trong nhóm Key Management / Backup:** Dòng 312 mới chỉ đề cập local master key (`keyFile`) tồn tại trên máy host mà **thiếu rủi ro lộ/mất đồng bộ bản sao lưu của collection `encryption.__keyVault`** (dù có KMS ngoài thì làm hỏng hoặc roll back nhầm `__keyVault` vẫn làm mất khả năng giải mã toàn bộ dữ liệu đã mã hóa).

### 3.2. Bảng rủi ro đã sửa và chuẩn hóa (kèm mức bằng chứng và URL MongoDB v8.0)

| # | Rủi ro còn lại trên C5 | Mức bằng chứng chuẩn hóa | Giảm thiểu khả thi trên **MongoDB Community 8.0.13** (trong DB) | Giải pháp **Enterprise / Atlas / Ngoài DB** | Nguồn chính thức MongoDB v8.0 & chuẩn liên quan |
|---|---|---|---|---|---|
| 1 | Tài khoản có quyền ghi (`application_user`, `hr_manager`) ghi sai dữ liệu thật hoặc tráo ciphertext giữa 2 document / 2 trường (cùng 1 DEK) | **Đã kiểm chứng (E15: WPM2–WPM5, `12/12`)** | Tách quyền ghi theo nguyên tắc tối thiểu; chỉ cấp quyền ghi cho tác vụ thật sự cần và kiểm đầu vào trước khi mã hóa | Tách DEK/KMS quản lý tập trung + cơ chế ký/MAC toàn vẹn ở tầng ứng dụng; dùng `Queryable Encryption` (Enterprise/Atlas hoặc replica set) hoặc kiểm toán ghi | Authorization: `https://www.mongodb.com/docs/v8.0/core/authorization/` ; CSFLE Manual: `https://www.mongodb.com/docs/v8.0/core/csfle/fundamentals/manual-encryption/` |
| 2 | Ghi `BinData` sai `subtype` (`0` thay vì `6`) vượt qua `$jsonSchema`, làm lỗi bước giải mã phía client | **Đã kiểm chứng (E15: WPM1, `2/2` lọt `insert`; `decrypt` chặn bằng lỗi subtype)** | Không thể chặn ở `$jsonSchema` vì `bsonType: "binData"` không lọc `subtype`; phải chặn từ phía client bằng luôn mã hóa qua `ClientEncryption` | Tầng ứng dụng từ chối ghi trực tiếp không qua wrapper `ClientEncryption` | Schema Validation: `https://www.mongodb.com/docs/v8.0/core/schema-validation/` |
| 3 | `libmongocrypt 1.20.1` trả nguyên `BinData subtype 6` không nhận ra (`245/256` giá trị `firstByte`, `CVE-2026-106434`, `CVE-2026-106433`) | **Đã kiểm chứng (E14: `245/256`; E15: WPM2a/b, `4/4`)** | Không sửa được ở server Community; vá ở **client driver** bằng nâng `mongodb-client-encryption` lên `>= 7.2.2` (`libmongocrypt 1.20.5`) và kiểm kiểu trả về trước khi dùng | Nâng cấp phụ thuộc client + tích hợp quét CVE trong CI/CD (ngoài DB) | Release `v7.2.2`: `https://github.com/mongodb-js/mongodb-client-encryption/releases/tag/v7.2.2` ; CVE: `https://www.cve.org/CVERecord?id=CVE-2026-106434` |
| 4 | Không ngăn được đọc/liệt kê metadata hoặc tạo tải truy vấn trên tập kết quả nếu client đọc hợp lệ | **Suy ra từ đặc tả** | Giảm phạm vi collection trên role đọc, dùng view (như `employees_public_view`) giới hạn trường lộ | **Auditing** ghi nhật ký truy cập (chỉ Enterprise/Atlas) | Auditing (Enterprise): `https://www.mongodb.com/docs/v8.0/core/auditing/` |
| 5 | Không có mã hóa dữ liệu tĩnh ở tầng DB (`Encryption at Rest`) | **Đã kiểm cấu hình (`mongod.conf`)** | **Không có trong Community** (không có lựa chọn bật WiredTiger Encryption at Rest) | **Encrypted Storage Engine** (Enterprise/Atlas) hoặc mã hóa toàn đĩa/volume ở **tầng OS/hạ tầng** | Encryption at Rest (Enterprise): `https://www.mongodb.com/docs/v8.0/core/security-encryption-at-rest/` |
| 6 | Lộ `local master key`, không xoay khóa KMS ngoài, và **rủi ro mất/lệch bản sao lưu `encryption.__keyVault`** | **Đã kiểm cấu hình (`keys/`, KMS local)** | Giới hạn quyền đọc `__keyVault` (chỉ role được phép giải mã mới có `read` trên `encryption.__keyVault`), tách tiến trình sao lưu `__keyVault` cẩn thận | Dùng **KMS ngoài (AWS/Azure/GCP/KMIP)** với `explicit encryption` (Community vẫn hỗ trợ kết nối KMS qua driver/API) hoặc dịch vụ KMS Enterprise/Atlas | KMS Providers: `https://www.mongodb.com/docs/v8.0/core/csfle/fundamentals/kms-providers/` |
| 7 | Không có database audit log bản địa để truy vết `WPM` sau sự cố | **Đã kiểm cấu hình (`mongod.conf` / phiên bản Community)** | **Không có trong Community** | **MongoDB Auditing** (Enterprise/Atlas) hoặc gom log hệ thống / log lớp ứng dụng tập trung **ngoài DB** | Auditing (Enterprise): `https://www.mongodb.com/docs/v8.0/core/auditing/` |
| 8 | Kết nối TLS chỉ xác thực một chiều server (`allowConnectionsWithoutCertificates: true`) và xác thực người dùng chỉ dùng SCRAM | **Đã kiểm cấu hình (`mongod.conf`) & kiểm vận hành (`SEC11`)** | Bật **mTLS** (`allowConnectionsWithoutCertificates: false` kết hợp `CAFile`) và xác thực chứng chỉ **X.509** trên Community `8.0.13` | Quản lý vòng đời chứng chỉ PKI tập trung ở hạ tầng ngoài DB | TLS/SSL: `https://www.mongodb.com/docs/v8.0/core/security-transport-encryption/` ; Configure TLS: `https://www.mongodb.com/docs/v8.0/tutorial/configure-ssl/` ; X.509: `https://www.mongodb.com/docs/v8.0/core/security-x.509/` |
| 9 | Truy vấn nặng / lạm dụng `find` / `$regex` gây cạn kiệt tài nguyên (DoS từ user được cấp quyền đọc) | **Suy ra từ đặc tả (chưa đo hiệu năng DoS)** | Đặt `maxTimeMS` trên truy vấn, ép dùng index phù hợp, tránh cấp quyền chạy `$where`/JavaScript server-side | Giới hạn tốc độ (`rate-limit`) và circuit-breaker tại tầng **ứng dụng/API gateway (ngoài DB)** | Authorization: `https://www.mongodb.com/docs/v8.0/core/authorization/` |

---

## 4. Mạch kể Chương 5 sau khi có WPM (Việc 4)

### 4.1. Kết quả `WPM` (`14/14`) có làm yếu lập luận C5 trước hội đồng không?
- **Không**, nếu đặt đúng khung mục tiêu kiến trúc:
  - Ở **mục 5.2**, C5 giải quyết bài toán kiểm soát truy cập đối với *kẻ tấn công không có quyền ghi* và *lỗ hổng cấu hình mặc định* (`22/22 SEC`, `9/9` trích xuất trái phép, `12/12` phép thử `WP1–WP9b` đều bị chặn). Đó là phần C5 **hứa và chứng minh được**.
  - Ở **mục 5.4**, kết quả `WPM1–WPM5` đóng vai trò **vạch ranh giới trung thực của cơ chế bảo vệ tầng CSDL**: khi kẻ tấn công đã chiếm được *tài khoản ghi hợp lệ* (`application_user`, `hr_manager`), RBAC và `$jsonSchema` không còn là tuyến phòng thủ đủ mạnh để chống ghi đè, tráo ciphertext, hay lạm dụng passthrough của thư viện client (`CVE-2026-106434`). Điều này biến `WPM` thành điểm sáng học thuật (nêu rõ ranh giới nghiên cứu và đề xuất phòng thủ chiều sâu ở tầng ứng dụng/KMS), thay vì một thất bại của cấu hình C5.

### 4.2. Đoạn văn đề xuất cho mạch kể mục `5.2` và `5.4` (134 chữ)

> Ở mục 5.2, cấu hình C5 đóng hoàn toàn các đường tấn công từ tài khoản thấp quyền (`hr_staff`, `auditor`) và lỗi cấu hình mặc định: 22/22 kiểm thử SEC, 9/9 luồng trích xuất trái phép và 12/12 phép thử ghi `WP1–WP9b` đều bị chặn tại RBAC (`code 13`). Sang mục 5.4, bộ phép thử `WPM1–WPM5` (14/14 xác nhận rủi ro) chuyển sang kịch bản khắt khe hơn: tài khoản đã có quyền ghi hợp lệ (`application_user`, `hr_manager`). Kết quả này không hạ thấp đóng góp của C5, mà chỉ rõ ranh giới phòng thủ thuần tầng CSDL khi dùng `$jsonSchema` và một DEK chung, qua đó dẫn tới khuyến nghị thực tế về nguyên tắc tối thiểu cho tài khoản ghi, cập nhật `libmongocrypt`, và bảo vệ toàn vẹn ở tầng ứng dụng.

---

## 5. Nhận xét Ghi chú E bản 3 và Quyết định 10 (Việc 5)

### 5.1. Ghi chú E bản 3 (dòng 63–67)
- **Đã đạt yêu cầu khắc phục vòng lặp:** Đoạn văn hiện tại dẫn giải thiết kế embedding của 3 collection (`departments`, `employees`, `salaries`) từ chính yêu cầu nghiệp vụ của hệ thống `SecureHR` (nhanh ở luồng tra cứu hồ sơ 1:1, tách `salaries` theo mô hình snapshot/lịch sử), **không còn** dựa ngược vào kết quả thực nghiệm W1–W10 để giải thích thiết kế.
- **Hai điểm nhỏ dễ bị hỏi nếu giữ nguyên:**
  1. Thẻ `[CẦN NHÓM XÁC NHẬN]` vẫn còn ở dòng 67 — không thể để nguyên thẻ nhắc việc này khi xuất bản báo cáo cuối.
  2. Hội đồng vẫn có thể hỏi: *"Nếu lý lịch lương đã được nhúng vào `employees` để đọc 1 lần cho nhanh, vì sao vẫn giữ collection tên `salaries` riêng thay vì đặt tên `salary_history`?"* — Nhóm nên chuẩn bị sẵn 1 câu giải thích ngắn: `salaries` đóng vai trò bản ghi lịch sử/thay đổi lương theo thời điểm, tách biệt khỏi ảnh chụp lương hiện hành trên `employees` và không chứa dữ liệu cho câu truy vấn chính của `W1–W10`.

### 5.2. Quyết định 10 — Công thức `throughput` (dòng 24–25)
- **Điểm nhạy cảm lớn nhất cần chủ động giải thích:** Theo số liệu thực tế đã đối chiếu trong `benchmark-summary.csv` và `statistical-layer-summary.csv`:
  - Theo công thức gộp **`Σops / Σtime`** (dùng cho Bảng 5.9 mô tả): `RBAC` giảm **`3,90%`**, `TLS` giảm **`3,00%`**, `CSFLE` giảm **`5,39%`** → **RBAC suy giảm nhiều hơn TLS**.
  - Theo **trung bình per-run** (`statistical-layer-summary.csv`): `RBAC` là **`-3,327%`**, `TLS` là **`-3,92%`**, `CSFLE` là **`-4,928%`** → **TLS lại suy giảm nhiều hơn RBAC**.
- **Rủi ro bị hội đồng hỏi:** Nếu người đọc so Bảng 5.9 với bảng kiểm định thống kê ở Chương 5 và thấy thứ tự giữa `RBAC` và `TLS` bị đảo ngược, hội đồng sẽ nghi ngờ có sai sót tính toán hoặc chọn số liệu theo ý.
- **Cách phòng ngừa bắt buộc khi viết Chương 5:**
  - Giữ đúng hai bảng tách biệt như Quyết định 10 đã chốt, nhưng **bổ sung ngay 1 chú thích chân bảng (hoặc 2 câu trong 5.1)** giải thích: do bất đẳng thức Jensen ($\frac{\sum ops}{\sum t} \neq \frac{1}{n}\sum \frac{ops_i}{t_i}$) kết hợp độ phân tán giữa các lần lặp (đặc biệt trên `TLS`), hai chỉ số không đồng biến hoàn toàn giữa các cấu hình có chênh lệch nhỏ (`~0,6%`), và vì vậy kết luận so sánh cặp nên dựa thêm trên độ trễ trung vị (`p50`) và `latency change` từng cấu hình.

---

## 6. Ba câu hỏi bảo vệ mới nhắm vào `WPM` và `E14`

1. **Câu 1 (về `WPM1` và `$jsonSchema`):** *"Trong `WPM1`, `insertOne` với `BinData subtype 0` vẫn lọt vào database, nhưng `ClientEncryption.decrypt` lại ném lỗi chứ không passthrough. Vậy rốt cuộc `$jsonSchema` có giá trị bảo vệ nào không khi đã bật CSFLE?"*
   - **Nguồn:** `run-c5-privileged-write-probes.mjs` (`WPM1`, dòng 47–61), `c5-privileged-write-probes.json` (dòng 11–14, 66–69), `DE_CUONG_BAN_MOI.md` (dòng 210–212, 232).
   - **Gợi ý trả lời:** Tách hai lớp: (i) `$jsonSchema` vẫn có giá trị chặn sai định dạng cơ bản (`string`, `int`, thiếu trường bắt buộc, sai regex `employeeCode` — như chính lần chạy lỗi `HR_MANAGER` trước đó bị chặn mã `121`); (ii) tuy nhiên, riêng với trường mã hóa, validator của MongoDB không kiểm được `subtype` nên không ngăn được kẻ có quyền ghi bơm dữ liệu rác `subtype 0` gây hỏng thao tác đọc của ứng dụng (integrity/DoS); phía client `decrypt` chỉ giúp không trả nhầm `subtype 0` như giá trị thật mà ném exception cho ứng dụng xử lý.

2. **Câu 2 (về `WPM3b` và kiến trúc DEK):** *"Lab của nhóm chỉ dùng 1 DEK chung, tại sao nhóm lại dám kết luận trong đề cương rằng ngay cả mô hình mỗi trường một DEK riêng cũng không chặn được tráo giá trị giữa hai document?"*
   - **Nguồn:** `DE_CUONG_BAN_MOI.md` (dòng 218–220, 233), `run-c5-privileged-write-probes.mjs` (`WPM3b`, dòng 90–103), `MongoDB/scripts/lib/encryption.mjs`.
   - **Gợi ý trả lời:** Thừa nhận thẳng lab chỉ dùng 1 DEK nên thực nghiệm `WPM3b` chỉ chứng minh trực tiếp cho kịch bản tráo cùng trường `salary` dưới cấu hình 1 DEK; phần mở rộng sang *"DEK riêng theo trường"* là **suy luận từ đặc tả CSFLE/FLE1**: với thiết kế mỗi trường một DEK (ví dụ DEK riêng cho `salary`, DEK riêng cho `citizenId`), tất cả các document trong `employees` vẫn dùng chung DEK của trường `salary`, và ciphertext của FLE1 không gắn với `_id` của document nguồn nên `WPM3b` vẫn tái hiện được trên kiến trúc đó.

3. **Câu 3 (về `E14` và `CVE-2026-106434`):** *"Vì sao nhóm chỉ quét `bytes[0]` trên buffer `96` byte với 2 kiểu phần đệm mà kết luận được tỷ lệ passthrough `245/256`, và liệu nâng cấp lên `mongodb-client-encryption@7.2.2` có giải quyết hết rủi ro `WPM2` không?"*
   - **Nguồn:** `scan-decrypt-passthrough.mjs` (dòng 21–59), `decrypt-passthrough-scan.json` (dòng 6–12, 1310–1316), Quyết định 4 (`DE_CUONG_BAN_MOI.md` dòng 17–18), mục `E14` (dòng 236–244).
   - **Gợi ý trả lời:** (i) Hành vi passthrough của `libmongocrypt 1.20.1` xảy ra khi `bytes[0]` không khớp các giá trị đầu blob mã hóa hợp lệ (245/256 giá trị), nên khi `bytes.slice(1, 17)` không trúng `keyId` thật trong vault thì nội dung 95 byte còn lại không làm thay đổi nhánh quyết định; tuy vậy nhóm cần ghi rõ phạm vi kết luận là cho payload 96 byte và 11 giá trị lỗi có thể đổi nhánh lỗi HMAC nếu trúng `keyId` thật. (ii) Nâng lên `mongodb-client-encryption@7.2.2` (`libmongocrypt 1.20.5`) chặn được việc trả nhầm ciphertext giả về ứng dụng (`WPM2a/b` bước `decrypt`), nhưng **không** ngăn được tài khoản có quyền ghi nhét dữ liệu giả vào DB (`insert`/`update`) và cũng không ngăn được `WPM3`/`WPM5`.

---

## 7. Kết luận: Bản 3 đã đủ để bắt đầu viết Chương 4–5 chưa?

**Kết luận: ĐỦ điều kiện để bắt đầu viết Chương 4 và Chương 5 ngay**, vì 10 quyết định phương pháp luận đã khóa ổn định, toàn bộ dữ liệu thực nghiệm `E1–E15` (gồm `WP1–WP9b`, `WPM1–WPM5`, và `E14`) đã chạy lại sạch, minh bạch phạm vi và dọn sạch canary.

Tuy nhiên, để tránh mang lỗi nhỏ vào bản thảo nộp hội đồng, cần xử lý **5 việc dọn dẹp nhỏ** song song hoặc trước khi chốt bản cuối (không việc nào chặn việc khởi viết Chương 4–5):
1. **Chốt và gỡ các thẻ `[CẦN KIỂM CHỨNG]` / `[CẦN NHÓM XÁC NHẬN]`:** Xác minh cấu hình phần cứng `E4–E6`, Bảng `6.11` (dòng 108–110, 326), và xác nhận chính thức Ghi chú E (dòng 67).
2. **Sửa 4 lỗi kỹ thuật trong bảng C.5 (dòng 306–316):** Đổi `14/14` ở dòng `WPM2–WPM5` thành `12/12`; chuyển các biện pháp OS/app/ngoài DB sang đúng cột; sửa dòng `allowConnectionsWithoutCertificates: true` từ `Chưa kiểm` sang `Đã kiểm cấu hình / SEC11`; bổ sung rủi ro bản sao lưu `encryption.__keyVault`.
3. **Sửa câu diễn giải `WPM3b` ở dòng 233:** Tách phần *đã đo (1 DEK)* khỏi phần *suy luận theo đặc tả FLE1 (DEK riêng theo trường)*.
4. **Cập nhật mục `5.1` của bảng mục B (dòng 145):** Ghi rõ phải sửa dòng `disabledProtocols` ở Bảng `4.5` cho khớp nhận định ở C.2 (dòng 277) — hoặc chạy thêm 1 phép đo handshake TLS read-only để xác nhận thực thi.
5. **Giải thích chênh lệch thứ tự `RBAC` vs `TLS` giữa hai công thức `throughput`** ngay dưới Bảng `5.9` khi viết mục `5.1`, theo đúng Quyết định 10.

---

## 8. Đối chiếu với `DOI_CHIEU_CODEX_V3.md` — Các điểm bất đồng

Tại thời điểm hoàn tất Mục 1–7 của `DOI_CHIEU_ANTIGRAVITY_V3.md`, đã kiểm tra tệp `D:\Ths\CSDLNCV2\DOI_CHIEU_CODEX_V3.md` và xác nhận tệp **chưa tồn tại** trong thư mục làm việc (`file does not exist`). Vì vậy chưa thể thực hiện phần đối chiếu bất đồng giữa hai phản biện cho Đợt 3.

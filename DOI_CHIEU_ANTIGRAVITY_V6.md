# ĐỐI CHIẾU PHẢN BIỆN ĐỘC LẬP — ĐỢT 6 (ANTIGRAVITY)

**Vai trò:** Giảng viên môn Cơ sở dữ liệu nâng cao đọc bản thảo Chương 6 và rà soát bản 2 Chương 4–5 trước buổi bảo vệ (phản biện độc lập).
**Phạm vi kiểm tra:** `DE_CUONG_BAN_MOI.md` (bản 4.1), `CHUONG_6_BAN_THAO.md`, `CHUONG_4_BAN_THAO.md` (bản 2), `CHUONG_5_BAN_THAO.md` (bản 2), `DOI_CHIEU_ANTIGRAVITY_V5.md`, cùng các tệp nguồn trong `MongoDB/` (`benchmark/extension/encrypted-query/encrypted-query.json`, `benchmark/scripts/run-encrypted-query.mjs`, `scripts/lib/dataset.mjs`, `benchmark/extension/key-management/key-management.json`, `benchmark/extension/replica-qe/replica-qe.json`, `benchmark/scripts/run-replica-qe.mjs`, `docker/rs/compose.yml`, `docker/rs/mongod.conf`, `scripts/rs-lab.mjs`, `scripts/certs/generate-certs.mjs`) và tài liệu chính thức MongoDB v8.0 qua công cụ tìm kiếm web.
**Tuân thủ giới hạn:** Không đọc `DOI_CHIEU_CODEX_V6.md`; không sửa tệp cũ; không đọc `.env`, `keys/`, private key trong `certs/`; không dựng container hay chạy lệnh nào trên MongoDB.

---

## 1. Đối chiếu phần bảo mật với nguồn (Việc 1)

| Mã | Bảng hoặc mục | Số hoặc nhận định | Nguồn đã mở (đường dẫn + dòng/khóa) | Kết quả | Đề xuất sửa |
|---|---|---|---|---|---|
| **V6-01** | Bảng 6.2 (`CHUONG_6_BAN_THAO.md:56–63`) & mục `6.1.3` (`dòng 67–75`) | `D`: `20` ciphertext, `20` mức thật, `100,00%` (phụ trợ chính xác), `0,00%` (độc lập). `R`: `10.000` ciphertext, `0,00%` (chính xác), `0,02% (2 bản ghi)` (độc lập). Đoán mù: `5,41%` (chính xác) và `5,59%` (độc lập). `citizenIdDeterministicDistinct = 10.000` | `MongoDB/benchmark/extension/encrypted-query/encrypted-query.json` (`leakage`, dòng 130–164); `MongoDB/benchmark/scripts/run-encrypted-query.mjs:69–90, 111–112` | **Khớp** | Không (mục `6.1.3` có thể giải thích ngắn 1 câu vì sao `R` có 10.000 lớp tần suất 1 nên hàm `frequencyAttack` vẫn gán nhãn 20 phần tử đầu và trùng ngẫu nhiên `2/10.000 = 0,02%`) |
| **V6-02** | Mục `6.1.3` (`CHUONG_6_BAN_THAO.md:71`) | Câu *"lương phân bố đều trên 20 mức"* | `MongoDB/scripts/lib/dataset.mjs:24, 33` (`salaryBand = Math.floor(random() * 20)`, `salary = 15_000_000 + salaryBand * 1_000_000`) | **Khớp** | Không |
| **V6-03** | Bảng 6.3 (`CHUONG_6_BAN_THAO.md:85–99`) | `K1` (`10/10` DEK trong `2,73 ms`, ciphertext giữ nguyên từng byte, `keyMaterial` đổi, `local:v2`, `1.000/1.000` v2, `0/1.000` v1 với lỗi `"KMS provider \`local:v2\` is not configured"`); `K2` (`EMP000007`, `deletedCount=1`, `0,88 ms`, `99` đọc được, `1` lỗi `"not all keys requested were satisfied"`); `K3` (instance cũ đọc được, mới không đọc được) | `MongoDB/benchmark/extension/key-management/key-management.json` (dòng 5–48) | **Khớp** | Không |
| **V6-04** | Bảng 6.4 (`CHUONG_6_BAN_THAO.md:123–135`) & `RS05` (`dòng 143–149`) | Toàn bộ trạng thái `PASS` (`7/7`), giá trị `actual` ở `RS01–RS07`, `lagMs` `110,3 ms` và `121,4 ms`, cơ chế đo `RS05` (`performance.now()` đặt trước `withClient`, tuần tự từng secondary, `sleep(50)`) | `MongoDB/benchmark/extension/replica-qe/replica-qe.json` (`security`, dòng 176–223); `MongoDB/benchmark/scripts/run-replica-qe.mjs:88–173, 355–357` | **Khớp** (riêng cột `Kỳ vọng` hàng `RS05` ở `dòng 131` rút gọn cụm `"(đo độ trễ áp dụng)"` có trong `replica-qe.json:203` — giữ cách rút gọn ở bản thảo là hợp lý vì `143–149` đã bác bỏ cách đọc như độ trễ sao chép) | Bổ sung giải thích ở ghi chú `Bảng 6.4` rằng giá trị cột `Kỳ vọng` của `RS05` bỏ cụm `"đo độ trễ áp dụng"` từ JSON để khớp phần đính chính phương pháp đo ở ngay bên dưới |
| **V6-05** | Mục `6.3.1` (`CHUONG_6_BAN_THAO.md:111–120`) | `mongo1` ưu tiên primary (`priority: 2`), `3` node cùng Docker host, mỗi node `2` CPU / `4 GiB`, `requireTLS`, `disabledProtocols: TLS1_0,TLS1_1`, `authorization: enabled`, `javascriptEnabled: false`, `keyFile`, chứng chỉ chung có SAN `mongo1`–`mongo3`, `localhost`, `127.0.0.1` và EKU `serverAuth`, `clientAuth`, localhost exception 1 lần, role `qe_application` | `MongoDB/docker/rs/compose.yml` (dòng 1–72), `MongoDB/docker/rs/mongod.conf` (dòng 1–20), `MongoDB/scripts/rs-lab.mjs` (dòng 7–8, 61–86), `MongoDB/scripts/certs/generate-certs.mjs:105–125` | **Khớp** (thiếu 2 chi tiết ngữ cảnh nhỏ trong `docker/rs/mongod.conf:13` và `run-replica-qe.mjs:179–189`) | (1) Mục `6.3.1` (`dòng 116`) nên ghi thêm `allowConnectionsWithoutCertificates: true` có trong `docker/rs/mongod.conf:13` (như đã nêu cho C5 ở Chương 5); (2) mục `6.4.1` nên ghi rõ benchmark QE và write concern thực chất kết nối bằng tài khoản `root` (`run-replica-qe.mjs:179–189`), còn `qe_application` chỉ dùng trong `RS07` (`dòng 167`) |
| **V6-06** | Hàng cuối Bảng 6.6 & mục `6.4.2` (`CHUONG_6_BAN_THAO.md:197–198, 206, 209`) | Khôi phục `salary` `0,00%` (phụ trợ chính xác, đoán mù `5,41%`), `10.000` ciphertext `citizenId` khác nhau, `13` tag `__safeContent__` mỗi document, `130.000` tag khác nhau, `163.150` document trong mỗi collection ESC và ECOC | `MongoDB/benchmark/extension/replica-qe/replica-qe.json` (`leakage`, dòng 148–159; `storage`, dòng 131–142) | **Khớp** | Không |

---

## 2. Ý kiến cho ba chỗ Claude sửa so với v3.0 (Việc 2)

1. **Tách mức đoán mù thành hai cột (`5,41%` và `5,59%`):**
   - **Đồng ý hoàn toàn.** `encrypted-query.json:137, 144, 153, 160` ghi rõ `blindGuessBaselinePercent` của `exactAuxiliary` là `5,41%` và của `independentAuxiliary` là `5,59%` (vì hai tập được sinh từ hai seed độc lập `SEED` và `SEED + 1` ở `run-encrypted-query.mjs:109–112` nên tần suất lớp phổ biến nhất khác nhau nhẹ). Việc `v3.0` (Bảng 6.11) gộp chung `5,41%` cho cả hai cột là sai với tệp nguồn; tách hai cột giúp bảng 6.2 trung thực hoàn toàn.
2. **Randomized với phụ trợ độc lập là `0,02%` (`2` bản ghi), không phải `0,00%`:**
   - **Đồng ý hoàn toàn.** Trên thực tế, `frequencyAttack` (`run-encrypted-query.mjs:77–82`) vẫn sắp xếp `10.000` ciphertext duy nhất (tất cả đều có tần suất `= 1`) rồi gán 20 ciphertext đầu tiên cho 20 mức lương của phụ trợ độc lập. Xác suất khớp đúng ngẫu nhiên tại mỗi vị trí trong 20 cặp gán là `1/20`, nên kỳ vọng trúng `1` bản ghi (`0,01%`) và trong lần chạy với seed cụ thể này trúng `2` bản ghi (`2 / 10.000 = 0,02%`, ghi tại `encrypted-query.json:158–159`). Báo đúng `0,02% (2 bản ghi)` thay vì làm tròn/ép thành `0,00%` như `v3.0` là chuẩn xác về tính trung thực khoa học.
3. **Không đọc các thời gian của `RS05` (`45,6 ms`, `110 ms`, `121 ms`) như độ trễ ack và độ trễ sao chép:**
   - **Đồng ý hoàn toàn.** Kiểm tra `run-replica-qe.mjs:134–149` xác nhận biến `written` bấm giờ trước khi mở kết nối (`withClient`), đồng nghĩa `45,6 ms` gộp cả TLS handshake + SCRAM auth; sau đó vòng `for (const member of [1, 2])` chạy tuần tự từng secondary, mỗi lần lại mở kết nối mới và thăm dò mỗi `50 ms` (`sleep(50)`). Do đó `110,3 ms` và `121,4 ms` chỉ là cận trên của thời điểm quan sát được bản ghi sau kiểm tra tuần tự, tuyệt đối không phải replication lag thuần túy.

---

## 3. Tài liệu chính thức MongoDB v8.0 (Việc 3)

*(Lưu ý minh bạch phương pháp: các lần tìm kiếm trên `mongodb.com/docs/v8.0/` trong phiên này trả về bản tóm tắt grounding từ trang tài liệu chính thức MongoDB 8.0, không tải toàn bộ HTML nguyên văn từng câu văn bản; các nội dung trích xuất dưới đây bám sát phần tóm tắt đã đối chiếu trực tiếp, không tự suy diễn ngoài nội dung quan sát được.)*

1. **Write Concern v8.0 — `w: "majority"` và hiển thị trên secondary (`CHUONG_6_BAN_THAO.md:149`):**
   - **URL chính thức:** `https://www.mongodb.com/docs/v8.0/reference/write-concern/`
   - **Nội dung đối chiếu:**
     - `w: "majority"` yêu cầu xác nhận rằng **đa số được tính toán của các thành viên biểu quyết mang dữ liệu (`calculated majority of data-bearing voting members`, công thức $1 + \lfloor N/2 \rfloor$)** đã ghi bền vững thay đổi vào **oplog cục bộ (`local oplog`)** của chúng; khi đã ack, bản ghi bảo đảm không bị rollback kể cả khi primary gặp sự cố.
     - Các secondary còn lại đồng bộ bất đồng bộ từ oplog. Ngay cả sau khi lệnh ghi `w: "majority"` trả về thành công, một truy vấn nhắm vào secondary (qua `readPreference: secondary` hoặc `secondaryPreferred`) vẫn có thể **chưa nhìn thấy dữ liệu mới ngay lập tức** do trễ áp dụng oplog cục bộ lên trạng thái dữ liệu của secondary đó (và cần tới **Causally Consistent Sessions** hoặc đọc `linearizable` trên primary nếu đòi hỏi tính nhất quán đọc ngay).
   - **Khuyến nghị thay `[CẦN KIỂM CHỨNG]` ở dòng 149:** Dẫn URL trên cùng tóm tắt hai ý: `w: "majority"` xác nhận ghi bền vào oplog của đa số thành viên biểu quyết mang dữ liệu (chống rollback), nhưng không bảo đảm mọi secondary đều đã áp dụng để hiển thị ngay cho lượt đọc nhắm vào secondary.

2. **QE Limitations v8.0 — yêu cầu replica set hoặc sharded cluster (`CHUONG_6_BAN_THAO.md:113`):**
   - **URL chính thức:** `https://www.mongodb.com/docs/v8.0/core/queryable-encryption/reference/limitations/`
   - **Nội dung đối chiếu:** Trang *Queryable Encryption Limitations* của MongoDB 8.0 nêu rõ cả **replica sets** và **sharded clusters** đều được hỗ trợ đầy đủ (`fully supported`), trong khi **standalone deployments không được hỗ trợ (`not supported`)** và **secondary reads không được hỗ trợ**. Ngoài ra, trên sharded cluster, các collection metadata nội bộ (`enxcol_.<collectionName>.esc` và `enxcol_.<collectionName>.ecoc`) không được phép shard và shard key không được là trường mã hóa.
   - **Đánh giá dòng 113:** Bản thảo dẫn URL và nội dung chính xác.

3. **Compaction (`compactStructuredEncryptionData`) và vai trò của `ECOC` (`CHUONG_6_BAN_THAO.md:212`):**
   - **URL chính thức:** `https://www.mongodb.com/docs/v8.0/reference/command/compactStructuredEncryptionData/` (và phần tổng quan QE v8.0 tại `https://www.mongodb.com/docs/v8.0/core/queryable-encryption/`).
   - **Nội dung đối chiếu:**
     - MongoDB tự động tạo các collection metadata tiền tố `enxcol_.<collectionName>.`: **`esc` (Encrypted State Collection)** lưu trạng thái chuyển đổi/metadata mật mã và **`ecoc` (Encrypted Count and Object Collection)** lưu dữ liệu cấu trúc và bộ đếm phục vụ truy vấn bằng/khoảng trên ciphertext. Qua các thao tác `insert`/`update`/`delete`, các bản ghi dư thừa tích tụ trong `esc` và `ecoc` làm phình dung lượng lưu trữ.
     - Lệnh **`compactStructuredEncryptionData`** (giới thiệu từ MongoDB 8.0, khả dụng trên **MongoDB Community, Enterprise và Atlas**, trừ Atlas Free/Flex; hàm bao trong `mongosh` là `db.collection.compactStructuredEncryptionData()`) dùng để nén và xóa các document dư thừa trong collection metadata bằng `compactionTokens`, yêu cầu quyền như `readWriteAnyDatabase` hoặc `dbOwner`.
   - **Đánh giá dòng 212:** Bản thảo nêu đúng tên lệnh `compactStructuredEncryptionData` và hiện tượng `ECOC` tăng theo số lần ghi; nên chèn trích dẫn URL lệnh trên ngay tại dòng `212`.

---

## 4. Câu nói quá, tự hạ đóng góp và kiểm định `6.4.2` / `Bảng 6.7` (Việc 4)

### 4.1. Bảng câu nói quá hoặc tự hạ đóng góp trong Chương 6

| Mã | Mục | Câu hiện tại | Vấn đề | Đề xuất sửa |
|---|---|---|---|---|
| **C6-OV01** | `6.4.2` (dòng 206) | *"Trong ba thí nghiệm của nghiên cứu, QE là phương án duy nhất vừa hỗ trợ truy vấn bằng lẫn truy vấn khoảng trên server, vừa không để lộ phân phối tần suất trước kẻ có bản sao dữ liệu."* | **Cần đọc thận trọng ở vế phạm vi:** câu có thêm tiền tố *"Trong ba thí nghiệm của nghiên cứu"* nên không bị lỗi tuyên bố tuyệt đối toàn ngành, **nhưng** dễ bị hiểu nhầm rằng `QE` hoàn toàn không rò rỉ thông tin nào hoặc không thể xây dựng chỉ mục khoảng khác ngoài DB (trong khi ngay dưới `dòng 218` mới nêu rò rỉ access pattern / result volume; hơn nữa QE dùng cùng tham số cố định `contentionFactor=8`, và trên thực tế Community vẫn cần `bypassQueryAnalysis` + explicit encrypt). | *"Trong phạm vi các phương án có thể triển khai trên máy chủ MongoDB của nghiên cứu (Bảng 6.1 và 6.6), QE là phương án duy nhất vừa thực thi truy vấn bằng và truy vấn khoảng ngay trên server, vừa chống được tấn công khôi phục phân phối tần suất từ bản sao tĩnh (`0,00%` với phụ trợ chính xác) — đổi lại vẫn để lộ mẫu truy cập và khối lượng kết quả khi quan sát liên tục."* |
| **C6-OV02** | `6.4.3`, `Bảng 6.7` hàng `citizenId` (dòng 229) | `Chế độ đề xuất: CSFLE deterministic hoặc blind index (H)` · `Căn cứ trong lab: D, H: IXSCAN, ×1,16 và ×1,33 so với P` · `Đánh đổi: Lộ quan hệ bằng nhau. H cần quản lý thêm một khóa HMAC và một trường tag.` | **Thiếu 3 yếu tố quan trọng trên thực tế:** (1) Mục `6.1` chỉ đo **tra cứu đọc (read)** trên `10.000` document tĩnh, chưa đo **overhead ghi (`insert`/`update`)** và kích thước ghi thêm của `D` (`totalIndexSize = 991.232 B` so với `139.264 B` của P, gấp ~7,1 lần!) và `H` (`602 B/doc`, gấp ~4,2 lần index P); (2) Không nêu **rủi ro lộ khóa HMAC** ở phương án `H`: nếu kẻ tấn công vừa có bản sao DB vừa chiếm được khóa HMAC (hoặc máy ứng dụng), kẻ đó có thể tính ngoại tuyến HMAC cho các giá trị ứng viên (`citizenId` có cấu trúc định dạng như CCCD 12 số hoặc tiền tố cố định) để dò ngược giá trị; (3) Nếu lộ hoặc cần xoay khóa HMAC, phải **tính lại toàn bộ `citizenIdTag` và xây lại index** trên toàn collection (khác `K1` xoay CMK không chạm vào document). | Giữ đề xuất `D` hoặc `H`, nhưng sửa cột `Đánh đổi` của `Bảng 6.7` (`dòng 229`): *"Lộ quan hệ bằng nhau (và suy ra tồn tại/trùng lặp). Chưa đo chi phí ghi `D/H` trong E4 (chỉ số index của `D` gấp 7,1 lần `P`). Riêng `H` đòi hỏi quản lý vòng đời một khóa HMAC và trường `tag` riêng: nếu lộ khóa HMAC cùng bản sao DB, kẻ tấn công dò từ điển ngoại tuyến các định danh có cấu trúc; khi xoay khóa HMAC phải tính lại toàn bộ trường `tag`."* |
| **C6-OV03** | `6.1.3` (dòng 69) | *"Con số 0,00% của D với phụ trợ độc lập cần đọc thận trọng..."* nhưng chưa nhắc đến **`citizenId`** ở dòng `229` có thể bị đoán/từ điển nếu phân phối không còn bảo vệ? (Không sai về số, nhưng chú ý `dòng 75` viết *"chỉ lộ quan hệ bằng nhau"* — bỏ qua rò rỉ tồn tại/không gian định danh có quy luật.) | **Nhẹ — thiếu sắc thái mật mã học:** với `citizenId` duy nhất (`10.000` giá trị), deterministic (`D`) hoặc blind index khi lộ khóa HMAC ngoài *"lộ quan hệ bằng nhau"* còn cho phép kẻ nắm danh sách CCCD/mã nhân viên ứng viên kiểm tra tư cách thành viên (*known-plaintext / membership probing*) nếu không có salt/HMAC bí mật. | Bổ sung vào cuối dòng `75`: *"Với `D`, một giá trị `citizenId` lặp lại ở trường hợp nhập trùng hay truy vấn lặp sẽ tạo cùng ciphertext; nếu kẻ tấn công có quyền chèn hoặc biết khóa bí mật thì có thể dò khớp."* |
| **C6-OV04** | `6.5` Tiểu kết (dòng 243) | *"Queryable Encryption. Hỗ trợ truy vấn bằng và khoảng mà không lộ phân phối tần suất trước kẻ có bản sao dữ liệu..."* | **Hơi tóm tắt thiếu phần cảnh báo rò rỉ động:** so với mục `6.4.2` (`dòng 218`), tiểu kết `6.5` lại lược mất câu *"vẫn lộ mẫu truy cập và khối lượng kết quả khi quan sát liên tục [47], [48]"*, làm đoạn tiểu kết nghe mạnh hơn nội dung phân tích trong `6.4.2`. | Thêm một mệnh đề vào dòng `243`: *"...trước kẻ có bản sao dữ liệu tĩnh (dù theo tài liệu [47], [48] vẫn không che được mẫu truy cập và khối lượng kết quả nếu bị quan sát liên tục), đổi lại..."* |
| **C6-UN01** | `6.3.2` (`RS05`, dòng 149) | *"[CẦN KIỂM CHỨNG: chưa mở trang Write Concern v8.0 để dẫn nguồn]"* | **Thiếu trích dẫn làm yếu giá trị kiểm chứng `RS05`:** nay đã có URL chính thức `https://www.mongodb.com/docs/v8.0/reference/write-concern/` xác nhận đúng cơ chế durable oplog trên đa số vs trễ hiển thị đọc ở secondary. | Thay thẻ giữ chỗ bằng trích dẫn `Write Concern v8.0`. |
| **C6-UN02** | `6.4.1` & `6.4.2` (`dòng 175–180, 189–197`) | Bảng 6.6 trình bày `Dữ liệu (MB) = 48,79 (gồm ESC 7,67 và ECOC 17,16)` và `163.150` document metadata, nhưng mục `6.5` không nhấn thêm rằng **chi phí phình này xảy ra với cấu hình `BypassQueryAnalysis` trên Community 8.0.13 vẫn hoàn toàn chạy được truy vấn bằng và khoảng QE bằng explicit encryption**. | **Tự hạ nhẹ đóng góp triển khai Community:** nhiều độc giả nhầm QE bắt buộc Enterprise hoàn toàn (vì Enterprise mới có auto-encryption); thực tế lab đã chứng minh **explicit QE** (cả equality và range, cùng compaction `compactStructuredEncryptionData`) hoạt động được trên MongoDB Community 8.0.13 replica set! | Thêm 1 câu ngắn ở `6.4.1` (`dòng 175`) hoặc `6.5` (`dòng 243`): *"Thí nghiệm cũng xác nhận explicit QE vẫn thực thi được truy vấn bằng và khoảng trên phiên bản Community 8.0.13 khi dựng replica set và trả chi phí mã hóa tường minh phía client."* |

---

## 5. Nhận xét mạch lập luận và trình bày (Việc 5)

### 5.1. Chương 6 có trả lời `RQ3` và nối đúng với `A3` / `C5` ở Chương 5 không?
- **Có nối mạch hợp lý và không bị rời thành phụ lục**, nhờ ba điểm neo trực tiếp từ Chương 4–5 sang Chương 6:
  1. Mở đầu `6.1` (`dòng 17`) nối thẳng từ cấu hình `C4`/`C5`: vì dùng CSFLE randomized để đóng `A3`, `A5`, `A6` nên hệ thống mất khả năng tra cứu `citizenId` trên server — bài toán `P/D/R/H` ở `6.1` chính là lời giải đánh đổi cho cái giá truy vấn của `C4`/`C5`.
  2. Mục `6.1.2` (`dòng 45`) giải thích chính xác mức phình kích thước `295 → 539 byte (+82,7%)` vốn được giả thuyết làm chậm `W7` ở `4.3.3` và `5.3.3`.
  3. Mục `6.2` (`K2–K3`, `dòng 107`) nối thẳng vào bài toán quản trị khóa và `keyId` của `WPM3b` ở `5.4.3`; còn `6.3–6.4` mở rộng mô hình từ `mongod` standalone ở Chương 4–5 sang replica set có chứng thực nội bộ (`keyFile` + `requireTLS`) và `Queryable Encryption`.
- **Điểm cần bồi thêm để mạch nối chặt hơn:** Đầu Chương 6 (`dòng 3`) chỉ mới nhắc ngắn *"trên một mongod standalone"* mà chưa nhắc lại 1 câu về **"chiếc cầu" từ Chương 5**: cấu hình `C5` dừng ở `CSFLE randomized + 1 DEK chung + standalone` nên còn ba câu hỏi kiến trúc mở cần giải quyết trong Chương 6: (1) tìm kiếm được trên trường đã mã hóa không, (2) xoay/xóa khóa ở quy mô nhiều khóa và nhiều tiến trình ra sao, và (3) triển khai cụm nhiều node (`replica set` + `QE`) tốn chi phí nào. Chèn 2 câu định khung này ở `dòng 3` sẽ khóa chặt Chương 6 với Chương 5.

### 5.2. Chỗ lặp giữa `6.1–6.4` và tiểu kết `6.5`
- Mục `6.5` (`CHUONG_6_BAN_THAO.md:238–244`) hiện tóm tắt theo 5 gạch đầu dòng khá gọn (~7 dòng), **không lặp dài dòng**, nhưng:
  - Lặp lại gần nguyên văn các con số đã viết ở các mục ngay trước (`×153,97`, `×1,16`, `×1,33`, `100,00%`, `82,7%`, `17,47 lần`, `7/7`, `7,4 lần`). Nên rút bớt số chi tiết ở `6.5` để tập trung vào **bản chất đánh đổi của `RQ3`** (để số liệu chi tiết nằm trong `6.1–6.4` và `Bảng 6.7`).
  - Ý về `w:majority` *"phục vụ tính toàn vẹn và độ sẵn sàng"* (`dòng 162`) và `w:majority` tăng `7,4 lần` (`dòng 242`) hợp lý, không trùng thừa.

### 5.3. Kích thước các bảng `6.1`, `6.2`, `6.6`, `6.7` trên trang A4 dọc
1. **`Bảng 6.1` (`dòng 30–35`) — 9 cột:** **Quá rộng cho trang A4 dọc.** Có thể xử lý gọn còn **6 cột** mà không mất thông tin chính: (a) gộp `Độ trễ TB (ms)` và `CI95 (ms)` thành 1 cột `"Độ trễ TB ± CI95 (ms)"` (ví dụ `1,056 ± 0,132`), giữ `P95 (ms)` và `So với P`; (b) gộp `Kế hoạch thực thi` và `Docs examined` thành 1 cột `"Truy xuất (Plan / Docs)"` (`IXSCAN / 1` vs `COLLSCAN / ≈ N/2`); (c) giữ `avgObjSize (B)` + `Dữ liệu so với P` thành 1 cột hoặc để tách 2 cột nếu còn đủ chỗ. Khi đó từ 9 cột còn **6–7 cột**, vừa khít trang A4 dọc.
2. **`Bảng 6.2` (`dòng 58–61`) — 7 cột, chỉ 2 hàng dữ liệu (`D` và `R`):** **Rất vừa vặn chiều ngang nếu viết tiêu đề cột ngắn gọn trên 2 dòng**, nhưng hiện tại các nhãn cột (`Khôi phục – phụ trợ chính xác`, `Đoán mù (phụ trợ chính xác)`...) quá dài. Rút ngắn tiêu đề dạng phân nhóm (`Phụ trợ chính xác: Khôi phục / Đoán mù` và `Phụ trợ độc lập: Khôi phục / Đoán mù`, hoặc viết gọn nhãn cột) là vừa đẹp A4 dọc.
3. **`Bảng 6.6` (`dòng 186–198`) — 4 cột × 11 hàng:** Chiều rộng **rất gọn** (4 cột), chiều dài vừa dưới nửa trang A4; có thể bỏ 1 hàng trùng thông tin (`Thời gian nạp (ms)` — xem Việc 6 câu 2) để bảng thoáng hơn.
4. **`Bảng 6.7` (`dòng 226–232`) — 5 cột nhiều chữ:** Dài và rộng hơn `Bảng 6.6` một chút nhưng hoàn toàn **nằm gọn trong 1 trang A4 dọc** nếu viết súc tích cột `Căn cứ trong lab` và `Đánh đổi`.

### 5.4. Tính thống nhất thuật ngữ và đánh số với Chương 4–5
- **Đánh số (liên tục):** `Bảng 6.1 → 6.7` (7 bảng, liên tục); `Hình 6.1 → 6.5` (5 hình, liên tục); Ví dụ: không có. Khớp 100% logic đánh số của Chương 4–5.
- **5 điểm không thống nhất nhỏ cần rà chung trước khi dán Word:**
  1. **`P95` vs `p95`:** Chương 4 và `Bảng 6.1` viết **`P95`** hoa; mục `6.3.3`, `Bảng 6.5` và `Bảng 6.6` viết **`p95`** thường (cạnh `p50` thường). Nên thống nhất theo một chuẩn (khuyên dùng `p50`, `p95`, `p99` hoặc `P50`, `P95`, `P99` xuyên suốt Chương 4–6).
  2. **Dấu thập phân tiếng Việt trong trích xuất nguyên văn:** `Bảng 6.4` dòng `131` viết `45.6 ms` (dấu chấm từ log tiếng Anh) ngay bên trên văn bản dùng `110,3 ms`, `121,4 ms`, `45,6 ms` (dấu phẩy). Nếu giữ trích nguyên văn log ở cột `Kết quả thực tế` của `Bảng 6.4` thì nên chú thích thêm *"trích nguyên văn từ JSON"* như `Ghi chú Bảng 6.4` đã ghi (`dòng 135`), giống cách đề xuất cho `Bảng 4.1` và `Bảng 5.3`.
  3. **Dấu ngoặc mã bằng chứng và tài liệu tham khảo:** Giống Chương 4–5, Chương 6 đang dùng lẫn ngoặc vuông cho `[E4]`, `[E5]`, `[E6]` và trích dẫn học thuật `[7]`, `[22]`, `[29]`, `[47]`, `[48]`, cộng 1 link Markdown trần `[QE limitations v8.0](...)` ở dòng `113`. Cần chuyển `[E4]–[E6]` sang `(E4)–(E6)` và chuyển mọi URL sang danh mục Tài liệu tham khảo.
  4. **Đơn vị `doc/s` vs `ops/s`, `MB`:** Mục `6.4.2` định nghĩa `MB = 10⁶ byte` (`dòng 200`) là rất rõ ràng (tránh nhầm với MiB ở `docker stats`); chỉ cần giữ nhất quán đơn vị khi vẽ `Hình 6.5`.
  5. **Thống nhất kiểu chữ cho tên role/collection/trường:** Cần bọc monospace thống nhất cho `hr_staff`, `hr_manager`, `qe_application`, `root`, `citizenId`, `salary`, `bankAccount` khi dán sang Word.

---

## 6. Trả lời 4 câu hỏi ở cuối `CHUONG_6_BAN_THAO.md` (Việc 6)

1. **Câu 1 (Có giữ suy luận *"xác suất không ghép đúng mức nào khoảng 37% ($\approx 1/e$)"* ở dòng 72 không? Kiểm tra toán học):**
   - **Kiểm tra toán học:** Với phân phối đều giả định khiến phép xếp hạng giữa 20 lớp ciphertext và 20 mức lương mẫu độc lập hành xử gần như một **hoán vị ngẫu nhiên đều** trên $n = 20$ phần tử:
     - Gọi $X$ là số điểm bất động (số mức lương ghép trúng đúng nhãn thật). Theo tính tuyến tính của kỳ vọng, $\mathbb{E}[X] = \sum_{i=1}^{20} \frac{1}{20} = 1$, tức kỳ vọng tỷ lệ bản ghi khôi phục là $1/20 = 5\%$.
     - Xác suất **không ghép trúng mức nào** ($X = 0$, bài toán *derangement* $D_{20}/20!$) là:
       $$P(X = 0) = \sum_{k=0}^{20} \frac{(-1)^k}{k!} \approx e^{-1} \approx 0{,}367879 \approx 36{,}8\% \approx 37\%$$
       Sai số xấp xỉ $|D_{20}/20! - e^{-1}| < \frac{1}{21!} \approx 2 \times 10^{-20}$, **hoàn toàn chính xác về mặt toán học**.
   - **Ý kiến:** **Nên giữ** câu suy luận này kèm nhãn *"theo suy luận, không đo"* đã có ở dòng 72 — nhưng **bổ sung 2 chữ điều kiện nhỏ**: *"nếu bỏ qua trường hợp đồng hạng tần suất khiến thứ tự phá đồng hạng phụ thuộc cách duyệt"*.
   - **Lý do:** Đây là luận điểm cực mạnh để giải tỏa câu hỏi hiển nhiên của hội đồng (*"tại sao D dùng với phụ trợ độc lập lại ra 0,00% — an toàn ngang R à?"*): nó chứng minh `0,00%` không phải vì `D` che được phân phối, mà chỉ là một lần gieo rơi vào biến cố xác suất xảy ra tới ~37%.

2. **Câu 2 (`Bảng 6.6` có nên bỏ hàng `Thời gian nạp (ms)` không?):**
   - **Ý kiến:** **Nên bỏ hàng `Thời gian nạp (ms)`** khỏi `Bảng 6.6` (vẫn có thể giữ số `90.172,7 ms so với 428,9 ms` ngay trong đoạn văn giải thích tỷ lệ `~210 lần` ở dòng `209`).
   - **Lý do:** Hàng đầu tiên của `Bảng 6.6` đã báo `Nạp 10.000 document (doc/s)` (`23.314,5` vs `7.599,8` vs `110,9`), mà `thời gian nạp = 10.000 / tốc độ nạp` nên hai hàng hoàn toàn dư thừa (tương quan 1:1). Bỏ đi giúp `Bảng 6.6` ngắn gọn hơn một dòng mà vẫn giữ đủ số liệu tỷ lệ ~210 lần trong phần diễn giải bên dưới.

3. **Câu 3 (Hàng `p95` insert của `P = 37,87 ms` nên giữ trong bảng chính hay chuyển phụ lục?):**
   - **Ý kiến:** **Nên GIỮ hàng `Insert một document, w:majority, p95 (ms)` ngay trong `Bảng 6.6`** (cùng với hàng `p50`), miễn là giữ nguyên câu cảnh báo thứ tự đo `P → D → QE` ngay ở `Ghi chú Bảng 6.6` (`dòng 200`) và giải thích ngắn thêm ở dòng `211`.
   - **Lý do:** Việc giữ `P = 37,87 ms` thể hiện sự trung thực hoàn toàn với dữ liệu gốc (`replica-qe.json:39`) và minh họa trực quan hiện tượng nhiễu ngay sau pha nạp hàng loạt (gần `fsync`/checkpoint/cache warmup) khi thứ tự đo chưa được ngẫu nhiên hóa (nối liền với bài học phương pháp luận ở Chương 4–5). Nếu giấu riêng hàng `p95` sang phụ lục trong khi `Bảng 6.6` vẫn giữ hàng `p95` cho truy vấn khoảng, người đọc khó tính có thể nghi nhóm né các số `P > QE`.

4. **Câu 4 (`Bảng 6.7` nên giữ dạng bảng hay viết thành đoạn văn?):**
   - **Ý kiến:** **Chắc chắn NÊN GIỮ dạng bảng** (`Bảng 6.7`), sau khi bổ sung các lưu ý đánh đổi đầy đủ hơn ở hàng `citizenId` (chi phí chỉ mục, xoay/lộ khóa HMAC).
   - **Lý do:** `Bảng 6.7` tổng hợp trực tiếp đầu ra thực hành của toàn bộ `RQ3` (liên kết `6.1` và `6.4` theo đúng 5 trường hợp thực tế của `SecureHR` và là cầu nối trực tiếp sang phần Kết luận ở `dòng 245`). Dạng bảng dễ tra cứu hơn hẳn đoạn văn dài và rất có giá trị khi trình bày slide bảo vệ.

---

## 7. Kiểm nhanh bản 2 của Chương 4–5 đối với các góp ý ở `DOI_CHIEU_ANTIGRAVITY_V5.md` (Việc 7)

| Mã ở `DOI_CHIEU_ANTIGRAVITY_V5.md` | Nội dung góp ý ở Đợt 5 | Trạng thái ở Chương 4–5 bản 2 | Vị trí & nhận xét chi tiết |
|---|---|---|---|
| **V7-01** *(gợi ý phụ)* | Cân nhắc Việt hóa cột `Kỳ vọng`/`Kết quả` của `Bảng 4.1` (hoặc ghi chú trích nguyên văn) | **Chưa** *(chủ động để sang bước dàn Word)* | `CHUONG_4_BAN_THAO.md:18–35, 356`: đã ghi nhận rõ ở phần *"Còn để lại cho bước dàn Word"*, không sai số liệu. |
| **V7-06** | Hàng `A2` `Bảng 5.4` bổ sung vế `drop attack_canary` | **Đã sửa đúng** | `CHUONG_5_BAN_THAO.md:135`: *"Đọc `salaries` và drop `attack_canary` đều bị từ chối (not authorized)"*, khớp `attack-matrix-c5-sau-sua/attack-matrix.json:126`. |
| **V7-10** | Sửa dấu chấm `5.3 → 5,3` ở `CVSS` và chú thích nguồn CNA | **Đã sửa đúng** | `CHUONG_5_BAN_THAO.md:387, 483`: đã đổi thành `5,3` và ghi chú minh bạch về 2 số `8,7` / `1.1.0`. |
| **OV-01** | Sửa câu `5.2.3` (dòng 158) về quyền ghi của `hr_staff` | **Đã sửa đúng** | `CHUONG_5_BAN_THAO.md:158`: giới hạn rõ *"cho ba trường nhạy cảm. Với ba trường này, quyền ghi... không phục vụ luồng nghiệp vụ nào trong lab"*, khớp hoàn toàn `5.1.3`. |
| **OV-02** | Đặt `TLS` và `RBAC` ngang hàng khi kết luận `H2` ở `5.5` | **Đã sửa đúng** | `CHUONG_5_BAN_THAO.md:418–422`: tách 4 gạch đầu dòng rạch ròi (`CSFLE` ủng hộ; `TLS` và `RBAC` cùng mức mới là xu hướng cùng chiều chưa đủ khẳng định; `Auth` & `C5` không ủng hộ; phần tài nguyên không được RCBD đo). |
| **OV-03** | Sửa cụm `"giữ nguyên môi trường"` thành giữ nguyên thư viện | **Đã sửa đúng** | `CHUONG_5_BAN_THAO.md:389`: *"để mọi lượt thực nghiệm đã có cùng dùng `mongodb-client-encryption` 7.2.1 (libmongocrypt 1.20.1)"*, khớp Quyết định 4 và `5.3.1`. |
| **OV-04** | Thêm chú thích quy đổi `z = 1,96 → Student t (df=9)` ở `Bảng 4.6` | **Đã sửa đúng** | `CHUONG_4_BAN_THAO.md:137`: đã bổ sung ghi chú chi tiết ngay dưới `Bảng 4.6`, nêu cả ví dụ `±0,090` vs `±0,104` ở `W3, C3`. |
| **OV-05** | Nêu rõ `CI95` cấp lớp ở `5.3.1`/`5.3.3` bootstrap trên `8` ước lượng điểm và mọi workload RBAC đều chứa `0` | **Đã sửa đúng** | `CHUONG_5_BAN_THAO.md:208–209, 254, 275`: tách rành mạch hai tầng bootstrap và bổ sung cả chú thích `ln tỷ số = −1,403` của khối 17 giải thích cỡ hiệu ứng `0,30` ở `W1` (`Bảng 5.8`, dòng `265`). |
| **UN-01** | Bổ sung đối chiếu `H1`, `H2` (gồm vế tài nguyên) ở `4.5` Tiểu kết | **Đã sửa đúng** | `CHUONG_4_BAN_THAO.md:317, 324`: bổ sung đủ cả 2 vế `H1` và ghi rõ phần tài nguyên của `H2` chưa kết luận được do `350/800` lượt thiếu mẫu `Docker stats`. |
| **UN-02** | Tách `WPM1` khỏi `WPM2–WPM5` ở `Tổng hợp 5.4.3` | **Đã sửa đúng** | `CHUONG_5_BAN_THAO.md:408`: ghi rõ `12/12` ở `WPM2–WPM5` và `2/2` ở `WPM1` (client `decrypt` báo lỗi khi đọc lại `WPM1`). |
| **UN-03** | Thêm cột trạng thái `Holm` và chú thích ghép cặp ở `Bảng 5.9` | **Đã sửa đúng** | `CHUONG_5_BAN_THAO.md:293–303`: thêm cột `"Workload có ý nghĩa"` (`0/16 (Holm)` ở dòng đầu, `0/8 (Holm)` ở dòng RCBD), và thêm ghi chú ghép cặp vs không ghép cặp. |

*(Ghi chú bổ sung về bản 2 Chương 4–5: ngoài các mục trên, nhóm đã tách `Throughput change` sang `Bảng 4.9` riêng, sửa `4,03%` ở `Bảng 4.7` vs `4,04%` ở `Bảng 4.8` kèm giải thích ở dòng `179`, rút gọn `Bảng 5.10` còn 8 cột có tên tấn công, chuyển 6 dòng ít trọng tâm của `Bảng 5.13` sang `Bảng PL.1`, sửa hàng `C2` ở `Bảng 5.11`, và bổ sung trích dẫn `Views v8.0` ở `Bảng 5.2`.)*

---

## 8. Ba câu hỏi bảo vệ dễ gặp nhất về Chương 6 (Việc 8)

*(Không trùng các câu đã nêu ở Đợt 4 và Đợt 5.)*

1. **Câu 1 (về `Bảng 6.2` — `D = 0,00%` vs `R = 0,02%` với phụ trợ độc lập):** *"Trong Bảng 6.2, với tập phụ trợ độc lập, phương án mã hóa tất định `D` chỉ khôi phục `0,00%` trong khi `R` (randomized) lại khôi phục được `0,02% (2 bản ghi)`. Phải chăng với dữ liệu ngoài thực tế thì `D` an toàn ngang hoặc hơn `R`?"*
   - **Nguồn trong lab:** `MongoDB/benchmark/scripts/run-encrypted-query.mjs:69–90, 109–112`, `MongoDB/scripts/lib/dataset.mjs:24, 33`, `MongoDB/benchmark/extension/encrypted-query/encrypted-query.json:139–162`, `CHUONG_6_BAN_THAO.md:69–74`.
   - **Gợi ý trả lời:** Bác bỏ ngay cách hiểu đó bằng ba ý từ code: (i) Trong thí nghiệm, lương được sinh **phân bố đều** trên `20` mức (`15`–`34` triệu, `dataset.mjs:24, 33`), khiến sai lệch ngẫu nhiên nhỏ trong tần suất mẫu độc lập (`SEED + 1`) làm đảo lộn hoàn toàn thứ hạng 20 bậc; một hoán vị ngẫu nhiên của 20 bậc có ~`37%` (`≈ 1/e`) xác suất không trùng bậc nào, nên `0,00%` của `D` chỉ là kết quả may mắn của 1 seed trên phân bố đều chứ **không** giữ nguyên với phân bố lương thực tế lệch phải/chuẩn; (ii) với `R`, `10.000` ciphertext khác nhau hoàn toàn (`distinctStoredValues = 10.000`), và con số `0,02%` chỉ do script `frequencyAttack` gán nhãn 20 phần tử đầu tiên (tần suất 1) một cách ngẫu nhiên nên trùng ngẫu nhiên `2/10.000` bản ghi — **kém xa mức đoán mù `5,59%`**, chứng tỏ kẻ tấn công không học thêm được gì về `salary` từ `R`.

2. **Câu 2 (về chi phí `Queryable Encryption` và điều kiện triển khai thực tế):** *"Trong Bảng 6.6, QE làm chậm tốc độ nạp tới `210` lần (`110,9` vs `23.314,5 doc/s`) và phình dung lượng logic + index gấp `17,47` lần, lại còn chạy với `bypassQueryAnalysis` bằng tài khoản `root`. Vậy QE trong lab có phản ánh đúng hệ thống production trên MongoDB Community không?"*
   - **Nguồn trong lab:** `MongoDB/benchmark/scripts/run-replica-qe.mjs:179–240, 316–329`, `MongoDB/benchmark/extension/replica-qe/replica-qe.json:17–32, 112–146`, `MongoDB/docker/rs/mongod.conf`, `CHUONG_6_BAN_THAO.md:175, 208–218`.
   - **Gợi ý trả lời:** Tách rạch ròi ba điểm: (i) Trên bản **Community 8.0.13**, tự động mã hóa phía client không được hỗ trợ, nên việc dùng **`explicit encryption` + `bypassQueryAnalysis: true`** đúng là cách hợp lệ để dùng QE trên Community (trong khi server vẫn thực hiện lưu trữ metadata `ESC`/`ECOC` và tìm kiếm trên cây `Range`/equality y hệt bản Enterprise); (ii) tuy nhiên, cần thừa nhận thẳng 3 giới hạn thực nghiệm là cụm `3` node nằm trên cùng `1` host (chưa có độ trễ mạng LAN/WAN), chạy đo bằng tài khoản `root` thay vì role `qe_application`, và chưa đo nén metadata bằng lệnh `compactStructuredEncryptionData` khi collection cập nhật liên tục; (iii) con số `×210` nạp và `×17,47` dung lượng cho thấy không nên bật QE (đặc biệt truy vấn khoảng với `13` tag `__safeContent__`) cho mọi trường, mà chỉ áp dụng chọn lọc cho trường ít giá trị bắt buộc cần truy vấn khoảng/bằng ngay trên server như khuyến nghị ở `Bảng 6.7`.

3. **Câu 3 (về `K2`/`K3` crypto-shredding và vòng đời khóa `H` blind index):** *"Khi áp dụng crypto-shredding (`K2`) để tuân thủ quyền được xóa, nhóm thấy instance cũ vẫn giải mã được (`K3`). Vậy trong thực tế cần bao nhiêu lâu cache DEK mới hết hạn, và nếu dùng phương án `H` (`blind index`) thì khi xóa DEK hoặc xoay khóa HMAC có phát sinh rủi ro gì?"*
   - **Nguồn trong lab:** `MongoDB/benchmark/extension/key-management/key-management.json:28–48`, `MongoDB/benchmark/scripts/run-encrypted-query.mjs:100–101, 119`, `CHUONG_6_BAN_THAO.md:103–107, 229`.
   - **Gợi ý trả lời:** (i) Khẳng định thẳng trong báo cáo là lab **chưa đo TTL cụ thể của DEK cache** trong `libmongocrypt` (chỉ quan sát đối chiếu instance cũ vs instance mới ngay sau `deleteKey` ở `K3`); vì vậy trong quy trình xóa dữ liệu cá nhân (`K2`), ngoài việc xóa DEK ở cả bản chính và bản backup của `encryption.__keyVault`, ứng dụng phải thiết kế cơ chế làm mới/khởi động lại tiến trình giữ `ClientEncryption` (hoặc tái tạo `MongoClient`/`ClientEncryption` theo chu kỳ) để ép dọn cache; (ii) đối với phương án `H` (HMAC blind index), xóa DEK chỉ làm mất khả năng giải mã ciphertext `citizenId`, còn giá trị `citizenIdTag` vẫn nằm dạng hash trong DB — nếu khóa HMAC cũ bị lộ sau này, kẻ tấn công vẫn kiểm tra được liệu `citizenId` đó đã từng tồn tại trước khi xóa hay chưa, và khi xoay khóa HMAC buộc phải tính lại trường `tag` trên toàn collection.

---

## 9. Kết luận: Điểm nào còn chặn việc đưa Chương 6 vào Word?

**Kết luận: KHÔNG còn lỗi nghiêm trọng hay sai lệch số liệu nào chặn việc đưa Chương 6 vào Word** (toàn bộ số bảng `6.1`–`6.6` đều đã đối chiếu khớp 100% với tệp JSON và mã nguồn). Chỉ cần xử lý nhanh **5 điểm dọn dẹp nhẹ** ngay khi biên tập vào bản Word:

1. **Thay thẻ `[CẦN KIỂM CHỨNG]` ở mục `6.3.2` (`RS05`, dòng 149):** Dẫn URL chính thức `https://www.mongodb.com/docs/v8.0/reference/write-concern/` và chèn URL `https://www.mongodb.com/docs/v8.0/reference/command/compactStructuredEncryptionData/` tại dòng `212`.
2. **Sửa hai điểm nói quá/thiếu sắc thái ở `6.4.2`–`6.5` (`C6-OV01`, `C6-OV02`, `C6-OV04`):** Bổ sung rủi ro lộ/xoay khóa HMAC và ghi nhận chưa đo chi phí ghi cho `H`/`D` vào hàng `citizenId` của `Bảng 6.7`; bổ sung lại cảnh báo rò rỉ mẫu truy cập/khối lượng kết quả [47], [48] vào tiểu kết `6.5`.
3. **Bổ sung 2 chi tiết ngữ cảnh thiết kế ở `6.3.1` & `6.4.1`:** Ghi nhận `allowConnectionsWithoutCertificates: true` trong `docker/rs/mongod.conf:13` và lưu ý benchmark QE/write concern chạy bằng `root` (còn `qe_application` kiểm ở `RS07`); thêm 2 câu mở đầu Chương 6 nối rõ từ 3 câu hỏi mở sau `C5`.
4. **Thu gọn bảng cho trang A4 dọc:** Rút `Bảng 6.1` từ 9 cột xuống 6–7 cột (gộp `Độ trễ TB ± CI95`, `Plan / Docs`), viết gọn tiêu đề cột của `Bảng 6.2`, và cân nhắc bỏ hàng `Thời gian nạp (ms)` thừa trong `Bảng 6.6` (vẫn giữ con số `90.172,7 ms` trong lời).
5. **Đồng bộ ký hiệu với Chương 4–5 bản 2:** Thống nhất `p95`/`P95`, đổi `[E4]–[E6]` sang `(E4)–(E6)`, đối chiếu số thứ tự tài liệu tham khảo `[7], [22], [29], [47], [48]`, bọc monospace đồng nhất cho tên role/trường/collection, và chú thích `45.6 ms` trong `Bảng 6.4` là trích nguyên văn từ JSON.

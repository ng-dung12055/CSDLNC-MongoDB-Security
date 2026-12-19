# CHANGELOG bản v4: nhóm P0

Đầu vào: `Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.docx` (40574820CDCF28B2). Bản này không bị sửa.

Đầu ra:

| Tệp | Hash | Ghi chú |
|---|---|---|
| `Bao_cao_CSDLNC_MongoDB_Security_v4.docx` | 008753A9DA31F3C0 | Track Changes đang bật, tác giả "Claude" |
| `Bao_cao_CSDLNC_MongoDB_Security_v4.pdf` | B0AC88031061129F | 133 trang A4, xuất ở chế độ không hiện markup |

Số trang dưới đây là số in ở chân trang của bản v4. Các trang đầu (bìa, phiếu chấm, lời cam đoan, phân công) không đánh số.

Quy tắc track:
- Mọi thay đổi chữ đều nằm trong `w:ins`/`w:del`: 240 chỗ chèn, 19 chỗ xóa. Word gộp lại thành 56 revision.
- Thay đổi định dạng toàn văn (P0.1) không track.
- Trên bản trước khi Word cập nhật trường, validate.py `--author Claude` chạy PASSED.
- Trên bản cuối, chỗ khác biệt không track duy nhất là kết quả trường mục lục và danh mục (số trang, hai dòng Bảng 5.14, 5.15). Word sinh lại các kết quả này khi cập nhật trường.

## P0.1 Định dạng toàn văn (không track)

| Vị trí | Trước (v3) | Sau (v4) | Căn cứ |
|---|---|---|---|
| Cả 4 section | Letter 12240×15840; lề trái 3,5 cm ở thân bài, 3 cm ở bìa | A4 11906×16838; lề trên 2,5, dưới 2,5, trái 3, phải 2 cm ở mọi section | P0.1 |
| docDefaults (Normal kế thừa) | TNR 13 pt, line 360 (1,5) | TNR 14 pt, line 300 (1,25). Thân bài không có cỡ chữ gán tay nên không phải sửa từng đoạn | P0.1 |
| 67 bảng | Rộng 9120 twip (bảng bìa 9405); chữ 10,5 pt (một số bảng 10 pt); giãn dòng 1,15 | Rộng 9071 twip (vừa khổ A4), chia tỷ lệ theo cột; chữ 12 pt; giãn dòng 1,0 | P0.1 |
| Ngoại lệ cỡ chữ trong bảng | — | Phiếu chấm và Bảng phân công 13 pt; bảng thông tin trên bìa giữ cỡ chữ của bìa (14 pt); 8 khung mã (Ví dụ, Consolas) giữ 10 pt để dòng lệnh không bị ngắt | Khung mã là ví dụ mã, không phải bảng số liệu |
| Style Caption | Màu 0E2841 (xanh, themeColor text2) | Màu đen. Word bỏ khai báo màu trùng vì Caption kế thừa 000000 từ Normal; các run chú thích có `color auto` | P0.1 |
| 17 chú thích hình | Đặt trên hình | Đặt dưới hình: đoạn ảnh có keepNext, chú thích tắt keepNext. Chú thích bảng vẫn ở trên bảng | P0.1 |
| Bảng 5.14, 5.15 (mục 5.4.4, tr. 76–77) | Style Caption nhưng số "14", "15" là chữ thường, không có trường SEQ, nên **không** có trong Danh mục bảng | Thêm trường `SEQ Bảng \* ARABIC \s 1`; đã có trong Danh mục bảng (tr. vi) | P0.1 |
| 8 chú thích Ví dụ (3.1, 3.2, 5.1, 5.2, PL.1–PL.4) | Không có SEQ | Thêm `SEQ Ví_dụ` (chương: `\s 1`; phụ lục: PL.1 `\r 1`, các ví dụ sau nối tiếp). Chữ hiển thị không đổi | P0.1: "Tất cả dùng style Caption với field SEQ" |
| Mục lục, danh mục bảng, danh mục hình | 181 mục | 184 mục (thêm Bảng 5.14, 5.15, PL.5); Word cập nhật trường và số trang ở chế độ Final | P0.1 |
| Tab của TOC1–3, TableofFigures | 9120 | 9071 (lề phải mới) | Khổ A4 |

## P0.2 Bìa và phần đầu (track)

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| Bìa, bảng thông tin | "Giảng viên hướng dẫn" | "Giảng viên giảng dạy" | P0.2 |
| Bìa | "Sinh viên thực hiện" | "Học viên thực hiện" | P0.2 |
| Bìa | — | Thêm hàng đầu: "Học phần: Cơ sở dữ liệu nâng cao (CNTT004)". Bìa vẫn vừa một trang | P0.2; mã học phần lấy từ đề cương CNTT004 |
| Phiếu chấm, cột 2 | "Họ và tên sinh viên" | "Họ và tên học viên" | Thống nhất với bìa |
| Sau phiếu chấm (trang riêng) | — | Trang "LỜI CAM ĐOAN", nội dung [CẦN BỔ SUNG]; trong đó có mục "Khai báo sử dụng công cụ trí tuệ nhân tạo", nội dung [CẦN BỔ SUNG] | P0.2 |
| Trang tiếp theo | — | "BẢNG PHÂN CÔNG NHIỆM VỤ": STT, họ tên, mã số (lấy từ phiếu chấm), nhiệm vụ, mức độ hoàn thành; hai cột cuối để [CẦN BỔ SUNG] | P0.2 |
| Logo trên bìa | alt text "A blue and white logo … AI-generated content may be incorrect." | "Logo Trường Đại học Điện lực" (thuộc tính ẩn, không track được) | P0.2 |

## P0.3 Từ khóa `encrypt` của $jsonSchema (track, có lượt đo mới E20)

### Lượt E20 đã chạy

| Thông số | Giá trị |
|---|---|
| Thời điểm | 18/12/2026, 17:52 UTC |
| Máy | Ryzen 5 5500U |
| MongoDB | 8.0.13 Community (`buildInfo.modules` rỗng) |
| Thư viện mã hóa | libmongocrypt 1.20.1 |
| Docker | 29.6.2 |

Các bước:
1. Dựng C5 mới tinh và seed 10.000 hồ sơ.
2. Lần lượt áp ba validator bằng `collMod`, chỉ khác nhau ở ba trường nhạy cảm:
   - `bsonType: "binData"`, như C5;
   - `encrypt: {}`;
   - `encrypt` kèm `keyId`, `algorithm` và `bsonType`. Kiểu đọc từ byte 17 của ciphertext đã seed: string, int, string.
3. Với mỗi validator, chạy CTRL, WPM1, WPM2a, WPM2c (mới), WPM3a, WPM3c (mới), WPM3b và WPM4 bằng application_user và hr_manager, chỉ trên canary.
4. Sau mỗi biến thể: xóa canary và kiểm số document (10.000 → 10.000). Cuối lượt, trả validator về như lúc seed và kiểm lại (`validatorRestored: true`, không còn canary).

Tệp liên quan:
- Script: `MongoDB/benchmark/scripts/extra/run-e20.mjs` (4F6F4D9459F132BB)
- Kết quả: `MongoDB/benchmark/extension/e20/encrypt-validator-probes.json` (DF2A241298C6E0C3), kèm `.log` và `datasets/C5-10000.json`

Kết quả (giống nhau ở cả hai tài khoản):

| Phép thử | bsonType binData | encrypt: {} | encrypt kèm bsonType |
|---|---|---|---|
| CTRL (ciphertext thật) | Nhận | Nhận | Nhận |
| WPM1 (subtype 0) | Nhận | Từ chối 121 | Từ chối 121 |
| WPM2a (subtype 6, byte đầu 0xFF) | Nhận | Nhận | Từ chối 121 |
| WPM2c (subtype 6, phần đầu hợp lệ) | Nhận | Nhận | Nhận (giải mã: HMAC validation failure) |
| WPM3a (salary ← citizenId) | Nhận | Nhận | Từ chối 121 |
| WPM3c (citizenId ↔ bankAccount, cùng kiểu) | Nhận | Nhận | Nhận |
| WPM3b (chép salary A → B) | Nhận | Nhận | Nhận |
| WPM4 ($merge salary ← citizenId) | Nhận | Nhận | Từ chối 121 |

**Khác với tiền đề trong brief.** Brief viết rằng `encrypt` không chặn được WPM2a và WPM3–WPM4. Điều này chỉ đúng với `encrypt: {}`. Khi khai báo kèm `bsonType` (như ví dụ trong tài liệu MongoDB), server từ chối cả WPM2a, WPM3a và WPM4. Ba phép vẫn qua được là WPM2c, WPM3c và WPM3b. Văn bản được viết theo đúng dữ liệu này.

### Các chỗ sửa trong văn bản

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| 2.4.2, tr. 18 | "…biến quy ước "phải mã hóa" thành ràng buộc do server thực thi." | Thêm: với CSFLE, $jsonSchema còn có từ khóa `encrypt`, server từ chối ghi nếu trường không phải Binary subtype 6 [67]; C5 dùng `bsonType: "binData"`; mục 5.4.3 so hai cách (E20) | Tài liệu [67], E20 |
| 2.4.2, giới hạn 1, tr. 18 | "Validator chỉ kiểm kiểu. Nó không biết giá trị nhị phân có phải ciphertext hợp lệ hay không." | "Validator chỉ kiểm hình thức của giá trị. Bằng bsonType, validator chỉ kiểm kiểu; bằng encrypt, nó kiểm thêm subtype và phần đầu của ciphertext. Server không giữ khóa nên không kiểm được nội dung ciphertext…" | E20 (WPM2a bị từ chối, WPM2c được nhận) |
| 5.1.3, tr. 53 | "$jsonSchema chỉ kiểm kiểu binData" | "Validator của C5 chỉ kiểm kiểu binData" | Giới hạn thuộc về cách khai báo |
| 5.2.3, WP1, tr. 55 | "vì $jsonSchema chỉ kiểm kiểu binData" | "vì validator của C5 chỉ kiểm kiểu binData" | Như trên |
| Bảng 5.12, hàng WPM1, tr. 68 | "$jsonSchema chấp nhận;" | "$jsonSchema (bsonType: "binData") chấp nhận;" | Như trên |
| 5.4.3, ý WPM1, tr. 69 | "$jsonSchema không phân biệt subtype (WPM1). … MongoDB 8.0 không có toán tử $subtype; toán tử này chỉ có từ 8.3." | "bsonType: "binData" không phân biệt subtype (WPM1). … Đây là giới hạn của cách khai báo, không phải của MongoDB 8.0: từ khóa encrypt … buộc trường phải là Binary subtype 6 [67]. Toán tử biểu thức $subtype chỉ có từ 8.3, nhưng không cần cho việc này." | P0.3, [67] |
| 5.4.3, sau ý $merge, tr. 70 | — | Đoạn mới "Validator dùng từ khóa encrypt (E20)", 3 gạch đầu dòng kết quả và đoạn giới hạn (chưa tách byte 0 với byte 17; chưa thử keyId lạ) | E20 |
| Bảng 5.13, hàng $jsonSchema, tr. 73 | Mức bằng chứng: "(E15: WPM1, 2/2)". Giảm thiểu: "Mã hóa bắt buộc…; $subtype chỉ có từ 8.3." | Thêm "; E20: encrypt chặn WPM1, không chặn ciphertext giả có phần đầu hợp lệ và tráo cùng kiểu". Giảm thiểu mở đầu bằng "Khai báo trường bằng encrypt kèm bsonType thay cho bsonType: "binData" (E20)". Đổi thành "Toán tử biểu thức $subtype chỉ có từ 8.3." | P0.3 |
| Tổng hợp 5.4.3, tr. 75 | "…khi dùng $jsonSchema và một DEK chung. Nó dẫn tới ba khuyến nghị: quyền ghi tối thiểu, …" | Thêm câu về E20; "bốn khuyến nghị: khai báo các trường mã hóa bằng encrypt, quyền ghi tối thiểu, …" | E20 |
| Kết luận, RQ1, tr. 97 | "…không bảo đảm giá trị nằm đúng chỗ." | Thêm câu: encrypt kèm bsonType chặn thêm bản ghi không phải ciphertext và ciphertext sai kiểu, không chặn ciphertext giả có phần đầu hợp lệ hay tráo cùng kiểu (E20) | E20 |
| Khuyến nghị, ý 5, tr. 99 | — | Thêm: "Ở server, khai báo các trường mã hóa bằng từ khóa encrypt kèm bsonType…" | E20 |
| TLTK, tr. 108 | — | [67] MongoDB Inc., "CSFLE Server-Side Schema Enforcement," MongoDB Database Manual v8.0, https://www.mongodb.com/docs/v8.0/core/csfle/reference/server-side-schema/ (truy cập 19/12/2026) | Đã mở trang và đối chiếu câu "The server rejects any write operations … not Binary (BinData) subtype 6" |
| Phụ lục D, tr. 117 | — | Câu dẫn, Bảng PL.5 (8 phép × 3 validator) và ghi chú nguồn | E20. Đặt ở phụ lục để không phải đánh lại số Bảng 5.13–5.15 trước P1/P2 |

## P0.4 CI của RBAC và Hình 5.2 (track)

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| Tiểu kết Chương 5, đối chiếu H2, tr. 79 | "Với TLS và RBAC, mới có xu hướng cùng chiều (CI95 cấp lớp không chứa 0)…" | "Với TLS, … (CI95 theo khối của trung vị cấp lớp là [1,34; 7,31]%, không chứa 0)… Với RBAC, CI95 theo khối là [−1,91; 2,84]% và chứa 0, 0/8 workload có ý nghĩa (mục 5.3.3), nên dữ liệu RCBD không ủng hộ vế này cho RBAC." | E18 `rcbd-block-bootstrap.json`: C3/C2 [1,337; 7,306], C2/C1 [−1,914; 2,842]; khớp 5.3.3 |
| Hình 5.2, tr. 65 | Ảnh cũ: tiêu đề và phụ đề "CI không chứa 0 ⇒ overhead nhất quán" nằm trong ảnh; nhãn tiếng Anh; thanh RCBD là bootstrap qua 8 workload | Ảnh mới (tracked: xóa ảnh cũ, chèn ảnh mới): không có tiêu đề trong ảnh, nhãn tiếng Việt, dấu phẩy thập phân, 300 dpi; thanh RCBD là CI95 bootstrap theo khối (E18) | P0.4; vẽ bằng `cong_cu/ve_hinh_5_2.py` từ `summary/statistical-tests.json` và E18 |
| Ghi chú Hình 5.2, tr. 65 | "Thanh CI của RCBD trong hình là bootstrap qua 8 workload của script gốc; CI bootstrap theo khối nằm ở Bảng 5.7." | "Thanh CI của RCBD là CI95 bootstrap theo khối (E18…), trùng với cột "CI95 theo khối" của Bảng 5.7. Thanh CI của benchmark gốc là bootstrap qua 16 tổ hợp… (E1-TK)." Thêm "Với RBAC, CI theo khối của RCBD chứa 0." | E18, E1-TK |

Kiểm lại: trong PDF v4, "không chứa 0" chỉ còn ở hai chỗ:
- câu chung về cách đọc CI trong Ghi chú Hình 5.2;
- câu về TLS ở Tiểu kết.

Không còn câu nào nói CI của RBAC không chứa 0.

## P0.5 Mã lượt chạy (track)

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| 3.4, tr. 28 | "từ E1 đến E17" | "từ E1 đến E20" | Brief ghi E19; có thêm E20 nên ghi E20 |
| B.2, tr. 112 | "chạy ở ba đợt: 22/08, 26/11 và 17/12/2026" | "chạy ở bốn đợt: 22/08, 26/11, 17/12 và 18/12/2026" | E18, E19, E20 thuộc ngày 18/12 |
| B.2, quy tắc 2 | "E9 đến E15 chạy sau." | "E9 đến E15, E19 và E20 chạy sau." | E19, E20 chạy trên C5 đã sửa quyền |
| Bảng PL.1, tr. 112–113 | Không có E10, E12, E14 (chỉ có ở PL.2 và ghi chú) và chưa có E20 | Thêm hàng E10 (17/12, 12:24), E12 (17/12, 13:23), E14 (17/12, 13:49) với "— (thay bằng E13 / E16)", và E20 (18/12, 17:52, Ryzen 5 5500U) | Mốc `generatedAt` trong `_archive/` và E20 |
| Bảng PL.2, tr. 114 | — | Hàng E20: `extension/e20/encrypt-validator-probes.json`, log, script | E20 |

Kiểm lại: mọi mã nhắc tới trong thân bài đều có trong cả PL.1 và PL.2. Danh sách: E1, E1-SEC, E1-SEC', E1-TK, E1-VAL, E2–E20.

## Kiểm tra cuối

| Mục | Kết quả |
|---|---|
| Khổ, lề | A4; lề 2,5/2,5/3/2 cm ở mọi section |
| Chữ thân bài | TNR 14 pt, giãn 1,25 |
| Bảng | 67/67 bảng rộng 9071 twip, không tràn lề |
| Mục lục và danh mục | 184/184 mục đúng trang. 3 dòng báo "MISS" của trình kiểm là tiêu đề trang dính vào mục đầu, như ở v3 |
| Số trong bảng đã sửa | Bảng PL.5 sinh trực tiếp từ JSON E20; script dừng nếu kết quả hai tài khoản khác nhau hoặc khác mẫu đã viết. Số trong P0.4 khớp E18. Mốc giờ PL.1 khớp `generatedAt` |
| Trích dẫn | 67 mục [1]–[67]; không có trích dẫn thiếu mục, không có mục không được trích |
| CI của RBAC | Không còn câu nói CI của RBAC "không chứa 0" |
| Kiểm tra kỹ thuật | validate.py: XSD PASSED; `Application` = Microsoft Office Word; zip không có mục thư mục |
| Tệp gốc | NangCap, DinhDang, v3.0, BanMoi_v3 giữ nguyên hash |

Điểm cần lưu ý: chữ 12 pt làm các bảng nhiều chữ dài thêm. Ví dụ Bảng 5.13 nay khoảng 3 trang và có từ bị ngắt trong ô hẹp ("application_us/er"). Chưa chỉnh độ rộng cột của các bảng này.

## Chỗ [CẦN BỔ SUNG] còn lại (tô vàng)

| # | Vị trí | Nội dung cần nhóm điền |
|---|---|---|
| 1 | Trang Lời cam đoan (sau phiếu chấm) | Nội dung lời cam đoan theo mẫu của Khoa, ngày, chữ ký |
| 2 | Cùng trang, mục "Khai báo sử dụng công cụ trí tuệ nhân tạo" | Khoa có yêu cầu khai báo hay không. Nếu có: công cụ, phần việc, phần đã tự kiểm chứng. Nếu không: xóa mục |
| 3–4 | Bảng phân công nhiệm vụ, cột "Nhiệm vụ được giao" | Nhiệm vụ của Nguyễn Hoàng Dũng và của Phạm Quang Huy |
| 5–6 | Bảng phân công nhiệm vụ, cột "Mức độ hoàn thành" | Hai ô, mỗi ô một người |

## Không kiểm chứng được

- **Tên giảng viên.** Bìa ghi "TS. Vũ Văn Định". Đề cương CNTT004 ghi giảng viên phụ trách là PGS.TS. Nguyễn Hà Nam. v4 giữ nguyên tên trên bìa; nhóm cần xác nhận ai là giảng viên giảng dạy lớp.
- **Nhãn "MSV" trong phiếu chấm.** v4 giữ nguyên vì không biết mã của học viên có được gọi là MSV hay không.
- **Quy định của Khoa** về lời cam đoan và khai báo AI.
- **Phạm vi của E20:**
  - chưa tách được WPM2a bị từ chối vì byte 0 (loại blob) hay vì byte 17 (kiểu gốc);
  - chưa thử ciphertext mang keyId không có trong key vault;
  - chỉ chạy trên một mongod standalone, hai tài khoản, libmongocrypt 1.20.1.
  
  Trang tài liệu [67] không nói gì về Community hay Enterprise. Việc server Community 8.0.13 thực thi `encrypt` là kết quả quan sát ở E20.
- **Máy chạy E10, E12.** Tệp kết quả không ghi; PL.1 ghi "Không ghi trong tệp".
- **CI của benchmark gốc trong Hình 5.2.** Đây vẫn là bootstrap qua 16 tổ hợp của script gốc, tức coi 16 tổ hợp là độc lập. Phần này thuộc P1.4.

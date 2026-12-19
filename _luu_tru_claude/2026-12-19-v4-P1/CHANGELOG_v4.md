# CHANGELOG bản v4

Đầu vào: `Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.docx` (40574820CDCF28B2). Bản này không bị sửa.

Đầu ra hiện tại (sau P1):

| Tệp | Hash | Ghi chú |
|---|---|---|
| `Bao_cao_CSDLNC_MongoDB_Security_v4.docx` | 66A28BA81976E122 | Track Changes đang bật, tác giả "Claude" |
| `Bao_cao_CSDLNC_MongoDB_Security_v4.pdf` | 92DFDA403FE682E9 | 136 trang A4, xuất ở chế độ không hiện markup |

Bản sau P0 được lưu ở `_luu_tru_claude/2026-12-19-v4-P0/`:
- docx 008753A9DA31F3C0;
- pdf B0AC88031061129F, 133 trang.

Số trang là số in ở chân trang. Các trang đầu (bìa, phiếu chấm, lời cam đoan, phân công) không đánh số.
- Phần P0 ghi theo bản P0.
- Phần P1 ghi theo bản hiện tại. Ở bản này, số trang in = số trang PDF − 15.

Quy tắc track, tính đến hết P1:
- Mọi thay đổi chữ nằm trong `w:ins`/`w:del`: 275 chỗ chèn, 28 chỗ xóa. Word gộp lại thành 80 revision.
- Hai thay đổi toàn văn không track:
  - định dạng ở P0.1;
  - ở P1: đánh số lại tài liệu tham khảo (P1.6) và cân lại độ rộng cột bảng.

# Nhóm P0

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

## Kiểm tra cuối của P0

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

Điểm cần lưu ý: chữ 12 pt làm các bảng nhiều chữ dài thêm. Ví dụ Bảng 5.13 nay khoảng 3 trang và có từ bị ngắt trong ô hẹp ("application_us/er"). Chưa chỉnh độ rộng cột của các bảng này ở P0; đã xử lý ở P1 (mục "Cân lại độ rộng cột bảng").


# Nhóm P1

Quy trình tạo bản P1:
1. Lấy bản P0 trước khi Word cập nhật trường.
2. Chạy `cong_cu/sua_v4_p1.py` (C3B64362E6363D63). Script đọc trực tiếp các tệp JSON nguồn và dừng nếu số không khớp giá trị đã viết.
3. Chạy `cong_cu/can_cot_bang_v4.py` (31B7FBC04E230FD9) để cân lại cột bảng.
4. Dùng Word thật (`cong_cu/cap_nhat_muc_luc_v4.ps1`) cập nhật mục lục, danh mục và xuất PDF.

Kiểm track: đã tạo một bản không đánh số lại tài liệu tham khảo, chỉ để kiểm. So với bản P0, validate.py `--author Claude` chạy PASSED trên bản đó. Vậy mọi thay đổi chữ của P1 đều được track, trừ việc đánh số lại ở P1.6.

## P1.1 Toàn vẹn, tương tranh và view ở Chương 2 (track)

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| Chương 2, mục mới 2.5, tr. 19–20 | Không có. Sau "Lab dùng CMK cục bộ…" là mục "Tổng hợp" | Mục 2.5 "Đối chiếu với lý thuyết toàn vẹn, tương tranh và bảo mật bằng view". Mục "Tổng hợp" thành 2.6, "Tiểu kết" thành 2.7. Nội dung ở dòng dưới | P1.1 |
| 2.5, đoạn mở | — | Ba nhóm khái niệm kinh điển dùng để đọc các lựa chọn của MongoDB, trích giáo trình [59] | Đề cương CNTT004, Ch3; giáo trình [1] của đề cương |
| 2.5, "Toàn vẹn thực thể và toàn vẹn tham chiếu" | — | Hai ràng buộc [59]. MongoDB có `_id` và unique index `ux_employeeCode`, không có khóa ngoại. `employees.departmentId` (DEP001–DEP020) trỏ tới `departments._id` nhưng server không kiểm. Validator C5 chỉ kiểm mẫu `^DEP[0-9]{3}$` [54], tức một ràng buộc miền, nên DEP999 vẫn được nhận; ghi rõ đây là suy ra, chưa chạy thử. Ba cách bù: transaction [34], `$lookup`, nhúng | `MongoDB/scripts/seed/seed.mjs` (departments, validator C5) |
| 2.5, "Điều khiển tương tranh" | — | Khả tuần tự và khóa hai pha [59]. WiredTiger dùng MVCC, ghi trùng document thì gặp write conflict [31]; read concern "snapshot" [40]. Cô lập snapshot không tương đương khả tuần tự (write skew) [60]. Ví dụ DEP005. Ghi rõ lab chạy standalone nên chỉ phân tích, chưa thử | [31], [40], [60] |
| 2.5, "View như một cơ chế bảo mật" | — | GRANT trên view [59]. View chỉ đọc của MongoDB [30]. C5: `hr_staff` chỉ đọc `employees_directory` (SEC17, A3, mục 5.2). Quyền ghi vẫn cấp trên `employees`, là chỗ hở ở 5.2 và 5.4.3 | Kết quả SEC17, A3 đã có trong Chương 5 |
| TLTK, tr. 111 | — | [59] Hồ Thuần và Hồ Cẩm Hà, *Các hệ cơ sở dữ liệu: Lý thuyết và thực hành*. NXB Giáo Dục, 2009 | Giáo trình [1] trong đề cương CNTT004 |
| TLTK, tr. 111 | — | [60] H. Berenson et al., "A Critique of ANSI SQL Isolation Levels," Proc. ACM SIGMOD, 1995, pp. 1–10, doi: 10.1145/223784.223785 | Đã đối chiếu DOI và số trang trên web |

## P1.2 W9 giảm throughput khi bật TLS (track)

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| 4.3.3, sau đoạn "Vì vậy các con số "RBAC +4,03%, TLS +3,08%"…", tr. 46 | Không nói tới W9 | Đoạn mới "Trung vị cấp lớp che một ngoại lệ ở workload ghi đồng thời." Nội dung ở dòng dưới | P1.2 |
| (tiếp) số liệu E1 | — | Throughput C3 so với C2: −17,0% ở 10 client (1.716,30 → 1.424,62 ops/s), −17,2% ở 20 client (1.777,19 → 1.472,19 ops/s). Độ trễ +20,56% và +20,87%; Welch p 0,025 và 0,002; g 1,06 và 1,57; p Holm 1 và 0,109 | Bảng 4.4 (đọc từ văn bản); `summary/statistical-tests.json` (E1-TK) |
| (tiếp) giả thuyết | — | Hai giả thuyết, ghi rõ chưa kiểm: chi phí bắt tay TLS khi pool mở thêm kết nối; mã hóa bản ghi TLS tranh 2 CPU với việc ghi | Giả thuyết, không có số liệu |
| (tiếp) RCBD | — | W9 10 client: +14,16% (CI95 [0,71; 22,06]%, Wilcoxon p 0,189, p Holm 1) (E2), cùng hướng nhưng chưa đủ kết luận | `extension/rcbd/rcbd-analysis.json` |
| Kết luận, RQ2, tr. 100 | "…TLS tăng khoảng 3–4% ở cả hai thí nghiệm nhưng chưa có ý nghĩa ở từng workload." | Thêm: "Trung vị này che một ngoại lệ: ở W9 với 10 và 20 client, throughput giảm khoảng 17% khi bật TLS (Bảng 4.4); mức giảm chưa có ý nghĩa sau Holm và chưa rõ nguyên nhân (mục 4.3.3)." | Như trên |

## P1.3 Mức nền ~2 ms và hiệu ứng pha loãng (track)

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| 5.3.3, ý "Mức tuyệt đối khác giữa hai thí nghiệm.", tr. 65–66 | Dừng ở "…nên không quy chênh lệch này riêng cho phần cứng." | Thêm phần dùng E19 (dòng dưới) | P1.3 |
| (tiếp) E19 | — | E19 chạy trên máy Ryzen, thứ tự ngẫu nhiên trong 10 khối, vẫn có p50 từ 2,11 đến 2,54 ms ở W1, W2, W3, W5. Nghĩa là mức nền gắn với máy đo (gồm đường Docker Desktop trên máy đó), không do thứ tự cố định của E1. E19 không tách được phần CPU và phần mạng | `extension/e19/resources.json` |
| (tiếp) ví dụ pha loãng | — | RCBD W1: C3 hơn C2 khoảng 22 µs (0,4406 so với 0,4626 ms), khoảng +5%. Cộng 22 µs vào p50 2,18 ms của C2 ở E19 thì còn khoảng +1%. So với MDE khoảng 16% ở E1 (mục 4.3.3) | `rcbd-analysis.json` (W1c1 C3/C2), E19 C2 W1c1 |
| (tiếp) giới hạn | — | Pha loãng **không** giải thích được RBAC +4,04% (E1) lớn hơn +0,76% (RCBD); chuyển sang mục 5.4.1 | Lập luận: pha loãng phải làm tỷ lệ ở máy nền cao nhỏ hơn |

Khác với brief: brief ghi p50 của E19 "khoảng 2,2–2,4 ms". Số đúng trong tệp là 2,11–2,54 ms. RCBD cũng chạy Docker trên Windows, nên văn bản viết "gắn với máy đo", không viết "do Docker Desktop".

## P1.4 Lặp giả, công thức "113", cỡ hiệu ứng vững (track)

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| 4.3.2, sau ý "Cấp lớp: trung vị của 16…", tr. 42 | Không có ghi chú lặp giả | Ý mới "Giới hạn của cấp lớp:". 16 tổ hợp dùng chung container, dataset, thứ tự và thời gian; W8, W9 có bốn mức client của cùng thao tác. CI và p ở cấp lớp có thể hẹp hoặc nhỏ hơn thực tế (lặp giả, pseudo-replication). Chỉ đọc là xu hướng cùng chiều. Chương 5 xử lý bằng bootstrap theo khối (E18) | P1.4 |
| 4.3.3, "cần khoảng 113 lần lặp mỗi nhóm", tr. 46 | Không có công thức | Thêm "(n = ⌈2(z₀,₉₇₅ + z₀,₈₀)²/g²⌉ với g = 0,373 là trung vị Hedges' g của 16 tổ hợp C2/C1, xấp xỉ chuẩn, α = 0,05 hai phía; hàm requiredSampleSize trong scripts/lib/inferential.mjs, E1-TK). Nếu làm tròn g thành 0,37, công thức cho 115; dùng phân phối t thay cho xấp xỉ chuẩn cho 114–116" | `statistical-tests.json` (C2/C1: medianHedgesG 0.373, 113); tính lại: 112,83 → 113; g = 0,37 → 115; theo t: 114 (g 0,373) và 116 (g 0,37) |
| Sau Bảng 5.8, tr. 63–64 | Không có ghi chú | "Ghi chú Bảng 5.8." (cùng kiểu ghi chú Bảng 5.7, 12 pt): định nghĩa d; W1 có d = 0,30 dù 19/20 khối tăng, vì khối 17 có p50 C3 = 2,198 ms, gấp 4,75 lần mức điển hình 0,463 ms (ln tỷ số −1,40). d vững trung vị/(1,4826 × MAD): 2,72 (W1), 2,02 (W5), 1,54 (W7), 5,03 (W10); bỏ khối 17 thì d W1 = 2,52. Các giá trị p không đổi | `rcbd-analysis.json` (integrity.interference, khối 17); tệp mới `extension/reanalysis/rcbd-robust-effect-size.json` (C6AEF940248E5946) từ script `scripts/extra/rcbd-robust-effect-size.mjs` (7D3D664A7FF871FF), đọc raw/ của E2 |

## P1.5 Sơ đồ (track: xóa ảnh cũ, chèn ảnh mới)

Ba ảnh mới đều xuất ở 300 dpi và chèn rộng 15,5 cm. Ảnh cũ và script cũ được lưu ở `_luu_tru_claude/2026-12-19-v4-P1-truoc/hinh_moi/`.

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| Hình 2.1, tr. 10 | Font không chân; nhãn tiếng Anh (Key–Value, Document…); ví dụ ghi "Redis / Dynamo" | Times New Roman; nhãn "Khóa–giá trị (key–value)", "Tài liệu (document)", "Cột rộng (wide-column)", "Đồ thị (graph)"; ví dụ "Redis, Amazon DynamoDB"; nhánh document được tô | `hinh_moi/ve_hinh_2_1.py` (mới) |
| Hình 2.2, tr. 22 | CSFLE vẽ ở cuối, sát dữ liệu, như một lớp phía server; ô mạng ghi "giới hạn cổng (C0)" | Thứ tự: kiểm đầu vào → CSFLE "driver mã hóa trước khi gửi" → mạng và TLS → xác thực → phân quyền → kiểm soát tại server → dữ liệu. Có ngoặc vùng phía client / mạng / phía server. Chú thích: cổng chỉ publish trên 127.0.0.1 ở mọi cấu hình C0–C5, lớp mạng chỉ thêm TLS ở C3 | `hinh_moi/ve_hinh_2_2.py`; `MongoDB/docker/c*/compose.yml` |
| 2.6, tr. 21 | "Mã hóa cấp trường bảo vệ dữ liệu ngay cả khi server bị đọc." | Thêm: "Lớp này nằm ở phía client: driver mã hóa trường nhạy cảm trước khi dữ liệu đi qua TLS, nên cả đường truyền lẫn server chỉ thấy ciphertext." | Khớp Hình 2.2 mới |
| Hình 3.1, tr. 23 | Hai khối host và container nối thẳng; không có mạng Docker và đường lấy DEK; nhãn "Chỉ ở C4" | Thêm khung Docker Desktop (WSL2) với hai mạng `host-lab` (cổng 127.0.0.1:27017; C0–C2 dạng rõ, C3–C5 TLS) và `secure-lab` (internal). Container ghi 2 CPU, 4 GiB. Thêm đường nét đứt: driver đọc DEK đã bọc từ key vault qua kết nối `host-lab`. Nhãn mã hóa đổi thành "Ở C4–C5" | `hinh_moi/ve_hinh_3_1.py`; `compose.yml` (networks, giới hạn tài nguyên) |
| 3.1.2, tr. 24 | Ý "Phía server" kết thúc ở "…nó không có CMK."; ý "Phía client" kết thúc ở "…khóa chủ (CMK) nằm ở phía này." | Thêm ở ý server: driver đọc DEK đã bọc từ key vault qua chính kết nối tới server, rồi giải bọc bằng CMK ở client. Thêm ở ý client: "C5 (Chương 5) dùng lại đúng các thành phần mã hóa này." | Khớp Hình 3.1 mới |
| Hình 5.3 (cũ) | Ảnh ma trận tấn công trên sáu cấu hình và chú thích | Xóa ảnh và chú thích; số liệu vẫn ở Bảng 5.10. Chương 5 còn Hình 5.1, 5.2; không có tham chiếu nào tới hình sau 5.3 | P1.5 (trùng Bảng 5.10) |
| 5.4.2, tr. 69 | "…→ 6 → 9 từ C0 đến C5 (Hình 5.3)" | "(Bảng 5.10)" | Như trên |

Chú thích Hình 3.1 vẫn ghi "Kiến trúc môi trường thực nghiệm C0–C4", vì Chương 3 chỉ dùng C0–C4. Phần C5 được nối bằng câu mới ở 3.1.2.

## P1.6 Cách tìm tài liệu và đánh số lại tài liệu tham khảo

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| 1.3.4, trước đoạn "Trong phạm vi tìm kiếm của nhóm…", tr. 7 (track) | — | "Các công trình ở mục 1.3 được tìm trên [CẦN BỔ SUNG: tên các cơ sở dữ liệu học thuật đã tra cứu] với các từ khóa [CẦN BỔ SUNG: các từ khóa tìm kiếm]. Nhận định về khoảng trống dưới đây chỉ xét công trình bình duyệt giai đoạn 2018–2025 [CẦN BỔ SUNG: thời điểm tìm kiếm và tiêu chí chọn hoặc loại công trình]. Tài liệu kỹ thuật về cơ chế của MongoDB lấy từ MongoDB Database Manual bản 8.0." | Mốc 2018–2025 lấy từ câu sẵn có ở đoạn sau. Cách tìm chỉ nhóm biết |
| Toàn văn và danh mục TLTK (không track) | 69 mục đánh số theo thứ tự cũ | Đánh lại theo thứ tự trích dẫn lần đầu, tính cả phụ lục, bỏ qua khung mã. Nhóm "[a], [b]" được xếp tăng dần. Danh mục được sắp lại theo số mới | Chuẩn IEEE |

Bảng đổi số (số cũ là số ở bản P0, cộng hai mục mới: 68 là giáo trình, 69 là Berenson):

| cũ → mới | cũ → mới | cũ → mới | cũ → mới | cũ → mới | cũ → mới | cũ → mới | cũ → mới | cũ → mới | cũ → mới |
|---|---|---|---|---|---|---|---|---|---|
| 1 → 26 | 2 → 27 | 3 → 38 | 4 → 46 | 5 → 1 | 6 → 47 | 7 → 42 | 8 → 50 | 9 → 53 | 10 → 51 |
| 11 → 2 | 12 → 3 | 13 → 41 | 14 → 33 | 15 → 34 | 16 → 35 | 17 → 36 | 18 → 31 | 19 → 6 | 20 → 11 |
| 21 → 16 | 22 → 17 | 23 → 22 | 24 → 23 | 25 → 43 | 26 → 45 | 27 → 61 | 28 → 62 | 29 → 58 | 30 → 12 |
| 31 → 5 | 32 → 4 | 33 → 69 | 34 → 54 | 35 → 48 | 36 → 57 | 37 → 52 | 38 → 7 | 39 → 8 | 40 → 9 |
| 41 → 10 | 42 → 13 | 43 → 14 | 44 → 15 | 45 → 18 | 46 → 19 | 47 → 20 | 48 → 21 | 49 → 24 | 50 → 25 |
| 51 → 30 | 52 → 63 | 53 → 67 | 54 → 39 | 55 → 68 | 56 → 40 | 57 → 44 | 58 → 49 | 59 → 56 | 60 → 64 |
| 61 → 65 | 62 → 66 | 63 → 28 | 64 → 32 | 65 → 29 | 66 → 37 | 67 → 55 | 68 → 59 | 69 → 60 | |

Kiểm lại:
- Thứ tự xuất hiện lần đầu trong văn bản đúng là 1, 2, …, 69.
- Danh mục liền mạch từ [1] đến [69].
- Không có số trích dẫn thiếu mục, không có mục không được trích.

Việc đánh số lại thay chữ ở rất nhiều chỗ nên không track. Nếu cần bản có track cho bước này, có thể tạo lại từ script.

## P1.7 Bảng PL.1 và kho mã (track)

| Vị trí | Trước | Sau | Căn cứ |
|---|---|---|---|
| Ghi chú Bảng PL.1, tr. 116 | "E10, E12 và E14 là các lượt trung gian, được thay bằng E13 và E16." | Nêu từng lượt (dòng dưới) | P1.7 |
| (tiếp) E10, E12, E13 | — | E10 (script bản 1): 5 phép WP1–WP5 bằng `hr_staff`, cả 5 bị từ chối "not authorized"; tệp không phân loại mã lỗi, không ghi máy đo. E12 (bản 2): thêm WP1b, 6/6 bị từ chối code 13, ciphertext giả có byte đầu 0x00. E13 thay cả hai: 12 phép, phân loại mã lỗi 13, 121 và 166, byte đầu 0xFF, dọn canary trong `finally`, có ghi tên máy. Kết luận không đổi | Tệp E10, E12 trong `extension/_archive/`; tệp E13 |
| (tiếp) E14, E16 | — | E14 và E16 có cùng số đếm: 245 trả lại, 11 báo lỗi trên 256 giá trị byte đầu, ở cả deterministic và random. Nhưng E14 chỉ ghi "PASSTHROUGH". E16 thêm SHA-256 đầu vào và đầu ra, và xác nhận cả 245 trường hợp được trả lại nguyên vẹn (PASSTHROUGH_IDENTICAL) | Tệp E14 trong `_archive/`; tệp E16 |
| B.1, sau "Chạy các lệnh trong thư mục MongoDB.", tr. 114 | Không có địa chỉ kho | Kho https://github.com/ng-dung12055/CSDLNC-MongoDB-Security. Commit d264ce2 chứa E1–E19. E20, script cỡ hiệu ứng vững và bản v4 chưa có trên kho [CẦN BỔ SUNG: mã commit sau khi đẩy bản v4 lên kho]. Kho không chứa `.env`, khóa riêng, CMK cục bộ, khóa của chứng chỉ | `git log`; `git ls-files` (trong `keys/` và `certs/` chỉ có `.gitkeep`) |

## Cân lại độ rộng cột bảng (định dạng, không track)

Ở P0, chữ trong bảng tăng từ 10,5 lên 12 pt mà độ rộng cột giữ nguyên, nên trong ô hẹp có từ bị ngắt giữa chừng. P1 xử lý bằng `cong_cu/can_cot_bang_v4.py`:
- Script đo từ dài nhất của mỗi cột bằng font Times New Roman ở đúng cỡ chữ của ô.
- Cột thiếu chỗ được nới ra, bù bằng cách thu các cột thừa chỗ. Tổng độ rộng bảng giữ 9071 twip.
- Kết quả: 22 bảng được cân lại. Hai bảng phải thu lề ô xuống 0,1 cm: Bảng 4.7 (9 cột) và Bảng 4.10 (ma trận tấn công).
- Bảng không bị đụng tới: bìa, phiếu chấm, bảng phân công, khung mã, bảng có ô gộp ngang.

Số chỗ ngắt giữa từ trong bảng (đếm trên PDF) giảm từ 44 xuống 9. Chín chỗ còn lại:
- tên định danh dài không có chỗ ngắt: `confidential_documents` ở tr. 25, `application_user` ở tr. 76–77;
- xuống dòng trong khung mã ở tr. 114. Đây không phải lỗi.

## Kiểm tra cuối của P1

| Mục | Kết quả |
|---|---|
| Khổ, lề, chữ | A4 ở mọi section; lề 2,5/2,5/3/2 cm; docDefaults 14 pt, giãn 1,25 |
| Bảng | 67/67 bảng rộng 9071 twip |
| Track | 275 chèn, 28 xóa, 80 revision; chỉ có tác giả "Claude"; Track Changes bật |
| Mục lục và danh mục | Word cập nhật; 184 mục đúng trang. Có 3 dòng báo lỗi giống P0: tiêu đề trang dính vào mục đầu. Danh mục hình còn 22 hình (đã bỏ Hình 5.3) |
| PDF | 136 trang A4. Không còn chữ "Hình 5.3". Có mục 2.5–2.7 mới. Có Bảng 5.14, 5.15 trong danh mục |
| Số liệu mới | Đều do script đọc từ JSON nguồn hoặc từ Bảng 4.4. Script có `assert` cho các giá trị chủ chốt (20,56; 20,87; 0,373; 113; khối 17; d = 0,303; 22 µs) |
| Trích dẫn | [1]–[69] liền mạch, thứ tự xuất hiện lần đầu đúng |
| CI của RBAC | Vẫn không có câu nói CI của RBAC "không chứa 0" |
| Kiểm tra kỹ thuật | validate.py (XSD) PASSED cho bản sau script; bản không đánh số lại PASSED `--author Claude` |
| Tệp gốc | NangCap, DinhDang, v3.0, BanMoi_v3 (docx, pdf) giữ nguyên hash |

# Tình trạng sau P1

## Chỗ [CẦN BỔ SUNG] (tô vàng, 10 chỗ)

| # | Vị trí | Nội dung cần nhóm điền |
|---|---|---|
| 1 | Trang Lời cam đoan | Nội dung lời cam đoan theo mẫu của Khoa, ngày, chữ ký |
| 2 | Cùng trang, mục "Khai báo sử dụng công cụ trí tuệ nhân tạo" | Khoa có yêu cầu khai báo hay không. Nếu có: công cụ, phần việc, phần đã tự kiểm chứng. Nếu không: xóa mục |
| 3–4 | Bảng phân công, cột "Nhiệm vụ được giao" | Nhiệm vụ của Nguyễn Hoàng Dũng và của Phạm Quang Huy |
| 5–6 | Bảng phân công, cột "Mức độ hoàn thành" | Hai ô, mỗi người một ô |
| 7 | 1.3.4, tr. 7 | Tên các cơ sở dữ liệu học thuật đã tra cứu |
| 8 | 1.3.4, tr. 7 | Các từ khóa tìm kiếm |
| 9 | 1.3.4, tr. 7 | Thời điểm tìm kiếm, tiêu chí chọn hoặc loại công trình |
| 10 | B.1, tr. 114 | Mã commit sau khi đẩy bản v4 lên kho |

## Không kiểm chứng được

- **Tên giảng viên.** Bìa ghi "TS. Vũ Văn Định". Đề cương CNTT004 ghi giảng viên phụ trách là PGS.TS. Nguyễn Hà Nam. v4 giữ tên trên bìa; nhóm cần xác nhận.
- **Nhãn "MSV" trong phiếu chấm.** Giữ nguyên.
- **Quy định của Khoa** về lời cam đoan và khai báo AI.
- **Giáo trình [59] (Hồ Thuần, Hồ Cẩm Hà).** Thông tin xuất bản lấy theo đề cương; không có bản sách để đối chiếu từng khái niệm. Văn bản chỉ trích ở mức khái niệm, không ghi trang.
- **DEP999 và write skew ở mục 2.5.** Cả hai là suy luận từ validator và từ lý thuyết. Văn bản đã ghi là chưa chạy thử. Lab chạy standalone nên không thử được transaction.
- **Nguyên nhân W9 giảm khoảng 17% khi bật TLS.** Hai giả thuyết chưa được kiểm.
- **Phạm vi của E20:**
  - chưa tách được WPM2a bị từ chối vì byte 0 hay vì byte 17;
  - chưa thử keyId không có trong key vault;
  - chỉ chạy một mongod standalone, hai tài khoản, libmongocrypt 1.20.1.
- **Máy chạy E10, E12.** Tệp kết quả không ghi.
- **CI của benchmark gốc trong Hình 5.2.** Vẫn là bootstrap qua 16 tổ hợp. Mục 4.3.2 nay đã ghi giới hạn lặp giả.

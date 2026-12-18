# Prompt đối chiếu đợt 2 (17/12/2026)

Đợt 2 kiểm những gì Claude đã sửa sau khi đọc DOI_CHIEU_CODEX.md và DOI_CHIEU_ANTIGRAVITY.md.

Cách chạy:
- Codex và Antigravity chạy song song, mỗi bên một phiên riêng.
- Antigravity chỉ đọc báo cáo đợt 2 của Codex sau khi đã viết xong phần của mình.
- Kết quả ghi vào tệp mới. Không ghi đè báo cáo đợt 1.

## Prompt cho Codex

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Đây là đợt đối chiếu thứ hai. Ở đợt 1, bạn đã viết DOI_CHIEU_CODEX.md và Antigravity đã viết DOI_CHIEU_ANTIGRAVITY.md. Sau đó Claude sửa đề cương, script thử quyền ghi và bản ghi. Nhiệm vụ của bạn là kiểm độc lập những gì Claude đã làm ở đợt 2, và kiểm xem các điểm "Lệch" ở đợt 1 đã được xử lý đúng chưa.

Danh sách cần kiểm:
- Mục 7–10 của NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md (mục 1–6 là đợt 1).
- DE_CUONG_BAN_MOI.md bản 2.
- Bản đợt 1 của hai tệp trên nằm ở _luu_tru_claude/2026-12-17-ban-1/.
Coi mọi nhận định là chưa được xác minh cho tới khi bạn tự mở nguồn.

Giới hạn:
- Không sửa CSDLNC_MongoDB_Security_v3.0.docx, DE_CUONG_BAN_MOI.md, bản ghi, mã nguồn hay bất kỳ tệp kết quả nào.
- Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V2.md ở thư mục gốc.
- Không đọc hoặc sao chép nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng C4.
- Nếu chạy lại lệnh trên lab, trước hết chép tệp kết quả mà lệnh sẽ ghi đè sang thư mục riêng, khôi phục sau khi chạy, và báo rõ mọi lệnh đã chạy.

Việc 1 – Tệp và thao tác đợt 2 (mục 7 của bản ghi):
- Tính lại SHA-256 các tệp trong bảng mục 7 và so với bản ghi. Kiểm tra từng bản sao trong _luu_tru_claude/2026-12-17-ban-1/ và trong MongoDB/benchmark/extension/_archive/2026-12-17-wp-script-ban-1-sau-sua-rbac/ có trùng mã băm đợt 1 như bản ghi nói không.
- Xác nhận init-rbac.js vẫn có mã băm FDC52FA7E4B319DC (không đổi kể từ đợt 1).
- Rà các tệp trong D:\Ths\CSDLNCV2 và MongoDB (trừ node_modules) có mtime sau 19:25 ngày 17/12/2026. Liệt kê tệp nào bản ghi mục 7 không nhắc tới.
- Kiểm tra dòng cuối của MongoDB/logs/security-events.jsonl: bản ghi nói đợt 2 không ghi thêm.

Việc 2 – Script WP bản 2 (MongoDB/scripts/security/run-c5-write-probes.mjs, mục 8 của bản ghi):
- Đọc toàn bộ script. Xác nhận:
  - Chỉ code 13 được tính là REJECTED.
  - ERROR bị tính secure: false.
  - Ciphertext giả có byte đầu 0x00.
  - WP1b dùng subtype 0.
  - Metadata đúng với quyền hiện tại của hr_staff.
  - Script vẫn không ghi vào tệp kết quả SEC hay ma trận.
- Đọc MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json. Kiểm tra:
  - 6 phép thử đều REJECTED.
  - Mã lỗi trong detail là 13.
  - libmongocryptVersion là 1.20.1.
  - cleanup.restored là true.
- Nếu chạy lại script thì sao lưu tệp JSON trước, rồi báo kết quả.
- Đánh giá xem việc ép byte đầu về 0x00 có làm WP1, WP2 mất ý nghĩa so với kẻ tấn công thật không.

Việc 3 – Đối chiếu các điểm "Lệch" của đợt 1. Lập bảng cho mọi mã bạn đã ghi Lệch hoặc Không xác minh được ở DOI_CHIEU_CODEX.md, gồm T04, T07, T14, B04, B08, B13, B19, B26, L01, L04, L09, C03, C04, C06, C09, C10, W02 và các mã khác nếu có. Với mỗi mã ghi: đã xử lý / xử lý một phần / chưa xử lý, vị trí trong đề cương bản 2, và nhận xét.

Việc 4 – Số liệu mới hoặc thay đổi trong DE_CUONG_BAN_MOI.md bản 2. Mở đúng nguồn và kết luận Khớp / Lệch / Không xác minh được cho:
- Ghi chú F (bảng A1–A9): so với khóa attacks của MongoDB/benchmark/extension/attack-matrix/attack-matrix.json. Trích thêm công cụ và điều kiện SUCCEEDED của từng tấn công từ MongoDB/scripts/security/run-attack-matrix.mjs, ghi thành bảng, để nhóm đưa vào mục 3.4.
- Ghi chú G (bảng nguồn gốc E1–E12): mọi mốc thời gian, máy đo và đường dẫn. Riêng E4–E6, tìm xem có evidence môi trường nào cho biết máy đo không, để bỏ hoặc giữ nhãn [CẦN KIỂM CHỨNG].
- C.1: +2,34%, +4,57%, Wilcoxon p ≥ 0,2455.
- C.2: −0,31%, CI95 [−2,77; 1,15]%, W8c10 −5,41% [−12,77; 5,83]%, W9c10 [−7,46; 9,75]%.
- C.3: P = 2.950.000 + 978.944 B; QE = 48.793.900 + 19.832.832 B; contentionFactor 8; storageStats.size là kích thước chưa nén.
- C.4: giải thích hai đại lượng throughput.
- Bảng rủi ro còn lại: quyền của hr_manager, application_user và system_admin trong init-rbac.js đúng như mô tả không.
- Cột số trang của phần B so với Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.pdf.
- Quyết định 4: tìm phiên bản mongodb-client-encryption đầu tiên đóng gói libmongocrypt ≥ 1.20.5. Dùng nguồn chính thức: npm registry, release notes hoặc GitHub của mongodb-js. Ghi URL.

Việc 5 – Kiểm tính nhất quán với 8 quyết định ở đầu đề cương. Tìm trong đề cương bản 2 các câu sau:
- "đã có từ C4", "±3%", "2/256", "ngắn hơn một chu kỳ", "chỉ chạy trên replica set", "không phục vụ nghiệp vụ".
- Mọi câu khẳng định kết quả hành vi trên C4.
- Mọi câu khẳng định trình tự thời gian "phát hiện A3 rồi mới thiết kế C5".
Các câu này chỉ được xuất hiện trong bảng "Thay đổi so với bản 1", hoặc dưới dạng trích dẫn kèm chỉ dẫn sửa.

Đầu ra trong DOI_CHIEU_CODEX_V2.md:
1. Bảng: Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả (Khớp / Lệch / Không xác minh được) | Đề xuất sửa.
2. Bảng xử lý các điểm Lệch của đợt 1 (Việc 3).
3. Bảng công cụ và điều kiện SUCCEEDED của A1–A9 (Việc 4).
4. Danh sách tệp thay đổi sau 19:25 mà bản ghi bỏ sót, nếu có.
5. Danh sách lệnh bạn đã chạy và tệp bạn đã ghi.
6. Tối đa 5 vấn đề còn lại cần nhóm quyết định trước khi Claude bắt đầu viết Chương 4–5.
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao. Đây là đợt phản biện thứ hai. Ở đợt 1, bạn đã viết DOI_CHIEU_ANTIGRAVITY.md. Sau đó Claude sửa đề cương, script thử quyền ghi và bản ghi.

Đọc theo thứ tự:
1. DOI_CHIEU_ANTIGRAVITY.md (đợt 1 của bạn).
2. NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md, mục 7–10.
3. DE_CUONG_BAN_MOI.md bản 2, nhất là mục "Quyết định đã chốt", ghi chú E–G, phần kết quả WP, C.1–C.5 và bảng "Thay đổi so với bản 1".
4. MongoDB/scripts/security/run-c5-write-probes.mjs và MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json.

Bản 1 của đề cương nằm ở _luu_tru_claude/2026-12-17-ban-1/.

Giới hạn:
- Không đọc DOI_CHIEU_CODEX_V2.md cho tới khi viết xong phần của mình.
- Không sửa bất kỳ tệp nào. Chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY_V2.md.
- Không đọc nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng C4 và không chạy lệnh ghi dữ liệu trên lab.

Việc 1 – Năm vấn đề và sáu điểm bất đồng ở đợt 1. Với từng vấn đề và từng điểm, đánh giá bản 2 đã xử lý đủ / một phần / chưa. Ghi vị trí trong đề cương bản 2 và phần còn thiếu.

Việc 2 – Phản biện các mặc định nhóm đã chọn (mục "Quyết định đã chốt"). Với mỗi quyết định, nêu: có bảo vệ được trước hội đồng không, rủi ro bị hỏi là gì, câu trả lời ngắn nên chuẩn bị. Các quyết định gồm:
(a) Giữ cách (a), bỏ quyền ghi của hr_staff ở C5 và nêu cái giá về nghiệp vụ, thay vì chuyển sang tách collection.
(b) Ghi CVE-2026-106434 vào báo cáo, không nâng libmongocrypt.
(c) Không chạy WP trên C4.
(d) Kể theo trình tự lập luận, không khẳng định trình tự thời gian A3 → C5.
(e) RQ3 là câu hỏi khám phá, không có giả thuyết, thay vì thêm H3 sau khi đã có số liệu.
(f) Chương 2 giữ 4 mục con: 2.2 gộp lưu trữ, truy vấn và nhất quán; 2.3 nguy cơ, xác thực, RBAC, TLS; 2.4 mã hóa, schema, khóa. Không tách thành 2.5 như bạn đề xuất ở đợt 1.

Việc 3 – Script WP bản 2:
- Ép byte đầu về 0x00 có giữ đúng ý nghĩa của WP1, WP2 không?
- Chỉ tính code 13 là REJECTED đã đủ chưa?
- Giả định của WP5 đã được ghi đủ chưa?
- Có cần thêm phép thử nào cho hr_staff ở C5 không (ví dụ aggregation có $merge/$out vào employees)?
- Có nên thử WP với hr_manager hoặc application_user trên canary không? Nếu có, mô tả phép thử và tiêu chí, nhưng không chạy.

Việc 4 – Bảng rủi ro còn lại ở mục C.5:
- Mỗi dòng có đúng không?
- Nhãn "kiểm chứng" và "suy ra" có trung thực không?
- Còn thiếu rủi ro nào?
- Hướng giảm thiểu nào không khả thi trên MongoDB Community 8.0.13? Ví dụ: audit log là tính năng Enterprise. Kiểm bằng tài liệu chính thức v8.0 và ghi URL.

Việc 5 – Ghi chú E (lý do chọn embedding): có đủ thuyết phục trước câu hỏi "nhóm có cố ý thiết kế sai để tạo ra A3 không"? Nếu chưa đủ, đề xuất đoạn văn thay thế, dài tối đa 120 chữ.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY_V2.md:
1. Bảng xử lý các vấn đề và điểm bất đồng của đợt 1 (Việc 1).
2. Phản biện sáu quyết định (a)–(f) (Việc 2).
3. Nhận xét về script bản 2 và các phép thử đề xuất (Việc 3).
4. Bảng rủi ro còn lại đã sửa hoặc bổ sung, kèm nguồn (Việc 4).
5. Nhận xét về ghi chú E (Việc 5).
6. Ba câu hỏi bảo vệ mới, nhắm vào những gì thay đổi ở đợt 2. Mỗi câu kèm nguồn và gợi ý ý trả lời.
7. Sau khi viết xong sáu phần trên: đọc DOI_CHIEU_CODEX_V2.md nếu đã có, và ghi riêng những chỗ hai bên bất đồng.
```

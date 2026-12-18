# Prompt đối chiếu đợt 3 (17/12/2026)

Đợt 3 kiểm những gì Claude đã làm sau khi đọc DOI_CHIEU_CODEX_V2.md và DOI_CHIEU_ANTIGRAVITY_V2.md. Đợt này có ba lượt chạy mới trên C5: WP bản 3 (E13), quét decrypt (E14) và WPM với tài khoản còn quyền ghi (E15).

Cách chạy:
- Codex và Antigravity chạy song song, mỗi bên một phiên riêng.
- Antigravity chỉ đọc báo cáo đợt 3 của Codex sau khi đã viết xong phần của mình.
- Kết quả ghi vào tệp mới, không ghi đè báo cáo các đợt trước.

Cập nhật 17/12/2026: đề cương đã lên bản 3.1, chỉ có hai thay đổi:
- Ghi chú E viết lại theo v3.0 mục 2.4 (Bảng 2.2) và 4.3.
- Máy đo của E3–E6 ghi là i7-14700K theo xác nhận của nhóm. Bản 3 trước khi sửa nằm ở _luu_tru_claude/2026-12-17-ban-3/. Nếu đã gửi prompt cho Codex và Antigravity thì không cần gửi lại: hai bên vẫn kiểm bản 3, còn Claude sẽ tự đối chiếu góp ý về ghi chú E và G với bản 3.1 khi đọc kết quả.

## Prompt cho Codex

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Đây là đợt đối chiếu thứ ba. Ở đợt 2, bạn đã viết DOI_CHIEU_CODEX_V2.md. Nhiệm vụ của đợt này:
- Kiểm độc lập những gì Claude làm ở đợt 3, ghi ở mục 11–14 của NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md.
- Kiểm DE_CUONG_BAN_MOI.md bản 3.
- Kiểm xem các điểm "Lệch", "Không xác minh được" và "Xử lý một phần" trong DOI_CHIEU_CODEX_V2.md đã được xử lý đúng chưa.
Bản 2 của đề cương và bản ghi nằm ở _luu_tru_claude/2026-12-17-ban-2/. Coi mọi nhận định là chưa được xác minh cho tới khi bạn tự mở nguồn.

Giới hạn:
- Không sửa Word, đề cương, bản ghi, mã nguồn hay bất kỳ tệp kết quả nào. Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V3.md ở thư mục gốc.
- Không đọc hoặc sao chép nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng C4.
- Nếu chạy lại script nào trên lab, trước hết chép tệp kết quả mà script sẽ ghi đè sang thư mục riêng, khôi phục sau khi chạy, và báo rõ mọi lệnh đã chạy. Riêng run-c5-privileged-write-probes.mjs có ghi canary vào employees: chỉ chạy lại nếu thật cần, và sau khi chạy xác nhận số employee là 10.000 và không còn employeeCode nào bắt đầu bằng WPROBE-.

Việc 1 – Tệp và thao tác đợt 3 (mục 11 của bản ghi):
- Tính lại SHA-256 các tệp trong bảng mục 11 và so với bản ghi. Kiểm tra bản sao trong _luu_tru_claude/2026-12-17-ban-2/ và trong MongoDB/benchmark/extension/_archive/2026-12-17-wp-script-ban-2/ trùng mã băm đợt 2.
- Xác nhận init-rbac.js vẫn có mã băm FDC52FA7E4B319DC và dòng cuối của MongoDB/logs/security-events.jsonl vẫn là SEC22 lúc 12:24:05.969Z.
- Rà các tệp có mtime sau 20:35 ngày 17/12/2026 (trừ node_modules). Liệt kê tệp nào bản ghi mục 11 không nhắc tới.

Việc 2 – Ba script mới hoặc viết lại, cùng lib/probe-common.mjs:
- run-c5-write-probes.mjs (bản 3):
  - Mọi thao tác ghi có giới hạn vào canary không?
  - $out có bao giờ ghi vào employees không?
  - Bước dọn có nằm trong finally không?
  - Cách phân loại 13/121/166 có đúng không?
  - Thông tin host có lộ hostname hay dữ liệu cá nhân không?
- scan-decrypt-passthrough.mjs: có thật chỉ chạy phía client và không ghi vào MongoDB không?
- run-c5-privileged-write-probes.mjs:
  - Mọi filter, kể cả pipeline $merge và deleteMany, có giới hạn theo tiền tố canary của lượt chạy không?
  - Có thao tác nào có thể chạm vào 10.000 employee thật không?
- So các tệp JSON E13, E14, E15 với nội dung bảng WP, bảng WPM và mục "Quét decrypt" trong đề cương bản 3:
  - E13: 12 kết quả REJECTED, code 13.
  - E14: 245/11 với cả hai kiểu phần đệm, danh sách byte lỗi.
  - E15: 14 kết quả RISK_CONFIRMED cùng chi tiết từng phép.
  - Kiểm cleanup và khóa host.

Việc 3 – Lập bảng xử lý cho mọi mã ở DOI_CHIEU_CODEX_V2.md có kết quả Lệch, Không xác minh được hoặc Xử lý một phần. Gồm ít nhất F04, F07, WP08, WP10, T04, T09, T16, T18, N11, L01, W02, C03, C06, C10, S02, S05, S06, S07, S11, Q03, Q05, Q07, cùng A8 và dòng trang 6.5. Mỗi mã ghi: đã xử lý / xử lý một phần / chưa xử lý, vị trí trong đề cương bản 3 hoặc bản ghi, và nhận xét.

Việc 4 – Nội dung mới trong đề cương bản 3. Mở đúng nguồn và kết luận Khớp / Lệch / Không xác minh được cho:
- Quyết định 4, 5, 7, 9, 10.
- Ghi chú F: cột phương pháp và tiêu chí; đoạn độ phủ T1–T9 (T3 → SEC14, T6 → SEC15, T9 → K1–K3), đối chiếu với v3.0 mục 2.10.
- Ghi chú G: các dòng E1-SEC, E1-SEC', E12–E15, và quy ước "ghi trong tệp" / "theo nhật ký" / "theo xác nhận của nhóm". Với E3–E6, nhóm xác nhận máy i7-14700K: không cần chứng minh xác nhận này, chỉ kiểm xem các tệp của E3–E6 có chi tiết nào mâu thuẫn với nó không (thời điểm, đường dẫn, phiên bản).
- Mục 11 của bản ghi không liệt kê thư mục _luu_tru_claude/2026-12-17-ban-3/ và bản 3.1 của đề cương; hai thứ này được ghi ở mục 15.
- Bảng rủi ro còn lại ở C.5:
  - Cột mức bằng chứng có khớp E8, E11, E13–E15 và K3 không.
  - Cột Community / Enterprise có đúng với tài liệu MongoDB v8.0 không (ghi URL).
  - Nhận định "bỏ remove của app làm hỏng workload DELETE" có đúng với MongoDB/benchmark/scripts không.
- CVE-2026-106433: dải phiên bản, CWE, CVSS và điều kiện khai thác so với quyền key vault trong init-rbac.js (ghi URL).

Việc 5 – Tìm trong đề cương bản 3 các câu sau. Các câu này chỉ được xuất hiện trong bảng "Thay đổi qua các bản" hoặc dưới dạng trích kèm chỉ dẫn sửa:
- "C0–C4" khi nói về quyền của hr_staff.
- "chỉ còn trong v3.0".
- "không phải subtype FLE nào".
- Mọi câu gán CPU cho E7–E12 mà không có nhãn "theo nhật ký".
- Mọi câu nói WP1b kiểm $jsonSchema, hoặc WP5 sau sửa kiểm oracle.

Đầu ra trong DOI_CHIEU_CODEX_V3.md:
1. Bảng: Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa.
2. Bảng xử lý các điểm của đợt 2 (Việc 3).
3. Danh sách tệp thay đổi sau 20:35 mà bản ghi bỏ sót, nếu có.
4. Danh sách lệnh bạn đã chạy và tệp bạn đã ghi.
5. Kết luận: đề cương bản 3 đã đủ để Claude bắt đầu viết Chương 4–5 chưa. Nếu chưa, liệt kê tối đa 5 việc còn chặn.
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao. Đây là đợt phản biện thứ ba. Ở đợt 2, bạn đã viết DOI_CHIEU_ANTIGRAVITY_V2.md.

Đọc theo thứ tự:
1. DOI_CHIEU_ANTIGRAVITY_V2.md.
2. NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md, mục 11–14.
3. DE_CUONG_BAN_MOI.md bản 3, nhất là "Quyết định đã chốt", ghi chú E–G, phần "Kết quả phép thử quyền ghi (WP, WPM) và bản quét decrypt", C.1–C.5 và bảng "Thay đổi qua các bản".
4. Ba script MongoDB/scripts/security/run-c5-write-probes.mjs, run-c5-privileged-write-probes.mjs, scan-decrypt-passthrough.mjs, cùng lib/probe-common.mjs.
5. Ba tệp kết quả trong MongoDB/benchmark/extension/security-write-probes/.
Bản 2 của đề cương nằm ở _luu_tru_claude/2026-12-17-ban-2/.

Giới hạn:
- Không đọc DOI_CHIEU_CODEX_V3.md cho tới khi viết xong phần của mình.
- Không sửa tệp nào. Chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY_V3.md.
- Không đọc nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng C4 và không chạy lệnh ghi dữ liệu trên lab.

Việc 1 – Với từng góp ý ở DOI_CHIEU_ANTIGRAVITY_V2.md (mục 1, 3, 4, 5 và ba câu hỏi bảo vệ), đánh giá bản 3 đã xử lý đủ / một phần / chưa. Ghi vị trí và phần còn thiếu.

Việc 2 – Tính hợp lệ của các phép thử mới:
- WP6–WP9 có thật kiểm điều được nêu không?
- WPM1–WPM5:
  - Có chứng minh đúng điều được kết luận không?
  - WPM1 có tách được kết luận về $jsonSchema khỏi kết luận về decrypt không?
  - WPM3b có đủ để nói "DEK riêng theo trường không chống được tráo giữa document" không, khi lab chỉ có một DEK?
  - WPM4 có thể bị phản biện vì $merge vào chính collection nguồn không?
- E14: hai kiểu phần đệm có đủ để gọi 245/256 là kết quả ổn định cho phiên bản 1.20.1 không?
- Có phép thử nào nên thêm trước khi viết, hoặc phép thử nào nên bỏ khỏi báo cáo vì dễ gây hiểu nhầm?

Việc 3 – Bảng rủi ro còn lại ở mục C.5 bản 3:
- Mức bằng chứng ghi có trung thực không?
- Cột Community và cột Enterprise / ngoài DB có đúng với tài liệu MongoDB v8.0 không (ghi URL)?
- Còn rủi ro nào thiếu hoặc thừa?

Việc 4 – Mạch kể Chương 5 sau khi có WPM. Kết quả "đóng được hr_staff, nhưng app và hr_manager vẫn làm được 14/14" có làm yếu lập luận C5 trước hội đồng không? Đề xuất cách kể ở 5.2 và 5.4 trong tối đa 150 chữ, để vừa trung thực vừa không tự hạ thấp đóng góp.

Việc 5 – Ghi chú E và quyết định 10 (cách ghi throughput): còn điểm nào dễ bị hỏi không? Ghi chú E bản 3.1 đã viết lại theo v3.0 mục 2.4 và 4.3, đúng lý do nhóm xác nhận. Chỉ góp ý cách diễn đạt, câu nào vượt quá v3.0, và câu hỏi hội đồng có thể đặt ra.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY_V3.md:
1. Bảng xử lý các góp ý của đợt 2 (Việc 1).
2. Nhận xét tính hợp lệ của các phép thử mới (Việc 2).
3. Bảng rủi ro đã sửa hoặc bổ sung, kèm nguồn (Việc 3).
4. Đoạn đề xuất cho mạch kể Chương 5 (Việc 4).
5. Nhận xét Việc 5.
6. Ba câu hỏi bảo vệ mới về WPM và E14, mỗi câu kèm nguồn và gợi ý ý trả lời.
7. Kết luận: đề cương bản 3 đã đủ để bắt đầu viết Chương 4–5 chưa. Nếu chưa, liệt kê tối đa 5 việc còn chặn.
8. Sau khi viết xong bảy phần trên: đọc DOI_CHIEU_CODEX_V3.md nếu đã có, và ghi riêng những chỗ hai bên bất đồng.
```

# Prompt đối chiếu đợt 4 (17/12/2026)

Đợt 4 kiểm những gì Claude đã làm sau khi đọc DOI_CHIEU_CODEX_V3.md và DOI_CHIEU_ANTIGRAVITY_V3.md. Đợt này chỉ có thay đổi văn bản và một lượt chạy mới, chỉ phía client: quét decrypt bản 2 (E16).

Cách chạy:
- Codex và Antigravity chạy song song, mỗi bên một phiên riêng.
- Antigravity chỉ đọc báo cáo đợt 4 của Codex sau khi đã viết xong phần của mình.
- Kết quả ghi vào tệp mới, không ghi đè báo cáo các đợt trước.

Phạm vi hẹp hơn đợt 3: chỉ kiểm phần đổi từ bản 3.1 sang bản 4, và E16.

## Prompt cho Codex

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Đây là đợt đối chiếu thứ tư. Ở đợt 3, bạn đã viết DOI_CHIEU_CODEX_V3.md.

Nhiệm vụ:
- Kiểm mục 16 của NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md.
- Kiểm bảng "Bản 3.1 → bản 4" trong DE_CUONG_BAN_MOI.md.
- Kiểm các điểm trong mục 6 của DOI_CHIEU_CODEX_V3.md đã được xử lý đúng chưa.

Bản 3.1 nằm ở _luu_tru_claude/2026-12-17-ban-3.1/. Coi mọi nhận định là chưa được xác minh cho tới khi bạn tự mở nguồn.

Giới hạn:
- Không sửa Word, đề cương, bản ghi, mã nguồn hay tệp kết quả nào.
- Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V4.md ở thư mục gốc.
- Không đọc hoặc sao chép nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng C4.
- Nếu chạy lại scan-decrypt-passthrough.mjs, chép decrypt-passthrough-scan.json sang thư mục riêng trước, khôi phục sau khi chạy, và báo lệnh đã chạy. Không chạy WP hay WPM.

Việc 1 – Tệp và thao tác (mục 16 của bản ghi):
- Tính lại SHA-256 các tệp trong mục 16 và so với bản ghi.
- Kiểm bản sao bản 3.1 và bản sao E14 trùng mã băm đã công bố ở đợt 3.
- Xác nhận init-rbac.js vẫn là FDC52FA7E4B319DC và dòng cuối security-events.jsonl vẫn là SEC22 lúc 12:24:05.969Z.
- Rà tệp có mtime sau 21:14 ngày 17/12/2026 (trừ node_modules), liệt kê tệp nào mục 16 không nhắc tới.

Việc 2 – E16 và script bản 2:
- So scan-decrypt-passthrough.mjs với bản 1 trong MongoDB/scripts/security/_archive_ban_truoc/.
- Kiểm phép so byte và subtype: dùng `value.buffer.subarray(0, value.position)` có lấy đúng toàn bộ payload với bson 7.3.2 không.
- Đếm lại từ JSON: mỗi nhánh 256 dòng, 245 PASSTHROUGH_IDENTICAL, 11 ERROR, mọi dòng PASSTHROUGH có inputSha256 = outputSha256 và outputSubtype = 6.
- Kiểm thay đổi ở lib/probe-common.mjs chỉ là chú thích.

Việc 3 – Quyết định 10 mới:
- Mở MongoDB/benchmark/scripts/statistical-analysis.mjs và lib/inferential.mjs.
- Xác nhận −3,327 / −3,92 / −4,928% là trung vị qua 16 tổ hợp của % thay đổi throughput trung bình theo lượt (hoặc chỉ ra chỗ sai).
- Kiểm câu "thứ tự RBAC/TLS đảo giữa hai đại lượng" và mức chênh "0,6–0,9 điểm %".

Việc 4 – Mở đúng nguồn và kết luận Khớp / Lệch / Không xác minh được cho từng dòng của bảng "Bản 3.1 → bản 4". Chú ý:
- Bảng rủi ro C.5 mới: cột, mức bằng chứng, hai dòng mới (key vault backup, thông báo lỗi), dòng TLS.
- Câu về keyId ở byte 1–16 của blob FLE1 và việc explicit decrypt không biết blob thuộc trường nào: có tài liệu MongoDB hoặc spec nào xác nhận không (ghi URL).
- Danh sách 6 ý của Antigravity mà Claude không nhận: Claude có đúng không.

Việc 5 – Tìm trong đề cương bản 4, ngoài bảng "Thay đổi qua các bản":
- "trả lại nguyên" gán cho kết quả của script, không phải lời của CVE.
- "14/14" dùng cho riêng WPM2–WPM5.
- "mọi tài khoản còn quyền ghi".
- "trung bình từng lượt" cho bảng kiểm định throughput.
- Mọi câu nói DEK riêng theo trường tự chặn được tráo.

Đầu ra trong DOI_CHIEU_CODEX_V4.md:
1. Bảng: Mã | Nhận định hoặc thao tác | Vị trí | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả | Đề xuất sửa.
2. Bảng xử lý các điểm ở mục 6 của DOI_CHIEU_CODEX_V3.md.
3. Danh sách tệp thay đổi sau 21:14 mà bản ghi bỏ sót, nếu có.
4. Danh sách lệnh bạn đã chạy và tệp bạn đã ghi.
5. Kết luận: còn điểm nào chặn việc viết Chương 4–5 không (tối đa 5).
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao. Đây là đợt phản biện thứ tư. Ở đợt 3, bạn đã viết DOI_CHIEU_ANTIGRAVITY_V3.md.

Đọc theo thứ tự:
1. DOI_CHIEU_ANTIGRAVITY_V3.md.
2. DE_CUONG_BAN_MOI.md bản 4, nhất là bảng "Bản 3.1 → bản 4" và danh sách ý không được nhận ngay dưới bảng.
3. NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md, mục 16.
4. MongoDB/scripts/security/run-c5-write-probes.mjs, run-c5-privileged-write-probes.mjs, scan-decrypt-passthrough.mjs.
5. MongoDB/benchmark/extension/security-write-probes/decrypt-passthrough-scan.json (E16).

Giới hạn:
- Không đọc DOI_CHIEU_CODEX_V4.md cho tới khi viết xong phần của mình.
- Không sửa tệp nào. Chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY_V4.md.
- Không đọc nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng C4 và không chạy lệnh ghi dữ liệu trên lab.
- Khi nêu tên collection, role, phép thử hay giá trị, mở mã nguồn để kiểm trước. Ở đợt 3 có nhiều tên không khớp lab, liệt kê ở cuối bảng "Bản 3.1 → bản 4".

Việc 1 – Với từng ý ở DOI_CHIEU_ANTIGRAVITY_V3.md, đánh giá bản 4 đã xử lý đủ / một phần / chưa / không nhận. Với các ý Claude không nhận, nói rõ bạn đồng ý hay không, kèm dòng mã nguồn.

Việc 2 – Bảng rủi ro C.5 bản 4:
- Mức bằng chứng có trung thực không?
- Cách chia cột có còn chỗ đặt sai không?
- Lập luận về keyId và DEK riêng theo trường ở phần "Diễn giải WPM" có đứng được trước hội đồng không?

Việc 3 – Đoạn mạch kể 5.2/5.4 bản 4 (ở cuối mục "Những chỗ phải cập nhật khi viết"): còn câu nào nói quá, hoặc tự hạ đóng góp không? Đề xuất sửa trong tối đa 120 chữ.

Việc 4 – Quyết định 10 bản 4: chú thích về thứ tự RBAC/TLS đã đủ để hội đồng không nghi chọn số chưa?

Việc 5 – Ba câu hỏi bảo vệ mới mà hội đồng dễ hỏi nhất về Chương 5, mỗi câu kèm nguồn trong lab và gợi ý trả lời.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY_V4.md:
1. Bảng xử lý các góp ý của đợt 3 (Việc 1).
2. Nhận xét bảng rủi ro và lập luận DEK (Việc 2).
3. Đoạn mạch kể đề xuất (Việc 3).
4. Nhận xét Việc 4.
5. Ba câu hỏi bảo vệ (Việc 5).
6. Kết luận: còn điểm nào chặn việc viết Chương 4–5 không.
```

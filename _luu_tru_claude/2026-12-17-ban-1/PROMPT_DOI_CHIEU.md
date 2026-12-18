# Prompt đối chiếu công việc của Claude (17/12/2026)

Thứ tự đề xuất: chạy Codex và Antigravity song song, mỗi bên một phiên riêng. Antigravity chỉ đọc báo cáo của Codex sau khi đã viết xong nhận xét của mình. Một người trong nhóm giữ quyền quyết định sửa gì.

## Prompt cho Codex

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Nhiệm vụ của bạn là đối chiếu độc lập mọi việc Claude đã làm ngày 17/12/2026. Thư mục không dùng git, nên hãy dùng bản ghi NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md làm danh sách cần kiểm. Coi mọi nhận định trong bản ghi và trong DE_CUONG_BAN_MOI.md là chưa được xác minh cho tới khi bạn tự mở nguồn.

Giới hạn:
- Không sửa CSDLNC_MongoDB_Security_v3.0.docx, DE_CUONG_BAN_MOI.md, bản ghi, mã nguồn hay bất kỳ tệp kết quả nào.
- Chỉ ghi vào tệp mới DOI_CHIEU_CODEX.md ở thư mục gốc.
- Nếu cần chạy lại một lệnh trên lab, trước hết chép tệp kết quả mà lệnh đó sẽ ghi đè sang một thư mục riêng, rồi khôi phục sau khi chạy. Báo rõ mọi lệnh đã chạy.

Việc 1 – Tệp và thao tác (mục 2–5 của bản ghi):
- Tính lại SHA-256 và so với mã băm trong bản ghi.
- Kiểm tra attack-matrix/attack-matrix.json hiện tại trùng bản trong _archive/2026-12-17-truoc-sua-hr_staff/ và có generatedAt 2026-11-26T20:38:22.788Z.
- Đọc MongoDB/docker/shared/init-rbac.js. Xác nhận chỉ nhánh hardened của hr_staff thay đổi đúng như mô tả, và nhánh C0–C4 giữ nguyên.
- Rà toàn bộ thư mục MongoDB (trừ node_modules) để tìm tệp sửa ngày 17/12/2026 mà bản ghi không nhắc tới.
- Đọc MongoDB/scripts/security/run-c5-write-probes.mjs. Kiểm tra mỗi phép thử WP1–WP5 thực sự đo đúng điều bản ghi nói, rằng canary được xóa hết, và script không ghi vào tệp kết quả SEC hay ma trận tấn công.

Việc 2 – Kết quả kiểm thử:
- So security-test-results-C5.json hiện tại với bản trong _archive về số test và trạng thái từng test.
- So c5-write-probes.json hiện tại với bản trong _archive, kiểm tra đúng ACCEPTED/REJECTED như bản ghi.
- Kiểm tra attack-matrix-c5-sau-sua/attack-matrix.json là 9/9 và có checksum dataset 78dec25ca9ceb4b4….
- Lab C5 đang chạy. Nếu chạy lại run-c5-write-probes.mjs thì sao lưu c5-write-probes.json trước. Xác nhận 0/5 lỗ hổng và số employee giữ ở 10.000.

Việc 3 – Nhận định N1–N14 ở mục 6 của bản ghi: với mỗi nhận định, mở đúng tệp nguồn, ghi đường dẫn và dòng, khóa JSON hoặc cột CSV, rồi kết luận Khớp, Lệch hoặc Không xác minh được. Riêng N1, tự trích văn bản hai tệp .docx. Riêng N3, đối chiếu số trang với Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.pdf nếu bố cục giống nhau. Riêng N12, chỉ kiểm tra cấu hình; không dựng C4 nếu nhóm chưa đồng ý.

Việc 4 – Số liệu trong DE_CUONG_BAN_MOI.md: đối chiếu mọi con số ở phần A, phần B (cột số liệu và cột vị trí mục, bảng, trang trong v3.0), bảng "Nội dung đang lặp" và phần C.1–C.5 với v3.0 và với CSV/JSON trong MongoDB/benchmark. Giữ nguyên đơn vị và cách viết số của nguồn.

Đầu ra trong DOI_CHIEU_CODEX.md:
1. Bảng: Mã | Nhận định hoặc thao tác | Vị trí trong đề cương hoặc bản ghi | Nguồn đã mở (đường dẫn + dòng/khóa/cột) | Kết quả (Khớp / Lệch / Không xác minh được) | Đề xuất sửa.
2. Danh sách tệp bị thay đổi mà bản ghi bỏ sót, nếu có.
3. Danh sách lệnh bạn đã chạy và tệp bạn đã ghi.
4. Tối đa 5 vấn đề cần nhóm quyết định, xếp theo mức ảnh hưởng tới bản nộp.
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao. Hãy kiểm tra công việc Claude làm ngày 17/12/2026 cho báo cáo về bảo mật MongoDB trong hệ SecureHR. Đọc theo thứ tự: NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md, DE_CUONG_BAN_MOI.md, CSDLNC_MongoDB_Security_v3.0.docx, rồi các tệp mã và kết quả mà hai tài liệu đầu dẫn tới. Không đọc DOI_CHIEU_CODEX.md cho tới khi đã viết xong phần nhận xét của mình. Không sửa bất kỳ tệp nào; chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY.md.

Việc 1 – Tính đúng của phép thử và của bản sửa C5:
- WP1–WP5 trong MongoDB/scripts/security/run-c5-write-probes.mjs có chứng minh đúng điều được kết luận không? Xét cả trường hợp WP1 sinh byte đầu ngẫu nhiên.
- Bỏ insert/update trên employees của hr_staff ở C5 (MongoDB/docker/shared/init-rbac.js) có đủ không, hay còn đường tấn công khác? Xét hr_manager, auditor, application_user, quyền trên view và key vault, update kiểu pipeline, aggregation có $merge/$out.
- Việc hr_staff chỉ còn đọc có hợp lý với nghiệp vụ trong Bảng 3.3 của v3.0 không?
- Kết luận "RCBD không cần chạy lại" có đúng không?

Việc 2 – Đối chiếu tài liệu chính thức đúng phiên bản (MongoDB 8.0.13, Node.js driver 7.5.0, mongodb-client-encryption 7.2.1, libmongocrypt). Với mỗi khẳng định sau, ghi nguồn, phiên bản, mục hoặc URL, và kết luận Đúng / Sai / Chưa đủ nguồn:
(a) findAndModify cần quyền find;
(b) $jsonSchema với bsonType binData không kiểm tra được subtype hay ciphertext có hợp lệ không;
(c) ClientEncryption.decrypt trả lại nguyên giá trị BinData subtype 6 không nhận ra, thay vì báo lỗi;
(d) ciphertext CSFLE explicit không gắn với tên trường hay document;
(e) MongoDB cache thông tin user/role nên kiểm tra custom role không tốn thêm đáng kể (mục 6.3 của v3.0);
(f) mặc định TLS của MongoDB 8.0, và disabledProtocols TLS1_0,TLS1_1 có thay đổi gì không;
(g) các khẳng định về Queryable Encryption ở mục 3.7.2 và 6.8 của v3.0 (tính năng theo phiên bản, rò rỉ, yêu cầu replica set).

Việc 3 – Lập luận trong DE_CUONG_BAN_MOI.md, phần C.1–C.5: cách diễn đạt đề xuất cho chênh lệch RBAC +4,04% so với +0,76%, phạm vi của kết quả C5, giới hạn của thí nghiệm QE, và nhãn thống kê. Mỗi đề xuất có được dữ liệu hỗ trợ không, có chỗ nào quá dè dặt hoặc quá mạnh không?

Việc 4 – Cấu trúc đề cương: sáu chương, RQ1–RQ3, tên Chương 4 mới, việc giữ lý thuyết ở Chương 2. Chỉ ra những chỗ dễ bị trừ điểm. Tham khảo cách dẫn từ yêu cầu dữ liệu đến kiểm chứng trong C:\Users\hoang\Downloads\CH14CSDLNC_HoanThien_v2.docx, nhưng không lấy nội dung kỹ thuật Cassandra làm bằng chứng cho MongoDB.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY.md:
1. Tối đa 5 vấn đề đáng trừ điểm. Mỗi vấn đề ghi: vị trí (tệp, mục, dòng), bằng chứng đã xem, mức ảnh hưởng, câu sửa đề xuất, và đã kiểm tới đâu.
2. Bảng kết luận cho các khẳng định (a)–(g), kèm nguồn.
3. 5 câu hỏi bảo vệ bám vào kết quả thực tế. Mỗi câu kèm nguồn và gợi ý những ý cần có trong câu trả lời.
4. Sau khi viết xong ba phần trên: đọc DOI_CHIEU_CODEX.md nếu đã có, và ghi riêng những chỗ hai bên bất đồng.
```

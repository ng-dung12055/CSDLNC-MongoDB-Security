# Prompt đối chiếu đợt 8 (18/12/2026)

Đợt 8 kiểm các phần chưa ai đối chiếu và bản Word ghép hoàn chỉnh:
- CHUONG_1_BAN_THAO.md (SHA-256 bắt đầu bằng 85B6521ED60581E6)
- CHUONG_2_BAN_THAO.md (B09B97E5B70BD177)
- PHAN_DAU_CUOI_BAN_THAO.md (956A42447E2103A1): lời mở đầu, kết luận, khuyến nghị, hạn chế, hướng phát triển, phụ lục
- TAI_LIEU_VA_VIET_TAT.md (66CFD15EB87F2E10): 66 tài liệu tham khảo và các thay đổi ở bảng chữ viết tắt
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi.docx (28C81F13A4F74E0F) và bản .pdf đi kèm (137 trang)

Cách chạy:
- Codex và Antigravity chạy song song, mỗi bên một phiên riêng. Mỗi bên chỉ dán khối prompt của mình.
- Codex chỉ nhận phần số liệu, đường dẫn, lệnh, cấu hình phụ lục, thông tin thư mục của tài liệu tham khảo, và so bản Word với bản thảo. Phần lập luận, lý thuyết MongoDB, phân quyền, tấn công và trình bày giao cho Antigravity.
- Kết quả ghi vào tệp mới, không ghi đè báo cáo các đợt trước.

## Prompt cho Codex

```text
Mở thư mục D:\Ths\CSDLNCV2. Đây là báo cáo môn Cơ sở dữ liệu nâng cao về đo hiệu năng MongoDB trong lab cục bộ. Nhiệm vụ: đối chiếu số liệu, đường dẫn và cấu hình trong phần đầu, phần cuối và phụ lục với bản thảo các chương và tệp nguồn, rồi so bản Word ghép với bản thảo.

Giới hạn:
- Chỉ đọc. Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V8.md ở thư mục gốc. Không mở và không lưu lại tệp .docx bằng Word hay WPS; đọc bằng python-docx, pandoc hoặc giải nén XML.
- Không mở MongoDB/.env, MongoDB/keys/, MongoDB/certs/.
- Không dựng container, không chạy script đo, không chạy npm. Chỉ chạy lệnh đọc và tính lại số.
- Coi mọi con số trong bản thảo là chưa được xác minh cho tới khi bạn tự mở nguồn.

Việc 1 – Số liệu ở lời mở đầu và kết luận (PHAN_DAU_CUOI_BAN_THAO.md dòng 1–76):
- Liệt kê mọi con số và mọi câu dạng "x/y" (15/15, 6/9, 22/22, 9/9, 0/16, 3/64...), phần trăm, hệ số (×153,97...), thời gian.
- Với mỗi số, tìm chỗ tương ứng trong CHUONG_3 đến CHUONG_6_BAN_THAO.md và ghi Khớp / Lệch. Nếu chương không có số đó, mở tệp kết quả trong MongoDB/benchmark/ để kiểm.
- Kiểm riêng: các câu dẫn "Bảng x.y", "mục x.y" có trỏ đúng nội dung không.

Việc 2 – Phụ lục A và B (PHAN_DAU_CUOI_BAN_THAO.md dòng 78–174):
- Ví dụ PL.1 so với MongoDB/docker/c4/compose.yml. Ghi chú nói bản rút gọn chỉ bỏ healthcheck, tên container và chính sách khởi động lại: có đúng như vậy không, có dòng nào bị sửa nghĩa không?
- Ví dụ PL.2 (mongod.conf của C3 và C4) so với MongoDB/docker/c3/mongod.conf và c4/mongod.conf.
- Ví dụ PL.3 và PL.4: từng lệnh npm run có trong MongoDB/package.json không, chú thích bên phải có đúng việc mà script đó làm không. Các lệnh node scripts/... có tồn tại tệp không.
- Bảng PL.1: từng đường dẫn có tồn tại không, có đúng là tệp kết quả của lượt đó không. Đường dẫn tính từ MongoDB/benchmark/, riêng E1-SEC ghi đường dẫn đầy đủ (MongoDB/docs/...). Chú thích của Bảng PL.1 có mô tả đúng quy ước này không?
- Câu "nếu cổng 27017 đang bị dùng, đặt biến MONGO_HOST_PORT": biến này có trong compose.yml không, mặc định là bao nhiêu?

Việc 3 – Chương 1 và 2, chỉ phần số và đường dẫn:
- CHUONG_1_BAN_THAO.md: Bảng 1.1 so với MongoDB/docker/shared/init-rbac.js và init-auth-basic.js. Chỉ kiểm cột C0–C1, C2–C3, C4 có đúng quyền ghi trong tệp không; cột "Cần giá trị rõ?" là giả định, bỏ qua. Bảng 1.2: các mục ở cột "Trả lời ở mục" có tồn tại và đúng nội dung không.
- CHUONG_1_BAN_THAO.md dòng 76–107: các con số trích từ công trình khác (67.725.641 địa chỉ IP, 12.276 dịch vụ NoSQL, 278 honeypot...). Nếu có mạng, mở bài gốc theo DOI trong TAI_LIEU_VA_VIET_TAT.md và kiểm. Nếu không mở được, ghi Không xác minh được.
- CHUONG_2_BAN_THAO.md: Bảng 2.1 (kiểu BSON và ví dụ) so với dữ liệu sinh ra trong MongoDB/scripts/lib/dataset.mjs; cột "Nơi kiểm chứng" của Bảng 2.4 và 2.6 có trỏ đúng mục, đúng mã SEC, A, K, RS không.

Việc 4 – Tài liệu tham khảo (TAI_LIEU_VA_VIET_TAT.md):
- Mỗi số [1]–[66] có được trích ít nhất một lần trong bản thảo không, có số nào được trích mà không có trong danh mục không.
- Nếu có mạng: với các bài báo, kiểm tác giả, năm, tên hội nghị hoặc tạp chí, tập, trang, DOI. Với các trang tài liệu MongoDB, kiểm URL /docs/v8.0/ còn mở được và đúng tiêu đề. Nếu không có mạng, chỉ kiểm định dạng thống nhất và ghi rõ là chưa kiểm trực tuyến.

Việc 5 – Bản Word so với bản thảo (Bao_cao_CSDLNC_MongoDB_Security_BanMoi.docx):
- Tự trích văn bản Word và so với bản thảo Chương 1–6 và phần đầu, cuối (bỏ phần "Ghi chú cho nhóm"). Báo cáo đoạn nào thiếu, thừa hoặc khác chữ. Mã bằng chứng [E1] trong bản thảo được đổi thành (E1) trong Word; đó là chủ ý.
- Mọi con số trong bảng của bản thảo có xuất hiện đúng trong bảng tương ứng của Word không. Kiểm riêng Bảng 4.2–4.11, 5.6–5.12, 6.1–6.7.
- Số bảng, số hình, số ví dụ liên tục trong từng chương; mỗi bảng và hình được nhắc trong văn bản ít nhất một lần.
- Tìm chữ còn sót: "CẦN KIỂM CHỨNG", "v3.0", "Claude", "Codex", "Antigravity", "{{", "**", dấu backtick, "Error!".
- Mở bản PDF đi kèm: số trang ở mục lục và danh mục bảng, hình có khớp trang thật không (lấy mẫu ít nhất 20 mục).

Việc 6 – Câu nói chắc hơn bằng chứng trong các phần được giao, hoặc số bị làm tròn khác giữa hai chỗ.

Đầu ra trong DOI_CHIEU_CODEX_V8.md:
1. Bảng: Mã | Phần hoặc bảng | Số hoặc nhận định | Nguồn đã mở (đường dẫn + dòng/khóa) | Khớp / Lệch / Không xác minh được | Đề xuất sửa.
2. Bảng riêng cho Việc 5: Vị trí trong Word | Bản thảo | Word | Ghi chú.
3. Bảng riêng cho Việc 4: Số | Lỗi định dạng hoặc thông tin sai | Đề xuất sửa.
4. Lệnh đã chạy và tệp đã ghi.
5. Kết luận: lỗi phải sửa trước khi nộp (tối đa 8).
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao đọc bản báo cáo hoàn chỉnh trước buổi bảo vệ. Đây là đợt phản biện thứ tám. Ở đợt 7, bạn đã viết DOI_CHIEU_ANTIGRAVITY_V7.md.

Đọc theo thứ tự:
1. DE_CUONG_BAN_MOI.md: phần "Quyết định đã chốt", bảng câu hỏi nghiên cứu, hàng Chương 1, Chương 2 và phần đầu cuối ở phần A và B.
2. CHUONG_1_BAN_THAO.md và CHUONG_2_BAN_THAO.md, kể cả "Ghi chú cho nhóm" (phần ghi chú không đưa vào Word).
3. PHAN_DAU_CUOI_BAN_THAO.md và TAI_LIEU_VA_VIET_TAT.md.
4. Bao_cao_CSDLNC_MongoDB_Security_BanMoi.pdf, đọc toàn bộ. Dùng để kiểm trình bày và mạch của cả báo cáo.
5. Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx: chỉ để so hình thức (bìa, phiếu chấm, mục lục, danh mục, font, chú thích, bảng).

Giới hạn:
- Không đọc DOI_CHIEU_CODEX_V8.md cho tới khi viết xong phần của mình.
- Không sửa tệp nào, không mở rồi lưu lại tệp .docx. Chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY_V8.md.
- Không đọc nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng container, không chạy lệnh nào trên MongoDB.
- Khi nêu tên, số hoặc dòng mã, mở tệp để kiểm trước. Khi nhận xét về tài liệu MongoDB, mở trang /docs/v8.0/ tương ứng nếu có mạng; nếu không, ghi rõ là chưa kiểm trực tuyến.

Việc 1 – Chương 1:
- Bài toán SecureHR, ba trường nhạy cảm và năm vai trò có được đặt ra rõ, đủ để người đọc hiểu vì sao phải đo không?
- Bảng 1.1: cột "Cần giá trị rõ?" là giả định nghiệp vụ của nhóm. Giả định này có hợp lý cho một hệ nhân sự không? Có vai trò nào nên đổi không?
- RQ1–RQ3 và H1–H2 (gom lại từ RQ1–RQ8, H1–H6 của v3.0, không đăng ký trước): cách viết hiện tại có trung thực về việc giả thuyết được đặt sau không? Có câu hỏi nào không được trả lời ở chương sau không?
- Mục 1.3: các công trình được tóm tắt có đúng ý bài gốc không (nếu có mạng, mở ít nhất [19], [22], [38], [39], [45], [46], [47], [48])? Bảng 1.3 có đánh giá công bằng các công trình khác không? Khoảng trống ở 1.3.4 có nói quá không?
- Mục 1.4.3 (đóng góp): có đóng góp nào nói quá hoặc chưa được kết quả chứng minh không?
- Nghị định 356/2025/NĐ-CP được dùng thay Nghị định 13/2023/NĐ-CP. Cách dẫn và cách xếp loại dữ liệu có đúng không? Nếu biết có văn bản sửa đổi sau đó, nêu ra.

Việc 2 – Chương 2:
- Từng khẳng định về MongoDB 8.0 có đúng không: BSON và Binary subtype 6, WiredTiger và encryption at rest chỉ có ở Enterprise, query planner và explain, transaction trên standalone, write concern và read concern, privilege nhỏ nhất ở mức collection, SCRAM và X.509, TLS, ghi log so với auditing, $where/$function/$accumulator, ba lớp mã hóa, CSFLE deterministic và randomized, Queryable Encryption, schema validation, rewrapManyDataKey.
- Câu "bypassDocumentValidation nằm trong role dbAdmin và restore" suy ra từ tài liệu, chưa thử trong lab. Có đúng không? Báo cáo đã nói đủ rõ là chưa thử chưa?
- Bảng 2.4 (T1–T9) và Bảng 2.6: có mối đe dọa quan trọng nào bị bỏ sót, hoặc ô "nơi kiểm chứng" nào trỏ tới một kiểm thử không thật sự kiểm điều đó không?
- Hình 2.1 (lấy từ bản mẫu) và Hình 2.2 (vẽ mới, hinh_moi/hinh_2_2_phong_ve_nhieu_lop.png): đúng không, in đen trắng có đọc được không?
- Chương 2 có đủ "nâng cao" cho môn học không, hay chỉ liệt kê tính năng? Phần nào nên rút, phần nào thiếu?

Việc 3 – Lời mở đầu, kết luận, khuyến nghị, hạn chế, hướng phát triển:
- Kết luận có trả lời đúng RQ1–RQ3 và H1–H2 không, có nói mạnh hơn Chương 4–6 không?
- Khuyến nghị có dựa trên kết quả không, có khuyến nghị nào vượt phạm vi đã đo không?
- Mục hạn chế có đầy đủ không (thứ tự chạy, hai máy, một mongod standalone, CMK cục bộ, phép thử TLS chưa làm...)? Có hạn chế nào lặp lại nhiều lần đến mức làm báo cáo trông yếu hơn thực tế không?
- Phụ lục A–C có đủ để người khác chạy lại không? Có lộ thông tin không nên đưa vào báo cáo không?

Việc 4 – Bản Word so với mẫu DinhDang:
- Bìa, phiếu chấm, mục lục, danh mục bảng, danh mục hình, bảng chữ viết tắt, font, cỡ chữ, lề, giãn dòng, kiểu tiêu đề, chú thích bảng và hình: chỗ nào khác mẫu?
- Bìa ghi "tháng 10 năm 2026" trong khi thí nghiệm mới nhất chạy ngày 17/12/2026. Bản Word thêm số trang ở chân trang (mẫu không có). Báo cáo dài 137 trang (mẫu 95). Cho ý kiến từng điểm.
- Trang nào có bảng bị cắt, chữ tràn lề, khoảng trắng lớn, chú thích tách khỏi bảng hoặc hình, hình quá nhỏ để đọc? Ghi số trang PDF.
- Bảng chữ viết tắt: có từ viết tắt nào dùng trong bài mà thiếu, hoặc có mà không dùng?
- Tài liệu tham khảo: kiểu trích dẫn có thống nhất không? Có nên tách tài liệu MongoDB ra nhóm riêng không?

Việc 5 – Mạch của cả báo cáo (đọc PDF từ đầu đến cuối):
- Người đọc có đi được từ bài toán (Chương 1) qua giới hạn A3 (Chương 4) tới C5 (Chương 5) và phần mở rộng (Chương 6) không? Chỗ nào bị đứt?
- Phần nào lặp giữa các chương và nên cắt để rút số trang? Đề xuất cụ thể, ước số trang tiết kiệm được.
- Thuật ngữ nào chưa được giải thích ở lần đầu xuất hiện? Thuật ngữ nào dùng không thống nhất (ví dụ "control", "lớp", "cấu hình")?
- Sau đợt 7, Chương 3–6 chỉ sửa câu chữ, không đổi số (nhật ký NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md mục 24). Các câu đã sửa có làm sai ý không?

Việc 6 – Năm câu hỏi bảo vệ dễ gặp nhất về toàn bộ báo cáo, nhất là Chương 1–2 và kết luận. Mỗi câu kèm nguồn trong báo cáo và gợi ý trả lời. Không lặp các câu đã nêu ở đợt 4 đến 7.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY_V8.md:
1. Bảng Việc 1 và 2: Mã | Chương và mục | Nhận định | Nguồn đã mở (đường dẫn + dòng/khóa hoặc URL) | Kết quả (Đúng / Sai / Không xác minh được) | Đề xuất sửa.
2. Nhận xét phần đầu, cuối và phụ lục (Việc 3).
3. Bảng Việc 4: Mã | Trang PDF | Vấn đề | So với mẫu | Đề xuất sửa.
4. Nhận xét mạch, lặp và đề xuất rút gọn (Việc 5).
5. Năm câu hỏi bảo vệ (Việc 6).
6. Kết luận: điểm nào chặn việc nộp báo cáo (tối đa 5), và điểm nào chỉ nên sửa nếu còn thời gian.
```

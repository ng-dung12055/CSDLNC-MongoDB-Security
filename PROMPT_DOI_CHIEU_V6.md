# Prompt đối chiếu đợt 6 (17/12/2026)

Đợt 6 kiểm bản thảo Chương 6 (CHUONG_6_BAN_THAO.md, SHA-256 bắt đầu bằng 0B8D88340574D016) và kiểm nhanh các chỗ đã sửa ở Chương 4–5 bản 2.

Cách chạy:
- Codex và Antigravity chạy song song, mỗi bên một phiên riêng. Mỗi bên chỉ dán khối prompt của mình.
- Codex chỉ nhận phần hiệu năng và lưu trữ, vì ở đợt 5 prompt có phần bảo mật bị chặn. Phần rò rỉ tần suất, quản lý khóa và RS01–RS07 giao cho Antigravity.
- Kết quả ghi vào tệp mới, không ghi đè báo cáo các đợt trước.

## Prompt cho Codex

```text
Mở thư mục D:\Ths\CSDLNCV2. Đây là báo cáo môn Cơ sở dữ liệu nâng cao về đo hiệu năng MongoDB trong lab cục bộ. Nhiệm vụ: đối chiếu số liệu hiệu năng và lưu trữ trong bản thảo với tệp JSON/CSV nguồn.

Giới hạn:
- Chỉ đọc. Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V6.md ở thư mục gốc.
- Không mở MongoDB/.env, MongoDB/keys/, MongoDB/certs/.
- Không dựng container, không chạy script đo. Chỉ chạy lệnh đọc và tính lại số.
- Coi mọi con số trong bản thảo là chưa được xác minh cho tới khi bạn tự mở nguồn.

Việc 1 – Bảng 6.1 và lời văn mục 6.1.1–6.1.2 của CHUONG_6_BAN_THAO.md:
- Nguồn: MongoDB/benchmark/extension/encrypted-query/encrypted-query.json (khóa rows, queryPlans, storage) và MongoDB/benchmark/scripts/run-encrypted-query.mjs.
- Kiểm từng ô của bảng, kích thước index trong ghi chú, và các hệ số ×1,16; ×1,33; ×153,97; +82,7%; +104,1%.
- Kiểm cách tính CI95 (phân phối t trên 5 trung bình theo lần lặp) bằng cách đọc mã.
- Kiểm thiết kế đo: số lần lặp, số thao tác, warm-up, thứ tự P, D, H, R.

Việc 2 – Bảng 6.5 (mục 6.3.3):
- Nguồn: MongoDB/benchmark/extension/replica-qe/replica-qe.json, khóa writeConcern; MongoDB/benchmark/scripts/run-replica-qe.mjs, hàm measure và đoạn 343–353.
- Kiểm 2.500 thao tác, payload 200 byte, thứ tự đo, hệ số 7,4 của p50.

Việc 3 – Bảng 6.6 (mục 6.4.1–6.4.2), trừ hàng cuối của bảng:
- Nguồn: replica-qe.json, khóa seed, insertLatency, equality, range, storage; run-replica-qe.mjs đoạn 196–252.
- Kiểm từng ô và quy đổi MB = 10^6 byte.
- Tính lại ×2,0; ×5,3; khoảng 210 lần; 17,47 lần; 68.626.732 và 3.928.944 byte; 163.150 document; 1.501,3 document khớp trung bình.
- Kiểm câu "hai số này không phải dung lượng trên đĩa" và câu về thứ tự đo P, D, QE ngay sau pha nạp.

Việc 4 – Cách đo thời gian trong run-replica-qe.mjs:132–149:
- Mục 6.3.2 nói 45,6 / 110,3 / 121,4 ms gồm cả thời gian mở kết nối mới và chu kỳ thăm dò 50 ms, nên không phải độ trễ sao chép. Đọc mã và cho biết câu này đúng không.

Việc 5 – Số lặp lại trong Bảng 6.7 (cột Căn cứ và Đánh đổi) và tiểu kết 6.5 có khớp Bảng 6.1, 6.5, 6.6 không.

Việc 6 – Kiểm nhanh phần hiệu năng của bản 2 (CHUONG_4_BAN_THAO.md mục 4.2–4.3, CHUONG_5_BAN_THAO.md mục 5.3 và 5.4.1):
- Mở lại DOI_CHIEU_CODEX_V5.md. Với mỗi mục bạn từng ghi Lệch hoặc đề xuất sửa, cho biết bản 2 đã sửa đúng chưa.
- Kiểm bảng tách mới 4.8 (độ trễ) và 4.9 (throughput): có ô nào bị chép sai khi tách không.

Việc 7 – Tìm trong CHUONG_6_BAN_THAO.md các câu suy ra nhân quả từ số đo mô tả, hoặc suy rộng ra ngoài 10.000 document và một máy.

Đầu ra trong DOI_CHIEU_CODEX_V6.md:
1. Bảng: Mã | Mục hoặc bảng | Số | Nguồn đã mở (đường dẫn + dòng/khóa) | Khớp / Lệch / Không xác minh được | Đề xuất sửa.
2. Bảng riêng cho Việc 6: Mã ở V5 | Đã sửa đúng / Chưa / Sửa sai.
3. Lệnh đã chạy và tệp đã ghi.
4. Kết luận: lỗi số liệu phải sửa trước khi đưa vào Word (tối đa 8).
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao đọc bản thảo trước buổi bảo vệ. Đây là đợt phản biện thứ sáu. Ở đợt 5, bạn đã viết DOI_CHIEU_ANTIGRAVITY_V5.md.

Đọc theo thứ tự:
1. DE_CUONG_BAN_MOI.md: phần "Quyết định đã chốt", bảng câu hỏi nghiên cứu, hàng Chương 6 ở phần A, ghi chú G và mục C.3.
2. CHUONG_6_BAN_THAO.md, kể cả phần "Ghi chú cho nhóm" (phần này không đưa vào Word).
3. CHUONG_5_BAN_THAO.md, mục 5.4.3 và 5.5; CHUONG_4_BAN_THAO.md, mục 4.5. Dùng để kiểm chỗ nối.

Giới hạn:
- Không đọc DOI_CHIEU_CODEX_V6.md cho tới khi viết xong phần của mình.
- Không sửa tệp nào. Chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY_V6.md.
- Không đọc nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng container, không chạy lệnh nào trên MongoDB.
- Khi nêu tên, số hoặc dòng mã, mở tệp để kiểm trước.

Việc 1 – Đối chiếu phần bảo mật với nguồn, ghi Khớp / Lệch / Không xác minh được:
- Bảng 6.2: MongoDB/benchmark/extension/encrypted-query/encrypted-query.json, khóa leakage; hàm frequencyAttack ở MongoDB/benchmark/scripts/run-encrypted-query.mjs:69–90. Kiểm riêng hai mức đoán mù 5,41% và 5,59%, và 0,02% (2 bản ghi).
- Câu "lương phân bố đều trên 20 mức": MongoDB/scripts/lib/dataset.mjs:24,33.
- Bảng 6.3: MongoDB/benchmark/extension/key-management/key-management.json.
- Bảng 6.4: MongoDB/benchmark/extension/replica-qe/replica-qe.json, khóa security; run-replica-qe.mjs, hàm replicaSetSecurity.
- Mục 6.3.1: MongoDB/docker/rs/compose.yml, docker/rs/mongod.conf, scripts/rs-lab.mjs, scripts/certs/generate-certs.mjs:106–117.
- Hàng cuối Bảng 6.6 (khôi phục salary 0,00%) và các số 10.000 ciphertext, 130.000 tag: replica-qe.json, khóa leakage.

Việc 2 – Ba chỗ Claude sửa so với v3.0. Với mỗi chỗ, cho biết đồng ý hay không và vì sao:
- Tách mức đoán mù thành hai cột.
- Randomized với phụ trợ độc lập là 0,02%, không phải 0,00%.
- Không đọc các thời gian của RS05 như độ trễ sao chép.

Việc 3 – Tài liệu ngoài. Mở trang, ghi URL và trích câu liên quan:
- Write Concern v8.0: w:"majority" bảo đảm gì, và có nói bản ghi chưa chắc đọc được ngay trên mọi secondary không. Chỗ này ở mục 6.3.2 đang để [CẦN KIỂM CHỨNG].
- QE limitations v8.0: QE cần replica set hoặc sharded cluster.
- Compaction: compactStructuredEncryptionData và vai trò của ECOC.
Nếu không mở được trang, ghi "không mở được", không trả lời theo trí nhớ.

Việc 4 – Nói quá và tự hạ đóng góp:
- Liệt kê câu nói quá so với bằng chứng, kèm dòng và đề xuất sửa. Chú ý mục 6.4.2, Bảng 6.7 và tiểu kết 6.5.
- Câu "QE là phương án duy nhất vừa hỗ trợ truy vấn bằng lẫn truy vấn khoảng trên server, vừa không để lộ phân phối tần suất" có đứng được không?
- Hàng `citizenId` của Bảng 6.7 đề xuất deterministic hoặc blind index. Căn cứ có đủ không, và có cần nêu rủi ro mất hoặc lộ khóa HMAC không?
- Liệt kê câu tự hạ đóng góp mà bằng chứng cho phép nói mạnh hơn.

Việc 5 – Mạch lập luận và trình bày:
- Chương 6 có trả lời RQ3 và nối đúng với giới hạn A3 và C5 ở Chương 5 không, hay đọc như một phụ lục rời?
- Phần nào lặp giữa 6.1–6.4 và tiểu kết 6.5?
- Bảng 6.1, 6.2, 6.6, 6.7 có vừa trang A4 dọc không? Nên tách hay bỏ cột nào?
- Thuật ngữ và cách đánh số bảng, hình có thống nhất với Chương 4–5 không?

Việc 6 – Trả lời 4 câu hỏi ở cuối CHUONG_6_BAN_THAO.md, kèm lý do:
1. Có giữ suy luận "khoảng 37% (≈ 1/e)" không? Kiểm luôn phép suy luận này đúng về toán không.
2. Bảng 6.6 có nên bỏ hàng thời gian nạp không?
3. Hàng p95 insert (P = 37,87 ms) nên giữ trong bảng chính hay chuyển phụ lục?
4. Bảng 6.7 nên giữ dạng bảng hay viết thành đoạn văn?

Việc 7 – Kiểm nhanh bản 2 của Chương 4–5: mở DOI_CHIEU_ANTIGRAVITY_V5.md, với mỗi mục OV, UN và V7 có đề xuất sửa, cho biết bản 2 đã sửa đúng chưa.

Việc 8 – Ba câu hỏi bảo vệ dễ gặp nhất về Chương 6, mỗi câu kèm nguồn trong lab và gợi ý trả lời. Không lặp các câu đã nêu ở đợt 4 và 5.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY_V6.md:
1. Bảng Việc 1: Mã | Bảng hoặc mục | Số hoặc nhận định | Nguồn đã mở (đường dẫn + dòng/khóa) | Kết quả | Đề xuất sửa.
2. Ý kiến cho ba chỗ sửa (Việc 2).
3. URL và câu trích (Việc 3).
4. Bảng Việc 4: Mã | Mục | Câu hiện tại | Vấn đề | Đề xuất sửa.
5. Nhận xét mạch và trình bày (Việc 5).
6. Trả lời 4 câu hỏi (Việc 6).
7. Bảng Việc 7: Mã ở V5 | Đã sửa đúng / Chưa / Sửa sai.
8. Ba câu hỏi bảo vệ (Việc 8).
9. Kết luận: điểm nào chặn việc đưa Chương 6 vào Word (tối đa 5).
```

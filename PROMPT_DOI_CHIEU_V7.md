# Prompt đối chiếu đợt 7 (17/12/2026)

Đợt 7 kiểm bản thảo Chương 3 (CHUONG_3_BAN_THAO.md, SHA-256 bắt đầu bằng 4C25966991C9026E), Hình 3.1 mới, và các câu vừa sửa ở Chương 4–5 bản 4.

Cách chạy:
- Codex và Antigravity chạy song song, mỗi bên một phiên riêng. Mỗi bên chỉ dán khối prompt của mình.
- Codex chỉ nhận phần dữ liệu, môi trường và quy trình đo, và chỉ đọc một số dòng của Chương 3, để tránh bị chặn như ở đợt 5. Phần cấu hình, phân quyền và các kịch bản SEC, A giao cho Antigravity.
- Kết quả ghi vào tệp mới, không ghi đè báo cáo các đợt trước.

## Prompt cho Codex

```text
Mở thư mục D:\Ths\CSDLNCV2. Đây là báo cáo môn Cơ sở dữ liệu nâng cao về đo hiệu năng MongoDB trong lab cục bộ. Nhiệm vụ: đối chiếu phần mô tả dữ liệu, môi trường và quy trình đo trong bản thảo Chương 3 với mã nguồn và tệp kết quả.

Giới hạn:
- Chỉ đọc. Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V7.md ở thư mục gốc.
- Trong CHUONG_3_BAN_THAO.md, chỉ đọc dòng 26–71 (Bảng 3.1, mục 3.1.3) và dòng 239–309 (mục 3.4.3 đến 3.4.5). Các phần khác có người khác kiểm.
- Không mở MongoDB/.env, MongoDB/keys/, MongoDB/certs/.
- Không dựng container, không chạy script đo. Chỉ chạy lệnh đọc và tính lại số.
- Coi mọi con số trong bản thảo là chưa được xác minh cho tới khi bạn tự mở nguồn.

Việc 1 – Bảng 3.1 (môi trường hai máy):
- Nguồn: MongoDB/benchmark/evidence/environment-C0.json đến environment-C4.json; MongoDB/benchmark/extension/rcbd/evidence/environment-C4.json.
- Kiểm từng ô: CPU, số nhân và luồng, RAM, hệ điều hành, phiên bản Docker, Compose, MongoDB, Node.js, driver, mongosh, giới hạn container. Kiểm hai máy có cùng image ID không.

Việc 2 – Bảng 3.2 và mục 3.1.3 (dữ liệu):
- Nguồn: MongoDB/scripts/seed/seed.mjs, MongoDB/scripts/lib/dataset.mjs, các tệp trong MongoDB/benchmark/datasets/ và MongoDB/benchmark/extension/*/datasets/.
- Kiểm số document và tên trường của từng collection, seed 20260822, cách chia phòng ban, phân bố lương (20 mức, 15 đến 34 triệu đồng), các index.
- Đếm có bao nhiêu tệp metadata ghi checksum và có đúng là tất cả cùng một giá trị 78dec25c… không. Checksum được tính trước hay sau bước biến đổi dữ liệu ở C4?

Việc 3 – Bảng 3.7 (workload):
- Nguồn: MongoDB/benchmark/scripts/lib/workloads.mjs.
- Với từng workload W1–W10: thao tác được đo, số client, việc nào nằm trong khoảng bấm giờ, việc nào nằm ngoài.
- Kiểm riêng ba câu: chỉ W1, W5, W10 có bước mã hóa trong khoảng đo; chỉ W10 có bước giải mã; W6 chuẩn bị dữ liệu trước khi bấm giờ.

Việc 4 – Mục 3.4.4 (quy trình đo):
- Nguồn: MongoDB/benchmark/scripts/run-benchmark.mjs, run-all.mjs, summarize.mjs, lib/statistics.mjs, bộ lấy mẫu tài nguyên trong lib/, và MongoDB/benchmark/raw/C0 đến C4 (bỏ qua tệp .gitkeep).
- Tự đếm lại từ raw/: 800 lượt; 751.000 quan sát; số lỗi; số lượt không có mẫu docker stats trong cửa sổ đo (bản thảo ghi 350); số cửa sổ ngắn hơn 500 ms (bản thảo ghi 62); mốc bắt đầu và kết thúc của từng cấu hình.
- Trong 350 lượt không có mẫu, bao nhiêu lượt có cửa sổ ngắn hơn 500 ms? Câu "nguyên nhân không chỉ là lượt đo quá ngắn" có đứng được không?
- Kiểm: warm-up chỉ chạy một lần cho mỗi cấu hình; thứ tự workload giống nhau giữa năm cấu hình ở cả 10 lần lặp (Claude mới kiểm lần lặp 1); dãy hồ sơ đích không phụ thuộc cấu hình; dọn dẹp nằm ngoài khoảng đo; công thức throughput; cách tính CI 95%.

Việc 5 – Bảng 3.8 (nguồn gốc), chỉ các dòng E1, E1-VAL, E1-TK, E2, E4, E6, E17:
- Mở tệp kết quả tương ứng, kiểm thời điểm UTC và tên máy. Đường dẫn ở DE_CUONG_BAN_MOI.md, ghi chú G.
- Ghi rõ tệp nào có ghi tên máy, tệp nào không. Ghi chú dưới bảng có phản ánh đúng không?

Việc 6 – Tìm trong các dòng được giao những câu nói chắc hơn bằng chứng, hoặc mô tả thiếu một điểm ảnh hưởng tới cách đọc số đo (ví dụ một bước chuẩn bị nằm trong khoảng đo mà bản thảo không nói).

Đầu ra trong DOI_CHIEU_CODEX_V7.md:
1. Bảng: Mã | Mục hoặc bảng | Số hoặc nhận định | Nguồn đã mở (đường dẫn + dòng/khóa) | Khớp / Lệch / Không xác minh được | Đề xuất sửa.
2. Bảng riêng cho phép đếm ở Việc 4: Chỉ số | Bản thảo | Bạn tính được.
3. Lệnh đã chạy và tệp đã ghi.
4. Kết luận: lỗi phải sửa trước khi đưa vào Word (tối đa 8).
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao đọc bản thảo trước buổi bảo vệ. Đây là đợt phản biện thứ bảy. Ở đợt 6, bạn đã viết DOI_CHIEU_ANTIGRAVITY_V6.md.

Đọc theo thứ tự:
1. DE_CUONG_BAN_MOI.md: phần "Quyết định đã chốt", bảng câu hỏi nghiên cứu, hàng Chương 3 ở phần A và B, ghi chú E, F, G.
2. CHUONG_3_BAN_THAO.md, kể cả phần chuyển sang phụ lục và "Ghi chú cho nhóm" (phần ghi chú không đưa vào Word).
3. hinh_moi/hinh_3_1_kien_truc_lab.png.
4. CHUONG_4_BAN_THAO.md mục 4.1 và 4.4; CHUONG_5_BAN_THAO.md mục 5.1.1 và 5.4.2. Dùng để kiểm chỗ nối.

Giới hạn:
- Không đọc DOI_CHIEU_CODEX_V7.md cho tới khi viết xong phần của mình.
- Không sửa tệp nào. Chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY_V7.md.
- Không đọc nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng container, không chạy lệnh nào trên MongoDB.
- Khi nêu tên, số hoặc dòng mã, mở tệp để kiểm trước.

Việc 1 – Đối chiếu cấu hình với mã nguồn, ghi Khớp / Lệch / Không xác minh được:
- Bảng 3.3 và bốn điểm lưu ý: MongoDB/docker/c0 đến c4 (compose.yml, mongod.conf), MongoDB/docker/shared/. Tự so các tệp mongod.conf: C1 với C2, C2 với C3, C3 với C4.
- Bảng 3.4 và Ví dụ 3.1: MongoDB/docker/shared/init-rbac.js, từng role, từng action.
- Mục 3.3.2: hai mạng Docker, cổng loopback, allowConnectionsWithoutCertificates. Chứng chỉ: chỉ đọc mã sinh ở MongoDB/scripts/certs/generate-certs.mjs.
- Mục 3.3.3 và Ví dụ 3.2: MongoDB/scripts/lib/encryption.mjs. Ví dụ là bản rút gọn; bản rút gọn có làm sai ý mã gốc không?
- Ví dụ PL.1 và các đường dẫn ở Bảng PL.2: tệp có tồn tại không.

Việc 2 – Đối chiếu kịch bản với mã nguồn:
- Bảng 3.5: MongoDB/scripts/security/run-security-tests.mjs. Kiểm tài khoản, thao tác và tiêu chí của SEC01–SEC15. Kiểm câu "script tính PASS khi thao tác báo lỗi, bất kể lỗi gì" và các thông báo lỗi ở MongoDB/docs/CHAPTER_5_RESULTS.md:68–82.
- Bảng 3.6: MongoDB/scripts/security/run-attack-matrix.mjs. Kiểm tác nhân, cách thực hiện và tiêu chí thành công của A1–A9. Kiểm câu "tên control do script gán sẵn". So tên control với trường detail trong MongoDB/benchmark/extension/attack-matrix/attack-matrix.json: có ô nào tên control không khớp lỗi thật không?
- Bảng 3.8, các dòng E1-SEC, E1-SEC', E3, E5, E7, E8, E9, E11, E13, E15, E16: thời điểm và tên máy.

Việc 3 – Hình 3.1:
- Hình có đúng với mã nguồn không: nơi mã hóa và giải mã, nơi giữ CMK, nơi giữ DEK đã bọc, đường nào có TLS?
- So với Hình 4.1 của bản v3.0 (CSDLNC_MongoDB_Security_v3.0.docx): nhận định "hình cũ sai vì vẽ mã hóa và truy cập khóa ở phía MongoDB" có đúng không?
- In đen trắng trên A4 có đọc được không? Có thiếu hoặc thừa thành phần nào không?

Việc 4 – Ba thay đổi ở Chương 4–5 bản 4. Với mỗi chỗ, cho biết đồng ý hay không và vì sao:
- Tên control là do script gán sẵn, đã đối chiếu với bằng chứng (4.4.1).
- A8 được đóng ở C5 nhờ đổi hàm tra cứu của ứng dụng, không phải nhờ cấu hình MongoDB (4.4.4, 5.4.2). Nếu đồng ý, có cần ghi chú thêm cho các con số 6/9 và 9/9 không?
- SEC14 không chứng minh container bị cô lập hoàn toàn về mạng (4.1).

Việc 5 – Nói quá và tự hạ đóng góp:
- Liệt kê câu nói quá so với bằng chứng trong Chương 3, kèm dòng và đề xuất sửa. Chú ý câu "khác biệt giữa hai cấu hình liền kề gắn được với lớp vừa thêm" khi thứ tự chạy cố định.
- Chương 3 nêu nhiều giới hạn. Có giới hạn nào lặp lại hoặc đặt sai chỗ, khiến thiết kế trông yếu hơn thực tế không? Nên gộp hay chuyển câu nào?

Việc 6 – Mạch lập luận và trình bày:
- Chương 3 có trả lời câu hỏi ở đoạn mở đầu không? Người chưa đọc mã có hiểu được C0–C4, SEC, A và W không?
- Phần nào lặp với Chương 4 hoặc Chương 5 và nên cắt?
- Thuật ngữ nào chưa được giải thích ở lần đầu xuất hiện?
- Bảng 3.5, 3.6, 3.8 có vừa trang A4 dọc không? Nên tách hay bỏ cột nào?

Việc 7 – Trả lời 3 câu hỏi ở cuối CHUONG_3_BAN_THAO.md, kèm lý do:
1. Dùng Hình 3.1 mới thay Hình 4.1 của v3.0 được không?
2. Bảng 3.8 (18 dòng) giữ trong chương hay chuyển sang phụ lục?
3. Ví dụ 3.1 và 3.2 giữ trong chương hay chuyển sang phụ lục?

Việc 8 – Ba câu hỏi bảo vệ dễ gặp nhất về Chương 3, mỗi câu kèm nguồn trong lab và gợi ý trả lời. Không lặp các câu đã nêu ở đợt 4, 5 và 6.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY_V7.md:
1. Bảng Việc 1 và 2: Mã | Bảng hoặc mục | Nhận định | Nguồn đã mở (đường dẫn + dòng/khóa) | Kết quả | Đề xuất sửa.
2. Nhận xét Hình 3.1 (Việc 3).
3. Ý kiến cho ba thay đổi (Việc 4).
4. Bảng Việc 5: Mã | Mục | Câu hiện tại | Vấn đề | Đề xuất sửa.
5. Nhận xét mạch và trình bày (Việc 6).
6. Trả lời 3 câu hỏi (Việc 7).
7. Ba câu hỏi bảo vệ (Việc 8).
8. Kết luận: điểm nào chặn việc đưa Chương 3 vào Word (tối đa 5).
```

# Prompt đối chiếu đợt 9 (19/12/2026)

Đợt 9 kiểm bản nộp dự kiến **Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.docx** (SHA-256 bắt đầu bằng 40574820CDCF28B2) và bản .pdf đi kèm (2853636C5D3A63E3, 135 trang).

Từ đợt 8 đến nay có ba nhóm thay đổi:
1. **Nhóm sửa tay bản Word** thành bản v2 (126 trang). Bản v2 hiện nằm ở `_luu_tru_claude/2026-12-19-ban-cu-truoc-nop/`. Khi sửa, nhóm vô tình xóa 2.6, 5.5 Tiểu kết, Khuyến nghị, Hạn chế, đoạn E1-SEC' ở 4.1 và ghi chú Hình 5.3. Nhóm cũng chuyển Bảng 3.8 thành Bảng PL.1.
2. **Claude sửa v2 thành v3** theo một bản nhận xét kiểu giảng viên (20 ý, tóm tắt ở cuối tệp này):
   - khôi phục các mục bị xóa, chép từ bản dựng 18/12;
   - bìa giữ đúng bản DinhDang;
   - vẽ lại Hình 4.1–4.5, 5.1, 5.3, 6.3, 6.4;
   - bỏ số dòng mã khỏi bài;
   - thêm E18 (bootstrap theo khối cho CI cấp lớp của RCBD, không đo thêm).
3. **Đo bổ sung E19** (18/12, 15:37–16:43 UTC, máy Ryzen 5 5500U của benchmark gốc), đưa vào mục 5.4.4 (Bảng 5.14, 5.15) và các đoạn ở 6.1.2, 6.4.2:
   - chi phí view và kiểm đầu vào ở C5;
   - CPU, RAM đo bằng cgroup trên 10 khối RCBD;
   - nhiễu W8/W9 với 2 và 4 CPU;
   - chạy lại E4, E6 theo thứ tự ngẫu nhiên bằng tài khoản ít quyền.

**Bản Word v3 là nguồn chính.** Bản thảo `.md` không còn khớp với Word: chưa có các chỉnh sửa tay của nhóm, E18 và E19. Đừng báo lệch giữa Word và `.md` ở các phần đã liệt kê trên.

Vị trí trong PDF v3 (số trang PDF, tính cả bìa):

| Phần | Trang PDF |
|---|---|
| 2.6 Tiểu kết | 35 |
| Ghi chú Bảng 1.1 | 18 |
| E1-SEC' ở 4.1 | 50–51 |
| Bảng 5.7, ghi chú, Hình 5.1 | 78–79 |
| Đoạn "Workload đồng thời nhiễu hơn" | 81 |
| 5.4.4, Bảng 5.14, 5.15 | 91–94 |
| 5.5 Tiểu kết | 94 |
| E4 chạy lại | 99 |
| E6 chạy lại | 109 |
| Khuyến nghị, Hạn chế, Hướng phát triển | 114–117 |
| E18, E19 ở Bảng PL.1 và bảng tệp bằng chứng | 131–132 |
| Hình mới 4.1 | 53 |
| Hình mới 4.5 | 58 |
| Hình mới 5.3 | 84 |
| Hình mới 6.3 | 99–100 |
| Hình mới 6.4 | 108 |

Tệp tham chiếu:
- `_luu_tru_claude/2026-12-19-ban-cu-truoc-nop/BanMoi_ban_dung_V8_18-12.docx` (947A21C3CFF60EC9): bản dựng 18/12 mà các mục khôi phục được chép từ đó.
- `_luu_tru_claude/2026-12-19-ban-cu-truoc-nop/Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v2.docx` (58EEFE5EB3F79A13): bản nhóm sửa tay.
- Script:
  - `cong_cu/sua_v2_thanh_v3.py`: các sửa trên v2;
  - `cong_cu/them_e19_vao_v3.py`: đưa E19 vào Word, số đọc thẳng từ JSON;
  - `cong_cu/ve_hinh_bao_cao.py`: vẽ hình;
  - `MongoDB/benchmark/scripts/extra/rcbd-block-bootstrap.mjs`, `run-e19.mjs`, `e19-resources-net.mjs`.
- Bằng chứng:
  - `MongoDB/benchmark/extension/reanalysis/rcbd-block-bootstrap.json` (E18);
  - `MongoDB/benchmark/extension/e19/*.json` (E19).
- Nhật ký: `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` mục 26–28.

Cách chạy:
- Codex và Antigravity chạy song song, mỗi bên một phiên riêng, và chỉ dán khối prompt của mình.
- Codex nhận phần số liệu, script, bằng chứng và tính toàn vẹn của Word. Antigravity nhận phần lập luận, phương pháp đo, cách diễn giải và trình bày.
- Kết quả ghi vào tệp mới, không ghi đè báo cáo các đợt trước.

## Prompt cho Codex

```text
Mở thư mục D:\Ths\CSDLNCV2. Đây là báo cáo môn Cơ sở dữ liệu nâng cao về bảo mật và hiệu năng MongoDB trong lab cục bộ. Đọc phần đầu của PROMPT_DOI_CHIEU_V9.md (trước "## Prompt cho Codex") để biết những gì đã thay đổi và vị trí của chúng trong PDF. Nhiệm vụ: kiểm chứng số liệu và script của E18, E19, kiểm các mục được khôi phục, và kiểm tính toàn vẹn của bản Word v3.

Giới hạn:
- Chỉ đọc. Chỉ ghi vào tệp mới DOI_CHIEU_CODEX_V9.md ở thư mục gốc. Không mở và không lưu lại tệp .docx bằng Word hay WPS; đọc bằng python-docx, pandoc hoặc giải nén XML.
- Không mở MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng container, không chạy Docker, không chạy npm, không chạy các script trong MongoDB/benchmark/scripts (chúng ghi đè tệp bằng chứng). Muốn tính lại thì tự viết code Python hoặc Node chỉ đọc, đặt ngoài thư mục dự án hoặc chạy inline.
- Coi mọi con số trong bản Word là chưa được xác minh cho tới khi bạn tự mở nguồn.

Việc 1 – E18 (bootstrap theo khối):
- Đọc rcbd-block-bootstrap.mjs. Kiểm thiết kế: rút 20 khối có hoàn lại, dùng chung một lần rút cho cả 8 workload; mỗi workload lấy trung vị của r = 100·(p50 cấu hình mới / p50 cấu hình gốc − 1) qua các khối được rút; cấp lớp là trung vị qua 8 workload; 10.000 lần lấy mẫu, seed 20261218. Cách làm này có hợp lý không, có lỗi lập trình nào không?
- Tự tính lại từ MongoDB/benchmark/extension/rcbd/raw/ (không cần trùng seed). CI95 của 6 so sánh có cùng cỡ với rcbd-block-bootstrap.json không? Ước lượng điểm có khớp rcbd-layer-summary.csv không?
- So với Word: cột "CI95 theo khối" của Bảng 5.7; các CI theo khối trong đoạn RBAC, TLS, Authentication/C5 ở 5.3.3 và 5.4.1; dòng RCBD của Bảng 5.9; Ghi chú Bảng 5.7; Ghi chú Hình 5.2.

Việc 2 – E19, số liệu:
- Mọi con số trong mục 5.4.4 (Bảng 5.14, 5.15, các đoạn "Diễn giải phần view và kiểm đầu vào", "Tài nguyên (H2)", "Nhiễu ở W8, W9"), trong các đoạn "Chạy lại theo thứ tự ngẫu nhiên (E19)" ở 6.1.2 và đoạn E19 ở 6.4.2, trong RQ2 của Kết luận, trong Hạn chế (Tính hợp lệ nội tại, cấu trúc) và Hướng phát triển: đối chiếu với view-guard.json, resources.json, resources-net.json, idle.json, noise.json, order-e4.json, order-e6.json. Ghi Khớp / Lệch cho từng số.
- Tự tính lại các số dẫn xuất từ dữ liệu thô trong JSON, không tin trường summary:
  - số vòng tăng của view và guard (20/20, 9/20) và min, max;
  - chênh lệch CPU client C4–C3 theo khối và số khối dương ở W1, W5, W10;
  - CPU server thuần = (serverCpuMs − idle × durationMs/1000)/operations, các chênh lệch C4/C3 theo khối;
  - IQR/trung vị, số lượt bị throttling trong noise.json;
  - các tỷ số ×1,16, ×1,09, ×66,37 (E4) và ×1,08, ×1,64 (E6).
- Các số "0,486 ms ở Bảng 5.6" và "2,396 ms của W3 ở C4 trong benchmark gốc" có đúng nguồn không (rcbd và benchmark/summary/benchmark-summary.csv)?
- datasetSha256 trong các tệp E19 có trùng dataset của RCBD và của benchmark gốc không?

Việc 3 – E19, script (run-e19.mjs, e19-resources-net.mjs):
- Đọc code và tìm lỗi có thể làm sai kết luận. Ví dụ cần xem:
  - cách trừ chi phí docker exec khỏi usage_usec;
  - process.cpuUsage() trên Windows có độ phân giải thô, ảnh hưởng thế nào tới số µs/thao tác;
  - memory.peak tính từ lúc container khởi động;
  - docker update --cpus có thật sự đổi cpu.max (trường cpuMax trong noise.json);
  - warm-up và thứ tự ngẫu nhiên có đúng như mô tả;
  - order-e4 có thật sự đo bằng tài khoản không phải root;
  - order-e6 dùng tài khoản app và write concern majority.
- Có thao tác nào ghi vào dữ liệu ngoài collection thí nghiệm không? Mật khẩu tạm có bị ghi ra đĩa không? Tên máy có còn bị ghi không? (Trường hostname trong JSON đã được thay bằng nhãn trước khi công khai; nhật ký §27 ghi rõ việc này.)

Việc 4 – Các mục được khôi phục và các sửa khác của sua_v2_thanh_v3.py:
- So văn bản 2.6, 5.5 Tiểu kết, Khuyến nghị, Hạn chế, Hướng phát triển và đoạn E1-SEC' ở 4.1 của v3 với BanMoi_ban_dung_V8_18-12.docx. Báo cáo mọi khác biệt ngoài các bổ sung có chủ ý (rủi ro ở Bảng 5.13, câu về Chương 6, câu về view và tài nguyên, ý cgroup ở Hướng phát triển, các câu E19) và ngoài việc đánh lại số Bảng PL.n, Bảng 3.8 → Bảng PL.1.
- Các tham chiếu "Bảng PL.n", "Bảng 3.8", "mục x.y" trong toàn bài có trỏ đúng sau khi nhóm đánh lại số phụ lục không? Còn sót "Bảng 3.8" nào không?
- Câu "21 tệp metadata" ở 4.1: phần giải thích (6 + 6 + 6 + 1 + 1 + 1) có đúng các thư mục và số tệp trong MongoDB/benchmark/ không?
- Đã bỏ số dòng mã (.mjs:123) ở mọi chỗ chưa? Còn sót không?

Việc 5 – Hình vẽ lại (cong_cu/ve_hinh_bao_cao.py, thư mục hinh_moi/):
- Mỗi hình đọc đúng tệp, đúng cột, đúng cấu hình và workload không? Giá trị ghi trên hình (Hình 4.5, 6.3, 6.4) có khớp bảng tương ứng trong Word không (Bảng 4.x, 6.2, 6.6)?
- Hình 5.1: thanh là trung vị và sai số là IQR của p50/p50_C0 trong từng khối, như chú thích trong bài nói không?
- Ảnh trong v3.docx có đúng là các tệp PNG trong hinh_moi/ không (so hash hoặc kích thước pixel)?

Việc 6 – Toàn vẹn bản Word v3:
- Số bảng, hình, ví dụ liên tục trong từng chương (Chương 5 nay có tới Bảng 5.15). Mỗi bảng, hình được nhắc trong văn bản ít nhất một lần. Danh mục bảng có Bảng 5.14, 5.15 đúng trang.
- Lấy mẫu ít nhất 25 mục của mục lục và danh mục, so với trang thật trong PDF.
- Bảng PL.1 và bảng tệp bằng chứng: các hàng E18, E19 có đường dẫn tồn tại không, thời điểm và máy đo có khớp tệp không?
- Tìm chữ còn sót: "CẦN KIỂM CHỨNG", "v3.0", "Claude", "Codex", "Antigravity", "{{", "**", dấu backtick, "Error!", "qua API", "..", "_archive".
- docProps/app.xml ghi ứng dụng lưu là gì? Có thư mục rỗng trong zip không?

Đầu ra trong DOI_CHIEU_CODEX_V9.md:
1. Bảng: Mã | Phần hoặc bảng | Số hoặc nhận định | Nguồn đã mở (đường dẫn + dòng/khóa) | Khớp / Lệch / Không xác minh được | Đề xuất sửa.
2. Bảng riêng cho lỗi script (Việc 3): Tệp + dòng | Vấn đề | Ảnh hưởng tới số nào trong báo cáo | Mức độ.
3. Bảng riêng cho Việc 4 và 6: Vị trí trong Word | Bản dựng 18/12 hoặc mong đợi | Word v3 | Ghi chú.
4. Lệnh đã chạy và tệp đã ghi.
5. Kết luận: lỗi phải sửa trước khi nộp (tối đa 8).
```

## Prompt cho Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Bạn là phản biện độc lập, đóng vai giảng viên môn Cơ sở dữ liệu nâng cao chấm bản nộp cuối. Đây là đợt phản biện thứ chín; ở đợt 8 bạn đã viết DOI_CHIEU_ANTIGRAVITY_V8.md.

Đọc theo thứ tự:
1. Phần đầu của PROMPT_DOI_CHIEU_V9.md (trước "## Prompt cho Codex"), kể cả bản tóm tắt 20 ý nhận xét ở cuối tệp.
2. Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.pdf, đọc toàn bộ. Đọc kỹ các trang đã liệt kê trong bảng vị trí.
3. NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md mục 26–28.
4. Khi cần kiểm cách đo: MongoDB/benchmark/scripts/extra/run-e19.mjs và các tệp MongoDB/benchmark/extension/e19/*.json.
5. Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.pdf: chỉ để so hình thức bìa và phiếu chấm.

Giới hạn:
- Không đọc DOI_CHIEU_CODEX_V9.md cho tới khi viết xong phần của mình.
- Không sửa tệp nào, không mở rồi lưu lại tệp .docx. Chỉ ghi vào tệp mới DOI_CHIEU_ANTIGRAVITY_V9.md.
- Không đọc nội dung MongoDB/.env, MongoDB/keys/ hay private key trong MongoDB/certs/.
- Không dựng container, không chạy lệnh nào trên MongoDB.
- Khi nêu tên, số hoặc trang, mở tệp để kiểm trước. Khi nhận xét về hành vi MongoDB (view, cgroup, throttling, Queryable Encryption), mở tài liệu /docs/v8.0/ hoặc tài liệu Linux tương ứng nếu có mạng; nếu không, ghi rõ là chưa kiểm trực tuyến.

Việc 1 – Bản v3 đã đáp ứng 20 ý nhận xét đến đâu:
- Với từng ý trong bản tóm tắt cuối PROMPT_DOI_CHIEU_V9.md, ghi: Đã đáp ứng / Đáp ứng một phần / Chưa đáp ứng / Ý nhận xét không đúng. Ghi trang PDF làm bằng chứng.
- Có ý nào bản v3 sửa theo cách tạo ra vấn đề mới không?

Việc 2 – Phương pháp và diễn giải của E18:
- Bootstrap theo khối (rút 20 khối, dùng chung cho 8 workload) có phải cách phù hợp để lấy CI cấp lớp khi 8 workload cùng chạy trong 20 khối không? Có cách nào tốt hơn ở mức báo cáo môn học không (mô hình hỗn hợp, bootstrap hai tầng...)?
- Việc giữ cả hai cột CI trong Bảng 5.7 và nêu rằng CI của RBAC nay chứa 0 có trình bày trung thực và dễ hiểu không? Kết luận về RBAC ở 5.4.1, RQ2 và Tiểu kết có còn câu nào mạnh hơn CI mới không?

Việc 3 – Phương pháp và diễn giải của E19 (trang 91–94, 99, 109, 114–117):
- View và kiểm đầu vào: V0 (app đọc collection) và V1 (hr_staff đọc view) dùng hai tài khoản khác nhau. Kết luận "đọc qua view chậm hơn khoảng 7,2%" có đứng được không? Bài đã nêu đủ hạn chế này chưa? Kiểm đầu vào "không phân biệt được với 0" có nói đúng mức không?
- Tài nguyên: cách trừ CPU nền đo riêng (idle.json) khỏi CPU của cgroup có hợp lý không? Kết luận "CSFLE không làm tăng RAM của server" dựa trên memory.peak (gồm cả lúc nạp dữ liệu) có đứng được không? Kết luận "chi phí CPU của CSFLE nằm chủ yếu ở client" có đứng được không, khi CPU server không đo được đủ chính xác? Câu "Vế tài nguyên của H2 được trả lời một phần" có đúng mức không?
- Nhiễu: thiết kế 2 so với 4 CPU (docker update trên cùng container, xen kẽ ngẫu nhiên) có kiểm được giả thuyết giới hạn CPU không? Kết luận "góp một phần nhưng không giải thích được các điểm nhiễu lớn của RCBD" có đúng mức không, khi các điểm nhiễu lớn không tái hiện?
- Chạy lại E4, E6: E19 chạy trên máy Ryzen, còn E4, E6 gốc chạy trên máy i7. Bài đã nói rõ là không tách được thứ tự chạy khỏi khác biệt giữa hai máy chưa? Có câu nào còn quy kết cho thứ tự chạy mạnh hơn bằng chứng không?
- Vị trí: E19 đặt thành mục 5.4.4 trong 5.4 "Đối chiếu benchmark gốc với RCBD, ma trận C0–C5 và rủi ro còn lại", còn phần Chương 6 nằm rải ở 6.1.2 và 6.4.2. Cách đặt này có hợp lý không, hay nên thành một mục riêng hoặc một phụ lục?

Việc 4 – Các mục khôi phục và các sửa trình bày:
- 2.6, 5.5, Khuyến nghị, Hạn chế, Hướng phát triển sau khi khôi phục và bổ sung: có câu nào lặp, mâu thuẫn với 5.4.4 hoặc với nhau không? Mục Hạn chế có quá dài hoặc tự làm yếu báo cáo không?
- Hình 4.1–4.5, 5.1, 5.3, 6.3, 6.4: có đọc được khi in đen trắng không? Nhãn tiếng Việt, dấu phẩy thập phân, chú giải, đường tham chiếu có rõ không? Hình 5.3 ghi A8 "Chặn ở ứng dụng" có trung thực không?
- Bìa: có giống bản DinhDang không (chỉ khác "tháng 12")? Phiếu chấm còn trống cột "Nội dung thực hiện" (nhóm sẽ điền): ghi nhận, không cần đề xuất nội dung.
- Trang nào có bảng bị cắt, khoảng trắng lớn, chú thích tách khỏi bảng hoặc hình? Ghi số trang PDF.

Việc 5 – Năm câu hỏi bảo vệ dễ gặp nhất về E18, E19 và các mục vừa khôi phục. Mỗi câu kèm trang PDF và gợi ý trả lời. Không lặp các câu đã nêu ở đợt 4 đến 8.

Đầu ra trong DOI_CHIEU_ANTIGRAVITY_V9.md:
1. Bảng Việc 1: Ý nhận xét | Mức đáp ứng | Trang PDF | Ghi chú.
2. Bảng Việc 2 và 3: Mã | Mục và trang | Nhận định | Nguồn đã mở (đường dẫn + dòng/khóa hoặc URL) | Kết quả (Đúng / Nói quá / Sai / Không xác minh được) | Đề xuất sửa.
3. Bảng Việc 4: Mã | Trang PDF | Vấn đề | Đề xuất sửa.
4. Năm câu hỏi bảo vệ (Việc 5).
5. Kết luận: điểm nào chặn việc nộp (tối đa 5), và điểm nào chỉ nên sửa nếu còn thời gian.
```

## Tóm tắt 20 ý nhận xét (bản nộp v2, chấm 8,25/10)

1. Thiếu 5.5 Tiểu kết, Khuyến nghị, Hạn chế dù mục lục vẫn liệt kê; tài liệu [33] (Wohlin) không được trích.
2. Bìa: ghi "Sinh viên thực hiện" với MSV bắt đầu bằng 23, trong khi Lớp CH14, Khóa 2026-2028; thiếu tên học phần; hai tên trông như dính nhau.
3. Phiếu chấm trống cột "Nội dung thực hiện".
4. Vế tài nguyên của H2 chưa kiểm chứng (350/800 lượt không có mẫu docker stats).
5. RCBD không đo chi phí của view và Input Guard.
6. CI bootstrap cấp lớp của RCBD lấy trên 8 ước lượng workload không độc lập; nên dùng bootstrap theo khối.
7. Nhiễu ở W8/W9 chưa được cách ly.
8. Chương 6 chạy theo thứ tự cố định và bằng tài khoản root.
9. Môi trường rời rạc; vi phạm checklist Phụ lục A.3 (không ghi tên máy); mất JSON của E1-SEC.
10. A8 tự dựng nhưng vẫn được tính vào 9/9.
11. Lương phân phối đều.
12. Hình 5.3 ghi "qua API".
13. Bảng PL.1 nói E1-SEC' dùng ở 4.1 nhưng 4.1 không nhắc tới.
14. "21 tệp metadata" không được giải thích.
15. Biểu đồ Chương 4 lẫn tiếng Anh và tiếng Việt, dùng dấu chấm thập phân, vạch trục lẻ.
16. Hình 5.1 không có thanh sai số.
17. Hình 6.4 ghi 0,60 trong khi bảng ghi 0,605.
18. Hình 6.3 nhãn chồng nhau và thiếu đường 5,59%.
19. Ghi chú Bảng 1.1 có ".." và dính đoạn.
20. Quá nhiều tham chiếu tệp:dòng và nhắc tới lượt nháp, thư mục archive trong bài.

Về ý 2, nhóm quyết định giữ bìa đúng như bản DinhDang của trường.

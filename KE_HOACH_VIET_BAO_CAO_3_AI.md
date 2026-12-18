# Kế hoạch viết lại báo cáo MongoDB với Codex, Antigravity và Claude

Bản xuất phát là [CSDLNC_MongoDB_Security_v3.0.docx](CSDLNC_MongoDB_Security_v3.0.docx). Câu hỏi dẫn dắt bản viết lại là **mỗi lớp bảo mật bảo vệ được gì và làm thay đổi hiệu năng bao nhiêu trong điều kiện đã đo?** Mạch chính đi từ SecureHR và C0–C4 đến giới hạn của phân quyền trên dữ liệu nhúng, lý do xây dựng C5 và kết quả kiểm chứng. Replica set và Queryable Encryption trả lời câu hỏi mở rộng về bảo mật nội bộ cụm và truy vấn trên dữ liệu mã hóa.

## Phân vai

| Công cụ | Việc chính | Điểm mạnh cho việc này | Giới hạn cần quản lý |
|---|---|---|---|
| Codex | Đối chiếu mã, CSV, JSON và báo cáo. Tích hợp bản Word và PDF sau khi nhóm duyệt nội dung. | Có thể đọc tệp cục bộ, chạy công cụ kiểm tra dữ liệu và đối chiếu kết quả theo đường dẫn. | Cần chỉ đúng bộ kết quả gốc và bản mở rộng. Các đoạn phân tích nên qua một vòng phản biện riêng. [Tài liệu Codex CLI](https://learn.chatgpt.com/docs/codex/cli) |
| Claude Pro | Viết bản thảo tiếng Việt theo đề cương và biên tập nhất quán toàn bài. | Claude Projects cho phép dùng đề cương, bảng bằng chứng và hướng dẫn giọng văn làm ngữ cảnh chung. | Tệp dài và nhiều vòng chỉnh dùng hạn mức. Claude chat và Claude Code chia sẻ hạn mức, nên giao lần lượt theo cụm chương và dẫn mã bằng chứng. [Claude Projects](https://support.claude.com/en/articles/9517075-what-are-projects) · [Hạn mức Claude Code](https://support.claude.com/en/articles/11145838-use-claude-code-with-your-pro-max-or-ultra-plan) |
| Google Antigravity | Phản biện bản thảo, rà nguồn kỹ thuật, đề xuất chỉnh hình và chuẩn bị câu hỏi bảo vệ. | Có workspace, artifact cho nhận xét và có thể chọn Gemini để thêm một họ mô hình vào vòng phản biện. | Mô hình và tính năng phụ thuộc tài khoản. Yêu cầu ghi rõ bản đã đọc, vị trí bằng chứng và mỗi phát hiện đã kiểm tới đâu. [Artifacts](https://antigravity.google/docs/artifacts/) · [Chọn mô hình](https://antigravity.google/docs/models/) |

## Ba buổi làm việc

| Buổi | Công việc | Đầu ra để sang buổi sau |
|---|---|---|
| 1. Chốt đề cương và bằng chứng | Codex lập bảng nhận định, nguồn, kết quả và giới hạn. Claude phác đề cương từ v3.0 và yêu cầu của giảng viên nếu nhóm có. Antigravity đọc riêng v3.0 và nhận diện các câu dễ bị hỏi khi bảo vệ. Có thể bắt đầu ba việc song song. | Nhóm chốt đề cương, các kết quả được phép đưa vào bài, đóng góp thực tế của từng thành viên và những câu cần diễn đạt dè dặt hơn. |
| 2. Viết và phản biện | Claude viết phương pháp và kết quả trước, sau đó viết mở đầu, tổng quan và kết luận. Codex kiểm số liệu sau mỗi cụm chương. Antigravity đọc bản thảo mới trong phiên riêng với đề cương và nguồn gốc, rồi mới xem nhận xét của hai bên còn lại. | Một bản thảo thống nhất và danh sách phát hiện kèm vị trí, bằng chứng, mức ảnh hưởng và đề xuất sửa. |
| 3. Hoàn thiện và thử bảo vệ | Claude biên tập lượt cuối. Codex tổng hợp một bản Word mới, cập nhật mục lục, số hình bảng, danh mục tài liệu và kiểm PDF sau xuất. Antigravity gửi câu hỏi phản biện để hai thành viên tự trả lời. | Một cặp Word và PDF cùng phiên bản, bản ghi các sửa đổi quan trọng, và bộ câu hỏi bảo vệ bám vào kết quả thực tế. |

Nếu thời gian chỉ đủ một buổi, dùng kế hoạch này cho Lời mở đầu, mục 6.10 và Kết luận trước. Sau đó cập nhật các chỗ lặp lại cùng kết luận ở Chương 5 và Chương 6.

## Bảng bằng chứng khởi đầu

| Mã | Dữ liệu dùng để viết | Nguồn và phạm vi |
|---|---|---|
| E01 | Benchmark gốc có 800 lượt và 751.000 quan sát độ trễ. RCBD có 20 khối, mỗi khối đủ 6 cấu hình. | [Dữ liệu benchmark gốc](MongoDB/benchmark/raw/) · [Thiết kế RCBD](MongoDB/benchmark/extension/rcbd/design.json) · [Kết quả RCBD](MongoDB/benchmark/extension/rcbd/rcbd-analysis.json). Các số trên được đối chiếu từ tệp lưu của dự án. |
| E02 | Ước lượng chênh lệch RBAC là +4,04% ở benchmark gốc và +0,76% trong RCBD. | [Tổng hợp benchmark gốc](MongoDB/benchmark/summary/statistical-layer-summary.csv) · [Tổng hợp RCBD](MongoDB/benchmark/extension/rcbd/rcbd-layer-summary.csv). Hai thiết kế thay đổi cả thứ tự chạy, phần cứng và cách tổng hợp độ trễ, nên mức đóng góp riêng của từng yếu tố còn chưa xác định. |
| E03 | C5 so với C4 có ước lượng chênh lệch độ trễ p50 −0,31%, khoảng tin cậy 95% [−2,77%; +1,15%]. C5 đạt 22/22 kiểm thử và chặn 9/9 kịch bản trong ma trận lưu. | [Tổng hợp RCBD](MongoDB/benchmark/extension/rcbd/rcbd-layer-summary.csv) · [Kết quả kiểm thử C5](MongoDB/benchmark/extension/security/security-test-results-C5.json) · [Ma trận C0–C5](MongoDB/benchmark/extension/attack-matrix/attack-matrix.md). Diễn đạt trong phạm vi cấu hình, tải và kịch bản đã kiểm. |

Mỗi nhận định thêm cần ghi rõ chương hoặc mục, tệp và dòng hoặc bảng, điều kiện đo, câu chữ đề xuất và trạng thái kiểm tra. Khi hai công cụ bất đồng, mở lại nguồn và kiểm điều kiện đo. Nếu nguồn chưa đủ, đánh dấu cần xác minh trước khi đưa vào bản nộp. Một người giữ quyền gộp bản cuối để tránh ba công cụ sửa cùng `.docx`.

## Prompt dùng trực tiếp

### Codex

```text
Đọc KE_HOACH_VIET_BAO_CAO_3_AI.md và mở đúng thư mục D:\Ths\CSDLNCV2. Dùng bản Word v3.0 làm mốc. Bắt đầu bằng bảng bằng chứng mở rộng từ E01–E03. Với mỗi nhận định, ghi mục trong báo cáo, đường dẫn và vị trí trong nguồn, đơn vị, điều kiện đo, số đối chiếu được và câu kết luận được dữ liệu hỗ trợ. Ưu tiên Chương 5–6, C4/C5, RBAC, RCBD và Queryable Encryption. Ghi rõ kết quả nào đến từ tệp lưu. Giai đoạn này chỉ đọc nguồn và trả bảng kiểm tra, chưa chỉnh bản Word.
```

### Claude Pro

```text
Bạn là biên tập viên học thuật tiếng Việt. Dựa trên đề cương nhóm đã duyệt, bản v3.0 và bảng bằng chứng, hãy viết bản thảo theo từng cụm chương. Bắt đầu với phương pháp và kết quả. Nối phát hiện về phân quyền trên tài liệu có dữ liệu nhúng với thiết kế và kiểm chứng C5. Để replica set và Queryable Encryption ở phần mở rộng. Giữ đúng số liệu, đơn vị và phạm vi. Trong bản thảo, gắn mã bằng chứng sau các nhận định quan trọng và đánh dấu nguồn còn thiếu. Trả văn bản có thể đưa vào Word và danh sách câu cần nhóm xác nhận.
```

### Antigravity

```text
Mở đúng thư mục D:\Ths\CSDLNCV2. Dùng cùng bản thảo và các nguồn được chỉ định, làm phản biện độc lập như giảng viên Cơ sở dữ liệu nâng cao. Đối chiếu ưu tiên các câu kết luận về RBAC, C5, hiệu năng và truy vấn trên dữ liệu mã hóa. Đọc CSV, JSON, hình bảng và nguồn chính thức theo đúng phiên bản; ghi rõ tệp, mục hoặc trang, bằng chứng đã xem, mức ảnh hưởng và câu sửa đề xuất. Chọn tối đa 5 vấn đề đáng trừ điểm và soạn 5 câu hỏi bảo vệ có nguồn. Gửi nhận xét riêng để nhóm giải quyết trước khi gộp Word.
```

## Kiểm tra trước khi nộp

- Mỗi câu hỏi nghiên cứu có câu trả lời, bằng chứng và giới hạn tương ứng. Đối chiếu riêng các số xuất hiện ở cả Lời mở đầu và Kết luận.
- Phần nhận xét về hiệu năng phân biệt p50, trung bình, so sánh từng workload và kết quả tổng hợp. Phần bảo mật nêu rõ phạm vi kiểm thử.
- Rà nguyên văn các nhận định kỹ thuật quan trọng với tài liệu MongoDB đúng phiên bản. Thêm nguồn khi dùng định nghĩa hoặc khẳng định từ tài liệu ngoài.
- Hai thành viên điền đóng góp thực tế, tự trả lời các câu hỏi khó và kiểm bản PDF cuối, nhất là mục lục, chú thích, biểu đồ và trích dẫn.

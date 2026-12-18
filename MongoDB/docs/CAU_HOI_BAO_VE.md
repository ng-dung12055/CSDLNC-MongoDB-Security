# Bộ câu hỏi bảo vệ và gợi ý trả lời

Mỗi câu có **ý chính** (nói trong 20–40 giây) và **số liệu** để dẫn chứng. Số liệu lấy từ báo cáo và thư mục `benchmark/`.
Nguyên tắc chung: trả lời thẳng câu hỏi trước, dẫn một con số, rồi mới giải thích. Nếu không chắc, nói rõ giới hạn thay vì đoán.

---

## A. Tổng quan và đóng góp

**1. Đề tài giải quyết vấn đề gì?**
Ai cũng biết nên bật bảo mật cho CSDL, nhưng ít ai đo được *mỗi lớp chặn được tấn công nào* và *tốn bao nhiêu hiệu năng*. Đề tài dựng 6 cấu hình MongoDB C0–C5 với bảo mật tăng dần, tấn công thật vào từng cấu hình và đo overhead có kiểm định thống kê.

**2. Đóng góp chính là gì?**
Không đề xuất thuật toán mới. Đóng góp nằm ở bốn điểm:
- một lab tái lập được bằng mã nguồn;
- ma trận 9 tấn công × 6 cấu hình (0 → 1 → 2 → 3 → 6 → 9 tấn công bị chặn);
- đo overhead có Welch, Holm, bootstrap và tái lập bằng RCBD;
- định lượng đánh đổi giữa truy vấn, lưu trữ và rò rỉ của 4 chế độ mã hóa trường.

**3. Vì sao đề tài này thuộc môn CSDL nâng cao chứ không phải môn an toàn thông tin?**
Mọi kết quả đều xuất phát từ đặc điểm của hệ quản trị CSDL:
- RBAC cấp quyền theo collection, nên lương nhúng trong document bị lộ (A3).
- Mã hóa quyết định index còn dùng được hay không: tra cứu chậm ×154 khi phải quét.
- Kích thước document tăng làm aggregation chậm.
- Write concern đánh đổi độ bền với độ trễ.
- Oplog nhân bản dữ liệu ra mọi node.
- WiredTiger nén dữ liệu nhưng không mã hóa.

**4. Vì sao các cấu hình chồng dần lên nhau thay vì bật từng lớp riêng lẻ?**
Đó là cách hệ thống thật được gia cố, và chênh lệch giữa hai bậc liền kề cho biết chi phí biên của đúng lớp vừa thêm. Hạn chế: thiết kế này không đo được tương tác giữa các lớp. Ví dụ, chưa đo TLS khi không có RBAC.

---

## B. Câu hỏi về cơ sở dữ liệu

**5. Vì sao ở C3 nhân viên nhân sự vẫn đọc được lương dù đã có RBAC (A3)?**
RBAC của MongoDB chỉ cấp quyền đến mức collection hoặc view, không đến mức trường. Lương được nhúng trong `employees`, nên quyền `find` trên `employees` cũng là quyền đọc lương. SEC05 báo PASS vì nó chỉ kiểm tra collection `salaries`. Có ba cách khắc phục: tách trường nhạy cảm sang collection riêng, cấp quyền qua view chỉ chiếu các cột không nhạy cảm (C5), hoặc mã hóa trường (C4). Bài học: một test PASS chỉ chứng minh đúng điều nó kiểm tra.

**6. Embedding hay referencing ảnh hưởng gì tới bảo mật?**
Embedding tiện cho việc đọc nhưng gộp dữ liệu nhạy cảm và không nhạy cảm vào cùng một đơn vị phân quyền. Referencing cho phép cấp quyền riêng cho collection nhạy cảm, đổi lại cần lookup hoặc transaction. Thiết kế lược đồ cũng chính là thiết kế ranh giới phân quyền.

**7. View `employees_directory` có tốn hiệu năng không?**
View trong MongoDB không lưu sẵn dữ liệu (non-materialized). Mỗi lần đọc, server chạy pipeline `$project` trên collection gốc. Chi phí rất nhỏ vì chỉ bỏ bớt trường, và tài khoản ứng dụng trong benchmark không đi qua view. RCBD đo C5 so với C4 là −0,31% (CI95 [−2,77; 1,15]%), không phân biệt được với 0.

**8. Trường đã mã hóa còn dùng index được không?**
Tùy chế độ mã hóa:

| Chế độ | Cơ chế tra cứu | Tốc độ so với plaintext |
|---|---|---|
| Randomized | Không index được; phải quét và giải mã ở client | ×154 (162 ms/lần) |
| Deterministic | Cùng giá trị cho cùng ciphertext, nên index được | ×1,16 |
| Blind index (HMAC) | Index trên một trường phụ | ×1,33 |
| Queryable Encryption | Index trên tag `__safeContent__`; hỗ trợ cả truy vấn khoảng | equality ×2, range ×5,3 |

**9. Vì sao aggregation W7 chậm hơn ở C4 dù không mã hóa gì trong lúc đo?**
Document lớn lên từ 295 lên 539 byte (+82,7%), vì mỗi ciphertext mang thêm key ID, IV và HMAC. Pipeline phải đọc nhiều byte hơn. Trong RCBD, W7 tăng +12,3% và có ý nghĩa sau Holm.

**10. Write concern `majority` là gì, liên quan bảo mật thế nào?**
Lần ghi chỉ được xác nhận khi đa số node đã ghi bền vững, nên không bị mất khi primary sập. Cơ chế này phục vụ Integrity và Availability trong mô hình CIA. Chi phí đo trên replica set: p50 0,75 ms với w:1 và 5,61 ms với w:majority (×7,4).

**11. Queryable Encryption khác CSFLE thế nào? Vì sao cần replica set?**
- Khác biệt: QE mã hóa ngẫu nhiên nhưng vẫn truy vấn bằng và truy vấn khoảng được, nhờ tag và hai collection metadata ESC, ECOC. Kẻ có bản sao dữ liệu không thấy được phân phối tần suất: khôi phục 0%, so với 100% của deterministic.
- Vì sao cần replica set: QE phải ghi document và metadata trong cùng một transaction, mà transaction cần replica set hoặc sharded cluster.
- Cái giá: nạp dữ liệu chậm khoảng 210 lần (111 so với 23.314 doc/s), dung lượng lớn gấp khoảng 17,5 lần.

**12. Oplog và secondary có làm lộ dữ liệu không?**
Có, với mọi trường không được mã hóa ở client: oplog nhân bản mọi lần ghi ra mọi node và vào backup. RS06 xác nhận trường QE trên secondary và trong oplog chỉ là ciphertext.

**13. WiredTiger nén dữ liệu, như vậy có an toàn không?**
Không, vì nén không phải mã hóa. Ở A6, nhóm sao chép volume của C3 và mở bằng `mongod --noauth`, đọc được CCCD và lương dù C3 đã có mật khẩu, RBAC và TLS.

**14. Sao không dùng Encryption at Rest?**
Encrypted storage engine chỉ có ở bản Enterprise hoặc Atlas. Với bản Community, có thể mã hóa ở tầng ổ đĩa (BitLocker, LUKS); cách này chặn được A6 nhưng **không** chặn được A5, vì DBA hay server bị chiếm vẫn đọc qua mongod. Chỉ mã hóa phía client mới chặn được cả hai.

---

## C. Câu hỏi về bảo mật

**15. SCRAM không gửi mật khẩu qua mạng, vậy cần TLS để làm gì?**
SCRAM chỉ bảo vệ mật khẩu. Kết quả truy vấn vẫn đi dạng rõ. Ở A4, proxy chụp được 1.948 byte và thấy nguyên văn CCCD, số tài khoản. Có TLS thì 13.272 byte chụp được đều là bản ghi TLS, không có chuỗi dữ liệu nào.

**16. Vì sao không dùng deterministic cho cột lương để tìm kiếm được?**
Lương chỉ có 20 mức, nên deterministic tạo đúng 20 loại ciphertext và phân phối tần suất lộ nguyên vẹn. Với dữ liệu phụ trợ khớp chính xác, kẻ tấn công khôi phục 100% bản ghi. Quy tắc: deterministic chỉ dùng cho trường giá trị duy nhất như CCCD; trường có ít giá trị và cần truy vấn thì dùng QE.

**17. Với dữ liệu phụ trợ độc lập thì khôi phục được 0%, vậy deterministic an toàn à?**
Không. Lương được sinh phân bố đều, nên ghép theo thứ hạng tần suất gần như là hoán vị ngẫu nhiên: kỳ vọng khôi phục khoảng 5%, và ra 0% có xác suất khoảng 37%. Đó là kết quả của một lần thử, lại là trường hợp thuận lợi nhất cho deterministic. Lương thực tế phân bố lệch nên sẽ bị khôi phục nhiều hơn.

**18. Nếu kẻ tấn công lấy được master key thì sao?**
Khi đó CSFLE không còn tác dụng. Trong lab, local master key chỉ phục vụ tái lập. Production phải dùng KMS hoặc HSM và giới hạn ai đọc được key vault: ở C4/C5, `hr_staff` không đọc được key vault nên chỉ thấy ciphertext. Xoay vòng CMK dùng `rewrapManyDataKey`: 10 DEK được bọc lại trong 2,7 ms, ciphertext không đổi, và CMK cũ giải mã được 0/1000 bản ghi.

**19. Crypto-shredding là gì? Liên quan gì tới pháp luật?**
Mỗi chủ thể dữ liệu có một DEK riêng; xóa DEK thì dữ liệu của người đó trở thành ciphertext vĩnh viễn, kể cả bản nằm trong backup. Cách này hỗ trợ quyền xóa dữ liệu theo Nghị định 13/2023/NĐ-CP và Luật BVDLCN 2025. Lưu ý từ thí nghiệm K3: tiến trình đang chạy vẫn giải mã được nhờ DEK còn trong cache, nên phải khởi động lại ứng dụng.

**20. Vì sao MongoDB không tự chặn NoSQL injection (A8)?**
Payload `{"$ne": null}` được gửi bằng tài khoản ứng dụng hợp lệ, và server không phân biệt được với một truy vấn hợp lệ. Phải chặn ở tầng ứng dụng: chỉ nhận giá trị scalar đúng kiểu, cấm key bắt đầu bằng `$`. Với injection JavaScript (A7), tắt hẳn ở server bằng `security.javascriptEnabled: false`.

**21. `$jsonSchema` buộc trường phải là `binData`; nếu client ghi một ciphertext dùng sai khóa thì sao?**
Schema chỉ kiểm tra kiểu dữ liệu, không kiểm tra khóa: đây là giới hạn nên thừa nhận thẳng. Nó chặn được lỗi phổ biến nhất là quên mã hóa (A9). Muốn kiểm soát chặt hơn thì dùng automatic encryption với schema map, nhưng tính năng này cần bản Enterprise.

**22. keyFile và X.509 khác gì khi xác thực giữa các node?**
keyFile là một mật khẩu dùng chung: thí nghiệm RS04 cho thấy nó chính là mật khẩu của tài khoản `__system` có toàn quyền trên cụm. X.509 cấp cho mỗi node một chứng thư riêng, có thể thu hồi từng node. Production nên dùng X.509.

**23. Mô hình đe dọa chưa xét những gì?**
DoS, kẻ tấn công đã chiếm cả ứng dụng lẫn khóa KMS, rò rỉ mẫu truy cập của QE trước kẻ quan sát liên tục, tấn công kênh phụ và chuỗi cung ứng. Ma trận 9 tấn công là 9 kịch bản cụ thể, không phải toàn bộ không gian tấn công.

---

## D. Câu hỏi về thực nghiệm và thống kê

**24. Vì sao đơn vị phân tích là lần lặp, không phải từng operation?**
Các operation trong cùng một lần lặp chịu chung trạng thái cache và máy nên không độc lập. Coi 1.000 operation là 1.000 mẫu sẽ làm p-value nhỏ giả tạo. Vì vậy mỗi cấu hình có n = 10 lần lặp.

**25. Holm–Bonferroni dùng để làm gì?**
Với 64 phép kiểm định ở ngưỡng 0,05, trung bình sẽ có khoảng 3 kết quả "có ý nghĩa" chỉ do ngẫu nhiên. Holm kiểm soát xác suất mắc ít nhất một lỗi loại I trên cả họ 64 phép. Sau hiệu chỉnh còn 3/64 khác biệt có ý nghĩa, đều là C4/C3 ở các workload có mã hóa (W1, W5, W10).

**26. Vì sao TLS và RBAC tăng ở hầu hết workload mà vẫn không có ý nghĩa?**
Do công suất kiểm định. Với n = 10, hiệu ứng nhỏ nhất phát hiện được là khoảng 16%, trong khi hiệu ứng thật chỉ khoảng 3–4%. Muốn phát hiện g ≈ 0,37 với công suất 80% cần khoảng 113 lần lặp mỗi nhóm. Ở cấp độ lớp, hướng tăng vẫn nhất quán: Wilcoxon p = 3,05·10⁻⁵ cho RBAC, 0,008 cho TLS.

**27. RCBD là gì, vì sao phải làm thêm?**
Thiết kế gốc chạy theo thứ tự cố định C0 → C4, nên trôi theo thời gian (CPU nóng lên, trạng thái Docker) bị lẫn vào hiệu ứng cấu hình. RCBD chạy 20 khối; mỗi khối chạy cả 6 cấu hình theo thứ tự ngẫu nhiên, rồi so sánh trong cùng khối. Kết quả: overhead RBAC giảm từ 4,04% xuống 0,76%, tức phần lớn con số ban đầu là do thứ tự chạy. TLS gần như giữ nguyên (3,08% so với 3,81%).

**28. Vì sao RCBD dùng p50 thay vì trung bình?**
4 trong 960 lần đo bị nhiễu từ máy host, cao gấp 3,5–12,1 lần bình thường, và kéo trung bình đi rất xa. Nhóm không loại bỏ lần đo nào mà dùng chỉ số vững làm phân tích chính, giữ phân tích theo trung bình làm phân tích độ nhạy.

**29. Vì sao overhead CSFLE ở máy thứ hai (11–18%) cao hơn máy gốc (6–9%)?**
Chi phí mã hóa ở client gần như cố định cho mỗi thao tác, còn máy thứ hai nhanh hơn nhiều: W2 là 0,43 ms so với 2,33 ms. Cùng một chi phí cố định chia cho nền nhỏ hơn thì tỷ lệ phần trăm lớn hơn. Vì vậy nên báo cáo kèm latency tuyệt đối.

**30. Trong RCBD, ở W8/W9 C0 chậm hơn C1. Giải thích thế nào?**
Đó là nhiễu của workload đồng thời trên Docker Desktop. Tỷ lệ C1/C0 trong từng khối dao động từ −65% đến +36%, trung vị chỉ −3,5%; với workload đơn luồng khoảng này chỉ từ −10% đến +8%. Vì vậy kết luận dựa trên tỷ lệ trong khối, không so sánh trực tiếp giá trị cột.

**31. 10.000 bản ghi có quá nhỏ không?**
Với thao tác tra cứu theo index, latency gần như không phụ thuộc kích thước collection. Những thao tác phụ thuộc kích thước (quét randomized, aggregation) đã được chỉ ra là tăng tuyến tính. Có thể tăng `DATASET_SIZE` lên 100.000 hay 1.000.000 trong `.env`, nhưng đó là hướng phát triển.

**32. Làm sao biết số liệu không phải bịa?**
- Có đủ 800 file raw JSON và mã nguồn sinh mọi bảng, biểu đồ.
- Checksum dataset được ghi lại ở mọi lần dựng.
- Kết quả đã được tái lập trên một máy khác.
- Có thể chạy lại ngay tại chỗ: `npm run demo` (khoảng 1 phút) hoặc `npm run security:test:c5`.

**33. Kết quả có tổng quát hóa cho hệ thống thật không?**
Chỉ trong phạm vi đã nêu ở mục 6.11: một máy, mạng loopback, mongod standalone (replica set thì 3 node chạy trên cùng một máy), dataset 10.000 bản ghi, local KMS. Hướng kết luận (CSFLE đắt nhất, TLS rẻ, RBAC gần như miễn phí) vững vì đã tái lập trên phần cứng khác, nhưng con số tuyệt đối sẽ thay đổi theo hạ tầng.

---

## E. Câu hỏi "bẫy"

**34. C5 chặn 9/9, vậy C5 an toàn tuyệt đối?**
Không. C5 chặn 9 kịch bản đã thử. Nếu ứng dụng bị chiếm cùng với khóa KMS, kẻ tấn công vẫn đọc được mọi thứ ứng dụng đọc được. QE cũng không che được mẫu truy cập trước kẻ quan sát liên tục. Mục tiêu là giảm thiệt hại khi một lớp bị vượt qua (defense in depth), không phải bảo mật tuyệt đối.

**35. Sao không mã hóa luôn `fullName`?**
Đây là lựa chọn phạm vi: họ tên cần tìm kiếm và hiển thị thường xuyên, và mức nhạy cảm thấp hơn CCCD, lương, số tài khoản. Mỗi trường mã hóa thêm làm document lớn hơn và mất khả năng truy vấn. Có thể mã hóa thêm, kèm blind index nếu cần tìm kiếm.

**36. Vì sao chọn MongoDB chứ không phải PostgreSQL?**
Mô hình document đặt ra đúng bài toán mà PostgreSQL ít gặp: dữ liệu nhạy cảm nhúng trong document, phân quyền theo collection, server-side JavaScript, operator injection. Ngoài ra MongoDB Community có sẵn CSFLE và Queryable Encryption phía client để đo. PostgreSQL có row-level và column-level privilege, đó là một hướng so sánh hay cho nghiên cứu tiếp theo.

**37. Benchmark không có giao diện ứng dụng thì có thực tế không?**
Nhóm cố ý đo ở mức driver để kết quả phản ánh đúng chi phí của cơ chế CSDL, không lẫn nhiễu từ framework web hay frontend. Latency đo ở client đã bao gồm driver, mạng và việc mã hóa: đó chính là chi phí ứng dụng phải chịu.

**38. Mỗi thành viên làm phần nào?**
*(Hai bạn tự điền và thống nhất trước buổi bảo vệ, ví dụ: một người làm lab, benchmark và thống kê; người kia làm ma trận tấn công, mã hóa trường, replica set và báo cáo.)*

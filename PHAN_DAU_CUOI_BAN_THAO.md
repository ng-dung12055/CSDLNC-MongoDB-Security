# LỜI MỞ ĐẦU

Một cơ sở dữ liệu nhân sự phải phục vụ nhiều người cùng lúc, trong khi chỉ ít người được xem lương, số định danh và số tài khoản. MongoDB cho phép đặt mọi thông tin của một nhân viên trong cùng một document, nhờ vậy đọc nhanh và lược đồ dễ thay đổi. Cách lưu đó cũng đặt ra một câu hỏi bảo mật: khi quyền truy cập được cấp theo collection, điều gì bảo vệ từng trường bên trong document?

Báo cáo trả lời câu hỏi này bằng thực nghiệm trên SecureHR, một cơ sở dữ liệu nhân sự giả lập chạy MongoDB Community 8.0.13. Năm cấu hình C0–C4 lần lượt thêm kiểm soát truy cập, phân quyền tối thiểu, TLS và mã hóa trường ở phía client. Mỗi cấu hình chịu cùng bộ tấn công và cùng workload, nên có thể thấy mỗi lớp chặn được gì và làm chậm bao nhiêu.

Kết quả ở C4 là điểm xuất phát của phần sau. C4 đạt 15/15 ca kiểm thử bảo mật nhưng chỉ chặn 6/9 tấn công. Một hạn chế khác lộ ra ở C2 và C3: ca SEC05 kiểm quyền đọc collection `salaries` và đạt, nhưng nhân viên quyền thấp vẫn đọc được trường lương nhúng trong `employees` (tấn công A3). Báo cáo trình bày cấu hình C5 như bước xử lý các hạn chế này. C5 đạt 22/22 ca kiểm thử và chặn 9/9 tấn công trong các kịch bản đã chọn; trong đó A8 bị chặn nhờ kiểm đầu vào ở ứng dụng, không phải nhờ cấu hình server. C5 vẫn còn những rủi ro được nêu rõ.

Về chi phí, benchmark gốc gồm 800 lượt chạy với thứ tự cấu hình cố định. Báo cáo kiểm định thống kê trên dữ liệu này, rồi đo lại trên máy thứ hai bằng thiết kế khối ngẫu nhiên để xem ước lượng nào còn đứng vững. Phần mở rộng xét truy vấn trên dữ liệu mã hóa, quản lý khóa, replica set và Queryable Encryption.

Báo cáo gồm sáu chương:

- Chương 1 nêu bài toán SecureHR, câu hỏi nghiên cứu và khoảng trống so với các công trình liên quan.
- Chương 2 trình bày kiến trúc MongoDB và các rủi ro cần kiểm chứng.
- Chương 3 mô tả môi trường C0–C4, các kịch bản và nguồn gốc kết quả.
- Chương 4 đánh giá C0–C4 về bảo mật và hiệu năng.
- Chương 5 trình bày cấu hình C5 và phép đo lại chi phí với thứ tự chạy ngẫu nhiên.
- Chương 6 đánh giá phần mở rộng về mã hóa, khóa và replica set.

Các số thực nghiệm trong báo cáo truy về tệp kết quả của các lượt chạy thật, phép tính lại trên các tệp đó, hoặc bảng tổng hợp SEC gốc, với dữ liệu nhân sự giả lập. Bảng 3.8 và Phụ lục B cho biết số nào đến từ lượt chạy nào.

# KẾT LUẬN VÀ HƯỚNG PHÁT TRIỂN

## Kết luận

Bài toán SecureHR cho thấy một cơ sở dữ liệu có thể đạt kiểm thử phân quyền theo collection mà vẫn để lộ lương. Nguyên nhân là MongoDB phân quyền theo collection, còn dữ liệu nhạy cảm nằm ở cấp trường. Báo cáo trả lời ba câu hỏi nghiên cứu như sau.

**RQ1 – Mỗi lớp chặn được gì và còn lại rủi ro gì.** Số tấn công bị chặn tăng 0, 1, 2, 3, 6, 9 trên 9 từ C0 đến C5. Xác thực đóng truy cập không tài khoản. Phân quyền tối thiểu đóng việc lạm dụng tài khoản ứng dụng. TLS đóng nghe lén. CSFLE đóng ba tấn công đọc trường nhạy cảm, gồm cả quản trị viên database và kẻ có bản sao đĩa. Ba tấn công còn lại đi qua tài khoản ứng dụng hợp lệ và chỉ bị chặn khi C5 thêm schema validation, tắt JavaScript phía server và kiểm đầu vào ở ứng dụng; riêng A8 được đóng bởi mã ứng dụng, không phải bởi server. Kết quả này ủng hộ H1 trong phạm vi 9 kịch bản đã kiểm.

C5 không loại bỏ hết rủi ro. Phép thử quyền ghi phát hiện `hr_staff` ở C5 ban đầu có thể làm giả và tráo ciphertext; sau khi bỏ quyền ghi, cả 12 phép thử của vai trò này bị từ chối. Hai tài khoản còn quyền ghi, `application_user` và `hr_manager`, vẫn thực hiện được cả 14 kết quả thử, gồm 7 phép trên mỗi tài khoản, trên dữ liệu canary. Mã hóa giữ bí mật của giá trị nhưng tự nó không bảo đảm giá trị nằm đúng chỗ.

**RQ2 – Mỗi lớp tốn bao nhiêu và ước lượng nào đứng vững.** Chi phí của CSFLE đứng vững nhất. Nó có ý nghĩa sau hiệu chỉnh Holm ở W1, W5 và W10 trong cả hai thí nghiệm, và khi thứ tự chạy được ngẫu nhiên hóa, p50 của bốn workload có ý nghĩa tăng 10,88–18,40%. TLS tăng khoảng 3–4% ở cả hai thí nghiệm nhưng chưa có ý nghĩa ở từng workload. Ước lượng của RBAC giảm từ +4,04% (Bảng 4.7) xuống +0,76% (Bảng 5.7) khi đổi cùng lúc thứ tự chạy, máy đo, chỉ số (độ trễ trung bình sang p50) và tập workload (16 tổ hợp sang 8 workload). Với xác thực và các thay đổi ở C5, thí nghiệm không phát hiện khác biệt có ý nghĩa trên đường truy cập của tài khoản ứng dụng. Điều này không chứng minh chi phí bằng 0: với 10 lần lặp, benchmark gốc chỉ phát hiện được hiệu ứng từ khoảng 6–17% (MDE trung vị ước lượng), và cần khoảng 113 lần lặp mỗi nhóm để phát hiện hiệu ứng cỡ RBAC. Vì vậy H2 chỉ được ủng hộ rõ ràng cho CSFLE. Phần tài nguyên của H2 chưa kết luận được do thiếu mẫu đo.

**RQ3 – Đánh đổi khi mở rộng.** Với CSFLE randomized, tra cứu theo `citizenId` phải quét và giải mã ở client, có độ trễ trung bình gấp 153,97 lần so với dùng index trên dữ liệu rõ ở 10.000 hồ sơ. Deterministic và blind index giữ được truy vấn bằng với độ trễ ×1,16 và ×1,33. Khi áp deterministic cho trường ít giá trị như `salary`, phép phân tích tần suất khôi phục được 100,00% bản ghi nếu kẻ tấn công có phân phối lương chính xác. Với Queryable Encryption, phép tấn công này khôi phục 0/10.000 bản ghi trên bản sao tĩnh, kể cả khi có phụ trợ chính xác, và QE hỗ trợ cả truy vấn khoảng. Đổi lại, p50 của truy vấn bằng tăng 2,0 lần, truy vấn khoảng tăng 5,3 lần, dữ liệu chưa nén cộng index (đo trước khi compact) lớn hơn khoảng 17,47 lần, và hệ thống phải chạy replica set hoặc sharded cluster.

Bài học về phương pháp áp dụng được ngoài phạm vi MongoDB. Một kiểm thử đạt chỉ chứng minh đúng điều nó kiểm, nên phải kiểm chính dữ liệu cần bảo vệ chứ không chỉ tên collection. Một chi phí nhỏ đo với thứ tự chạy cố định cần được đo lại với thứ tự ngẫu nhiên trước khi quy cho một lớp bảo mật.

## Khuyến nghị

Các khuyến nghị dưới đây áp dụng cho hệ thống có đặc điểm giống SecureHR: dữ liệu cá nhân nhúng trong document, tự triển khai bản Community. Lựa chọn cấu hình theo chi phí và mức bảo vệ nằm ở Bảng 5.11; lựa chọn chế độ mã hóa nằm ở Bảng 6.7.

- **Không dùng C0 và C1 cho môi trường thật.** Ở C1, một tài khoản ứng dụng bị lộ đủ để đọc và xóa dữ liệu.
- **Dùng C3 làm mức tối thiểu** khi không có trường nhạy cảm. Bật TLS cả trong mạng nội bộ: cơ sở là A4 (nghe lén bị chặn từ C3) và RS02–RS03 trên replica set; chi phí mạng thật của TLS chưa được đo.
- **Dùng C5 khi có trường nhạy cảm.** Không dừng ở C4, vì C4 còn để hở ba tấn công đi qua tài khoản ứng dụng.
- **Phân quyền theo dữ liệu, không chỉ theo collection.** Vai trò không cần trường nhạy cảm thì đọc qua view hoặc đọc collection riêng. Ca kiểm thử phải đọc chính trường cần bảo vệ.
- **Giữ quyền ghi ở mức tối thiểu và kiểm tra dữ liệu sau khi giải mã.** Ứng dụng kiểm kiểu dữ liệu, và gắn mã xác thực với `_id` nếu cần phát hiện việc tráo giữa hai hồ sơ.
- **Nâng `mongodb-client-encryption` lên từ 7.2.2** (libmongocrypt từ 1.20.5) để nhận bản vá của CVE-2026-106434 và CVE-2026-106433.
- **Chọn chế độ mã hóa theo từng trường.** Dùng randomized cho trường không cần truy vấn. Chỉ dùng deterministic hoặc blind index cho định danh duy nhất. Xét Queryable Encryption khi cần truy vấn trên trường ít giá trị.
- **Đặt CMK trong KMS và sao lưu key vault riêng.** Khi xóa dữ liệu bằng cách xóa DEK, phải xóa DEK ở cả bản sao lưu và khởi động lại tiến trình còn giữ DEK trong cache.

## Hạn chế và các mối đe dọa đến tính hợp lệ

Phần này theo phân loại của Wohlin và cộng sự [33].

**Tính hợp lệ nội tại.** Benchmark gốc chạy các cấu hình theo thứ tự cố định, nên trôi theo thời gian có thể lẫn vào hiệu ứng của lớp bảo mật. RCBD xử lý điểm này, nhưng lại chạy trên máy khác, với chỉ số và tập workload khác. Vì vậy không tách riêng được phần nào của chênh lệch RBAC đến từ thứ tự chạy. RCBD chạy trước khi sửa quyền của `hr_staff`; quyền của tài khoản dùng để đo không đổi.

**Tính hợp lệ của kết luận thống kê.** Với 10 lần lặp, benchmark gốc không đủ công suất để phát hiện hiệu ứng dưới khoảng 6–17% tùy lớp (Bảng 4.7). Nghiên cứu không định trước ngưỡng tương đương, nên "không phát hiện khác biệt" không có nghĩa là hai cấu hình như nhau. Các số đo ở Chương 6 là mô tả, không có kiểm định giữa các phương án.

**Tính hợp lệ cấu trúc.** Độ trễ đo ở client, gồm cả driver, loopback của Docker và việc mã hóa. Trong các workload của benchmark, chỉ W10 có giải mã, nên chi phí đọc lương trong ứng dụng thật chưa được phản ánh đủ. Ma trận đo 9 kịch bản viết sẵn, không phải toàn bộ không gian tấn công. A8 và SEC22 gọi trực tiếp hàm xử lý, không đi qua HTTP. Phép thử quyền ghi chỉ chạy trên dữ liệu canary. Lab chưa có phép thử bắt tay bằng TLS 1.0/1.1, và server cho phép client kết nối không cần chứng chỉ (`allowConnectionsWithoutCertificates: true`), nên xác thực hai chiều (mTLS) chưa được kiểm. Các phép đo mã hóa chưa chạy lại trên libmongocrypt từ 1.20.5.

**Tính hợp lệ bên ngoài.** Kết quả đến từ 10.000 hồ sơ, hai máy Windows và một `mongod` standalone. Replica set có ba node nhưng cùng một máy, không thử failover và không có độ trễ mạng thật. CMK là tệp cục bộ, nên độ trễ của KMS chưa được đo. Lương của mỗi hồ sơ được rút ngẫu nhiên từ 20 mức với xác suất như nhau (số hồ sơ thực tế mỗi mức không bằng nhau), khác với dữ liệu thật, và điều này ảnh hưởng tới phép đo rò rỉ tần suất.

**Nguồn gốc bằng chứng.** Một số tệp kết quả không ghi tên máy đo; báo cáo dùng thông tin của nhóm và log server để xác định, và đánh dấu từng trường hợp ở Bảng 3.8. Kết quả SEC của lượt 22/08/2026 chỉ còn ở dạng bảng tổng hợp.

## Hướng phát triển

- **Tách trường nhạy cảm sang collection riêng** trên replica set, dùng transaction khi ghi cả hai phần, rồi so chi phí với phương án view của C5.
- **Chống tráo ciphertext.** Dùng DEK theo trường hoặc theo chủ thể kèm kiểm keyId ở ứng dụng, thêm mã xác thực gắn với `_id`, rồi chạy lại phép thử quyền ghi.
- **Nâng libmongocrypt lên từ 1.20.5** và chạy lại bộ SEC, phép thử quyền ghi và bản quét giải mã.
- **Bổ sung kiểm thử TLS:** bắt tay bằng TLS 1.0/1.1 và bắt buộc chứng chỉ phía client.
- **Dùng KMS thật** và đo độ trễ lấy khóa, xoay vòng khóa ở số lượng DEK lớn.
- **Triển khai replica set trên nhiều máy** với xác thực X.509 giữa các thành viên, thử failover và đo chi phí qua mạng.
- **Đánh giá Queryable Encryption rộng hơn:** nhiều bộ tham số, nhiều quy mô dữ liệu, tác động của compaction, và kẻ tấn công quan sát được truy vấn [47], [48].
- **Đo lại chi phí nhỏ với cỡ mẫu lớn hơn.** Ước lượng ở mục 4.3.3 cần khoảng 113 lần lặp mỗi nhóm cho hiệu ứng cỡ RBAC.
- **Đưa bộ SEC và ma trận tấn công vào quy trình tích hợp liên tục** để phát hiện sớm khi cấu hình hoặc quyền thay đổi.
- **Thử trên Enterprise hoặc Atlas** để đánh giá auditing và encryption at rest.

# PHỤ LỤC A. CẤU HÌNH THAM KHẢO CHO LAB

## A.1. Docker Compose

*Ví dụ PL.1. Tệp Compose của C4 (rút gọn từ `MongoDB/docker/c4/compose.yml`)*

```yaml
services:
  mongodb:
    image: mongo:8.0.13-noble
    command: ["mongod", "--config", "/etc/mongod.conf"]
    env_file: ../../.env
    environment:
      LAB_CONFIG: C4
      MONGO_INITDB_DATABASE: secure_hr_db
    ports:
      - "127.0.0.1:${MONGO_HOST_PORT:-27017}:27017"
    volumes:
      - mongodb-data:/data/db
      - ./mongod.conf:/etc/mongod.conf:ro
      - ../shared/init-rbac.js:/docker-entrypoint-initdb.d/10-init-rbac.js:ro
      - ../../certs/generated:/etc/mongodb/tls:ro
    cpus: "${MONGO_CPU_LIMIT:-2.0}"
    mem_limit: "${MONGO_MEMORY_LIMIT:-4g}"
    networks: [secure-lab, host-lab]
networks:
  secure-lab: { driver: bridge, internal: true }
  host-lab: { driver: bridge }
volumes:
  mongodb-data:
```

*Ghi chú Ví dụ PL.1.* Bản rút gọn bỏ khối `healthcheck`, tên container và chính sách khởi động lại.

## A.2. Cấu hình mongod

{{PL_MONGOD}}

## A.3. Danh mục kiểm tra trước khi chạy benchmark

- Chỉ chạy C0 trong mạng lab cô lập.
- Ghi phiên bản MongoDB, driver, Node.js, Docker và tên máy đo vào tệp kết quả.
- Giữ nguyên dữ liệu, index, giới hạn tài nguyên và connection pool giữa các cấu hình; so checksum sau khi nạp.
- Đóng các tiến trình nền không cần thiết và chạy warm-up trước khi đo.
- Ngẫu nhiên hóa thứ tự cấu hình khi muốn quy chênh lệch cho một lớp.
- Lưu dữ liệu thô ra tệp JSON hoặc CSV.
- Không đưa tệp `.env`, khóa riêng, CMK cục bộ hoặc khóa của chứng chỉ vào kho mã nguồn và bộ nộp bài.

# PHỤ LỤC B. TÁI LẬP THỰC NGHIỆM

## B.1. Các lệnh chạy lại

Cần Node.js 20.19–24.x, Docker Engine hoặc Docker Desktop kèm Docker Compose, và OpenSSL. Lệnh `npm install` cài đúng phiên bản ghi trong `package-lock.json`, gồm `mongodb` 7.5.0 và `mongodb-client-encryption` 7.2.1. Chạy các lệnh trong thư mục `MongoDB`.

*Ví dụ PL.3. Môi trường, benchmark gốc và kiểm thử C4*

```
npm install
npm run lab:env                        # sinh tệp môi trường cục bộ
npm run lab:certs                      # sinh CA và chứng chỉ của lab
npm run benchmark:all                  # 800 lượt trên C0–C4
npm run benchmark:validate-unexpected  # đo lại W3, W6, W8 theo thứ tự đảo
npm run security:test                  # SEC01–SEC15 trên C4
npm run verify                         # chạy lại C0–C4 rút gọn và SEC C4
```

*Ghi chú Ví dụ PL.3.* `npm run verify` không chỉ đọc kết quả có sẵn. Lệnh dựng lại C0–C4 với dữ liệu mới, chạy benchmark rút gọn (1 lần lặp, 20 thao tác, 1 và 5 client) vào `benchmark/evidence/verification/`, chạy lại SEC01–SEC15 trên C4, tạo lại bảng tổng hợp và biểu đồ từ 800 lượt gốc, rồi ghi `verification-report.json`. Lần chạy SEC ghi đè `summary/security-test-results.json` (E1-SEC').

*Ví dụ PL.4. Các thí nghiệm C5 và phần mở rộng*

```
npm run analysis:statistics            # kiểm định trên 800 lượt gốc
npm run security:attack-matrix         # A1–A9 trên C0–C5
npm run lab:up -- C5 --fresh
npm run seed -- C5
npm run security:test:c5               # SEC01–SEC22 trên C5
node scripts/security/run-c5-write-probes.mjs
node scripts/security/run-c5-privileged-write-probes.mjs
node scripts/security/scan-decrypt-passthrough.mjs
npm run extension:rcbd                 # 20 khối × 6 cấu hình
npm run extension:rcbd:analyze
npm run extension:encrypted-query      # bốn phương án P, D, R, H
npm run security:key-management        # xoay vòng CMK, crypto-shredding
npm run extension:replica-qe           # replica set và Queryable Encryption
npm run extension:charts               # vẽ biểu đồ phần mở rộng
node benchmark/scripts/extra/rbac-reanalysis-8-workloads.mjs   # E17
```

*Ghi chú Ví dụ PL.4.* Mã hiện tại là C5 sau khi sửa quyền của `hr_staff`. Chạy lại vì vậy cho các kết quả tương ứng với E9, E11, E13, E15 và E16. E7 và E8 là kết quả trước khi sửa quyền, chỉ còn trong thư mục lưu trữ (Bảng PL.1). Các lệnh ghi đè tệp kết quả cùng tên, ví dụ `security:attack-matrix` ghi lại `extension/attack-matrix/attack-matrix.json` (E3); cần sao lưu thư mục `benchmark/` trước khi chạy lại.

Nếu cổng 27017 đang bị dịch vụ khác dùng, đặt biến môi trường `MONGO_HOST_PORT` (ví dụ 27027) trước khi chạy. Cổng vẫn chỉ được publish trên 127.0.0.1.

## B.2. Tệp bằng chứng của từng lượt thực nghiệm

{{PL_EVIDENCE}}

# PHỤ LỤC C. CÁC RỦI RO CÒN LẠI KHÁC SAU C5

Bảng PL.2 bổ sung cho Bảng 5.13 ở mục 5.4.3.

{{PL_RISK}}

# PHỤ LỤC D. SỐ LIỆU BỔ SUNG

Bảng PL.3 bổ sung cho Bảng 4.2 và 4.3 ở mục 4.2.

*Bảng PL.3. Độ trễ đuôi p95/p99 (ms) của C0 và C4*

| Workload | p95 C0 | p95 C4 | p99 C0 | p99 C4 |
|---|---|---|---|---|
| Insert | 3,084 | 3,566 | 4,609 | 5,418 |
| Read theo _id | 3,113 | 3,540 | 4,904 | 5,972 |
| Read theo index | 2,926 | 3,198 | 3,636 | 4,929 |
| Update thường | 3,026 | 3,522 | 4,288 | 6,006 |
| Update trường nhạy cảm | 3,080 | 3,525 | 4,884 | 5,272 |
| Delete | 2,967 | 3,221 | 3,882 | 4,433 |
| Aggregation | 14,940 | 18,795 | 18,811 | 26,884 |
| Sensitive roundtrip | 5,734 | 7,076 | 8,592 | 10,103 |

*Ghi chú Bảng PL.3.* Nguồn: `MongoDB/benchmark/summary/benchmark-summary.csv`, các workload đơn luồng, cột p95 và p99 của C0 và C4 [E1].

---

## Ghi chú cho nhóm (không đưa vào Word)

- Các khối `{{PL_...}}` được ghép từ phần phụ lục của CHUONG_3_BAN_THAO.md và CHUONG_5_BAN_THAO.md.
- Trong Word, phụ lục được đánh số lại theo thứ tự xuất hiện: Bảng PL.1 = bảng tệp bằng chứng (bản thảo Chương 3 gọi là PL.2), Bảng PL.2 = bảng rủi ro khác (bản thảo Chương 5 gọi là PL.1), Ví dụ PL.2 = `mongod.conf` của C3 và C4 (bản thảo Chương 3 gọi là Ví dụ PL.1).
- Bỏ ý "kết hợp blockchain" trong Hướng phát triển của v3.0 vì không nối với kết quả nào của báo cáo.
- Phần này chưa được Codex và Antigravity đối chiếu.

**Bản 2 (18/12/2026, sau đối chiếu V8):** sửa Lời mở đầu (tách SEC05 và A3, C5 là bước trình bày, A8 do ứng dụng chặn), Kết luận (RQ1–RQ3 theo góp ý Codex, 14 kết quả thử = 7 phép × 2 tài khoản), khuyến nghị TLS, hạn chế (TLS 1.0/1.1, mTLS, libmongocrypt 1.20.5, cách rút lương). Phụ lục B thêm điều kiện cài đặt, ghi chú `npm run verify`, lệnh E17 và cảnh báo ghi đè. Thêm Phụ lục D (Bảng PL.3).

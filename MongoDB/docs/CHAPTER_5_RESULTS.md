# CHƯƠNG 5. THỰC NGHIỆM VÀ ĐÁNH GIÁ

> Tài liệu được sinh tự động từ raw benchmark và security-test results lúc 2026-11-26T20:47:07.309Z. Mọi số liệu trong chương này được đọc từ tệp kết quả chạy thực tế; script không chứa số liệu benchmark hard-code.

## 5.1. Mục tiêu thực nghiệm

Thực nghiệm đánh giá đồng thời hai khía cạnh: (1) khả năng thực thi chính sách bảo mật khi lần lượt bổ sung access control, least-privilege RBAC, TLS và explicit CSFLE; (2) chi phí của từng lớp đối với latency, throughput và tài nguyên MongoDB trong cùng một máy, dataset, index và workload. C0 chỉ là baseline cô lập, không phải cấu hình được khuyến nghị cho production.

## 5.2. Môi trường thực nghiệm

| Thông số | Giá trị đo/ghi nhận |
| --- | --- |
| CPU | AMD Ryzen 5 5500U with Radeon Graphics; 6 core vật lý/12 luồng |
| RAM host | 23,338 GiB |
| OS/kiến trúc | Microsoft Windows 11 Home Single Language 10.0.26200; 64-bit |
| MongoDB | 8.0.13; image mongo:8.0.13-noble |
| Node.js/Driver | v24.14.0; mongodb 7.5.0; mongodb-client-encryption 7.2.1 |
| Docker/Compose | 29.6.2; Compose 5.3.1 |
| mongosh | 2.5.8 |
| Giới hạn container MongoDB | 2,0 CPU; 4,0 GiB RAM |
| Dataset | 10.000 employees; seed 20260822; SHA-256 logic 78dec25ca9ceb4b450e4ba68d29136aaadbec718f7f8042bee3e0559dd5f119f |
| Index | _id_; ux_employeeCode {employeeCode:1} unique; ix_departmentId {departmentId:1} |
| Network | mongodb-security-c{0..4}_secure-lab theo từng config; internal=true; host binding={"27017/tcp":[{"HostIp":"127.0.0.1","HostPort":"27017"}]} |

MongoDB được publish duy nhất trên loopback để runner ở host kết nối; Docker network vẫn đặt `internal: true`. C3/C4 xác minh CA và hostname; không sử dụng `tlsAllowInvalidCertificates` hoặc cơ chế bỏ qua kiểm tra chứng thư.

## 5.3. Thiết kế cấu hình C0-C4

| Config | Authentication | RBAC | TLS | Field Encryption | Mục đích |
| --- | --- | --- | --- | --- | --- |
| C0 | Không | Không | Không | Không | Baseline trong local/Docker lab cô lập |
| C1 | SCRAM-SHA-256 | Built-in readWrite | Không | Không | Đo access-control cơ bản |
| C2 | SCRAM-SHA-256 | Custom least privilege | Không | Không | Đo ảnh hưởng RBAC hẹp |
| C3 | SCRAM-SHA-256 | Custom least privilege | requireTLS | Không | Đo thêm chi phí TLS |
| C4 | SCRAM-SHA-256 | Custom least privilege | requireTLS | Explicit CSFLE | Bảo vệ ba trường nhạy cảm ở client |

C1 không được diễn giải là authentication độc lập hoàn toàn với authorization: MongoDB thực thi authentication và role-based authorization khi access control được bật. Sự khác nhau giữa C1 và C2 nằm ở độ rộng role: C1 dùng `readWrite`, C2 trở đi dùng custom privileges theo collection/action. C4 dùng explicit CSFLE, không phải native WiredTiger Encryption at Rest.

## 5.4. Dataset

Dataset gồm 10.000 hồ sơ nhân viên giả lập, sinh bằng seed cố định 20260822; email dùng miền `example.invalid`, identifier đều có tiền tố `SYN-`. Checksum logic là `78dec25ca9ceb4b450e4ba68d29136aaadbec718f7f8042bee3e0559dd5f119f`. C0-C4 dùng cùng dữ liệu logic và các index `_id_`, `ux_employeeCode`, `ix_departmentId`. Riêng C4 lưu `citizenId`, `salary`, `bankAccount` dưới dạng BSON Binary subtype 6 và có key-vault index bắt buộc nằm ở database `encryption`, tách khỏi `secure_hr_db`.

## 5.5. Workload

| Mã | Thao tác | Nội dung |
| --- | --- | --- |
| W1 | INSERT | Mã hóa trước insert ở C4; cleanup ngoài khoảng đo |
| W2 | READ BY _id | Đọc ngẫu nhiên theo index mặc định |
| W3 | READ BY INDEX | Đọc theo employeeCode |
| W4 | UPDATE | Cập nhật field không nhạy cảm benchmarkTag |
| W5 | UPDATE SENSITIVE | Cập nhật salary; C4 gồm explicit encrypt |
| W6 | DELETE | Xóa tập document chuẩn bị riêng và reset sau lượt |
| W7 | AGGREGATION | Group theo departmentId và đếm active |
| W8 | CONCURRENT READ | Các mức 1, 5, 10, 20 client |
| W9 | CONCURRENT WRITE | Các mức 1, 5, 10, 20 client |
| W10 | SENSITIVE ROUNDTRIP | Encrypt + insert + fetch + decrypt ở C4; plaintext tương đương ở C0-C3 |

## 5.6. Quy trình benchmark

Mỗi workload được warm-up 200 operation tối đa trước khi lấy mẫu. Kết quả chính dùng 10 lần lặp, 1000 operation/lần (W7 dùng số lần aggregation riêng). Thứ tự workload được shuffle bằng seed cố định theo repetition và được áp dụng giống nhau cho C0-C4. Thứ tự cấu hình chính được kiểm soát cố định C0→C1→C2→C3→C4; tác động thứ tự/JIT được xem là một nguồn nhiễu và được kiểm tra bổ sung khi xuất hiện kết quả ngược kỳ vọng. Dữ liệu tạm của INSERT/DELETE được dọn sau lượt; UPDATE khôi phục dữ liệu ban đầu ngoài khoảng đo. Latency từng operation được lưu trong `benchmark/raw/C0-C4`.

Throughput được tính bằng tổng số operation chia tổng thời gian đo; P50/P95/P99 được tính trực tiếp từ raw latency. Standard deviation dùng từng operation; 95% confidence interval được tính trên mean latency của các repetition. `docker stats --no-stream` được gọi định kỳ 500 ms và thu 1.791 mẫu trên toàn bộ benchmark. Có 350/800 run ngắn hơn một chu kỳ lấy mẫu nên raw file giữ mẫu hoàn tất gần nhất và gắn warning. CPU theo quy ước của `docker stats`: 100% tương ứng xấp xỉ một CPU logic; giới hạn 2 CPU cho phép giá trị tới khoảng 200%.

## 5.7. Kết quả security testing

| ID | Kỳ vọng | Thực tế | Trạng thái | Thời điểm | Bằng chứng/tin nhắn |
| --- | --- | --- | --- | --- | --- |
| SEC01 | Unauthenticated database read is rejected | Rejected | PASS | 2026-08-22T11:27:21.948Z | Command find requires authentication |
| SEC02 | Wrong username/password is rejected | Rejected | PASS | 2026-08-22T11:27:21.982Z | Authentication failed. |
| SEC03 | Valid application credential authenticates | Authenticated; employee count=10000 | PASS | 2026-08-22T11:27:22.018Z | SCRAM-SHA-256 application credential accepted. |
| SEC04 | hr_staff can read employees | Allowed | PASS | 2026-08-22T11:27:22.053Z | Collection-level find privilege evaluated. |
| SEC05 | hr_staff cannot read salaries | Rejected | PASS | 2026-08-22T11:27:22.089Z | not authorized on secure_hr_db to execute command { find: "salaries", filter: {}, limit: 1, singleBatch: true, lsid: { id: UUID("f1aa5aaa-7a52-4124-9026-23b5e4ae3365") }, $db: "secure_hr_db" } |
| SEC06 | auditor cannot insert employees | Rejected | PASS | 2026-08-22T11:27:22.124Z | not authorized on secure_hr_db to execute command { insert: "employees", documents: [ { _id: ObjectId('6a89879a02c34c8205fb732f'), employeeCode: "SEC06-NO-WRITE" } ], ordered: true, lsid: { id: UUID("5c251459-f077-4ce9-8ac5-d0ce391c44a2") }, $db: "secure_hr_db" } |
| SEC07 | auditor cannot update employees | Rejected | PASS | 2026-08-22T11:27:22.174Z | not authorized on secure_hr_db to execute command { update: "employees", updates: [ { q: { _id: ObjectId('ffffffffffffffffffffffff') }, u: { $set: { benchmarkTag: "SEC07" } } } ], ordered: true, lsid: { id: UUID("9faa39fc-f765-4a5b-a43f-0c3a444d107f") }, $db: "secure_hr_db" } |
| SEC08 | auditor cannot delete employees | Rejected | PASS | 2026-08-22T11:27:22.213Z | not authorized on secure_hr_db to execute command { delete: "employees", deletes: [ { q: { _id: ObjectId('ffffffffffffffffffffffff') }, limit: 1 } ], ordered: true, lsid: { id: UUID("1f43bf86-7d9a-43e1-8417-1ea57c5a03f1") }, $db: "secure_hr_db" } |
| SEC09 | application_user cannot drop secure_hr_db | Rejected | PASS | 2026-08-22T11:27:22.247Z | not authorized on secure_hr_db to execute command { dropDatabase: 1, lsid: { id: UUID("7f680ffd-9622-402e-bbf8-bf269536231f") }, $db: "secure_hr_db" } |
| SEC10 | Plaintext connection is rejected by requireTLS | Rejected | PASS | 2026-08-22T11:27:22.280Z | connection <monitor> to 127.0.0.1:27017 closed |
| SEC11 | TLS connection with trusted CA and hostname validation succeeds | TLS verified and read succeeded | PASS | 2026-08-22T11:27:25.290Z | CA file=certs\generated\ca.crt; invalid-certificate bypass=false |
| SEC12 | Direct MongoDB read sees BSON Binary subtype 6 for sensitive fields | All three fields are ciphertext (BSON Binary subtype 6) | PASS | 2026-08-22T11:27:25.324Z | Checked citizenId, salary, and bankAccount without printing values. |
| SEC13 | Authorized application with key decrypts sensitive fields | Decryption succeeded | PASS | 2026-08-22T11:27:25.360Z | Plaintext was validated in memory and was not logged. |
| SEC14 | MongoDB host port is loopback-only and Docker network is internal | Host bindings=127.0.0.1:27017; internal=true | PASS | 2026-08-22T11:27:25.413Z | Runtime Docker inspection used as evidence. |
| SEC15 | Application security log has required fields and no plaintext secret/identifier | Structured redacted event found | PASS | 2026-08-22T11:27:25.592Z | Log path=logs\security-events.jsonl |

Bộ test đạt 15/15 PASS. Các test SEC01-SEC09 chứng minh access control và least-privilege role được server thực thi; SEC10-SEC11 kiểm tra chính sách TLS; SEC12-SEC13 phân biệt quan sát ciphertext ở database với khả năng giải mã của application có key; SEC14 kiểm tra network exposure runtime; SEC15 kiểm tra schema/redaction của application security log. MongoDB system log và application log là bằng chứng vận hành của bản Community, không được gọi là native MongoDB Auditing.

## 5.8. Kết quả benchmark

#### W1 - INSERT

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 2,330 | 2,225 | 3,084 | 4,609 | 429,20 | 58,18/114,67 | 175,95/305,50 | 0,000 |
| C1 | 1 | 10.000 | 2,328 | 2,207 | 3,116 | 4,676 | 429,51 | 69,47/124,57 | 276,68/399,60 | 0,000 |
| C2 | 1 | 10.000 | 2,428 | 2,265 | 3,468 | 5,150 | 411,85 | 96,38/130,74 | 272,52/402,90 | 0,000 |
| C3 | 1 | 10.000 | 2,479 | 2,346 | 3,310 | 4,833 | 403,34 | 76,83/145,13 | 289,46/392,80 | 0,000 |
| C4 | 1 | 10.000 | 2,750 | 2,634 | 3,566 | 5,418 | 363,50 | 86,33/136,83 | 327,73/438,20 | 0,000 |

#### W2 - READ_BY_ID

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 2,330 | 2,216 | 3,113 | 4,904 | 429,21 | 66,27/117,95 | 194,22/306,90 | 0,000 |
| C1 | 1 | 10.000 | 2,323 | 2,215 | 3,074 | 4,600 | 430,46 | 58,04/113,33 | 246,20/265,40 | 0,000 |
| C2 | 1 | 10.000 | 2,386 | 2,249 | 3,251 | 5,344 | 419,01 | 62,43/135,41 | 260,21/385,00 | 0,000 |
| C3 | 1 | 10.000 | 2,458 | 2,357 | 3,217 | 4,434 | 406,69 | 68,71/125,09 | 294,29/411,60 | 0,000 |
| C4 | 1 | 10.000 | 2,570 | 2,412 | 3,540 | 5,972 | 388,95 | 87,60/130,52 | 352,92/430,70 | 0,000 |

#### W3 - READ_BY_INDEX

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 2,303 | 2,227 | 2,926 | 3,636 | 434,17 | 51,96/100,79 | 179,29/282,60 | 0,000 |
| C1 | 1 | 10.000 | 2,323 | 2,222 | 3,003 | 4,123 | 430,52 | 74,08/121,29 | 286,04/392,50 | 0,000 |
| C2 | 1 | 10.000 | 2,478 | 2,293 | 3,526 | 6,229 | 403,53 | 64,55/118,23 | 271,56/397,70 | 0,000 |
| C3 | 1 | 10.000 | 2,536 | 2,402 | 3,418 | 5,457 | 394,28 | 84,50/137,90 | 286,96/408,70 | 0,000 |
| C4 | 1 | 10.000 | 2,493 | 2,396 | 3,198 | 4,930 | 400,99 | 55,40/119,24 | 309,76/429,90 | 0,000 |

#### W4 - UPDATE_NON_SENSITIVE

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 2,354 | 2,262 | 3,026 | 4,288 | 424,79 | 56,46/103,49 | 174,20/269,40 | 0,000 |
| C1 | 1 | 10.000 | 2,385 | 2,269 | 3,142 | 4,817 | 419,21 | 76,84/117,50 | 300,69/400,30 | 0,000 |
| C2 | 1 | 10.000 | 2,436 | 2,294 | 3,278 | 5,404 | 410,52 | 61,81/124,70 | 279,55/397,20 | 0,000 |
| C3 | 1 | 10.000 | 2,512 | 2,364 | 3,385 | 4,869 | 397,94 | 72,20/130,70 | 305,90/428,20 | 0,000 |
| C4 | 1 | 10.000 | 2,705 | 2,434 | 3,522 | 6,006 | 369,55 | 104,58/142,94 | 343,88/436,60 | 0,000 |

#### W5 - UPDATE_SENSITIVE_FIELD

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 2,365 | 2,267 | 3,081 | 4,884 | 422,81 | 74,23/109,65 | 209,11/296,20 | 0,000 |
| C1 | 1 | 10.000 | 2,371 | 2,244 | 3,118 | 5,033 | 421,72 | 58,35/117,33 | 278,61/370,60 | 0,000 |
| C2 | 1 | 10.000 | 2,410 | 2,286 | 3,248 | 4,972 | 414,94 | 51,29/106,77 | 279,33/382,90 | 0,000 |
| C3 | 1 | 10.000 | 2,532 | 2,411 | 3,420 | 5,108 | 394,84 | 83,65/142,07 | 309,69/422,60 | 0,000 |
| C4 | 1 | 10.000 | 2,705 | 2,594 | 3,525 | 5,272 | 369,53 | 72,10/139,20 | 315,87/432,40 | 0,000 |

#### W6 - DELETE

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 2,295 | 2,212 | 2,967 | 3,882 | 435,62 | 63,22/119,05 | 164,85/312,80 | 0,000 |
| C1 | 1 | 10.000 | 2,314 | 2,209 | 3,013 | 4,054 | 432,02 | 72,57/114,31 | 305,19/405,30 | 0,000 |
| C2 | 1 | 10.000 | 2,326 | 2,227 | 3,056 | 4,522 | 429,85 | 77,92/127,11 | 268,97/397,80 | 0,000 |
| C3 | 1 | 10.000 | 2,512 | 2,362 | 3,413 | 5,344 | 398,02 | 83,66/139,37 | 285,86/419,00 | 0,000 |
| C4 | 1 | 10.000 | 2,478 | 2,374 | 3,221 | 4,433 | 403,44 | 69,00/145,31 | 320,81/444,40 | 0,000 |

#### W7 - AGGREGATION

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 200 | 10,743 | 10,015 | 14,940 | 18,811 | 93,08 | 40,34/79,92 | 179,67/305,40 | 0,000 |
| C1 | 1 | 200 | 10,225 | 9,609 | 13,982 | 25,468 | 97,78 | 32,97/86,13 | 286,64/396,80 | 0,000 |
| C2 | 1 | 200 | 10,785 | 10,126 | 15,184 | 18,642 | 92,71 | 41,02/107,44 | 314,69/395,70 | 0,000 |
| C3 | 1 | 200 | 10,036 | 9,834 | 12,915 | 15,386 | 99,63 | 38,82/92,34 | 296,41/415,40 | 0,000 |
| C4 | 1 | 200 | 12,646 | 12,045 | 18,795 | 26,884 | 79,07 | 37,66/94,55 | 325,02/435,40 | 0,000 |

#### W8 - CONCURRENT_READ

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 2,347 | 2,248 | 3,097 | 4,266 | 426,01 | 82,92/122,36 | 212,37/302,30 | 0,000 |
| C1 | 1 | 10.000 | 2,382 | 2,252 | 3,144 | 5,355 | 419,68 | 55,27/115,83 | 287,55/393,10 | 0,000 |
| C2 | 1 | 10.000 | 2,580 | 2,348 | 3,953 | 6,538 | 387,57 | 64,94/139,33 | 293,03/411,90 | 0,000 |
| C3 | 1 | 10.000 | 2,549 | 2,420 | 3,367 | 5,214 | 392,24 | 70,87/129,98 | 282,30/421,80 | 0,000 |
| C4 | 1 | 10.000 | 2,488 | 2,366 | 3,261 | 4,549 | 401,84 | 57,92/139,23 | 318,29/433,80 | 0,000 |
| C0 | 5 | 10.000 | 3,293 | 3,065 | 5,037 | 9,001 | 1.515,90 | 28,07/81,08 | 173,36/294,90 | 0,000 |
| C1 | 5 | 10.000 | 3,289 | 3,027 | 4,892 | 9,469 | 1.517,97 | 34,30/80,08 | 274,61/382,10 | 0,000 |
| C2 | 5 | 10.000 | 3,491 | 3,184 | 5,439 | 10,331 | 1.430,13 | 18,59/82,48 | 263,14/354,50 | 0,000 |
| C3 | 5 | 10.000 | 3,480 | 3,325 | 4,699 | 8,779 | 1.434,79 | 21,18/84,52 | 272,02/395,50 | 0,000 |
| C4 | 5 | 10.000 | 3,895 | 3,476 | 6,441 | 10,830 | 1.281,73 | 50,20/101,66 | 326,54/412,40 | 0,000 |
| C0 | 10 | 10.000 | 6,468 | 6,036 | 9,923 | 14,253 | 1.542,75 | 12,76/74,39 | 146,41/167,30 | 0,000 |
| C1 | 10 | 10.000 | 6,173 | 5,885 | 8,364 | 14,512 | 1.616,89 | 23,03/87,60 | 285,97/394,40 | 0,000 |
| C2 | 10 | 10.000 | 6,708 | 6,046 | 11,578 | 18,596 | 1.488,48 | 32,54/81,27 | 266,01/398,10 | 0,000 |
| C3 | 10 | 10.000 | 6,701 | 6,525 | 8,804 | 12,657 | 1.486,66 | 56,73/117,23 | 284,03/417,80 | 0,000 |
| C4 | 10 | 10.000 | 7,359 | 6,894 | 11,048 | 15,420 | 1.356,54 | 50,49/110,21 | 295,89/405,10 | 0,000 |
| C0 | 20 | 10.000 | 11,546 | 11,116 | 15,750 | 20,373 | 1.729,30 | 45,78/117,10 | 179,59/278,90 | 0,000 |
| C1 | 20 | 10.000 | 11,515 | 11,127 | 15,265 | 19,623 | 1.733,86 | 33,58/138,19 | 277,73/405,60 | 0,000 |
| C2 | 20 | 10.000 | 13,078 | 12,749 | 17,855 | 24,280 | 1.526,79 | 20,04/122,05 | 244,47/265,40 | 0,000 |
| C3 | 20 | 10.000 | 13,782 | 13,106 | 20,225 | 31,241 | 1.448,63 | 42,16/113,42 | 302,50/406,60 | 0,000 |
| C4 | 20 | 10.000 | 13,895 | 13,532 | 19,174 | 24,419 | 1.433,13 | 50,67/94,52 | 302,22/434,60 | 0,000 |

#### W9 - CONCURRENT_WRITE

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 2,364 | 2,261 | 3,092 | 4,733 | 422,96 | 68,51/110,25 | 203,14/304,40 | 0,000 |
| C1 | 1 | 10.000 | 2,338 | 2,237 | 3,052 | 4,261 | 427,63 | 69,55/140,12 | 277,22/399,70 | 0,000 |
| C2 | 1 | 10.000 | 2,421 | 2,293 | 3,284 | 4,809 | 413,02 | 57,01/125,54 | 274,49/376,00 | 0,000 |
| C3 | 1 | 10.000 | 2,508 | 2,366 | 3,385 | 4,933 | 398,62 | 90,17/137,44 | 345,74/419,20 | 0,000 |
| C4 | 1 | 10.000 | 2,543 | 2,417 | 3,435 | 4,999 | 393,21 | 98,00/148,77 | 350,30/434,20 | 0,000 |
| C0 | 5 | 10.000 | 3,025 | 2,807 | 4,208 | 8,976 | 1.649,78 | 33,28/82,62 | 173,57/303,40 | 0,000 |
| C1 | 5 | 10.000 | 3,044 | 2,783 | 3,977 | 11,699 | 1.639,70 | 18,79/74,05 | 296,28/385,60 | 0,000 |
| C2 | 5 | 10.000 | 3,159 | 2,847 | 4,274 | 12,550 | 1.579,26 | 29,27/80,72 | 285,72/402,70 | 0,000 |
| C3 | 5 | 10.000 | 3,422 | 3,153 | 4,532 | 12,141 | 1.458,39 | 43,65/106,41 | 296,54/414,70 | 0,000 |
| C4 | 5 | 10.000 | 3,678 | 3,251 | 5,888 | 14,074 | 1.357,45 | 36,41/109,96 | 296,28/441,20 | 0,000 |
| C0 | 10 | 10.000 | 5,792 | 5,290 | 9,198 | 14,969 | 1.721,81 | 35,77/76,76 | 173,70/303,90 | 0,000 |
| C1 | 10 | 10.000 | 5,646 | 5,281 | 8,577 | 12,216 | 1.767,37 | 37,04/79,98 | 268,74/369,60 | 0,000 |
| C2 | 10 | 10.000 | 5,807 | 5,472 | 8,522 | 13,097 | 1.716,30 | 47,76/81,99 | 286,71/402,00 | 0,000 |
| C3 | 10 | 10.000 | 7,000 | 6,383 | 11,154 | 21,506 | 1.424,62 | 29,05/96,82 | 290,13/401,50 | 0,000 |
| C4 | 10 | 10.000 | 7,084 | 6,359 | 11,531 | 18,875 | 1.409,49 | 41,72/107,55 | 338,30/422,70 | 0,000 |
| C0 | 20 | 10.000 | 11,419 | 10,719 | 17,268 | 27,108 | 1.745,10 | 16,06/84,48 | 160,20/272,70 | 0,000 |
| C1 | 20 | 10.000 | 11,023 | 10,174 | 17,346 | 24,966 | 1.810,40 | 37,25/85,68 | 281,50/388,90 | 0,000 |
| C2 | 20 | 10.000 | 11,217 | 10,515 | 16,769 | 25,905 | 1.777,19 | 32,31/79,34 | 291,57/413,20 | 0,000 |
| C3 | 20 | 10.000 | 13,557 | 12,597 | 22,027 | 31,642 | 1.472,19 | 32,96/83,22 | 282,32/381,00 | 0,000 |
| C4 | 20 | 10.000 | 14,027 | 12,802 | 21,754 | 29,430 | 1.423,11 | 25,29/75,02 | 287,12/389,40 | 0,000 |

#### W10 - SENSITIVE_FIELD_ROUNDTRIP

| Config | Clients | Ops | Avg (ms) | P50 | P95 | P99 | Throughput (ops/s) | CPU avg/peak (%) | RAM avg/peak (MiB) | Error (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | 1 | 10.000 | 4,604 | 4,473 | 5,734 | 8,592 | 217,18 | 60,74/113,22 | 184,05/309,40 | 0,000 |
| C1 | 1 | 10.000 | 4,568 | 4,465 | 5,575 | 8,400 | 218,91 | 59,59/126,10 | 282,80/407,80 | 0,000 |
| C2 | 1 | 10.000 | 4,790 | 4,522 | 6,740 | 9,868 | 208,78 | 63,07/139,48 | 266,51/405,80 | 0,000 |
| C3 | 1 | 10.000 | 4,911 | 4,780 | 6,162 | 9,109 | 203,60 | 68,77/140,42 | 296,12/422,40 | 0,000 |
| C4 | 1 | 10.000 | 5,357 | 5,167 | 7,076 | 10,103 | 186,64 | 70,43/139,58 | 310,43/437,00 | 0,000 |

### Overhead theo C0 và theo từng lớp

| Config | So với | Workload | Clients | Latency overhead (%) | Throughput loss (%) | Vs C0 latency (%) | Vs C0 throughput loss (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| C1 | C0 | W1 | 1 | -0,07 | -0,07 | -0,07 | -0,07 |
| C2 | C1 | W1 | 1 | 4,29 | 4,11 | 4,21 | 4,04 |
| C3 | C2 | W1 | 1 | 2,10 | 2,07 | 6,40 | 6,03 |
| C4 | C3 | W1 | 1 | 10,96 | 9,88 | 18,06 | 15,31 |
| C1 | C0 | W2 | 1 | -0,29 | -0,29 | -0,29 | -0,29 |
| C2 | C1 | W2 | 1 | 2,73 | 2,66 | 2,44 | 2,38 |
| C3 | C2 | W2 | 1 | 3,02 | 2,94 | 5,53 | 5,25 |
| C4 | C3 | W2 | 1 | 4,56 | 4,36 | 10,34 | 9,38 |
| C1 | C0 | W3 | 1 | 0,85 | 0,84 | 0,85 | 0,84 |
| C2 | C1 | W3 | 1 | 6,69 | 6,27 | 7,60 | 7,06 |
| C3 | C2 | W3 | 1 | 2,33 | 2,29 | 10,10 | 9,19 |
| C4 | C3 | W3 | 1 | -1,68 | -1,70 | 8,26 | 7,64 |
| C1 | C0 | W4 | 1 | 1,33 | 1,31 | 1,33 | 1,31 |
| C2 | C1 | W4 | 1 | 2,11 | 2,07 | 3,47 | 3,36 |
| C3 | C2 | W4 | 1 | 3,15 | 3,06 | 6,73 | 6,32 |
| C4 | C3 | W4 | 1 | 7,69 | 7,14 | 14,94 | 13,00 |
| C1 | C0 | W5 | 1 | 0,26 | 0,26 | 0,26 | 0,26 |
| C2 | C1 | W5 | 1 | 1,63 | 1,61 | 1,89 | 1,86 |
| C3 | C2 | W5 | 1 | 5,07 | 4,85 | 7,06 | 6,62 |
| C4 | C3 | W5 | 1 | 6,86 | 6,41 | 14,40 | 12,60 |
| C1 | C0 | W6 | 1 | 0,83 | 0,83 | 0,83 | 0,83 |
| C2 | C1 | W6 | 1 | 0,51 | 0,50 | 1,34 | 1,33 |
| C3 | C2 | W6 | 1 | 7,99 | 7,40 | 9,43 | 8,63 |
| C4 | C3 | W6 | 1 | -1,35 | -1,36 | 7,95 | 7,39 |
| C1 | C0 | W7 | 1 | -4,82 | -5,05 | -4,82 | -5,05 |
| C2 | C1 | W7 | 1 | 5,48 | 5,19 | 0,39 | 0,39 |
| C3 | C2 | W7 | 1 | -6,95 | -7,47 | -6,58 | -7,04 |
| C4 | C3 | W7 | 1 | 26,01 | 20,64 | 17,71 | 15,05 |
| C1 | C0 | W8 | 1 | 1,51 | 1,48 | 1,51 | 1,48 |
| C2 | C1 | W8 | 1 | 8,29 | 7,65 | 9,92 | 9,02 |
| C3 | C2 | W8 | 1 | -1,20 | -1,20 | 8,60 | 7,93 |
| C4 | C3 | W8 | 1 | -2,39 | -2,45 | 6,00 | 5,67 |
| C1 | C0 | W8 | 5 | -0,14 | -0,14 | -0,14 | -0,14 |
| C2 | C1 | W8 | 5 | 6,15 | 5,79 | 6,00 | 5,66 |
| C3 | C2 | W8 | 5 | -0,32 | -0,33 | 5,67 | 5,35 |
| C4 | C3 | W8 | 5 | 11,93 | 10,67 | 18,27 | 15,45 |
| C1 | C0 | W8 | 10 | -4,57 | -4,81 | -4,57 | -4,81 |
| C2 | C1 | W8 | 10 | 8,67 | 7,94 | 3,71 | 3,52 |
| C3 | C2 | W8 | 10 | -0,11 | 0,12 | 3,60 | 3,64 |
| C4 | C3 | W8 | 10 | 9,82 | 8,75 | 13,77 | 12,07 |
| C1 | C0 | W8 | 20 | -0,27 | -0,26 | -0,27 | -0,26 |
| C2 | C1 | W8 | 20 | 13,57 | 11,94 | 13,27 | 11,71 |
| C3 | C2 | W8 | 20 | 5,38 | 5,12 | 19,36 | 16,23 |
| C4 | C3 | W8 | 20 | 0,82 | 1,07 | 20,35 | 17,13 |
| C1 | C0 | W9 | 1 | -1,09 | -1,10 | -1,09 | -1,10 |
| C2 | C1 | W9 | 1 | 3,53 | 3,42 | 2,40 | 2,35 |
| C3 | C2 | W9 | 1 | 3,61 | 3,49 | 6,10 | 5,75 |
| C4 | C3 | W9 | 1 | 1,38 | 1,36 | 7,56 | 7,03 |
| C1 | C0 | W9 | 5 | 0,60 | 0,61 | 0,60 | 0,61 |
| C2 | C1 | W9 | 5 | 3,78 | 3,69 | 4,41 | 4,27 |
| C3 | C2 | W9 | 5 | 8,34 | 7,65 | 13,12 | 11,60 |
| C4 | C3 | W9 | 5 | 7,46 | 6,92 | 21,56 | 17,72 |
| C1 | C0 | W9 | 10 | -2,52 | -2,65 | -2,52 | -2,65 |
| C2 | C1 | W9 | 10 | 2,84 | 2,89 | 0,25 | 0,32 |
| C3 | C2 | W9 | 10 | 20,56 | 17,00 | 20,86 | 17,26 |
| C4 | C3 | W9 | 10 | 1,20 | 1,06 | 22,30 | 18,14 |
| C1 | C0 | W9 | 20 | -3,47 | -3,74 | -3,47 | -3,74 |
| C2 | C1 | W9 | 20 | 1,76 | 1,83 | -1,78 | -1,84 |
| C3 | C2 | W9 | 20 | 20,87 | 17,16 | 18,72 | 15,64 |
| C4 | C3 | W9 | 20 | 3,47 | 3,33 | 22,84 | 18,45 |
| C1 | C0 | W10 | 1 | -0,79 | -0,80 | -0,79 | -0,80 |
| C2 | C1 | W10 | 1 | 4,86 | 4,63 | 4,03 | 3,87 |
| C3 | C2 | W10 | 1 | 2,54 | 2,48 | 6,67 | 6,25 |
| C4 | C3 | W10 | 1 | 9,09 | 8,33 | 16,36 | 14,06 |

Các tỷ lệ trên chỉ mô tả máy và workload của nghiên cứu này. Một giá trị âm không được chỉnh sửa hoặc loại bỏ; nó được giữ nguyên và xem xét trong bối cảnh cache, test order, GC, Docker scheduling và sai số lấy mẫu.

### Kiểm tra kết quả C4 nhanh hơn C3

Benchmark chính ghi nhận W3/c1 (-1,68%), W6/c1 (-1,35%), W8/c1 (-2,39%). Vì ba workload này không thực hiện mã hóa field trong cửa sổ đo, nghiên cứu đã chạy validation riêng 10 lần/workload theo thứ tự đảo C4→C3, không lấy resource sample để tránh tiến trình `docker stats` can thiệp. Kết quả validation:

| Workload | C3 avg (ms) | C4 avg (ms) | C4/C3 (%) | CI 95% C3 | CI 95% C4 | CI chồng lấn |
| --- | --- | --- | --- | --- | --- | --- |
| W3 | 2,488 | 2,497 | 0,35 | ±0,090 | ±0,052 | Có |
| W6 | 2,353 | 2,456 | 4,36 | ±0,057 | ±0,084 | Có |
| W8 | 2,469 | 2,424 | -1,84 | ±0,056 | ±0,063 | Có |

Ở validation, W3 và W6 đổi sang overhead dương, còn W8 vẫn âm nhẹ; khoảng tin cậy 95% C3/C4 chồng lấn ở cả ba workload. Do đó dấu âm của benchmark chính không đủ chứng minh CSFLE làm nhanh hơn. Cách giải thích thận trọng là các chênh lệch nhỏ nằm trong nhiễu cache/JIT/Docker scheduling của môi trường một máy. Dữ liệu chính không bị thay thế; validation được lưu riêng trong `benchmark/evidence/validation/`.

## 5.9. Ảnh hưởng của Authentication

Trong 16 tổ hợp workload/concurrency có cặp dữ liệu so sánh, trung vị thay đổi average latency của lớp Authentication/access control là **-0,20%**, còn trung vị throughput loss là **-0,20%**. Giá trị âm, nếu xuất hiện, biểu thị cấu hình bảo mật đo được nhanh hơn baseline tương ứng trong mẫu này; đó không được diễn giải là lớp bảo mật làm tăng hiệu năng mà là tín hiệu cần xét cache, scheduling, GC và nhiễu đo. Tổ hợp có P95 tuyệt đối lớn nhất trong nhóm là W9 (concurrency 20), P95=17,346 ms.

## 5.10. Ảnh hưởng của RBAC

Trong 16 tổ hợp workload/concurrency có cặp dữ liệu so sánh, trung vị thay đổi average latency của lớp least-privilege RBAC là **4,03%**, còn trung vị throughput loss là **3,90%**. Giá trị âm, nếu xuất hiện, biểu thị cấu hình bảo mật đo được nhanh hơn baseline tương ứng trong mẫu này; đó không được diễn giải là lớp bảo mật làm tăng hiệu năng mà là tín hiệu cần xét cache, scheduling, GC và nhiễu đo. Tổ hợp có P95 tuyệt đối lớn nhất trong nhóm là W8 (concurrency 20), P95=17,855 ms.

RBAC chủ yếu thay đổi tập privilege mà server kiểm tra, không thay đổi dataset/index. Bằng chứng quan trọng nhất là SEC04-SEC09: thao tác hợp lệ vẫn chạy trong khi đọc/ghi/drop trái quyền bị từ chối.

## 5.11. Ảnh hưởng của TLS

Trong 16 tổ hợp workload/concurrency có cặp dữ liệu so sánh, trung vị thay đổi average latency của lớp TLS là **3,08%**, còn trung vị throughput loss là **3,00%**. Giá trị âm, nếu xuất hiện, biểu thị cấu hình bảo mật đo được nhanh hơn baseline tương ứng trong mẫu này; đó không được diễn giải là lớp bảo mật làm tăng hiệu năng mà là tín hiệu cần xét cache, scheduling, GC và nhiễu đo. Tổ hợp có P95 tuyệt đối lớn nhất trong nhóm là W9 (concurrency 20), P95=22,027 ms.

SEC10 và SEC11 cho thấy C3/C4 thực thi `requireTLS`: kết nối plaintext bị loại bỏ còn kết nối tin CA lab thành công. Overhead nêu trên bao gồm mã hóa record TLS và trạng thái connection pool của Node driver trong phạm vi loopback Docker.

## 5.12. Ảnh hưởng của Field Encryption

Trong 16 tổ hợp workload/concurrency có cặp dữ liệu so sánh, trung vị thay đổi average latency của lớp explicit CSFLE là **5,71%**, còn trung vị throughput loss là **5,39%**. Giá trị âm, nếu xuất hiện, biểu thị cấu hình bảo mật đo được nhanh hơn baseline tương ứng trong mẫu này; đó không được diễn giải là lớp bảo mật làm tăng hiệu năng mà là tín hiệu cần xét cache, scheduling, GC và nhiễu đo. Tổ hợp có P95 tuyệt đối lớn nhất trong nhóm là W9 (concurrency 20), P95=21,754 ms.

W5 và W10 là hai workload phản ánh trực tiếp chi phí mã hóa/giải mã. So với C3, C4 đo được latency W5 thay đổi **6,86%** và throughput loss **6,41%**; với W10, hai giá trị tương ứng là **9,09%** và **8,33%**. SEC12 xác nhận server chỉ quan sát ciphertext, còn SEC13 xác nhận client có local master key và quyền đọc key vault có thể giải mã. Local KMS được dùng để tái tạo lab, không đại diện cho độ trễ hay mô hình vận hành của production KMS.

## 5.13. Ảnh hưởng của concurrency

W8/W9 cho thấy quan hệ giữa số client và throughput/latency trong giới hạn connection pool và container. Các đường cong được lưu ở `benchmark/charts/throughput-by-concurrency.*` và `benchmark/charts/latency-by-concurrency.*`. Kết luận về khả năng scale chỉ áp dụng cho 1, 5, 10, 20 client trên một mongod standalone.

## 5.14. Security-Performance Trade-off

Rubric không gán nhãn Low/Medium/High cảm tính. Cột checklist đếm bốn control triển khai được: Authentication, least-privilege RBAC, TLS và explicit CSFLE. Metric đại diện trong ma trận là W3 READ_BY_INDEX, concurrency=1.

| Config | Auth | RBAC | TLS | Encryption | Checklist | Avg W3 (ms) | P95 W3 | Throughput W3 | CPU | RAM |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| C0 | No | No | No | No | 0/4 | 2,303 | 2,926 | 434,17 | 51,96 | 179,29 |
| C1 | Yes | Basic | No | No | 1/4 | 2,323 | 3,003 | 430,52 | 74,08 | 286,04 |
| C2 | Yes | Least Privilege | No | No | 2/4 | 2,478 | 3,526 | 403,53 | 64,55 | 271,56 |
| C3 | Yes | Least Privilege | Yes | No | 3/4 | 2,536 | 3,418 | 394,28 | 84,50 | 286,96 |
| C4 | Yes | Least Privilege | Yes | Explicit CSFLE | 4/4 | 2,493 | 3,198 | 400,99 | 55,40 | 309,76 |

C0 không đáp ứng control nào và chỉ hợp lệ làm baseline cô lập. C2 cung cấp kiểm soát danh tính/quyền nhưng chưa bảo vệ traffic. C3 là mốc tối thiểu hợp lý cho dữ liệu không yêu cầu bảo mật ở cấp field trong mô hình lab này. C4 bổ sung bảo vệ dữ liệu nhạy cảm trước người chỉ có quyền quan sát database/backup, đổi lại chi phí thấy rõ nhất ở W5/W10. Lựa chọn cuối cùng phải dựa trên threat model và SLA, không chỉ chọn cấu hình nhanh nhất.

## 5.15. Trả lời câu hỏi nghiên cứu

**RQ1 - Các nguy cơ chính?** Các nguy cơ được kiểm chứng gồm truy cập không credential, credential sai, cấp quyền vượt nhu cầu, kết nối plaintext, phơi bày cổng mạng, dữ liệu nhạy cảm ở dạng rõ và thiếu log. C0 cố ý giữ các thiếu hụt để làm baseline; C1-C4 lần lượt giảm các nguy cơ tương ứng.

**RQ2 - Authentication/RBAC hoạt động ra sao?** Khi access control bật, SCRAM-SHA-256 xác minh danh tính và role quyết định action/resource. SEC01-SEC09 cung cấp bằng chứng cho cả đường thành công và bị từ chối; không có giả định rằng authentication hoạt động tách rời authorization.

**RQ3 - TLS bảo vệ như thế nào?** C3/C4 dùng server certificate ký bởi CA lab, SAN cho `localhost`, `127.0.0.1` và `mongodb`, server `requireTLS`, driver cung cấp CA. SEC10/SEC11 chứng minh enforcement ở mức kết nối; TLS bảo vệ data in transit nhưng không thay RBAC hoặc field encryption.

**RQ4 - Field Encryption bảo vệ như thế nào?** C4 mã hóa ba field ở client bằng explicit CSFLE randomized trước khi driver gửi document. Server lưu BSON Binary subtype 6; chỉ client có master key và quyền key vault giải mã. Cơ chế randomized không hỗ trợ equality query trên ciphertext, vì vậy benchmark không tuyên bố khả năng query field mã hóa.

**RQ5 - Các layer ảnh hưởng hiệu năng ra sao?** Các bảng 5.8-5.12 và cột incremental overhead cung cấp kết quả định lượng cho C1/C0, C2/C1, C3/C2 và C4/C3. Kết quả là đặc thù của môi trường này, không phải hằng số của MongoDB.

**RQ6 - Cấu hình nào hợp lý nhất?** Không có một đáp án độc lập với yêu cầu bảo mật. Trong phạm vi SecureHR, C3 là baseline vận hành hợp lý khi không cần chống lộ plaintext từ database; C4 phù hợp hơn cho citizenId/salary/bankAccount khi overhead W5/W10 quan sát được chấp nhận trong SLA. C0/C1 không đủ cho production; C2 còn thiếu transport encryption.

## 5.16. Hạn chế

- Benchmark chạy trên một máy Windows và một mongod standalone trong Docker; không đại diện replica set, sharded cluster hay network đa máy.
- Dataset 10.000 document là dữ liệu giả lập với access pattern cố định.
- Docker Desktop, filesystem host và loopback tạo overhead riêng.
- MongoDB Community không có native Auditing hoặc native WiredTiger Encryption at Rest; project dùng system/application log và không giả lập hai tính năng này.
- Local KMS master key chỉ phục vụ lab, không đại diện production KMS/HSM, key rotation hay latency mạng KMS.
- Explicit CSFLE randomized không benchmark query trên field mã hóa; Queryable Encryption nằm ngoài implementation này.
- Resource sampling dựa trên Docker stats theo chu kỳ; 350/800 run ngắn phải dùng mẫu hoàn tất gần nhất, nên CPU/RAM của W7 và concurrency c≥5 có độ phân giải thấp hơn latency/throughput.
- Cấu hình chính chạy theo thứ tự cố định C0→C4 trong cùng tiến trình Node; warm-up và validation đảo C4→C3 giảm nhưng không loại bỏ hoàn toàn ảnh hưởng cache/JIT/thứ tự.
- Kết quả không được suy rộng cho mọi dataset, hardware, topology, driver pool hoặc workload MongoDB.

## 5.17. Tiểu kết chương

Thực nghiệm đã đặt các control bảo mật và metric hiệu năng trong cùng một quy trình tái tạo. Security test trả lời control có được thực thi hay không; raw latency, throughput và resource samples định lượng chi phí từng bước C0-C4. Kết luận giữ nguyên cả các kết quả trái kỳ vọng và giới hạn phạm vi diễn giải ở máy/workload đã ghi nhận.

## Biểu đồ đi kèm

- `benchmark/charts/throughput-c0-c4.png`
- `benchmark/charts/average-latency-c0-c4.png`
- `benchmark/charts/p95-latency-c0-c4.png`
- `benchmark/charts/p99-latency-c0-c4.png`
- `benchmark/charts/mongodb-cpu-c0-c4.png`
- `benchmark/charts/mongodb-memory-c0-c4.png`
- `benchmark/charts/throughput-by-concurrency.png`
- `benchmark/charts/latency-by-concurrency.png`
- `benchmark/charts/field-encryption-overhead.png`

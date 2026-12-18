# Ma trận tính năng bảo mật MongoDB theo edition

Phạm vi xác minh: MongoDB Server 8.0, Node.js Driver 7.5.0, cập nhật ngày 22/08/2026. Bảng này phân biệt tính năng server native với control có thể triển khai ở application/OS.

| Security feature | MongoDB Community 8.0 | Enterprise Advanced / Atlas | Áp dụng trong đề tài |
| --- | --- | --- | --- |
| SCRAM-SHA-256 Authentication | Có | Có | C1-C4; chỉ cho phép SCRAM-SHA-256 |
| Access Control + RBAC | Có, gồm built-in và user-defined roles | Có | C1 dùng `readWrite`; C2-C4 dùng custom least-privilege roles |
| X.509 client authentication | Có trên self-managed khi cấu hình TLS | Có; Atlas cũng hỗ trợ X.509 | Không triển khai, hướng mở rộng |
| TLS transport encryption | Có | Có; Atlas dùng TLS cho kết nối | C3-C4 dùng `requireTLS`, CA và hostname verification |
| Network hardening | Có qua `bindIp`, firewall và kiến trúc mạng | Có; Atlas có IP access list/private endpoint | Tất cả cấu hình bind host port vào `127.0.0.1`; Docker network `internal` |
| Explicit Client-Side Field Level Encryption | Có | Có | C4 triển khai explicit CSFLE randomized |
| Explicit Queryable Encryption | Có; application phải thực hiện explicit encryption, và Community dùng đường explicit | Có; automatic encryption phụ thuộc Enterprise/Atlas | Không chọn cho C4 để tránh thêm cấu trúc encrypted collection/index và giữ workload dễ so sánh |
| Automatic CSFLE/Queryable Encryption | Automatic encryption không phải khả năng đầy đủ của Community; automatic decryption có thể dùng | Enterprise/Atlas | Không tuyên bố/không triển khai |
| MongoDB system log | Có | Có | Thu từ container log |
| Application security log | Do ứng dụng triển khai, không phải tính năng audit native | Do ứng dụng triển khai | Triển khai JSON Lines với redaction |
| Native MongoDB Auditing | **Không phải Community native feature** | MongoDB Enterprise có auditing facility; Atlas hỗ trợ auditing theo tier/cấu hình | Không giả lập và không gọi application log là native auditing |
| Native WiredTiger Encryption at Rest | **Không** | Enterprise cung cấp encrypted storage engine; Atlas mã hóa at rest | Chỉ nghiên cứu, không triển khai |
| FIPS mode | Không | Enterprise feature | Ngoài phạm vi |

## Căn cứ và lưu ý theo version

- [MongoDB 8.0 RBAC](https://www.mongodb.com/docs/v8.0/core/authorization/) nêu rằng bật access control làm người dùng phải xác thực và quyền được quyết định bởi role; role là cộng quyền, không dùng role hẹp để thu hồi quyền từ role rộng.
- [MongoDB 8.0 TLS](https://www.mongodb.com/docs/v8.0/core/security-transport-encryption/) và [cấu hình `requireTLS`](https://www.mongodb.com/docs/v8.0/tutorial/configure-ssl/) mô tả transport encryption và certificate settings.
- [Explicit CSFLE](https://www.mongodb.com/docs/v8.0/core/csfle/fundamentals/manual-encryption/) và [explicit Queryable Encryption](https://www.mongodb.com/docs/v8.0/core/queryable-encryption/fundamentals/manual-encryption/) được tài liệu liệt kê cho Community, Enterprise Advanced và Atlas. Với Community, lựa chọn explicit tránh tuyên bố sai về automatic encryption.
- [Auditing](https://www.mongodb.com/docs/manual/core/auditing/) ghi rõ auditing facility thuộc MongoDB Enterprise; Atlas auditing phụ thuộc tier/cấu hình dịch vụ.
- [Native Encryption at Rest](https://www.mongodb.com/docs/manual/tutorial/configure-encryption/) ghi rõ ngoài Atlas, encrypted storage engine chỉ có ở Enterprise dùng WiredTiger.
- [Node.js Driver compatibility](https://www.mongodb.com/docs/drivers/compatibility/) xác nhận driver 7.x tương thích MongoDB 8.0 và Node.js 24; project pin driver 7.5.0 và `mongodb-client-encryption` 7.2.1.

## Quyết định kỹ thuật cho C4

C4 dùng explicit CSFLE với thuật toán randomized `AEAD_AES_256_CBC_HMAC_SHA_512-Random`. Lựa chọn này bảo vệ ba field nhưng không cho equality query trực tiếp. Project không tạo claim về Queryable Encryption, không thêm encrypted collection metadata/index và không trộn overhead bắt buộc của Queryable Encryption vào so sánh index C0-C4. W10 đo encrypt + insert + fetch + decrypt; W5 đo cập nhật field nhạy cảm.


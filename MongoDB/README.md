# MongoDB Security Lab C0-C4

Repository này hiện thực môi trường SecureHR cho đề tài **“Nghiên cứu, triển khai và đánh giá các cơ chế bảo mật trong hệ quản trị cơ sở dữ liệu NoSQL MongoDB”**. Stack được cố định ở MongoDB Community Server 8.0.13 và MongoDB Node.js Driver 7.5.0.

Các cấu hình tăng dần:

- C0: baseline cô lập, không access control, không TLS, không field encryption.
- C1: access control với SCRAM-SHA-256 và application user dùng role `readWrite` tương đối rộng.
- C2: C1 + custom RBAC/least privilege.
- C3: C2 + TLS bắt buộc, client kiểm tra CA và hostname.
- C4: C3 + explicit Client-Side Field Level Encryption cho `citizenId`, `salary`, `bankAccount` bằng local KMS chỉ dùng trong lab.

MongoDB chỉ được publish trên `127.0.0.1:27017`; service giữ một network Docker `internal` cho data path và một bridge riêng phục vụ runner host của lab. C0 tuyệt đối không phải cấu hình production.

## Bắt đầu nhanh

Yêu cầu: Node.js 20.19-24.x, Docker Desktop/Engine, Docker Compose và OpenSSL. Trên Windows script certificate tự tìm OpenSSL đi kèm Git for Windows.

```powershell
npm install
npm run lab:env
npm run lab:certs
npm run benchmark:all
npm run verify
```

Chạy riêng từng cấu hình:

```powershell
npm run benchmark:c0
npm run benchmark:c1
npm run benchmark:c2
npm run benchmark:c3
npm run benchmark:c4
```

Security test đầy đủ SEC01-SEC15 chạy trên C4:

```powershell
npm run lab:up -- C4 --fresh
npm run seed -- C4
npm run security:test
```

`npm run verify` dựng fresh lần lượt C0-C4, seed lại cùng dataset, chạy smoke workload vào `benchmark/evidence/verification/` (không ghi đè raw benchmark chính), rồi kiểm tra lại security results, summary, charts, Chương 5 và dependency audit.

Hướng dẫn chi tiết, phương pháp reset, raw data và lệnh tái tạo nằm tại [benchmark/README.md](benchmark/README.md). Tài liệu TLS nằm tại [docs/TLS_SETUP.md](docs/TLS_SETUP.md).

## Phiên bản 2.0 – đánh giá mở rộng

Phần mở rộng không sửa raw data C0–C4; mọi kết quả mới nằm trong `benchmark/extension/` (và các file phân tích `benchmark/summary/statistical-*`).

- **C5 hardened**: C4 + `javascriptEnabled: false`, view `employees_directory` cho `hr_staff`/`auditor`, `$jsonSchema` buộc trường nhạy cảm là `binData`, input guard chống NoSQL injection, TLS ≥ 1.2. Xem [docs/HARDENING_C5.md](docs/HARDENING_C5.md).
- **Ma trận tấn công** 9 tấn công × C0–C5 (nghe lén qua proxy TCP, đánh cắp volume rồi chạy `mongod --noauth`, `$where`, `{"$ne": null}`, ghi plaintext...).
- **Thống kê suy luận** trên 800 raw run gốc: Welch, Mann–Whitney exact, Hedges' g, Holm, bootstrap, MDE.
- **Tái lập RCBD**: 20 khối × 6 cấu hình, thứ tự ngẫu nhiên trong khối, t-test cặp.
- **Truy vấn trên trường mã hóa**: plaintext / deterministic / randomized / blind index HMAC; chi phí lưu trữ; tấn công phân tích tần suất.
- **Quản lý khóa**: `rewrapManyDataKey` (xoay vòng CMK), crypto-shredding, cửa sổ cache DEK.
- **Replica set 3 node + Queryable Encryption**: keyFile + TLS nội bộ cụm (RS01–RS07), QE equality/range so với plaintext và deterministic, chi phí `w:majority` (`npm run extension:replica-qe`).

```powershell
npm run extension:all            # toàn bộ (~45 phút); hoặc từng bước, xem package.json
```

Nếu cổng 27017 đã bị dịch vụ khác dùng: `$env:MONGO_HOST_PORT=27027` trước khi chạy. Kết quả tổng hợp: [docs/EXTENSION_RESULTS.md](docs/EXTENSION_RESULTS.md). Danh sách thay đổi: [CHANGELOG.md](CHANGELOG.md).

## Lưu ý bảo mật

- Không commit `.env`, private key, certificate được sinh, hay local master key.
- `npm run lab:env` tạo credential ngẫu nhiên cho local lab.
- `npm run lab:certs` tạo CA/server certificate và local KMS master key dùng riêng cho lab.
- Community system log và application security log không được gọi là MongoDB native auditing.
- Native Auditing và native WiredTiger Encryption at Rest không được bật trong project Community này.

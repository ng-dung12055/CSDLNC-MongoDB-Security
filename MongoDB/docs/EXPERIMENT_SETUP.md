# Thiết lập thực nghiệm SecureHR

## Kiến trúc

```text
Node.js benchmark/security runner (host)
        │ 127.0.0.1:27017 only
        ▼
Docker port mapping ── internal bridge network ── MongoDB Community 8.0.13
                                                   │
                                  C4: ciphertext in secure_hr_db
                                                   │
                                  key vault in encryption.__keyVault

Local KMS master key: keys/generated/local-master-key.bin (outside database)
```

MongoDB bind `0.0.0.0` bên trong container để nhận traffic từ bridge. Container gắn vào `secure-lab` internal và một `host-lab` bridge dành riêng cho runner/mongosh; host publish chỉ trên `127.0.0.1`. Đây là local lab exposure có chủ đích; SEC14 kiểm tra binding runtime và thuộc tính `internal` của `secure-lab`.

## Version cố định

- MongoDB Community image: `mongo:8.0.13-noble` (multi-architecture tag, không dùng `latest`).
- Node.js Driver: `7.5.0`.
- `mongodb-client-encryption`: `7.2.1`.
- `sharp`: `0.35.3` để render chart PNG từ SVG.
- Node.js: `>=20.19.0 <25`.

MongoDB image tag hỗ trợ linux/amd64 và linux/arm64. Môi trường đã đo phải được ghi riêng trong `benchmark/evidence/environment-C0.json` đến `environment-C4.json`.

## Secrets và key

```powershell
npm run lab:env
npm run lab:certs
```

`.env`, certificate/private keys sinh ra và local master key không được commit. Local KMS chỉ dùng để tái tạo CSFLE trong lab.

## Dataset

`scripts/seed/seed.mjs` tạo dữ liệu giả lập bằng `DATASET_SEED`. Các identifier có tiền tố `SYN-`, email dùng `example.invalid`; không có dữ liệu cá nhân thật. Mỗi seed ghi logical SHA-256 và danh sách index vào `benchmark/datasets/`.

Mức mặc định là 10.000 employees. Có thể thay đổi `.env` thành 100.000, 500.000 hoặc 1.000.000 khi RAM/thời gian cho phép. Không so sánh các config nếu `DATASET_SIZE`, seed hoặc checksum logic khác nhau.

## Index cố định

- `_id_` mặc định.
- `ux_employeeCode { employeeCode: 1 }`, unique.
- `ix_departmentId { departmentId: 1 }`.

C4 thêm index duy nhất trên `encryption.__keyVault.keyAltNames`, đây là index quản lý key bắt buộc và không phải index workload trên `employees`.

## Logging

- MongoDB Community system log: thu qua stdout/stderr của container, evidence được copy bằng API Docker vào `benchmark/evidence/C4/security/mongodb-system.log`.
- Application security log: `logs/security-events.jsonl`, chỉ gồm timestamp, user, role, operation, resource, status, reason, requestId. Identifier nhạy cảm được hash; password/token/key không được ghi.

Hai nguồn log trên không phải native MongoDB Auditing.

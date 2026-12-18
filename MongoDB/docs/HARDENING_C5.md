# C5 – cấu hình hardened (đề xuất sau đánh giá)

C5 **không** thuộc chuỗi benchmark gốc C0–C4. Nó được thiết kế sau khi ma trận tấn công
(`npm run security:attack-matrix`) cho thấy C4 vẫn để lọt ba lớp tấn công (A7, A8, A9) và thiết kế
RBAC ban đầu không bảo vệ trường nhạy cảm ở C2/C3 (A3).

| Thành phần | C4 | C5 | Tấn công được đóng |
| --- | --- | --- | --- |
| Server-side JavaScript | bật (mặc định) | `security.javascriptEnabled: false` | A7 `$where` |
| `hr_staff`, `auditor` | `find` trên `employees` | `find` trên view `employees_directory` | A3 |
| `hr_manager` | CRUD `employees`, không đọc key vault | + `find` trên `encryption.__keyVault` | (khả dụng nghiệp vụ) |
| Schema validation | không | `$jsonSchema`: `citizenId`, `salary`, `bankAccount` phải là `binData` | A9 |
| Input ở ứng dụng | chép JSON vào filter | `scripts/lib/input-guard.mjs` | A8 |
| TLS | `requireTLS` | + `disabledProtocols: TLS1_0,TLS1_1` | – |

## Vị trí trong mã nguồn

- `docker/c5/mongod.conf`, `docker/c5/compose.yml`
- `docker/shared/init-rbac.js`: nhánh `LAB_CONFIG === "C5"`; C2–C4 giữ nguyên tập quyền đã benchmark.
- `scripts/seed/seed.mjs`: `employeeValidator()`, `DIRECTORY_FIELDS`, tạo view sau khi seed (vì seed `dropDatabase()` xoá cả view).
- `scripts/lib/input-guard.mjs`: `safeEmployeeLookup()` / `vulnerableEmployeeLookup()` (chỉ để minh hoạ).
- `scripts/security/run-security-tests.mjs C5`: SEC01–SEC22, kết quả ghi vào `benchmark/extension/security/`.

## Chạy

```powershell
npm run lab:up -- C5 --fresh
npm run seed -- C5
npm run security:test:c5
```

## Lưu ý

- View không thay thế CSFLE: `root`/DBA vẫn đọc được collection gốc, nhưng chỉ thấy ciphertext.
- `$jsonSchema` chỉ kiểm tra *kiểu* (`binData`), không xác minh ciphertext được tạo bằng đúng DEK.
- `javascriptEnabled: false` chặn cả `mapReduce` dùng JavaScript; kiểm tra ứng dụng không phụ thuộc trước khi bật ở production.
- Input guard là control tầng ứng dụng; MongoDB không phân biệt được filter hợp lệ với filter bị chèn toán tử.

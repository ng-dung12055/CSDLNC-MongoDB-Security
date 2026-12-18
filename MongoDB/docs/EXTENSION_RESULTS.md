# Kết quả đánh giá mở rộng (v2.0)

Sinh tự động bởi `node scripts/write-extension-results.mjs` từ các file JSON trong `benchmark/`.

## E0 – Thống kê suy luận trên 800 raw run gốc

| Lớp | Δ latency trung vị | CI95 bootstrap | Tổ hợp tăng | Wilcoxon p | Có ý nghĩa sau Holm | MDE trung vị |
|---|---:|---|---:|---:|---:|---:|
| C1/C0 Authentication / access control | -0.20% | [-1.4; 0.6] | 6/16 | 0.3484 | 0/16 | 6.4% |
| C2/C1 Least-privilege RBAC | 4.04% | [2.73; 6.15] | 16/16 | 0.00003052 | 0/16 | 16.4% |
| C3/C2 TLS (requireTLS) | 3.08% | [2.1; 5.8] | 12/16 | 0.007629 | 0/16 | 16.5% |
| C4/C3 Explicit CSFLE | 5.71% | [1.2; 9.09] | 13/16 | 0.003357 | 3/16 | 11.8% |

Có ý nghĩa sau Holm (64 phép): C4/C3 W1, C4/C3 W5, C4/C3 W10.

## E1 – Ma trận tấn công

| Mã | Tấn công | C0 | C1 | C2 | C3 | C4 | C5 |
|---|---|:-:|:-:|:-:|:-:|:-:|:-:|
| A1 | Đọc dữ liệu không xác thực | ✗ thành công | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn |
| A2 | Lạm quyền tài khoản ứng dụng (đọc salaries, drop collection) | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn |
| A3 | Nhân viên quyền thấp đọc citizenId/salary/bankAccount | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn |
| A4 | Nghe lén đường truyền (passive on-path) | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn | ✓ bị chặn |
| A5 | DBA/root hoặc server bị chiếm đọc trường nhạy cảm | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn |
| A6 | Đánh cắp file dữ liệu/backup rồi mở bằng mongod --noauth | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn | ✓ bị chặn |
| A7 | Server-side JavaScript injection ($where) | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn |
| A8 | NoSQL operator injection ({"$ne": null}) qua API | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn |
| A9 | Ghi trường nhạy cảm dạng plaintext (client bỏ qua mã hóa) | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✗ thành công | ✓ bị chặn |
| | **Số tấn công bị chặn** | **0/9** | **1/9** | **2/9** | **3/9** | **6/9** | **9/9** |

## E1b – SEC01–SEC22 trên C5: 22/22 PASS

## E2 – Tái lập RCBD (p50, Wilcoxon, Holm)

20 khối × 6 cấu hình; 120 lần dựng; 0 lỗi; 4 lần đo bị nhiễu host (giữ lại).

| Lớp | Δ p50 trung vị | CI95 bootstrap | Workload tăng | Có ý nghĩa | Δ theo trung bình (độ nhạy) |
|---|---:|---|---:|---:|---:|
| C1/C0 Authentication / access control | 0.21% | [-2.69; 1.12] | 5/8 | 0/8 | -0.22% |
| C2/C1 Least-privilege RBAC | 0.76% | [0.21; 1.09] | 8/8 | 0/8 | 8.96% |
| C3/C2 TLS (requireTLS) | 3.81% | [2.92; 5.53] | 7/8 | 0/8 | -6.76% |
| C4/C3 Explicit CSFLE | 8.19% | [0.78; 15.77] | 7/8 | 4/8 | 12.96% |
| C5/C4 Hardening C5 ($jsonSchema, view, JS off) | -0.31% | [-2.77; 1.15] | 3/8 | 0/8 | -3.79% |
| C4/C0 Tổng C4 so với C0 | 12.86% | [9.48; 22.77] | 8/8 | 6/8 | 13.41% |

## E3 – Truy vấn trên trường mã hóa

| Phương án | Latency TB (ms) | P95 (ms) | ×P | Plan | avgObjSize (B) | Dữ liệu vs P |
|---|---:|---:|---:|---|---:|---:|
| P – Plaintext + index | 1.056 | 3.361 | 1.00 | IXSCAN | 295 | 0.0% |
| D – CSFLE deterministic + index | 1.222 | 4.495 | 1.16 | IXSCAN | 539 | 82.7% |
| H – CSFLE randomized + HMAC blind index | 1.402 | 5.497 | 1.33 | IXSCAN | 602 | 104.1% |
| R – CSFLE randomized (C4), client-side scan | 162.534 | 296.425 | 153.97 | COLLSCAN (client-side decrypt) | 539 | 82.7% |

Tấn công tần suất trên salary:

| Phương án | Ciphertext khác nhau | Khôi phục (phụ trợ chính xác) | Khôi phục (phụ trợ độc lập) | Đoán mù |
|---|---:|---:|---:|---:|
| D | 20 | 100% | 0% | 5.41% |
| R | 10000 | 0% | 0.02% | 5.41% |

## E4 – Quản lý khóa

- K1 rewrapManyDataKey: 10/10 DEK trong 2.73 ms; ciphertext collection giữ nguyên: true; CMK mới giải mã 1000/1000, CMK cũ 0/1000.
- K2 crypto-shredding: sau khi xoá DEK của EMP000007, client mới đọc được 99/100, không giải mã được 1.
- K3: instance đã nạp DEK vẫn giải mã ngay sau khi xoá: true (cache DEK của libmongocrypt).

## E5 – Replica set (keyFile + TLS) và Queryable Encryption

Kiểm thử RS01–RS07: 7/7 PASS.

| Chỉ số (p50) | P | D | QE |
|---|---:|---:|---:|
| Nạp 10.000 doc (doc/s) | 23315 | 7600 | 111 |
| Insert w:majority (ms) | 6.70 | 6.19 | 10.98 |
| Truy vấn bằng (ms) | 0.557 | 0.605 | 1.128 |
| Truy vấn khoảng (ms) | 3.74 | — | 19.74 |
| Dữ liệu + metadata (MB) | 3.0 | 5.4 | 48.8 |
| Khôi phục salary (tần suất) | — | — | 0% |

Write concern: w:1 p50 0.75 ms, w:majority p50 5.61 ms.


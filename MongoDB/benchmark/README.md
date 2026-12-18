# Hướng dẫn tái tạo benchmark C0-C4

## 1. Cài dependency

```powershell
npm install
npm run lab:env
npm run lab:certs
```

Docker Desktop/Engine phải chạy. Không sửa `.env` giữa C0-C4, ngoại trừ thay dataset/benchmark profile trước khi bắt đầu toàn bộ chuỗi.

## 2. Chạy từng cấu hình

Mỗi lệnh dưới đây dừng cấu hình khác, xóa named volume của chính cấu hình đích, start MongoDB, seed dataset, warm-up và chạy các repetition:

```powershell
npm run benchmark:c0
npm run benchmark:c1
npm run benchmark:c2
npm run benchmark:c3
npm run benchmark:c4
```

Lệnh tương đương theo từng bước, ví dụ C3:

```powershell
npm run lab:up -- C3 --fresh
npm run seed -- C3
node benchmark/scripts/capture-environment.mjs C3
node benchmark/scripts/run-benchmark.mjs C3
npm run lab:down -- C3
```

`--fresh` xóa named volume của config đích; chỉ dùng cho dữ liệu lab. Không dùng với volume production.

## 3. Chạy toàn bộ

```powershell
npm run benchmark:all
```

Flow này chạy C0 → C4 với cùng biến môi trường, chạy SEC01-SEC15 trên C4, sau đó sinh summary, charts và Chương 5. C4 được giữ chạy ở cuối để có thể kiểm tra evidence; dừng bằng `npm run lab:down -- C4`.

## 4. Profile benchmark

Giá trị mặc định trong `.env`:

```text
DATASET_SIZE=10000
DATASET_SEED=20260822
BENCHMARK_REPETITIONS=10
BENCHMARK_WARMUP_OPERATIONS=200
BENCHMARK_OPERATIONS=1000
BENCHMARK_AGGREGATION_OPERATIONS=20
BENCHMARK_CONCURRENCY_LEVELS=1,5,10,20
RESOURCE_SAMPLE_INTERVAL_MS=500
```

Nếu cần smoke test do giới hạn thời gian, có thể giảm repetition/operations, nhưng kết quả phải ghi đúng profile thực tế và không được trình bày như profile 10 lần. Để chạy các mức dataset khác, sửa `DATASET_SIZE` trước khi chạy lại toàn bộ C0-C4.

## 5. Methodology

- Warm-up của mỗi workload không lưu vào kết quả chính.
- Mặc định 10 repetition.
- Thứ tự workload được shuffle deterministic theo repetition để giảm order bias nhưng giống nhau giữa C0-C4.
- Thứ tự cấu hình chính được kiểm soát cố định C0 → C4 và được ghi là một giới hạn liên quan cache/JIT/order.
- INSERT/DELETE dùng document tạm và cleanup ngoài cửa sổ đo.
- UPDATE khôi phục dữ liệu ban đầu ngoài cửa sổ đo.
- Raw JSON lưu latency từng operation, lỗi và các mẫu Docker CPU/RAM.
- Throughput dùng wall-clock của cửa sổ workload, không dùng tổng latency.
- P50/P95/P99 tính lại từ raw latency.
- 95% CI tính trên mean latency của các repetition.
- `docker stats --no-stream` có chu kỳ thực tế dài hơn một số workload concurrent; raw run gắn warning và giữ mẫu hoàn tất gần nhất khi không có mẫu nằm trọn trong cửa sổ đo.

## 6. Security tests

```powershell
npm run lab:up -- C4 --fresh
npm run seed -- C4
npm run security:test
```

Kết quả:

- `benchmark/summary/security-test-results.csv`
- `benchmark/summary/security-test-results.json`
- `benchmark/evidence/C4/security/security-test-evidence.json`
- `benchmark/evidence/C4/security/mongodb-system.log`

## 7. Summary, overhead và charts

```powershell
npm run benchmark:summary
npm run benchmark:charts
npm run report:chapter5
```

Script chỉ đọc raw results, không hard-code số liệu. Overhead được tính cả so với C0 và incremental C1/C0, C2/C1, C3/C2, C4/C3.

## 8. Output

```text
benchmark/
├── datasets/        # metadata, seed, checksum, index
├── raw/C0-C4/       # latency từng operation + resource samples
├── summary/         # CSV/JSON, security matrix, security tests
├── charts/          # PNG và SVG sinh từ summary
└── evidence/        # environment/version/runtime security evidence
```

Không xóa hoặc sửa raw data để làm đẹp kết quả. Nếu C4 nhanh hơn C3 ở một workload, kiểm tra cache, order, GC, Docker scheduling và chạy lại toàn chuỗi; nếu hiện tượng lặp lại, báo cáo đúng số đo với kết luận thận trọng.

Repository có lượt kiểm chứng chuyên biệt cho các trường hợp C4/C3 âm, chạy theo thứ tự đảo và lưu tách biệt:

```powershell
npm run benchmark:validate-unexpected
```

## 9. Verification end-to-end

```powershell
npm run verify
```

Lệnh này dựng fresh và seed C0-C4, chạy smoke workload tách biệt, chạy lại SEC01-SEC15, xác minh đủ 800 raw run chính/80 summary row/18 chart file, sinh lại Chương 5 và chạy `npm audit`. Báo cáo verification nằm tại `benchmark/evidence/verification/verification-report.json`.

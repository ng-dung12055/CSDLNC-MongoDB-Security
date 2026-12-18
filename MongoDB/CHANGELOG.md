# Changelog

## 2.1.0 – 2026-11-27 (replica set, Queryable Encryption, báo cáo)
- `docker/rs`, `scripts/rs-lab.mjs`: replica set rs0 3 node, keyFile, requireTLS, chứng chỉ thành viên (SAN mongo1–3, serverAuth+clientAuth) do `ensureReplicaSetMaterial()` sinh.
- `benchmark/scripts/run-replica-qe.mjs`: RS01–RS07, Queryable Encryption explicit (equality + range, contention 8) so với plaintext/deterministic, dung lượng ESC/ECOC, tấn công tần suất, w:1 vs w:majority.
- Báo cáo: tổng quan nghiên cứu viết lại với 13 công trình 2018–2025 đã đối chiếu DOI; Chương 2 rút gọn và gắn với bảo mật; mục 6.8 mới.

## 2.0.0 – 2026-11-27 (đánh giá mở rộng)

### Sửa lỗi phương pháp
- `benchmark/scripts/lib/statistics.mjs`: CI 95% của mean các lần lặp dùng Student t (n−1 bậc tự do) thay cho hệ số 1,96; với n = 10 CI cũ hẹp hơn ~13%.
- `benchmark/scripts/summarize.mjs`: `medianRunMeanLatencyMs` là trung vị thật (trung bình hai phần tử giữa khi n chẵn), trước đây lấy phần tử trên.
- `benchmark/summary/*`, `benchmark/charts/*`, `docs/CHAPTER_5_RESULTS.md` được sinh lại từ cùng raw data với công thức đã sửa.

### Phát hiện thiết kế
- RBAC C2/C3: `hr_staff`/`auditor` có `find` trên `employees`, nơi chứa `salary`, `citizenId`, `bankAccount` dạng rõ. SEC05 PASS nhưng không chứng minh được lương được bảo vệ (attack A3). Đã giữ nguyên C2–C4 để tái lập benchmark và khắc phục trong C5.
- `hr_manager` ở C4 không có quyền đọc key vault nên không giải mã được lương; C5 bổ sung.

### Thêm mới
- Cấu hình C5 (`docker/c5`, nhánh `LAB_CONFIG=C5` trong `init-rbac.js`, validator và view trong `seed.mjs`).
- `scripts/lib/input-guard.mjs`, `scripts/security/lib/sniffing-proxy.mjs`.
- `scripts/security/run-attack-matrix.mjs`, `run-key-management.mjs`; SEC16–SEC22 trong `run-security-tests.mjs C5`.
- `benchmark/scripts/lib/inferential.mjs` (Welch, Mann–Whitney exact, Wilcoxon exact, sign test, Hedges g, Holm, bootstrap, MDE, paired t).
- `benchmark/scripts/statistical-analysis.mjs`, `run-randomized-blocks.mjs`, `analyze-randomized-blocks.mjs`, `run-encrypted-query.mjs`, `generate-extension-charts.mjs`, `scripts/run-extension.mjs`.
- `MAIN_CONFIGS` tách chuỗi benchmark gốc C0–C4 khỏi C5; seed/capture-environment nhận `outputDir` để thí nghiệm mới không ghi đè evidence gốc.
- Báo cáo Word nâng cấp (Chương 6, tổng quan nghiên cứu, threats to validity, 19 tài liệu tham khảo mới) được dựng bằng `docs/report/build_report.py`.

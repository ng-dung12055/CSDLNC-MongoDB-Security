# Bản ghi thao tác của Claude ngày 17/12/2026

Bản ghi này phục vụ việc đối chiếu độc lập. Thư mục dự án không dùng git, nên không có diff. Bản ghi liệt kê mọi tệp Claude đã đọc, tạo, sửa hoặc khiến bị ghi đè, kèm mã băm SHA-256 (16 ký tự đầu) và thời gian sửa theo giờ máy (UTC+7) tại thời điểm lập bản ghi. Mọi đường dẫn tính từ `D:\Ths\CSDLNCV2`.

## 1. Tài liệu đã đọc (không sửa)

| Tệp | Cách đọc | Giới hạn |
|---|---|---|
| `CSDLNC_MongoDB_Security_v3.0.docx` | Trích toàn bộ đoạn văn và bảng theo thứ tự bằng python-docx | Không xem nội dung ảnh. Số trang lấy từ mục lục lưu sẵn trong tệp, chưa đối chiếu PDF. |
| `Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx` | Cùng cách trích | Văn bản trích ra trùng từng byte với v3.0. Chưa so chi tiết định dạng. |
| `C:\Users\hoang\Downloads\CH14CSDLNC_HoanThien_v2.docx` (báo cáo Cassandra) | Cùng cách trích | Đọc cấu trúc, Chương 1, 3, 5. Không tìm thấy rubric. |
| Một số CSV/JSON trong `MongoDB/benchmark/` | Đọc trực tiếp | Chỉ đọc các tệp được dẫn trong `DE_CUONG_BAN_MOI.md` |
| `MongoDB/scripts/**`, `MongoDB/docker/shared/init-rbac.js` | Đọc trực tiếp | — |

Script trích văn bản nằm ở thư mục tạm của phiên làm việc. Bên đối chiếu nên tự trích lại, không dựa vào bản trích của Claude.

## 2. Tệp Claude tạo mới

| Tệp | Nội dung | Mã băm | Sửa lúc |
|---|---|---|---|
| `DE_CUONG_BAN_MOI.md` | Đề cương đã duyệt: phần A, B, C, kết quả WP1–WP5 | 1F66FF411302A747 | 17/12 19:25 |
| `MongoDB/scripts/security/run-c5-write-probes.mjs` | Script thử quyền ghi của hr_staff trên C5 (WP1–WP5) | 1F3DD457ABDC943A | 17/12 19:23 |
| `MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json` | Kết quả WP1–WP5 **sau khi sửa** (generatedAt 2026-12-17T12:24:11.732Z): cả 5 REJECTED | 0F7BC415F40FD958 | 17/12 19:24 |
| `MongoDB/benchmark/extension/attack-matrix-c5-sau-sua/` | Ma trận tấn công chỉ chạy C5, sau khi sửa (generatedAt 2026-12-17T12:24:41.718Z), kèm `datasets/C5-10000.json` | attack-matrix.json: 208804B96427FFD0 | 17/12 19:24 |
| `MongoDB/benchmark/extension/_archive/2026-12-17-truoc-sua-hr_staff/` | Bản sao bằng chứng trước khi sửa: `security/`, `attack-matrix/`, `security-write-probes/` | xem mục 4 | — |
| `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Bản ghi này | — | — |
| `PROMPT_DOI_CHIEU.md` | Prompt cho Codex và Antigravity | — | — |

## 3. Tệp Claude sửa

### `MongoDB/docker/shared/init-rbac.js` (mã băm sau khi sửa: FDC52FA7E4B319DC, sửa lúc 17/12 19:23)

Chỉ nhánh `hardened` (C5) của role `hr_staff` thay đổi. Nhánh C0–C4 giữ nguyên.

Trước khi sửa (dòng 60–64):

```js
    ? [
        directory,
        { resource: { db: "secure_hr_db", collection: "employees" }, actions: ["insert", "update"] },
        { resource: { db: "secure_hr_db", collection: "departments" }, actions: ["find"] }
      ]
```

Sau khi sửa:

```js
    ? [
        // C5 (revised 17/12/2026): no insert/update on the base employees collection.
        // ... (4 dòng chú thích)
        directory,
        { resource: { db: "secure_hr_db", collection: "departments" }, actions: ["find"] }
      ]
```

### `MongoDB/scripts/security/run-c5-write-probes.mjs` (tệp của Claude, sửa hai lần sau lần chạy đầu)

1. **Sau lần chạy thứ nhất:** thêm hàm `describeDecrypt`. Lần chạy đầu ghi "hr_manager decrypt unexpectedly succeeded" cho WP1 và WP2. Kiểm tra riêng cho thấy `ClientEncryption.decrypt` trả lại nguyên một BinData subtype 6 không nhận ra, thay vì báo lỗi: 5/5 mẫu ngẫu nhiên đều trả lại nguyên, còn mẫu có byte đầu 1 hoặc 2 thì báo lỗi "not all keys requested were satisfied". **Kết quả của lần chạy thứ nhất không được lưu riêng**, vì lần chạy thứ hai đã ghi đè.
2. **Trước khi chạy lại sau khi sửa:** hàm `record` coi `REJECTED` là kết quả an toàn cho mọi phép thử. Trước đó, WP5 bị từ chối sẽ bị đánh dấu nhầm là lỗ hổng.

## 4. Tệp bị ghi đè hoặc khôi phục do các lệnh Claude chạy

| Tệp | Điều đã xảy ra | Mã băm hiện tại |
|---|---|---|
| `MongoDB/benchmark/extension/security/security-test-results-C5.json` và `.csv`, `security/C5/*` | Bị ghi đè bởi `npm run security:test:c5` sau khi sửa (generatedAt 2026-12-17T12:24:05.971Z, 22/22 PASS). Bản trước (generatedAt 2026-12-17T08:22:07Z) nằm trong `_archive/.../security/`. | hiện tại 677BDAC5294D55F8; bản lưu trữ 07B06EAF198127BD |
| `MongoDB/benchmark/extension/attack-matrix/` | Bị lệnh `security:attack-matrix -- C5` ghi đè. Claude chép kết quả mới sang `attack-matrix-c5-sau-sua/`, rồi khôi phục thư mục gốc từ `_archive`. | attack-matrix.json 128A6BAF4BCE6292, trùng bản lưu trữ, generatedAt 2026-11-26T20:38:22.788Z |
| `MongoDB/benchmark/extension/attack-matrix-c5-sau-sua/datasets/` | Lúc chép thư mục có kèm C0–C4-10000.json cũ. Claude đã xóa năm tệp này, chỉ giữ C5-10000.json mới. | — |
| `MongoDB/benchmark/datasets/C5-10000.json` | Bị ghi đè sau mỗi lần `npm run seed -- C5` (ba lần). Checksum logic vẫn là `78dec25ca9ceb4b4…`. | 01BBF36B7225BF5A |
| `MongoDB/logs/security-events.jsonl` | Được ghi thêm sự kiện khi chạy SEC01–SEC22 | — |
| `_archive/.../security-write-probes/c5-write-probes.json` | Kết quả WP1–WP5 **trước khi sửa**, lần chạy thứ hai (generatedAt 2026-12-17T12:18:56.093Z): ACCEPTED, ACCEPTED, ACCEPTED, REJECTED, NO_MATCH | 6CEA46905477D7F8 |

## 5. Lệnh đã chạy trên lab, theo thứ tự

1. `node scripts/security/run-c5-write-probes.mjs` trên container C5 đang chạy sẵn (lần 1, rồi lần 2 sau khi sửa phép kiểm). Mỗi lần tạo 5 document canary và xóa hết; số employee giữ ở 10.000.
2. Sửa `init-rbac.js`.
3. Sao lưu vào `_archive/2026-12-17-truoc-sua-hr_staff/`.
4. `npm run lab:up -- C5 --fresh`, rồi `npm run seed -- C5`.
5. `npm run security:test:c5`: 22/22 PASS.
6. `node scripts/security/run-c5-write-probes.mjs`: 0/5 lỗ hổng; 4 canary được tạo và xóa (WP1 bị từ chối nên không tạo document).
7. `npm run security:attack-matrix -- C5`: 9/9 bị chặn. Script tự gỡ container C5 khi chạy xong.
8. Chép kết quả sang `attack-matrix-c5-sau-sua/` và khôi phục `attack-matrix/`.
9. `npm run lab:up -- C5 --fresh`, rồi `npm run seed -- C5`, để trả lab về trạng thái đang chạy như lúc bắt đầu.

## 6. Nhận định Claude đưa ra cần được kiểm chứng

| Mã | Nhận định | Căn cứ Claude dùng |
|---|---|---|
| N1 | Phần chữ của bản Định dạng trùng hoàn toàn với v3.0 | So mã băm của hai bản trích |
| N2 | Không file nào có rubric; phiếu chấm chỉ có ô trống | Tìm từ khóa và đọc phần đầu ba file |
| N3 | Số trang trong phần B lấy từ mục lục lưu sẵn của v3.0 | Trường TOC trong v3.0 |
| N4 | RCBD cho RBAC +8,963% nếu tính theo trung bình; CI95 theo p50 là [0,21; 1,09]% | `extension/rcbd/rcbd-layer-summary.csv` |
| N5 | Hàng C4/C0 của Bảng 6.5 dùng Bonferroni trong 8 workload, không phải Holm | `rcbd-analysis.json` → `methodology.multipleComparisons`; `rcbd-tests.csv` cột `includedInHolmFamily` |
| N6 | Throughput trong Bảng 5.9 lệch với `statistical-layer-summary.csv` | So trực tiếp |
| N7 | Tỉ lệ nạp QE khoảng 210 và dung lượng khoảng 17,47 lần | `replica-qe.json` → `seed.*.durationMs`, `storage.*` |
| N8 | Không có SEC nào kiểm tra `disabledProtocols: TLS1_0,TLS1_1` | Danh sách SEC trong `run-security-tests.mjs` |
| N9 | Trước khi sửa, hr_staff ở C5 làm giả, ghi đè và tráo được ciphertext (WP1–WP3) | `_archive/.../c5-write-probes.json` |
| N10 | Tráo được ciphertext vì ba trường dùng chung một DEK và ciphertext CSFLE không gắn với tên trường | `scripts/lib/encryption.mjs` (một `keyAltName`), kết quả WP3 |
| N11 | `ClientEncryption.decrypt` trả lại nguyên BinData subtype 6 không nhận ra, thay vì báo lỗi | Kiểm tra riêng ở mục 3; chưa đối chiếu tài liệu libmongocrypt |
| N12 | Ở C4, hr_staff cũng có `insert`/`update` trên `employees`, nên lỗ hổng có thể đã có từ C4 | `init-rbac.js` nhánh không hardened. **Chưa chạy WP trên C4.** |
| N13 | RCBD đo bằng tài khoản `app`, nên việc sửa quyền hr_staff không làm thay đổi kết quả RCBD | `benchmark/scripts/run-randomized-blocks.mjs:82` |
| N14 | Sau khi sửa, SEC01–SEC22 vẫn 22/22, WP1–WP5 bị chặn hết, cột C5 của ma trận vẫn 9/9 | Các tệp ở mục 2 và 4 |

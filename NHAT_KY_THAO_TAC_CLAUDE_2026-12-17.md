# Bản ghi thao tác của Claude ngày 17/12/2026

Bản ghi này phục vụ việc đối chiếu độc lập. Thư mục dự án không dùng git, nên không có diff. Bản ghi liệt kê mọi tệp Claude đã đọc, tạo, sửa hoặc khiến bị ghi đè, kèm mã băm SHA-256 (16 ký tự đầu) và thời gian sửa theo giờ máy (UTC+7) tại thời điểm lập bản ghi. Mọi đường dẫn tính từ `D:\Ths\CSDLNCV2`.

**Bản ghi có hai đợt.**
- Mục 1–6 là đợt 1 (đến khoảng 19:25). Mã băm trong các mục này là mã băm lúc đó; một số tệp đã thay đổi ở đợt 2.
- Mục 7–10 là đợt 2 (khoảng 20:00–20:35), sửa theo kết quả đối chiếu của Codex và Antigravity.
- Mục 11–14 là đợt 3 (khoảng 20:45–21:05), sửa theo DOI_CHIEU_CODEX_V2.md và DOI_CHIEU_ANTIGRAVITY_V2.md. Bản đợt 2 của tệp này, của đề cương và của prompt V2 được lưu ở `_luu_tru_claude/2026-12-17-ban-2/`.
- Bản đợt 1 của tệp này, của đề cương và của prompt được lưu nguyên ở `_luu_tru_claude/2026-12-17-ban-1/`.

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

## 7. Đợt 2: tệp Claude tạo, sửa hoặc sao lưu

Đợt 2 bắt đầu sau khi Claude đọc [DOI_CHIEU_CODEX.md](DOI_CHIEU_CODEX.md) và [DOI_CHIEU_ANTIGRAVITY.md](DOI_CHIEU_ANTIGRAVITY.md). Nhóm duyệt các mặc định sau:
- Giữ cách (a).
- Ghi CVE vào báo cáo, không nâng cấp thư viện.
- Không chạy WP trên C4.
- Không khẳng định trình tự thời gian A3 → C5.
- Dẫn SEC C4 theo v3.0 và ghi rõ tệp hiện có sinh ngày 17/12.

Chi tiết các quyết định nằm ở `DE_CUONG_BAN_MOI.md`, mục "Quyết định đã chốt".

| Tệp | Thao tác | Mã băm sau thao tác | Giờ máy |
|---|---|---|---|
| `_luu_tru_claude/2026-12-17-ban-1/DE_CUONG_BAN_MOI.md` | Bản sao đợt 1 của đề cương, chép trước khi sửa | 1F66FF411302A747 (trùng mã băm đợt 1 ở mục 2) | — |
| `_luu_tru_claude/2026-12-17-ban-1/NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Bản sao đợt 1 của bản ghi này | 2A9E1578B2E9F5BB | — |
| `_luu_tru_claude/2026-12-17-ban-1/PROMPT_DOI_CHIEU.md` | Bản sao prompt đợt 1 | E2AAF5D9AE5A5667 | — |
| `MongoDB/benchmark/extension/_archive/2026-12-17-wp-script-ban-1-sau-sua-rbac/c5-write-probes.json` | Bản sao kết quả WP sau sửa RBAC, script bản 1, chép trước khi chạy bản 2 | 0F7BC415F40FD958 (trùng mã băm ở mục 2) | — |
| `MongoDB/scripts/security/run-c5-write-probes.mjs` | Viết lại thành bản 2 (mục 8) | A47B882089AC8DEC | 17/12 20:23 |
| `MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json` | Bị bản 2 ghi đè, generatedAt 2026-12-17T13:23:48.430Z | 214A4F70B6490CDC | 17/12 20:23 |
| `DE_CUONG_BAN_MOI.md` | Viết lại thành bản 2. Có bảng "Thay đổi so với bản 1" ở cuối tệp. | 649B744ACCBC8DA0 | 17/12 20:30 |
| `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Thêm ghi chú đầu tệp và mục 7–10 | — | — |
| `PROMPT_DOI_CHIEU_V2.md` | Prompt đối chiếu đợt 2 | — | — |
| `MongoDB/scripts/security/.tmp-scan.mjs` | Script tạm quét 256 byte đầu (mục 9). Đã tạo, chạy rồi xóa trước khi bắt đầu đợt 2. | Không còn | — |

Đợt 2 không sửa `init-rbac.js`. Đợt 2 không chạy SEC, ma trận tấn công, seed hay benchmark. Đợt 2 không dựng lại container nào. Container `mongodb-security-c5` vẫn chạy từ cuối đợt 1. `MongoDB/logs/security-events.jsonl` không được ghi thêm ở đợt 2: dòng cuối vẫn là SEC22 lúc 12:24:05.969Z.

## 8. Script WP bản 2

Các thay đổi so với bản 1, theo góp ý của Codex (T07, T14) và Antigravity (vấn đề 1):

1. **Phân loại kết quả.** Chỉ lỗi server có `code` 13 (Unauthorized) mới được tính là `REJECTED`. Lỗi khác là `ERROR` (không kết luận được) và bị tính `secure: false`. Ghi được thực thi nhưng `modifiedCount` = 0 là `NOT_APPLIED`.
2. **Ciphertext giả tất định.** 96 byte ngẫu nhiên, byte đầu ép về 0x00. 0x00 không phải subtype blob FLE nào, nên trên libmongocrypt < 1.20.5 luôn được trả lại nguyên.
3. **Thêm WP1b**, insert BinData subtype 0.
4. **Metadata.**
   - Sửa chuỗi `attacker` theo quyền sau ngày 17/12.
   - Thêm các khóa `scriptRevision`, `libmongocryptVersion` (đọc từ `MongoCrypt.libmongocryptVersion`, ra 1.20.1), `classification`, `forgedCiphertext`, `wp5Assumption`.
5. **Ghi mã lỗi.** Chi tiết của mỗi phép thử có kèm mã lỗi.

Lệnh đã chạy, trên container C5 đang chạy sẵn, từ `MongoDB/`: `node scripts/security/run-c5-write-probes.mjs`.

Kết quả:
- 6/6 bị từ chối với code 13 (WP1, WP1b, WP2, WP3, WP4, WP5).
- 0/6 không an toàn.
- 4 canary được tạo và xóa. Số employee là 10.000 trước và sau.

Trong thông báo lỗi của WP1b, server in lại nội dung BinData subtype 0 (byte ngẫu nhiên của canary). Đây không phải dữ liệu thật.

## 9. Kiểm chứng lại nhận định N11 (trước đợt 2)

Antigravity báo rằng con số "2/256" ở đợt 1 là sai. Claude đã tự quét lại:
- **Cách quét:** gọi `ClientEncryption.decrypt` qua hr_manager trên C5, lần lượt với 256 giá trị byte đầu của một BinData subtype 6 dài 96 byte. Dùng script tạm `.tmp-scan.mjs`, đã xóa sau khi chạy.
- **Kết quả:** 245/256 trả lại nguyên, 11/256 gây lỗi (byte 1, 2, 4, 6, 7, 9, 11, 14, 15, 16, 17). Khớp với Antigravity.
- **CVE:** tra cứu xác nhận đây là CVE-2026-106434 (MONGOCRYPT-966). Lỗi được vá từ libmongocrypt 1.20.5. Nguồn: https://security-tracker.debian.org/tracker/CVE-2026-106434 và https://app.opencve.io/cve/CVE-2026-106434.

## 10. Đính chính các nhận định ở mục 6 và ghi chú bổ sung

| Mã | Đính chính |
|---|---|
| N3 | Số trang trong đề cương bản 2 đã chuyển sang số trang PDF theo đối chiếu của Codex |
| N11 | Đúng trên libmongocrypt 1.20.1. Đây là lỗ hổng đã công bố (CVE-2026-106434), không phải hành vi chuẩn. Xác suất lỗi khi byte ngẫu nhiên là 11/256; con số "1 hoặc 2, khoảng 2/256" ở mục 3 là sai. |
| N12 | Chỉ là quyền trong cấu hình. Không có bằng chứng hành vi trên C4; nhóm quyết định không chạy WP trên C4. |
| N13 | Đúng về kỹ thuật, nhưng phải ghi kèm phạm vi: RCBD chạy ngày 26/11 trên RBAC trước sửa, và không đo đường truy cập của hr_staff/auditor |
| Mục 3, ý 1 | Câu "5/5 mẫu ngẫu nhiên đều trả lại nguyên" chỉ là quan sát trên 5 mẫu. Xác suất đúng ở mục 9. |
| Đề cương đợt 1 | Có các câu sai hoặc vượt bằng chứng: "không phục vụ nghiệp vụ hợp lệ nào", "đã có từ C4", "±3%", "350/800 run ngắn hơn một chu kỳ", "QE chỉ chạy trên replica set". Tất cả đã sửa trong bản 2. |

**32 tệp có mtime 17/12 từ 14:47 đến 15:25 không do Claude sửa trong phiên này.**
- Codex liệt kê các tệp này ở DOI_CHIEU_CODEX.md, mục 4. Trong số đó có `.env`, `certs/generated/*`, `keys/generated/local-master-key.bin`, kết quả SEC C4 trong `benchmark/summary/`, `benchmark/datasets/C4-10000.json`, `scripts/demo.mjs`, `package.json`, `docs/DEMO.md`, `docs/CAU_HOI_BAO_VE.md`, `logs/demo/*` và ảnh demo.
- Theo ngữ cảnh mà Claude được cung cấp, đó là việc của một phiên làm việc trước (chuẩn bị demo). Claude không có bản ghi lệnh của phiên đó, nên không xác minh được ai hay công cụ nào đã chạy.
- Hệ quả: tệp kết quả SEC01–SEC15 của C4 ngày 22/08 không còn trong thư mục. Tệp hiện có sinh lúc 2026-12-17T07:48:22.165Z, 15/15 PASS.
- Claude không đọc nội dung `.env`, khóa hay private key.

## 11. Đợt 3: tệp Claude tạo, sửa hoặc sao lưu

Nhóm giao Claude tự quyết các việc còn mở. Claude chọn:
- Sửa văn bản theo cả hai báo cáo.
- Chạy WP bản 3 cho hr_staff.
- Chạy quét decrypt có lưu dữ liệu gốc.
- Chạy WPM bằng `application_user` và hr_manager trên canary.
- Dùng đoạn embedding của Antigravity nhưng vẫn gắn nhãn chờ nhóm xác nhận.
- Chốt cách ghi throughput (quyết định 10 trong đề cương).

| Tệp | Thao tác | Mã băm sau thao tác |
|---|---|---|
| `_luu_tru_claude/2026-12-17-ban-2/DE_CUONG_BAN_MOI.md` | Bản sao đề cương bản 2 | 649B744ACCBC8DA0 |
| `_luu_tru_claude/2026-12-17-ban-2/NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Bản sao bản ghi đợt 2 | 4EB04651396DDCA1 |
| `_luu_tru_claude/2026-12-17-ban-2/PROMPT_DOI_CHIEU_V2.md` | Bản sao prompt V2 | B4EC06273D7DB568 |
| `MongoDB/benchmark/extension/_archive/2026-12-17-wp-script-ban-2/c5-write-probes.json` | Bản sao kết quả WP bản 2 (E12), chép trước khi chạy bản 3 | 214A4F70B6490CDC |
| `MongoDB/scripts/security/lib/probe-common.mjs` | Tạo mới: hàm dùng chung (phân loại theo mã 13/121/166, ciphertext giả byte đầu 0xFF, thông tin host không gồm hostname) | A6799DDC5CC2E8FB |
| `MongoDB/scripts/security/run-c5-write-probes.mjs` | Viết lại thành bản 3 (mục 12) | 2CB94989F6148038 |
| `MongoDB/scripts/security/scan-decrypt-passthrough.mjs` | Tạo mới (mục 13) | 38A83207B317110D |
| `MongoDB/scripts/security/run-c5-privileged-write-probes.mjs` | Tạo mới (mục 14) | C0102A6D9E5E4705 |
| `MongoDB/benchmark/extension/security-write-probes/c5-write-probes.json` | Bị bản 3 ghi đè (E13, generatedAt 2026-12-17T13:49:37.266Z) | 220FD4380DBE83CB |
| `MongoDB/benchmark/extension/security-write-probes/decrypt-passthrough-scan.json` | Tạo mới (E14, generatedAt 2026-12-17T13:49:53.168Z) | 3D271AB84DDBDAD3 |
| `MongoDB/benchmark/extension/security-write-probes/c5-privileged-write-probes.json` | Tạo mới (E15, generatedAt 2026-12-17T13:50:51.544Z) | 5D8803EF6EBC1D2F |
| `DE_CUONG_BAN_MOI.md` | Viết lại thành bản 3 | 174DB644E6EC21A3 |
| `NHAT_KY_THAO_TAC_CLAUDE_2026-12-17.md` | Thêm ghi chú đầu tệp và mục 11–14 | — |
| `PROMPT_DOI_CHIEU_V3.md` | Prompt đối chiếu đợt 3 | — |

Những thứ đợt 3 không động tới:
- `init-rbac.js` vẫn có mã băm FDC52FA7E4B319DC.
- Không chạy SEC, ma trận tấn công, seed hay benchmark. Không dựng lại container.
- `MongoDB/logs/security-events.jsonl` không được ghi thêm: dòng cuối vẫn là SEC22 lúc 12:24:05.969Z.

Ghi chú về danh sách đợt 2 (Codex V2, F04): `benchmark/datasets/C5-10000.json`, `PROMPT_DOI_CHIEU.md` (bản gốc), `DOI_CHIEU_CODEX.md` và `DOI_CHIEU_ANTIGRAVITY.md` có mtime sau 19:25. Hai tệp đầu thuộc cuối đợt 1 (mục 2 và 4). Hai tệp sau do Codex và Antigravity viết, Claude chỉ đọc.

## 12. Script WP bản 3 và các lượt chạy

Thay đổi so với bản 2:
- Byte đầu của ciphertext giả là 0xFF. Byte 0x00 ở bản 2 là marking FLE1 "intent-to-encrypt", nên chú thích ở bản 2 sai.
- Lỗi từ chối được phân theo mã: 13 (RBAC), 121 (`$jsonSchema`), 166 (view).
- Canary được dọn trong `finally`.
- Ghi thông tin host (CPU, số luồng, RAM, nền tảng, Node, libmongocrypt), không ghi hostname.
- Thêm WP6–WP9: `$merge` từ view vào `employees`; `$out` ra collection mới, không ra `employees`; insert vào view; đọc key vault; `deleteOne` canary; `collMod` không tùy chọn.

Các lượt chạy, tất cả từ `MongoDB/`:
1. `node scripts/security/run-c5-write-probes.mjs`
   - 12/12 phép thử bị từ chối với code 13.
   - Script dừng ở bước kiểm cuối khi gọi `listCollections`, vì hr_manager không có quyền này.
   - Lệnh xóa canary đã chạy trước đó. Claude kiểm riêng bằng hr_manager: còn 10.000 employee, 0 canary.
   - Lượt này không ghi tệp kết quả: mã băm vẫn là 214A4F70….
2. Sửa script: không dùng `listCollections` nữa, việc có collection `$out` sót lại hay không suy ra từ kết quả WP7. Chạy lại cùng lệnh. Kết quả:
   - 12/12 bị từ chối với code 13.
   - 5 canary được xóa; số employee 10.000 trước và sau.
   - Không có collection `$out` sót lại.

## 13. Quét decrypt có lưu dữ liệu gốc (E14)

Lệnh: `node scripts/security/scan-decrypt-passthrough.mjs`.
- Script chỉ chạy phía client, đọc key vault qua hr_manager, không ghi vào MongoDB.
- Cả hai kiểu phần đệm (cố định và ngẫu nhiên) đều cho 245/256 PASSTHROUGH và 11/256 ERROR, ở các byte 1, 2, 4, 6, 7, 9, 11, 14, 15, 16, 17.
- Kết quả trùng với lượt quét bằng script tạm ở mục 9 và với kết quả của Antigravity. Từ nay đã có dữ liệu gốc để đối chiếu.

## 14. WPM1–WPM5 với `application_user` và hr_manager (E15)

Lệnh: `node scripts/security/run-c5-privileged-write-probes.mjs`.

1. **Lượt 1, hỏng.**
   - Phần của `app` chạy đủ 7 phép, cả 7 đều được server thực hiện. WPM5 của `app` đã xóa 8/8 canary của chính nó.
   - Phần của hr_manager hỏng ở bước tạo canary. Validator từ chối (code 121) vì `employeeCode` chứa "HR_MANAGER", có dấu gạch dưới, mà mẫu là `^[A-Z0-9-]{3,80}$`.
   - Bước dọn trong `finally` xóa 0, vì không còn canary nào; số employee 10.000.
   - Script dừng trước khi ghi tệp kết quả.
2. **Sửa và chạy lại.** Mã tài khoản đổi thành APP/HRM. Chạy lại cả hai tài khoản. Kết quả:
   - 14/14 RISK_CONFIRMED, chi tiết ở đề cương bản 3.
   - Bước dọn cuối xóa 0 canary, vì WPM5 của mỗi tài khoản đã xóa hết canary của mình; số employee 10.000.

Mọi thao tác ghi đều có filter theo `_id` của canary hoặc theo tiền tố `^WPROBE-PRIV-<run>-<APP|HRM>-`. Pipeline `$merge` bắt đầu bằng `$match` theo tiền tố đó.

Thông báo lỗi của server ở WP1b và ở lượt WPM hỏng có in lại nội dung canary (dữ liệu tổng hợp, không có dữ liệu thật).

## 15. Xác nhận của nhóm, đề cương bản 3.1

Ngày 17/12/2026, nhóm xác nhận ba điểm:
1. Lý do chọn embedding là lý do đã viết trong v3.0. Đoạn văn phải theo v3.0.
2. Đợt chạy ngày 26/11/2026 dùng máy Intel Core i7-14700K.
3. Người chạy đợt đó là Phạm Quang Huy.

Thao tác:
- Sao lưu bản 3 vào `_luu_tru_claude/2026-12-17-ban-3/`. Mã băm bản sao:
  - DE_CUONG_BAN_MOI.md: 174DB644E6EC21A3
  - Bản ghi này, trước khi thêm mục 15: 56D0A4F603049CCA
  - PROMPT_DOI_CHIEU_V3.md: 966304FF02218FDE
- Sửa ghi chú E của DE_CUONG_BAN_MOI.md theo v3.0:
  - Nguồn: mục 2.4 (đoạn mở đầu, Bảng 2.2, đoạn sau bảng) và mục 4.3 (đoạn sau bảng collection).
  - Bỏ câu "tối ưu truy vấn trước rồi mới áp RBAC" vì v3.0 không có ý này.
  - Ý về `salaries` lấy từ `seed.mjs:93` và SEC05.
- Sửa ghi chú G:
  - Thêm quy ước "Theo xác nhận của nhóm".
  - Cột máy đo của E3–E6 ghi là i7-14700K theo xác nhận của nhóm, kèm ghi chú rằng tệp kết quả không ghi host.
  - Đoạn sau bảng đổi theo.
- Sửa bảng B (dòng "Hạn chế và tính hợp lệ") và mục C.5: "E4–E12" đổi thành "E3–E12". Nguồn được tách thành E3–E6 theo nhóm và E7–E12 theo nhật ký.
- Thêm bảng "Bản 3 → bản 3.1".
- Thêm ghi chú cập nhật vào PROMPT_DOI_CHIEU_V3.md, sửa Việc 4 của Codex và Việc 5 của Antigravity.

Mã băm sau khi sửa:
- DE_CUONG_BAN_MOI.md: FDD26144755E6C14
- PROMPT_DOI_CHIEU_V3.md: 73BFB9AF4D7CADB1

Không chạy lab, không sửa Word, mã nguồn hay tệp kết quả.

## 16. Đợt 4: đọc đối chiếu V3, quét decrypt bản 2, đề cương bản 4

Đầu vào: DOI_CHIEU_CODEX_V3.md (mtime 21:14) và DOI_CHIEU_ANTIGRAVITY_V3.md (mtime 21:06). Hai tệp do Codex và Antigravity viết, Claude chỉ đọc.

**Sao lưu trước khi sửa:**

| Tệp | Bản sao | SHA-256 (16 ký tự đầu) |
|---|---|---|
| DE_CUONG_BAN_MOI.md bản 3.1 | `_luu_tru_claude/2026-12-17-ban-3.1/` | FDD26144755E6C14 |
| Bản ghi này, trước mục 16 | `_luu_tru_claude/2026-12-17-ban-3.1/` | D963938CACD37FE5 |
| PROMPT_DOI_CHIEU_V3.md | `_luu_tru_claude/2026-12-17-ban-3.1/` | 73BFB9AF4D7CADB1 |
| decrypt-passthrough-scan.json (E14) | `MongoDB/benchmark/extension/_archive/2026-12-17-scan-ban-1/` | 3D271AB84DDBDAD3 |
| scan-decrypt-passthrough.mjs bản 1 | `MongoDB/scripts/security/_archive_ban_truoc/scan-decrypt-passthrough.rev1.mjs` | 38A83207B317110D |

`lib/probe-common.mjs` không được sao lưu trước khi sửa. Thay đổi duy nhất là chú thích ở dòng 40–41:
- Câu cũ: "96 bytes, first byte 0xFF: not an FLE blob subtype value (0 is the FLE1 intent-to-encrypt marking), so libmongocrypt < 1.20.5 passes it back unchanged (CVE-2026-106434). firstByte can be overridden."
- Mã băm cũ: A6799DDC5CC2E8FB. Mã chạy không đổi.

**Sửa mã:**
- `scan-decrypt-passthrough.mjs` bản 2: khi decrypt trả về Binary, so subtype và từng byte với đầu vào (PASSTHROUGH_IDENTICAL / PASSTHROUGH_ALTERED), lưu SHA-256 vào/ra từng dòng, thêm `scriptRevision: 2` và phạm vi vào `note`.
- `lib/probe-common.mjs`: chỉ sửa chú thích về byte 0xFF.

**Lượt chạy E16:**
- Lệnh: `node scripts/security/scan-decrypt-passthrough.mjs`, chạy từ `MongoDB/`. Chỉ chạy phía client, đọc key vault qua hr_manager, không ghi vào MongoDB.
- `generatedAt` 2026-12-17T14:18:22.713Z.
- Cả hai kiểu đệm: 245 PASSTHROUGH_IDENTICAL, 11 ERROR, cùng tập byte lỗi như E14. Claude kiểm lại từ JSON: mọi dòng PASSTHROUGH có `inputSha256 = outputSha256` và `outputSubtype = 6`; mỗi nhánh đủ 256 giá trị byte đầu.
- Dòng cuối `MongoDB/logs/security-events.jsonl` vẫn là SEC22 lúc 12:24:05.969Z. `init-rbac.js` vẫn là FDC52FA7E4B319DC.

**Kiểm lại một số nhận định của hai bên trước khi sửa đề cương:**
- `statistical-analysis.mjs:47,89,136,146` và `lib/inferential.mjs:215`: −3,327 / −3,92 / −4,928% là trung vị qua 16 tổ hợp, không phải trung bình từng lượt như quyết định 10 đã ghi.
- `run-security-tests.mjs:116`: SEC11 chỉ kiểm kết nối TLS với CA tin cậy thành công.
- `init-rbac.js:22–30`: system_admin chỉ có role trên `secure_hr_db`.
- Script WP, WPM: WP9a/WP9b là hr_staff; WPM5 là `deleteMany`; WP8a dùng `canaryDocument`.
- v3.0: T1–T9 ở mục 3.2, Bảng 3.2.

Kết quả sửa đề cương xem bảng "Bản 3.1 → bản 4" trong DE_CUONG_BAN_MOI.md.

**Mã băm sau khi sửa:**
- DE_CUONG_BAN_MOI.md: 415893F5AB49E435
- scan-decrypt-passthrough.mjs: 511ADCF591E6323E
- lib/probe-common.mjs: 463E55A08881F28D
- decrypt-passthrough-scan.json (E16): 132B44FE5320D577

Không sửa Word, `init-rbac.js`, SEC, ma trận tấn công, benchmark, WP hay WPM. Không chạy lệnh ghi trên lab.

Tệp mới cuối đợt 4: PROMPT_DOI_CHIEU_V4.md (SHA-256 39C773C858505F49), yêu cầu Codex và Antigravity ghi DOI_CHIEU_CODEX_V4.md và DOI_CHIEU_ANTIGRAVITY_V4.md.

## 17. Đợt 5: đọc đối chiếu V4, đề cương bản 4.1

Đầu vào: DOI_CHIEU_CODEX_V4.md (mtime 21:42) và DOI_CHIEU_ANTIGRAVITY_V4.md (mtime 21:30), chỉ đọc. Hai bên kết luận không còn điểm nào chặn việc viết Chương 4–5.

Sao lưu bản 4 vào `_luu_tru_claude/2026-12-17-ban-4/`:
- DE_CUONG_BAN_MOI.md: 415893F5AB49E435
- Bản ghi này, trước mục 17: 92A03897D6A384E4
- PROMPT_DOI_CHIEU_V4.md: 39C773C858505F49

Claude kiểm lại trước khi sửa: `generate-chapter5.mjs:24–28` lấy trung vị của `incrementalThroughputLossPercent` qua các tổ hợp, nên "loss" cũng là trung vị qua 16 tổ hợp (đúng như Codex T03 và Antigravity mục 4).

Chỉ sửa câu chữ của DE_CUONG_BAN_MOI.md, xem bảng "Bản 4 → bản 4.1". Mã băm sau khi sửa: 6909FC58D9ACD14A.

Không chạy lab. Không sửa mã nguồn, tệp kết quả hay Word.

## 18. Đợt 6: viết bản thảo Chương 4 và Chương 5

Đầu vào: đề cương bản 4.1 và v3.0 (bản trích văn bản trong scratchpad của phiên). Nhóm duyệt việc viết sau khi có kết quả V4.

**Tệp mới:**
- CHUONG_4_BAN_THAO.md. Mã băm cuối: 7E0D5EA0CFE06957.
- CHUONG_5_BAN_THAO.md. Mã băm: 941E2E163B2B8634.
- `MongoDB/benchmark/scripts/extra/rbac-reanalysis-8-workloads.mjs` (EE0F5044F2EAB2EC). Script chỉ đọc `benchmark/raw/C1` và `benchmark/raw/C2` của E1.
- `MongoDB/benchmark/extension/reanalysis/rbac-8-workloads.json` (7A88B5B98AB1678B), E17, sinh lúc 2026-12-17T14:50:14.467Z. Kết quả: p50 +2,340411%, mean +4,573255%, khớp số Codex và Antigravity tính độc lập.

Lần thử đầu của Claude định nghĩa "mean" là trung vị của mean từng lượt và ra 3,553%, không khớp. Định nghĩa đúng là trung bình của mean từng lượt (trùng với mean gộp). Tệp E17 chỉ chứa kết quả của định nghĩa đúng.

**Sửa DE_CUONG_BAN_MOI.md (ghi chú G):**
- Thêm dòng E1-VAL (kiểm tra thứ tự đảo C4 → C3, `evidence/validation/c4-vs-c3-negative-overhead-validation.json`, 22/08/2026 11:08:03 UTC, tệp không ghi máy). Mã băm trước khi thêm: 6909FC58D9ACD14A; sau: D4A638C3A4389B50.
- Thêm dòng E17. Mã băm sau: AF71A833C4340DC6.
- Không đổi số bản của đề cương, không sao lưu riêng: chỉ thêm hai dòng vào bảng nguồn gốc.

**Kiểm lại khi viết Chương 5** (chỉ đọc):
- `rcbd-analysis.json`: 120 bản ghi, 0 lỗi, một checksum; 4 lần đo nhiễu; Holm trên 40 phép; C4/C0 dùng Bonferroni.
- `rcbd-layer-summary.csv`, `rcbd-tests.csv`: các số của Bảng 5.7–5.8; C2/C1 chỉ 10–13/20 khối tăng ở từng workload.
- Tính lại từ `rcbd-descriptive.csv`: Δ của Bảng 6.15 v3.0 khớp (+1,04/+0,54/+5,24/+11,96/+10,39%; W10 +3,52/+2,26/+8,57/+23,98/+23,36%).
- Tính lại từ `extension/rcbd/raw/`: khoảng C1/C0 theo khối ở W2 (−9,7 đến +7,5%), W8 (−64,5 đến +35,7%), W9 (−67,7 đến +62,0%).
- `extension/rcbd/evidence/environment-C4.json`: i7-14700K, 31,769 GiB, Docker 29.8.2; `evidence/environment-C4.json` (E1): Docker 29.6.2.
- E7, E9 đều 22/22. E8: WP1–WP3 ACCEPTED, WP4 REJECTED, WP5 NO_MATCH. E11: 9/9 BLOCKED.
- `scripts/seed/seed.mjs:10–36, 95–104`: validator và view. `init-rbac.js`: quyền của auditor, hr_manager, `application_user` ở C4 và C5.

**Trạng thái lab:** không chạy lệnh nào trên MongoDB trong đợt này. `init-rbac.js` vẫn là FDC52FA7E4B319DC.

Không sửa Word, mã nguồn của lab, tệp kết quả SEC, ma trận, benchmark, WP hay WPM.

Tệp mới cuối đợt 6: PROMPT_DOI_CHIEU_V5.md (SHA-256 C94D14D50DE9E7FD), yêu cầu Codex và Antigravity ghi DOI_CHIEU_CODEX_V5.md và DOI_CHIEU_ANTIGRAVITY_V5.md.

Codex chặn prompt V5 vì bộ lọc an ninh mạng, kể cả bản viết trung tính. Tệp thêm:
- PROMPT_DOI_CHIEU_V5_CODEX_TRUNG_TINH.md (EB7AF82A2A773455): cùng phạm vi, diễn đạt trung tính. Bị chặn.
- PROMPT_DOI_CHIEU_V5_CODEX_HIEU_NANG.md (258E7EF661133326): chỉ phần hiệu năng và thống kê.
- PROMPT_DOI_CHIEU_V5.md thêm Việc 7 cho Antigravity (đối chiếu phần bảo mật nếu Codex không làm được). Mã băm mới: 20935A792B9C6673.

## 19. Đợt 7: đọc đối chiếu V5, sửa bản thảo Chương 4–5 thành bản 2

Đầu vào, chỉ đọc: DOI_CHIEU_CODEX_V5.md (mtime 22:47; Codex chỉ kiểm phần hiệu năng và thống kê theo PROMPT_DOI_CHIEU_V5_CODEX_HIEU_NANG.md) và DOI_CHIEU_ANTIGRAVITY_V5.md (mtime 22:16; có làm Việc 7, đối chiếu phần bảo mật).

Sao lưu bản 1 vào `_luu_tru_claude/2026-12-17-chuong-4-5-ban-1/`: CHUONG_4_BAN_THAO.md 7E0D5EA0CFE06957, CHUONG_5_BAN_THAO.md 941E2E163B2B8634.

Claude kiểm lại trước khi sửa (chỉ đọc):
- `benchmark-summary.csv`: trung vị `incrementalLatencyOverheadPercent` của C2 là 4,03435 (Codex P09 đúng); `statistical-layer-summary.csv` ghi 4,035.
- `run-randomized-blocks.mjs:91–93`: warm-up `min(200, operations)` mỗi workload, `aggregationOperations: 3` (Codex R02 đúng).
- `analyze-randomized-blocks.mjs:107–162`: độ nhạy là `paired.meanDiff / mean(a)`; CI cấp lớp là `bootstrapCi(changes)` trên 8 ước lượng (Codex R04, R11; Antigravity OV-05 đúng).
- Tính lại từ `extension/rcbd/raw/`: ln tỷ số C4/C3 W1 ở khối 17 là −1,403; cỡ hiệu ứng 0,303 có khối 17, 2,521 nếu bỏ (Antigravity 3.2 đúng).
- `rcbd/raw/*.json`: không có khóa lấy mẫu tài nguyên (RCBD không đo CPU, RAM).
- E11, A2: chi tiết có cả `salaries` và drop `attack_canary` (Antigravity V7-06 đúng).
- Tìm web (mongodb.com): trang Views v8.0 ghi view chỉ đọc. Claude chỉ đọc kết quả tìm kiếm, chưa mở trang.

Danh sách sửa ở phần "Ghi chú cho nhóm" của từng bản thảo. Mã băm sau khi sửa: CHUONG_4_BAN_THAO.md 22E21884D01A9070; CHUONG_5_BAN_THAO.md 8B75580E8E8E7A3D.

Không chạy lab. Không sửa Word, đề cương, mã nguồn hay tệp kết quả.

## 20. Đợt 8: viết bản thảo Chương 6

Tệp mới: CHUONG_6_BAN_THAO.md. Nguồn: v3.0 mục 6.6–6.8 và 6.10, đề cương bản 4.1 (mục A, B, C.3).

Kiểm lại từ tệp nguồn (chỉ đọc): `extension/encrypted-query/encrypted-query.json` (E4), `extension/key-management/key-management.json` (E5), `extension/replica-qe/replica-qe.json` (E6); `benchmark/scripts/run-encrypted-query.mjs`, `run-replica-qe.mjs`, `scripts/rs-lab.mjs`, `docker/rs/compose.yml`, `docker/rs/mongod.conf`, `scripts/certs/generate-certs.mjs:106–125` (chỉ đọc đoạn sinh cấu hình chứng chỉ, không mở khóa), `scripts/lib/dataset.mjs:24,33`.

Phát hiện khi kiểm:
- Mức đoán mù của phép phụ trợ độc lập là 5,59%, không phải 5,41% như Bảng 6.11 của v3.0.
- R với phụ trợ độc lập khôi phục 0,02% (2 bản ghi), v3.0 viết 0,00%.
- RS05: mốc thời gian bắt đầu trước khi mở kết nối mới; mỗi secondary kiểm bằng kết nối mới, thăm dò 50 ms, tuần tự. 45,6 / 110,3 / 121,4 ms không phải độ trễ sao chép.

Mã băm CHUONG_6_BAN_THAO.md ghi ở dòng dưới. Không chạy lab. Không sửa Word, đề cương, mã nguồn hay tệp kết quả.
- CHUONG_6_BAN_THAO.md: 0B8D88340574D016

Tệp mới cuối đợt 8: PROMPT_DOI_CHIEU_V6.md (DF7BF91ABDA5AE75), yêu cầu Codex và Antigravity ghi DOI_CHIEU_CODEX_V6.md và DOI_CHIEU_ANTIGRAVITY_V6.md. Codex chỉ nhận phần hiệu năng và lưu trữ.

## 21. Đợt 9: đọc đối chiếu V6, sửa Chương 6 thành bản 2, Chương 4–5 thành bản 3

Đầu vào, chỉ đọc: DOI_CHIEU_CODEX_V6.md và DOI_CHIEU_ANTIGRAVITY_V6.md.

Sao lưu trước khi sửa vào `_luu_tru_claude/2026-12-17-truoc-sua-V6/`: CHUONG_4 (22E21884D01A9070), CHUONG_5 (8B75580E8E8E7A3D), CHUONG_6 (0B8D88340574D016), DE_CUONG_BAN_MOI.md (AF71A833C4340DC6).

Claude kiểm lại trước khi sửa (chỉ đọc):
- Tính lại từ `extension/rcbd/raw/`: trung vị C4/C3 của W1 là 18,3955%, nên làm tròn thành 18,40% (Codex V6-03 đúng).
- `run-replica-qe.mjs`: 1.501,3 là trung bình của 50 dải đầu; insert đơn đo sau khi tạo index P/D; số liệu lưu trữ lấy ở cuối phần QE (Codex V3-08, V3-12, V3-13 đúng).
- `replica-qe.json`: 163.150 = (10.000 + 2.550) × 13. ESC và ECOC gồm cả metadata của 2.550 bản ghi thử đã xóa. Tỷ số lưu trữ quy về 10.000 document khoảng 16,18 (ước tính). Hai bên phản biện chưa nêu điểm này.
- Đã tải và đọc các trang tài liệu v8.0: Write Concern, QE limitations, Manage collections, compactStructuredEncryptionData, collStats, totalIndexSize, Views.

Sửa: danh sách ở phần "Ghi chú cho nhóm" của từng bản thảo. Đề cương: hai ý ở mục C.3 (thứ tự đo insert, ghi chú về 17,47 lần).

Mã băm sau khi sửa: CHUONG_4 A61FCB5E43974EC7; CHUONG_5 BA3B11F5C57B1206; CHUONG_6 DF2F6D0F67871D63; DE_CUONG_BAN_MOI.md 7B58C7545FD20154.

Không chạy lab. Không sửa Word, mã nguồn hay tệp kết quả.

## 22. Đợt 10: viết bản thảo Chương 3, sửa nhỏ Chương 4–5 (bản 4)

Tạo CHUONG_3_BAN_THAO.md và thư mục `hinh_moi/` (Hình 3.1: `ve_hinh_3_1.py`, PNG, SVG).

Sao lưu trước khi sửa vào `_luu_tru_claude/2026-12-17-truoc-chuong-3/`: CHUONG_4 (A61FCB5E43974EC7), CHUONG_5 (BA3B11F5C57B1206).

Kiểm lại từ tệp nguồn (chỉ đọc): `docker/c0`–`c4`, `docker/shared/init-rbac.js`, `scripts/seed/seed.mjs`, `scripts/lib/` (dataset, config, encryption), `scripts/security/run-security-tests.mjs`, `run-attack-matrix.mjs`, `benchmark/scripts/run-benchmark.mjs`, `lib/workloads.mjs`, `summarize.mjs`, `attack-matrix.json`, các tệp môi trường, 800 tệp `raw/`. Không mở `.env`, `keys/` hay khóa riêng trong `certs/`.

Phát hiện chính:
- Hình 4.1 của v3.0 vẽ mã hóa và truy cập khóa ở phía MongoDB; thực tế ở client.
- Tên control trong ma trận do script gán sẵn, không lấy từ thông báo lỗi. Chương 4 bản 3 chép câu sai này từ v3.0; đã sửa.
- 350/800 lượt không có mẫu trong cửa sổ đo, nhưng chỉ 62/800 cửa sổ ngắn hơn 500 ms.

Sửa Chương 4, 5: danh sách "Bản 4" trong phần ghi chú của từng tệp. Không đổi số liệu nào.

Mã băm: CHUONG_3 4C25966991C9026E; CHUONG_4 57A18D63177CFBBC; CHUONG_5 F3F2E158A6C4BC9D; hinh_3_1_kien_truc_lab.png 5E3F856A6D050F49.

Không chạy lab. Không sửa Word, đề cương, mã nguồn hay tệp kết quả.

Tệp mới cuối đợt 10: PROMPT_DOI_CHIEU_V7.md (79D2DDFF8FD65B9A), yêu cầu Codex và Antigravity ghi DOI_CHIEU_CODEX_V7.md và DOI_CHIEU_ANTIGRAVITY_V7.md. Codex chỉ nhận phần dữ liệu, môi trường và quy trình đo.

## 23. Đợt 11: đọc đối chiếu V7, sửa Chương 3 thành bản 2, Chương 4–5 thành bản 5

Đầu vào, chỉ đọc: DOI_CHIEU_CODEX_V7.md và DOI_CHIEU_ANTIGRAVITY_V7.md.

Sao lưu trước khi sửa vào `_luu_tru_claude/2026-12-17-truoc-sua-V7/`: CHUONG_3 (4C25966991C9026E), CHUONG_4 (57A18D63177CFBBC), CHUONG_5 (F3F2E158A6C4BC9D), DE_CUONG_BAN_MOI.md (7B58C7545FD20154), `hinh_moi/`.

Claude kiểm lại trước khi sửa (chỉ đọc):
- Đếm lại từ `raw/`: 1.791 mẫu, 1.139 trong cửa sổ, 652 hoàn tất sau cửa sổ; 350 lượt thiếu mẫu là trọn bảy tổ hợp (W7; W8, W9 với 5, 10, 20 client), hai bên phản biện chưa nêu điểm này. Thứ tự workload giống nhau ở cả 10 lần lặp; W6 luôn cuối (Codex đúng).
- `mongodb-system.log` của E1-SEC', E7, E9: client Windows build 10.0.26300, trùng khóa `host` trong tệp E13 (Ryzen) và khác máy i7 (10.0.22631). Vì vậy không hạ máy đo của E7 như Antigravity đề nghị.
- `run-attack-matrix.mjs`: A3 chỉ kiểm `citizenId`, không lưu `baseError` ở C5 (Antigravity đúng). SEC16 của E9 ghi "not authorized".

Sửa: danh sách trong phần "Ghi chú cho nhóm" của từng bản thảo. Đề cương: cột máy đo của E1-SEC', E7, E9 ở ghi chú G và câu về máy đo ở phần hạn chế nguồn gốc. Không đổi số liệu nào.

Mã băm sau khi sửa: CHUONG_3 EC53DE875DF01AF6; CHUONG_4 AD0C4F99BF1B96AD; CHUONG_5 978E8B1F9D1BDBE0; DE_CUONG_BAN_MOI.md E781796AE4B0422F; hinh_3_1_kien_truc_lab.png 0328E76791465DD1.

Không chạy lab. Không sửa Word, mã nguồn hay tệp kết quả.

## 24. Đợt 12 (17–18/12/2026): viết Chương 1, 2, phần đầu/cuối và ghép báo cáo Word

Sao lưu trước khi làm: `_luu_tru_claude/2026-12-17-truoc-ghep-word/` (bản thảo Chương 3–6, đề cương, nhật ký, `hinh_moi/`).

Tạo mới: CHUONG_1_BAN_THAO.md, CHUONG_2_BAN_THAO.md, PHAN_DAU_CUOI_BAN_THAO.md, TAI_LIEU_VA_VIET_TAT.md (66 tài liệu), `hinh_moi/hinh_2_2_phong_ve_nhieu_lop.*`, `cong_cu/ghep_word.py`, `cong_cu/cap_nhat_muc_luc.ps1`, báo cáo BanMoi (.docx và .pdf).

Sửa câu chữ ở Chương 3–6, không đổi số liệu: bỏ nhắc "v3.0" trong thân bài; dịch cột kỳ vọng/kết quả của Bảng 4.1 và 5.3 sang tiếng Việt; nhắc mọi bảng và hình trong văn bản; sửa "W5 và W10 là hai workload thực sự mã hóa" thành "hai trong ba workload có mã hóa"; đánh số phụ lục PL.1–PL.2; Bảng 4.11 dòng A3 dùng dấu phẩy thay dấu gạch chéo; Bảng 5.13 dòng TLS dẫn mục 5.1.1 thay vì ghi lại tên tham số.

Kiểm tra bản cuối: 137 trang, 63 bảng, 18 ảnh (logo và 17 hình); số bảng/hình liên tục; mục lục và danh mục trỏ đúng trang; 66 tài liệu đều được trích; mọi con số trong bản thảo Chương 1–6 có trong bản Word; xem bằng mắt toàn bộ trang dựng bằng Microsoft Word 16. Các bản dựng trước đó dùng WPS (lệnh COM Word.Application trên máy này mở WPS).

Không chạy lab. Không sửa ba tệp Word cũ, mã nguồn hay tệp kết quả.

Mã băm:
- CHUONG_1_BAN_THAO.md 85B6521ED60581E6
- CHUONG_2_BAN_THAO.md B09B97E5B70BD177
- CHUONG_3_BAN_THAO.md 2337AC0FEDA2EE79
- CHUONG_4_BAN_THAO.md 61C39058041B84AA
- CHUONG_5_BAN_THAO.md 5A56DC1DDB5709C2
- CHUONG_6_BAN_THAO.md 46333C6205C19FD5
- PHAN_DAU_CUOI_BAN_THAO.md 956A42447E2103A1
- TAI_LIEU_VA_VIET_TAT.md 66CFD15EB87F2E10
- cong_cu/ghep_word.py 045573B1DF70F30B
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi.docx 28C81F13A4F74E0F
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi.pdf DD6BADF00D638988
- Bao_cao_CSDLNC_MongoDB_Security_NangCap.docx CF49C5795D1124FA
- Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx 1A2C6F0AD362CF1E
- CSDLNC_MongoDB_Security_v3.0.docx 9CC8DBF64073B415

## 25. Đợt 13 (18/12/2026): sửa theo đối chiếu V8, cỡ chữ bảng, chuyển Bảng 4.4

Sao lưu trước khi làm: `_luu_tru_claude/2026-12-18-truoc-sua-V8/` (bản thảo, đề cương, `ghep_word.py`, `cap_nhat_muc_luc.ps1`, `hinh_moi/`, báo cáo BanMoi .docx/.pdf cũ).

Nội dung (không đổi số liệu đo):
- Lời mở đầu, Kết luận, Khuyến nghị, Hạn chế theo nhóm 2 của đề xuất V8 (SEC05 khác A3; A8 do ứng dụng chặn; RQ2 nêu MDE 6–17% và 113 lần lặp; RQ3 "độ trễ trung bình gấp 153,97 lần", QE 0/10.000, 17,47 lần là dữ liệu chưa nén cộng index trước compact; TLS dựa trên A4 và RS02–RS03; thêm TLS 1.0/1.1, mTLS, libmongocrypt 1.20.5; lương rút đều từ 20 mức).
- Chương 1: H2, vai trò hr_staff/auditor, ghi chú system_admin, Bảng 1.3 [46]. Giữ [39] = "Có" (bài báo có Mongo-honeypot tương tác cao).
- Chương 2: ghi chú Bảng 2.1, Hình 2.2; Bảng 2.4, 2.6; OST. Đã đọc PDF [46] (Aug. 10, 2023): OST là tên lược đồ, không được giải nghĩa, nên không thêm vào bảng chữ viết tắt.
- Chương 3: SEC14 kiểm "một phần" T3; Bảng PL.1 dòng E1 thêm `evidence/`.
- Chương 4: Bảng 4.4 chuyển thành Bảng PL.3 (Phụ lục D mới); Bảng 4.5–4.11 thành 4.4–4.10 ở Chương 4, 5 và phần cuối; SEC02 "Sai mật khẩu bị từ chối".
- Chương 5–6: đổi liên kết URL thành số trích dẫn [11], [12], [51]–[55] (Word không đổi); rút gọn bốn dòng mã trong Ví dụ 5.2 cho vừa phông đơn cách.
- Phụ lục B: điều kiện cài đặt (Node 20.19–24.x, Docker Compose, OpenSSL, mongodb 7.5.0, mongodb-client-encryption 7.2.1); ghi chú `npm run verify` (dựng lại C0–C4, ghi đè `security-test-results.json`); lệnh E17; cảnh báo ghi đè tệp kết quả.
- Tài liệu tham khảo: trang/DOI theo Codex cho [1]–[3], [19]–[27], [29], [33]; URL [30], [46], liên kết dự phòng [60]; [41] Art. no. 3, [42] vol. 1, [45] LNCS 10991, [55] "Encrypted Collections". Chữ viết tắt thêm AEAD, AES, COLLSCAN, HTTP, IXSCAN, SHA-256, UTC; cột đầu rộng 1700 twip.

Trình bày (`ghep_word.py`): mọi bảng 10,5 pt (dự phòng 10 pt); khối mã Consolas 10 pt; bảng thấp giữ liền một trang, bảng cao không để hàng lẻ đầu/cuối; bìa "tháng 12 năm 2026"; 4 section: bìa và phiếu chấm không số trang, mục lục đến chữ viết tắt i–xii, từ Lời mở đầu đánh 1. Khổ giấy vẫn US Letter như mẫu.

Sự cố: `cap_nhat_muc_luc.ps1` bản cũ gọi BindToMoniker trước khi Word mở tệp, nên WPS mở và lưu tệp (app.xml ghi WPS). Đã viết lại: chỉ gắn khi cửa sổ Word hiện đúng tệp, từ chối nếu phiên bản khác 16.0 hoặc tệp chỉ đọc, đóng tiến trình Word do script mở. Bản cuối do Microsoft Office Word lưu.

Kiểm tra bản cuối: 135 trang, 63 bảng, 18 ảnh; dãy Bảng/Hình/PL liên tục; 182/182 mục của mục lục và danh mục trỏ đúng trang; 66/66 tài liệu được trích; số trong bản thảo Chương 1–6 và phần đầu/cuối đều có trong Word; không còn mã nội bộ; validate.py PASSED; xem bằng mắt toàn bộ trang.

Mã băm:
- CHUONG_1_BAN_THAO.md E458173911DAC2D0
- CHUONG_2_BAN_THAO.md 4A6E7C3BFD48C61D
- CHUONG_3_BAN_THAO.md C6F823F0F066B172
- CHUONG_4_BAN_THAO.md EA9B89FC501E321E
- CHUONG_5_BAN_THAO.md 4EA844B821989A91
- CHUONG_6_BAN_THAO.md BF9F321EF6997CF0
- PHAN_DAU_CUOI_BAN_THAO.md 7B11260621C7DE56
- TAI_LIEU_VA_VIET_TAT.md AF8CDE026F30D050
- cong_cu/ghep_word.py EFDDD241CAEAE2E0
- cong_cu/cap_nhat_muc_luc.ps1 703D4AF08503CAAA
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi.docx 947A21C3CFF60EC9
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi.pdf BC61C78462460CCC
- Bao_cao_CSDLNC_MongoDB_Security_NangCap.docx CF49C5795D1124FA (không đổi)
- Bao_cao_CSDLNC_MongoDB_Security_NangCap_DinhDang.docx 1A2C6F0AD362CF1E (không đổi)
- CSDLNC_MongoDB_Security_v3.0.docx 9CC8DBF64073B415 (không đổi)

## 26. Đợt 14 (18/12/2026): sửa bản v2 của nhóm theo bản nhận xét kiểu giảng viên

Đầu vào: Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v2.docx (nhóm chỉnh tay, 126 trang). Đối chiếu với bản dựng §25 thì nhóm đã xóa 1.4.4, các đoạn mở chương, 2.6 Tiểu kết, 5.5 Tiểu kết, Khuyến nghị, Hạn chế, đoạn E1-SEC' ở 4.1, ghi chú Hình 5.3 và phần lớn "Ghi chú Bảng". Nhóm cũng đã chuyển Bảng 3.8 thành Bảng PL.1. Để giữ các chỉnh sửa tay, v3 được sửa thẳng trên v2 (cong_cu/sua_v2_thanh_v3.py) thay vì ghép lại từ bản thảo .md. Các mục bị xóa được chép nguyên khối từ bản dựng §25.

Đã sửa:
- Khôi phục 5.5 Tiểu kết, Khuyến nghị, Hạn chế và đoạn E1-SEC'. Hạn chế được bổ sung: chi phí view và kiểm tra đầu vào chưa đo, tài nguyên H2, thứ tự cố định và tài khoản root ở Chương 6.
- E18 (mới, không đo thêm): bootstrap theo khối cho CI cấp lớp của RCBD, bằng scripts/extra/rcbd-block-bootstrap.mjs. Lấy mẫu lại 20 khối, 10.000 lần, seed 20261218. Ước lượng điểm không đổi. CI của C2/C1 thành [−1,91; 2,84]%, nên RBAC không còn khác 0. Bảng 5.7 có thêm cột CI theo khối.
- W8/W9: nêu hai giả thuyết nhiễu, ghi rõ là chưa kiểm.
- Vẽ lại Hình 4.1–4.5, 5.1 (thêm IQR), 5.3, 6.3, 6.4 bằng cong_cu/ve_hinh_bao_cao.py, dùng nhãn tiếng Việt và dấu phẩy thập phân.
- Sửa ghi chú Bảng 1.1 và giải thích "21 tệp metadata".
- Bỏ số dòng mã và các nhắc lượt trung gian khỏi bài.
- Bìa: thêm tên học phần.

Chưa làm:
- Lớp/Khóa và "Sinh viên/Học viên" trên bìa, phiếu chấm: cần dữ liệu của nhóm.
- 2.6 Tiểu kết: chưa khôi phục.
- Các phép đo mới.

Bản thảo .md và ghep_word.py không còn khớp với bản Word.

Kiểm tra: 130 trang, 63 bảng, 18 ảnh; 179 mục mục lục và danh mục trỏ đúng trang; validate.py PASSED; Microsoft Office Word lưu; bìa một trang.

Mã băm:
- cong_cu/sua_v2_thanh_v3.py C91EE122B01BA519
- cong_cu/ve_hinh_bao_cao.py 177A00A0900E7639
- MongoDB/benchmark/scripts/extra/rcbd-block-bootstrap.mjs 7BCFCF284FAE4ED5
- MongoDB/benchmark/extension/reanalysis/rcbd-block-bootstrap.json 4E61777C7EAC3CBD
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v2.docx 58EEFE5EB3F79A13 (không đổi)
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.docx 4E7AA56FA55F2974
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.pdf 335BF1223C0305A4
- Ba tệp gốc NangCap, DinhDang, v3.0 không đổi (CF49C5795D1124FA, 1A2C6F0AD362CF1E, 9CC8DBF64073B415).

## 27. Đợt 15 (18/12/2026): bìa theo DinhDang, khôi phục 2.6, đo bổ sung E19

Yêu cầu: bìa giống bản DinhDang; khôi phục 2.6 nếu cần; làm các phép đo còn thiếu.

Phần Word:
- Bìa: bỏ dòng "HỌC PHẦN" do §26 thêm, và bỏ đoạn trống thừa của v2. Bìa giờ trùng DinhDang, trừ "tháng 12" (DinhDang ghi tháng 10) và màu chữ auto do nhóm đặt.
- Khôi phục 2.6 Tiểu kết chương (3 phần tử, chép từ bản dựng §25).
- E19 được đưa vào bằng cong_cu/them_e19_vao_v3.py, số đọc thẳng từ JSON:
  - mục 5.4.4 mới, Bảng 5.14, 5.15;
  - đoạn chạy lại ở 6.1.2 và 6.4.2;
  - sửa câu về tài nguyên H2 (4.5, 5.3, RQ2), về W8/W9, Tính hợp lệ nội tại và cấu trúc, Hướng phát triển;
  - thêm dòng E19 vào Bảng PL.1 và bảng tệp bằng chứng.

E19, chạy 15:37–16:43 UTC ngày 18/12 trên máy Ryzen 5 5500U của benchmark gốc (Docker 29.6.2, WSL2), bằng benchmark/scripts/extra/run-e19.mjs. Container đều dựng mới; không dùng root để đo; không ghi vào dữ liệu ngoài phần benchmark tự dọn. Docker Desktop do Claude bật và tắt lại sau khi đo.
- view-guard (C5, 20 vòng × 1.000 thao tác):
  - view employees_directory (hr_staff) so với đọc employees cùng projection (app): +7,17%, tăng ở 20/20 vòng;
  - safeEmployeeLookup: −0,62%, chỉ 9/20 vòng tăng; riêng hàm kiểm tốn 0,458 µs mỗi lần.
- resources (10 khối × C0–C5 × 8 workload, cgroup v2):
  - RAM đỉnh 266,6 MiB ở C0, 397,2 MiB ở C3 và C4;
  - CPU client C4 so với C3: +227,5 µs/thao tác ở W1 (10/10 khối), +524 µs ở W10 (10/10).
- idle: CPU nền khi rảnh 283–403 ms/s. Do mức nền này, CPU phía server theo từng lớp phần lớn không tách được khỏi nhiễu. resources-net.json là phần tính lại sau khi trừ CPU nền, không đo thêm.
- noise (C2, cpus 2 và 4, 20 vòng):
  - throttling chỉ có khi đặt 2 CPU;
  - IQR/trung vị của W8 là 17,9% với 2 CPU, 14,3% với 4 CPU;
  - không lượt nào chậm tới ×3.
- order-e4 (thứ tự ngẫu nhiên, tài khoản e19_reader chỉ có find, mật khẩu ngẫu nhiên chỉ nằm trong bộ nhớ): D ×1,16 (khớp E4), H ×1,09 (E4 là ×1,33), R 161,5 ms.
- order-e6 (thứ tự ngẫu nhiên, tài khoản app):
  - p95 insert: P 11,13 ms, D 10,97 ms, QE 22,92 ms (Bảng 6.6 ghi P 37,87 ms);
  - truy vấn bằng: QE ×1,64 so với P.
  - Lần chạy đầu lỗi Unauthorized (listCollections trên db encryption). Đã sửa bằng một keyVaultClient thường rồi chạy lại.

Kiểm tra: 135 trang, 65 bảng, 18 ảnh; 181 mục mục lục và danh mục trỏ đúng trang; validate.py PASSED; Microsoft Office Word lưu.

Mã băm:
- cong_cu/sua_v2_thanh_v3.py CA6FB1FCAFA5C692
- cong_cu/them_e19_vao_v3.py C16DBFD8FA844172
- MongoDB/benchmark/scripts/extra/run-e19.mjs C18E0EAFFA6EEC60
- MongoDB/benchmark/scripts/extra/e19-resources-net.mjs 00FC3F19A16075F8
- e19/view-guard.json 399349D3A51A3D04
- e19/resources.json 649169B01328DBDC
- e19/resources-net.json 4DD62DFE41D6DA16
- e19/idle.json 3E4035659B7959D5
- e19/noise.json C4722D59060C167A
- e19/order-e4.json 00FB1924DDD71344
- e19/order-e6.json 40C9FD438110BC8B
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.docx BC97E1116CF0AC5B
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.pdf B49E0D5055031F61
- v2 (58EEFE5EB3F79A13) và ba tệp gốc NangCap, DinhDang, v3.0 không đổi.

Bổ sung §27 trước khi push (18/12/2026): trường hostname trong 6 tệp JSON của E19 được thay bằng nhãn "[đã ẩn khi công khai; máy Ryzen 5 5500U của benchmark gốc]", và run-e19.mjs không còn ghi tên máy. Số đo không đổi. Mã băm mới:
- scripts/extra/run-e19.mjs 4865D65A1723371E
- extension/e19/idle.json 7F357ED006B2CFB9
- extension/e19/noise.json 3192571027BD3511
- extension/e19/order-e4.json 02870B00CC5FE723
- extension/e19/order-e6.json B166CAECD319D0C5
- extension/e19/resources.json 274B8EEAE6AA8A45
- extension/e19/view-guard.json BB78F38B6C2D721C

## 28. Đợt 16 (19/12/2026): dọn bản nộp, sửa Bảng 5.7, nói rõ chỗ không tách được thứ tự khỏi máy, prompt V9

- Chuyển BanMoi.docx/pdf (bản nhóm sửa tay và PDF V8 cũ) và BanMoi_v2.docx/pdf vào _luu_tru_claude/2026-12-19-ban-cu-truoc-nop/; chép thêm bản dựng 18/12 (BanMoi_ban_dung_V8_18-12.docx, 947A21C3CFF60EC9) để đối chiếu. Thư mục gốc chỉ còn v3 là bản báo cáo mới.
- Bảng 5.7: chia lại độ rộng cột (1550, 1050, 1400, 1400, 1200, 1350, 1170), không còn từ bị ngắt giữa chừng.
- 6.1.2, 6.4.2, Tính hợp lệ nội tại: nói rõ E19 chạy trên máy Ryzen còn E4, E6 trên máy i7, nên thay đổi ở H và ở p95 insert của P có thể do thứ tự chạy hoặc do khác máy.
- Viết PROMPT_DOI_CHIEU_V9.md cho Codex và Antigravity.
- Kiểm tra: 135 trang; 181 mục mục lục và danh mục đúng trang; validate.py PASSED; Microsoft Office Word lưu.

Mã băm:
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.docx 40574820CDCF28B2
- Bao_cao_CSDLNC_MongoDB_Security_BanMoi_v3.pdf 2853636C5D3A63E3
- cong_cu/them_e19_vao_v3.py C0743DCFA66DCC3D
- PROMPT_DOI_CHIEU_V9.md C36FC1CC3783CBE0
- Ba tệp gốc NangCap, DinhDang, v3.0 không đổi (CF49C5795D1124FA, 1A2C6F0AD362CF1E, 9CC8DBF64073B415).

## 29. Đợt 17 (19/12/2026): bản v4, nhóm P0 của yêu cầu biên tập theo đề cương CNTT004

- Đo mới E20 (18/12/2026, 17:52 UTC, máy Ryzen 5 5500U). C5 dựng mới, áp ba validator bằng collMod: bsonType binData; encrypt: {}; encrypt kèm keyId, algorithm, bsonType. Chạy CTRL và WPM1, 2a, 2c, 3a, 3b, 3c, 4 bằng application_user và hr_manager, chỉ trên canary. Sau mỗi biến thể kiểm số document (10.000 → 10.000). Cuối lượt, validator được trả về như lúc seed. Docker Desktop do Claude bật và đã tắt sau lượt đo.
- Dựng v4 từ v3 đã gộp run: `python -X utf8 cong_cu/sua_v3_thanh_v4.py <v3_merged.docx> <v4.docx>`. Thay đổi nội dung có Track Changes (tác giả Claude), thay đổi định dạng toàn văn không track. Cập nhật trường bằng `cong_cu/cap_nhat_muc_luc_v4.ps1`: tắt track khi cập nhật, xem ở chế độ Final, bật lại trước khi lưu, xuất PDF không markup.
- Hình 5.2 vẽ lại bằng `cong_cu/ve_hinh_5_2.py` (E1-TK và E18).
- Bảng 5.14 và 5.15 ở v3 thiếu trường SEQ nên không có trong danh mục bảng (ghi nhận ở §28 rằng đã có là sai); v4 đã thêm.
- Chi tiết từng thay đổi, các chỗ [CẦN BỔ SUNG] và những gì chưa kiểm chứng nằm ở CHANGELOG_v4.md.
- Kiểm tra: 133 trang A4; 184 mục mục lục và danh mục đúng trang; trích dẫn [1]–[67] khớp danh mục; validate.py XSD PASSED; Microsoft Office Word lưu.

Mã băm:
- Bao_cao_CSDLNC_MongoDB_Security_v4.docx 008753A9DA31F3C0
- Bao_cao_CSDLNC_MongoDB_Security_v4.pdf B0AC88031061129F
- cong_cu/sua_v3_thanh_v4.py 442B5AF49298A98A
- cong_cu/ve_hinh_5_2.py 4B78C1EFA9532869
- cong_cu/cap_nhat_muc_luc_v4.ps1 8AF99C5371A6696A
- hinh_moi/hinh_5_2_chi_phi_theo_lop.png E46EFF0FCE8AA870
- MongoDB/benchmark/scripts/extra/run-e20.mjs 4F6F4D9459F132BB
- MongoDB/benchmark/extension/e20/encrypt-validator-probes.json DF2A241298C6E0C3
- v3 (40574820CDCF28B2) và ba tệp gốc NangCap, DinhDang, v3.0 không đổi.

## 30. Đợt 18 (19/12/2026): bản v4, nhóm P1

- Dựng từ bản P0 trước khi Word cập nhật trường, qua ba bước:
  1. `python -X utf8 cong_cu/sua_v4_p1.py <v4a.docx> <v4p1.docx>`: các mục P1.1–P1.7, có Track Changes, tác giả Claude.
  2. `python -X utf8 cong_cu/can_cot_bang_v4.py <in> <out>`: cân lại cột 22 bảng, không track.
  3. `cong_cu/cap_nhat_muc_luc_v4.ps1`: Word thật cập nhật trường và xuất PDF.
- Đánh lại số 69 tài liệu tham khảo theo thứ tự trích dẫn lần đầu, không track. Bảng đổi số ở CHANGELOG_v4.md và `_luu_tru_claude/2026-12-19-v4-P1/doi_so_tltk_P1.json`.
- Tính lại cỡ hiệu ứng vững cho Bảng 5.8 trên raw/ của E2. Không chạy lab và không bật Docker.
- Vẽ lại Hình 2.1, 2.2, 3.1 ở 300 dpi; bỏ Hình 5.3. Ảnh và script cũ ở `_luu_tru_claude/2026-12-19-v4-P1-truoc/hinh_moi/`.
- Kiểm tra:
  - 136 trang A4; 184 mục mục lục và danh mục đúng trang;
  - trích dẫn [1]–[69] khớp danh mục;
  - bản không đánh số lại qua validate.py `--author Claude`;
  - 275 chèn, 28 xóa, 80 revision; Microsoft Office Word lưu.
- Bản P1 được chép vào `_luu_tru_claude/2026-12-19-v4-P1/`. Chi tiết ở CHANGELOG_v4.md.

Mã băm:
- Bao_cao_CSDLNC_MongoDB_Security_v4.docx 66A28BA81976E122
- Bao_cao_CSDLNC_MongoDB_Security_v4.pdf 92DFDA403FE682E9
- CHANGELOG_v4.md 43F2A031BD8ACB74
- cong_cu/sua_v4_p1.py C3B64362E6363D63
- cong_cu/can_cot_bang_v4.py 31B7FBC04E230FD9
- hinh_moi/ve_hinh_2_1.py A457A59C2A526C5B, hinh_2_1_phan_loai_nosql.png BE994606CDC1445F
- hinh_moi/ve_hinh_2_2.py E954E7CEEC727732, hinh_2_2_phong_ve_nhieu_lop.png 9E31D762CA389CAB
- hinh_moi/ve_hinh_3_1.py 67870AD7851C61F8, hinh_3_1_kien_truc_lab.png DE960996E0B55485
- MongoDB/benchmark/scripts/extra/rcbd-robust-effect-size.mjs 7D3D664A7FF871FF
- MongoDB/benchmark/extension/reanalysis/rcbd-robust-effect-size.json C6AEF940248E5946
- Không đổi: v3 (40574820CDCF28B2, pdf 2853636C5D3A63E3) và ba tệp gốc NangCap, DinhDang, v3.0.

## 31. Đợt 19 (19/12/2026): bản v4, nhóm P2 (văn phong)

- Dựng từ bản P1 trước khi Word cập nhật trường:
  1. `python -X utf8 cong_cu/sua_v4_p2.py <v4p1b.docx> <v4p2.docx>`: chỉ sửa câu chữ, có Track Changes, tác giả Claude, mốc 2026-12-19T12:00:00Z (P0/P1 dùng 00:00:00Z).
  2. `cong_cu/cap_nhat_muc_luc_v4.ps1`: Word thật cập nhật trường và xuất PDF.
- Nội dung: gộp gạch đầu dòng ở Diễn giải 4.3.3 và các Tiểu kết; bỏ đoạn trùng "ba cách tách quyền" ở 1.1.3; các câu brief chỉ định; 4.3.2 giải thích 4,03% (Bảng 4.6) và 4,04% (Bảng 4.7) theo tệp nguồn; giảm "Một cách giải thích" (6/7) và "X, không phải Y" (12, giữ 8); "nhóm tác giả" (11); "lab" thành "môi trường thực nghiệm" (51); đổi hoặc chú nghĩa thuật ngữ tiếng Anh; 19 nhãn tiếng Anh trong bảng.
- Vẽ lại Hình 3.1 chỉ để đổi chữ "ciphertext" trong ảnh thành "bản mã". Bản P1 của ảnh và script ở `_luu_tru_claude/2026-12-19-v4-P2-truoc/hinh_moi/`.
- Lần chạy đầu bỏ sót hai chữ "lab" đứng trước dấu hai chấm (3.3.3, Bảng 5.13) và một "Explicit CSFLE" trong lời văn (5.4.3); câu ở 6.4.2 "không bằng dung lượng" dễ đọc nhầm. Đã sửa script và chạy lại cả chuỗi. Bản của lần chạy đầu chỉ để trong scratchpad, không lưu vào dự án.
- Không chạy môi trường thực nghiệm, không bật Docker, không đổi số liệu.
- Kiểm tra:
  - validate.py: XSD PASSED; so với bản P1 `--author Claude` PASSED (3481 → 3481 đoạn);
  - tập số của văn bản chỉ đổi ở các chỗ dự kiến (4,03435; 4,035; 4,03 → 4,04; nhãn bảng 4.6 → 4.7; câu bị xóa ở 4.4.3); tập trích dẫn không đổi, thứ tự lần đầu 1..69;
  - 136 trang A4; 184 mục mục lục và danh mục đúng trang; 10 chỗ [CẦN BỔ SUNG];
  - tổng 642 chèn, 344 xóa, 22 pPrChange, 699 revision; chỉ tác giả Claude; Microsoft Office Word lưu.
- Bản P2 được chép vào `_luu_tru_claude/2026-12-19-v4-P2/`. Chi tiết ở CHANGELOG_v4.md.

Mã băm:
- Bao_cao_CSDLNC_MongoDB_Security_v4.docx EBAC05CA76CA4DA0
- Bao_cao_CSDLNC_MongoDB_Security_v4.pdf A182CDEDBD6BABDC
- CHANGELOG_v4.md 8A2644BE957D3319
- cong_cu/sua_v4_p2.py 4F68E8BF47480336
- hinh_moi/ve_hinh_3_1.py 861FF7F607594D39, hinh_3_1_kien_truc_lab.png 7130FBB008E631DE
- Không đổi: v3 (40574820CDCF28B2, pdf 2853636C5D3A63E3) và ba tệp gốc NangCap, DinhDang, v3.0.

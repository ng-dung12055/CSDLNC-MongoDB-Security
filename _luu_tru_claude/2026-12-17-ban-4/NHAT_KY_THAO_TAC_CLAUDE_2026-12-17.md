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
